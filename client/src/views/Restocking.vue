<template>
  <div class="restocking">
    <div class="page-header">
      <h2>{{ t('restocking.title') }}</h2>
      <p>{{ t('restocking.description') }}</p>
    </div>

    <div class="card budget-card">
      <label class="budget-label" for="budget-slider">
        {{ t('restocking.budget') }}: <strong>{{ formatCurrency(budget, currentCurrency) }}</strong>
      </label>
      <input
        id="budget-slider"
        v-model.number="budget"
        class="budget-slider"
        type="range"
        min="0"
        max="500000"
        step="5000"
      />
    </div>

    <div v-if="confirmation" class="confirmation">
      <strong>{{ t('restocking.orderPlaced') }}</strong>
      <span>{{ t('restocking.orderId') }}: {{ confirmation.id }}</span>
      <span>{{ t('restocking.expectedDelivery') }}: {{ formatDate(confirmation.expected_delivery) }}</span>
      <router-link to="/orders" class="confirmation-link">{{ t('restocking.viewOrders') }}</router-link>
    </div>
    <div v-if="submitError" class="error">{{ submitError }}</div>

    <div v-if="loading" class="loading">{{ t('common.loading') }}</div>
    <div v-else-if="error" class="error">{{ error }}</div>
    <div v-else-if="items.length === 0" class="card empty-state">{{ t('restocking.empty') }}</div>
    <div v-else>
      <div class="summary-grid">
        <div class="card summary-item">
          <div class="summary-label">{{ t('restocking.selectedTotal') }}</div>
          <div class="summary-value">{{ formatCurrency(selectedTotal, currentCurrency) }}</div>
        </div>
        <div class="card summary-item">
          <div class="summary-label">{{ t('restocking.remaining') }}</div>
          <div class="summary-value">{{ formatCurrency(remainingBudget, currentCurrency) }}</div>
        </div>
        <div class="card summary-item">
          <div class="summary-label">{{ t('restocking.leadTime') }}</div>
          <div class="summary-value">{{ t('restocking.days', { count: leadTimeDays }) }}</div>
        </div>
      </div>

      <div class="card">
        <div class="table-container">
          <table>
            <thead>
              <tr>
                <th>{{ t('restocking.table.select') }}</th>
                <th>{{ t('restocking.table.sku') }}</th>
                <th>{{ t('restocking.table.name') }}</th>
                <th>{{ t('restocking.table.trend') }}</th>
                <th class="num">{{ t('restocking.table.onHand') }}</th>
                <th class="num">{{ t('restocking.table.forecast') }}</th>
                <th class="num">{{ t('restocking.table.shortfall') }}</th>
                <th class="num">{{ t('restocking.table.quantity') }}</th>
                <th class="num">{{ t('restocking.table.unitCost') }}</th>
                <th class="num">{{ t('restocking.table.lineTotal') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in items" :key="item.sku">
                <td>
                  <input
                    type="checkbox"
                    :checked="!deselected.has(item.sku)"
                    :aria-label="item.sku"
                    @change="toggleItem(item.sku)"
                  />
                </td>
                <td><strong>{{ item.sku }}</strong></td>
                <td>{{ translateProductName(item.name) }}</td>
                <td>{{ trendLabel(item.trend) }}</td>
                <td class="num">{{ item.quantity_on_hand }}</td>
                <td class="num">{{ item.forecasted_demand }}</td>
                <td class="num">{{ item.shortfall }}</td>
                <td class="num">{{ item.recommended_quantity }}</td>
                <td class="num">{{ formatCurrency(item.unit_cost, currentCurrency) }}</td>
                <td class="num"><strong>{{ formatCurrency(item.line_total, currentCurrency) }}</strong></td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <div class="actions">
        <button
          class="place-order-btn"
          type="button"
          :disabled="selectedItems.length === 0 || submitting"
          @click="placeOrder"
        >
          {{ submitting ? t('restocking.submitting') : t('restocking.placeOrder') }}
        </button>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, watch, onMounted, onBeforeUnmount } from 'vue'
import { api } from '../api'
import { useI18n } from '../composables/useI18n'
import { formatCurrency } from '../utils/currency'

export default {
  name: 'Restocking',
  setup() {
    const { t, currentCurrency, currentLocale, translateProductName } = useI18n()

    const budget = ref(50000)
    const items = ref([])
    const remainingBudget = ref(0)
    const leadTimeDays = ref(14)
    const loading = ref(true)
    const error = ref(null)
    const submitting = ref(false)
    const submitError = ref(null)
    const confirmation = ref(null)
    // Tracks unchecked SKUs (default is checked); reset on each new recommendation set
    const deselected = ref(new Set())

    const selectedItems = computed(() => items.value.filter(i => !deselected.value.has(i.sku)))
    const selectedTotal = computed(() => selectedItems.value.reduce((sum, i) => sum + i.line_total, 0))

    const toggleItem = (sku) => {
      // Replace the Set so the ref triggers reactivity
      const next = new Set(deselected.value)
      if (next.has(sku)) next.delete(sku)
      else next.add(sku)
      deselected.value = next
    }

    // Guards against out-of-order responses when the slider moves quickly
    let requestId = 0
    const loadRecommendations = async () => {
      const current = ++requestId
      loading.value = true
      error.value = null
      try {
        const data = await api.getRestockingRecommendations(budget.value)
        if (current !== requestId) return
        items.value = data.items || []
        remainingBudget.value = data.remaining_budget
        leadTimeDays.value = data.lead_time_days ?? 14
        deselected.value = new Set()
      } catch (err) {
        if (current !== requestId) return
        error.value = t('restocking.loadError')
        console.error('Recommendations error:', err)
      } finally {
        if (current === requestId) loading.value = false
      }
    }

    // Debounce slider changes (~250ms) before fetching
    let timer = null
    watch(budget, () => {
      clearTimeout(timer)
      timer = setTimeout(loadRecommendations, 250)
    })
    onBeforeUnmount(() => clearTimeout(timer))

    const placeOrder = async () => {
      if (selectedItems.value.length === 0 || submitting.value) return
      submitting.value = true
      submitError.value = null
      confirmation.value = null
      try {
        confirmation.value = await api.placeRestockingOrder(
          selectedItems.value.map(i => ({ sku: i.sku, quantity: i.recommended_quantity }))
        )
      } catch (err) {
        submitError.value = t('restocking.orderError')
        console.error('Place order error:', err)
      } finally {
        submitting.value = false
      }
    }

    const trendLabel = (trend) => {
      const key = `trends.${trend}`
      const label = t(key)
      return label === key ? trend : label
    }

    const formatDate = (dateString) => {
      const date = new Date(dateString)
      if (!dateString || isNaN(date.getTime())) return '-'
      return date.toLocaleDateString(currentLocale.value === 'ja' ? 'ja-JP' : 'en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric'
      })
    }

    onMounted(loadRecommendations)

    return {
      t,
      currentCurrency,
      translateProductName,
      formatCurrency,
      budget,
      items,
      remainingBudget,
      leadTimeDays,
      loading,
      error,
      submitting,
      submitError,
      confirmation,
      deselected,
      selectedItems,
      selectedTotal,
      toggleItem,
      placeOrder,
      trendLabel,
      formatDate
    }
  }
}
</script>

<style scoped>
.budget-card {
  padding: 1rem 1.25rem;
  margin-bottom: 1.5rem;
}

.budget-label {
  display: block;
  margin-bottom: 0.75rem;
  color: #475569;
}

.budget-slider {
  width: 100%;
  accent-color: #475569;
}

.summary-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 1rem;
  margin-bottom: 1.5rem;
}

.summary-item {
  padding: 1rem 1.25rem;
}

.summary-label {
  font-size: 0.813rem;
  color: #64748b;
}

.summary-value {
  font-size: 1.5rem;
  font-weight: 600;
  color: #0f172a;
}

.num {
  text-align: right;
}

.empty-state {
  padding: 2rem;
  text-align: center;
  color: #64748b;
}

.actions {
  display: flex;
  justify-content: flex-end;
  margin-top: 1rem;
}

.place-order-btn {
  padding: 0.625rem 1.5rem;
  background: #334155;
  color: white;
  border: none;
  border-radius: 6px;
  font-weight: 500;
  cursor: pointer;
}

.place-order-btn:hover:not(:disabled) {
  background: #1e293b;
}

.place-order-btn:disabled {
  background: #cbd5e1;
  cursor: not-allowed;
}

.confirmation {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 1rem;
  padding: 0.75rem 1rem;
  margin-bottom: 1rem;
  background: #f0fdf4;
  border: 1px solid #bbf7d0;
  border-radius: 8px;
  color: #166534;
}

.confirmation-link {
  margin-left: auto;
  color: #166534;
  font-weight: 500;
  text-decoration: underline;
}

.error {
  margin-bottom: 1rem;
}
</style>
