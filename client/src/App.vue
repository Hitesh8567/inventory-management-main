<template>
  <div class="app-shell" :class="{ collapsed }">
    <div v-if="menuOpen" class="sidebar-backdrop" @click="menuOpen = false"></div>
    <aside id="sidebar" class="sidebar" :class="{ open: menuOpen }">
      <div class="sidebar-top">
        <div class="sidebar-brand">
          <span v-if="collapsed" class="brand-mark" aria-hidden="true">{{ brandMark }}</span>
          <template v-else>
            <span class="brand-name">{{ t('nav.companyName') }}</span>
            <span class="brand-subtitle">{{ t('nav.subtitle') }}</span>
          </template>
        </div>
        <button
          class="sidebar-toggle"
          type="button"
          :aria-label="toggleLabel"
          :title="toggleLabel"
          aria-controls="sidebar"
          :aria-expanded="!collapsed"
          @click="toggleCollapsed"
        >
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <rect x="3" y="4" width="18" height="16" rx="2" />
            <path d="M9 4v16" />
            <path :d="collapsed ? 'M14 9l3 3-3 3' : 'M17 9l-3 3 3 3'" />
          </svg>
        </button>
      </div>
      <nav class="sidebar-nav" aria-label="Main">
        <router-link
          v-for="item in navItems"
          :key="item.to"
          :to="item.to"
          :exact-active-class="item.exact ? 'active' : undefined"
          :active-class="item.exact ? undefined : 'active'"
          :title="collapsed ? t(item.label) : undefined"
          :aria-label="collapsed ? t(item.label) : undefined"
        >
          <svg class="nav-icon" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path v-for="d in item.icon" :key="d" :d="d" />
          </svg>
          <span class="nav-label">{{ t(item.label) }}</span>
        </router-link>
      </nav>
      <div class="sidebar-footer">
        <LanguageSwitcher :compact="collapsed" />
        <ProfileMenu
          :compact="collapsed"
          @show-profile-details="showProfileDetails = true"
          @show-tasks="showTasks = true"
        />
      </div>
    </aside>
    <div class="app-main">
      <div class="mobile-bar">
        <button
          class="menu-button"
          type="button"
          aria-label="Menu"
          aria-controls="sidebar"
          :aria-expanded="menuOpen"
          @click="menuOpen = !menuOpen"
        >
          <svg width="20" height="20" viewBox="0 0 20 20" fill="none" aria-hidden="true">
            <path d="M3 5h14M3 10h14M3 15h14" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
          </svg>
        </button>
        <span class="brand-name">{{ t('nav.companyName') }}</span>
      </div>
      <div class="content">
        <FilterBar />
        <main class="main-content">
          <router-view />
        </main>
      </div>
    </div>

    <ProfileDetailsModal
      :is-open="showProfileDetails"
      @close="showProfileDetails = false"
    />

    <TasksModal
      :is-open="showTasks"
      :tasks="tasks"
      @close="showTasks = false"
      @add-task="addTask"
      @delete-task="deleteTask"
      @toggle-task="toggleTask"
    />
  </div>
</template>

<script>
import { ref, onMounted, onBeforeUnmount, computed, watch } from 'vue'
import { useRoute } from 'vue-router'
import { api } from './api'
import { useAuth } from './composables/useAuth'
import { useI18n } from './composables/useI18n'
import FilterBar from './components/FilterBar.vue'
import ProfileMenu from './components/ProfileMenu.vue'
import ProfileDetailsModal from './components/ProfileDetailsModal.vue'
import TasksModal from './components/TasksModal.vue'
import LanguageSwitcher from './components/LanguageSwitcher.vue'

export default {
  name: 'App',
  components: {
    FilterBar,
    ProfileMenu,
    ProfileDetailsModal,
    TasksModal,
    LanguageSwitcher
  },
  setup() {
    const { currentUser } = useAuth()
    const { t } = useI18n()
    const route = useRoute()
    const menuOpen = ref(false)
    watch(() => route.fullPath, () => { menuOpen.value = false })

    const navItems = [
      { to: '/', label: 'nav.overview', exact: true, icon: ['M3 11l9-8 9 8', 'M5 10v10h14V10', 'M10 20v-6h4v6'] },
      { to: '/inventory', label: 'nav.inventory', icon: ['M21 8l-9-5-9 5 9 5 9-5z', 'M3 8v8l9 5 9-5V8', 'M12 13v8'] },
      { to: '/orders', label: 'nav.orders', icon: ['M9 4h6a1 1 0 0 1 1 1v1H8V5a1 1 0 0 1 1-1z', 'M8 6H6a1 1 0 0 0-1 1v13a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1V7a1 1 0 0 0-1-1h-2', 'M9 12h6', 'M9 16h6'] },
      { to: '/spending', label: 'nav.finance', icon: ['M12 3v18', 'M16.5 7.5C16 6.2 14.3 5.5 12 5.5c-2.5 0-4 1-4 2.75S9.5 11 12 11.5s4 1.2 4 3-1.5 2.75-4 2.75c-2.4 0-4.2-.8-4.7-2.2'] },
      { to: '/demand', label: 'nav.demandForecast', icon: ['M3 3v18h18', 'M7 15l4-4 3 3 6-7', 'M16 7h4v4'] },
      { to: '/restocking', label: 'nav.restocking', icon: ['M20 12a8 8 0 0 1-14 5.3', 'M4 12a8 8 0 0 1 14-5.3', 'M18 3v4h-4', 'M6 21v-4h4'] },
      { to: '/reports', label: 'nav.reports', icon: ['M14 3H7a1 1 0 0 0-1 1v16a1 1 0 0 0 1 1h10a1 1 0 0 0 1-1V7l-4-4z', 'M14 3v4h4', 'M9 13h6', 'M9 17h6'] }
    ]

    // Sidebar collapse: an explicit user choice (persisted) wins; otherwise
    // the 901-1200px range defaults to the icon rail. At <=900px the sidebar
    // is an off-canvas drawer and always shows full labels.
    const STORAGE_KEY = 'sidebarCollapsed'
    const readStored = () => {
      try {
        const v = window.localStorage.getItem(STORAGE_KEY)
        return v === 'true' ? true : v === 'false' ? false : null
      } catch (e) {
        return null // storage unavailable (privacy mode, blocked)
      }
    }
    const userChoice = ref(readStored())
    const isMidWidth = ref(false)
    const isDrawer = ref(false)
    const collapsed = computed(() => {
      if (isDrawer.value) return false
      return userChoice.value !== null ? userChoice.value : isMidWidth.value
    })
    const toggleCollapsed = () => {
      userChoice.value = !collapsed.value
      try {
        window.localStorage.setItem(STORAGE_KEY, String(userChoice.value))
      } catch (e) {
        // Ignore: choice still applies for this session
      }
    }
    const toggleLabel = computed(() => t(collapsed.value ? 'nav.expandSidebar' : 'nav.collapseSidebar'))
    const brandMark = computed(() => (t('nav.companyName') || '').trim().charAt(0).toUpperCase())

    const queries = []
    const watchQuery = (query, target) => {
      if (typeof window === 'undefined' || !window.matchMedia) return
      const mql = window.matchMedia(query)
      const update = () => { target.value = mql.matches }
      update()
      mql.addEventListener('change', update)
      queries.push(() => mql.removeEventListener('change', update))
    }
    // Registered synchronously in setup so the first paint already has the
    // right state (avoids an expanded-to-collapsed flash).
    watchQuery('(min-width: 901px) and (max-width: 1200px)', isMidWidth)
    watchQuery('(max-width: 900px)', isDrawer)
    onBeforeUnmount(() => queries.forEach(off => off()))
    const showProfileDetails = ref(false)
    const showTasks = ref(false)
    const apiTasks = ref([])

    // Merge mock tasks from currentUser with API tasks
    const tasks = computed(() => {
      return [...currentUser.value.tasks, ...apiTasks.value]
    })

    const loadTasks = async () => {
      try {
        apiTasks.value = await api.getTasks()
      } catch (err) {
        console.error('Failed to load tasks:', err)
      }
    }

    const addTask = async (taskData) => {
      try {
        const newTask = await api.createTask(taskData)
        // Add new task to the beginning of the array
        apiTasks.value.unshift(newTask)
      } catch (err) {
        console.error('Failed to add task:', err)
      }
    }

    const deleteTask = async (taskId) => {
      try {
        // Check if it's a mock task (from currentUser)
        const isMockTask = currentUser.value.tasks.some(t => t.id === taskId)

        if (isMockTask) {
          // Remove from mock tasks
          const index = currentUser.value.tasks.findIndex(t => t.id === taskId)
          if (index !== -1) {
            currentUser.value.tasks.splice(index, 1)
          }
        } else {
          // Remove from API tasks
          await api.deleteTask(taskId)
          apiTasks.value = apiTasks.value.filter(t => t.id !== taskId)
        }
      } catch (err) {
        console.error('Failed to delete task:', err)
      }
    }

    const toggleTask = async (taskId) => {
      try {
        // Check if it's a mock task (from currentUser)
        const mockTask = currentUser.value.tasks.find(t => t.id === taskId)

        if (mockTask) {
          // Toggle mock task status
          mockTask.status = mockTask.status === 'pending' ? 'completed' : 'pending'
        } else {
          // Toggle API task
          const updatedTask = await api.toggleTask(taskId)
          const index = apiTasks.value.findIndex(t => t.id === taskId)
          if (index !== -1) {
            apiTasks.value[index] = updatedTask
          }
        }
      } catch (err) {
        console.error('Failed to toggle task:', err)
      }
    }

    onMounted(loadTasks)

    return {
      t,
      navItems,
      collapsed,
      toggleCollapsed,
      toggleLabel,
      brandMark,
      menuOpen,
      showProfileDetails,
      showTasks,
      tasks,
      addTask,
      deleteTask,
      toggleTask
    }
  }
}
</script>

<style>
:root {
  --space-1: 4px; --space-2: 8px; --space-3: 12px; --space-4: 16px;
  --space-6: 24px; --space-8: 32px; --space-12: 48px;

  --bg: #f8fafc;
  --surface: #ffffff;
  --surface-muted: #f8fafc;
  --border: #e2e8f0;
  --border-strong: #cbd5e1;
  --text: #0f172a;
  --text-body: #334155;
  --text-muted: #64748b;

  --accent: #16a34a;
  --accent-strong: #15803d;
  --accent-soft: #dcfce7;
  --accent-faint: #f0fdf4;
  --focus-ring: 0 0 0 3px rgba(22, 163, 74, 0.25);

  --success-bg: #d1fae5; --success-text: #065f46;
  --warning-bg: #fed7aa; --warning-text: #92400e;
  --danger-bg: #fecaca; --danger-text: #991b1b;
  --info-bg: #dbeafe; --info-text: #1e40af;

  --radius-sm: 6px; --radius-md: 10px;
  --shadow-sm: 0 1px 2px rgba(15, 23, 42, 0.06);
  --shadow-md: 0 4px 12px rgba(15, 23, 42, 0.08);
  --shadow-lg: 0 10px 25px rgba(15, 23, 42, 0.12);

  --font-xs: 0.75rem; --font-sm: 0.8125rem; --font-md: 0.9375rem;
  --font-lg: 1.25rem; --font-xl: 1.5rem;

  --sidebar-width: 240px;
  --sidebar-width-collapsed: 72px;
}

* { margin: 0; padding: 0; box-sizing: border-box; }

body {
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
  background: var(--bg);
  color: var(--text-body);
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }

/* Shell */
.app-shell {
  display: grid;
  grid-template-columns: var(--sidebar-width) minmax(0, 1fr);
  min-height: 100vh;
  background: var(--bg);
  transition: grid-template-columns 0.2s ease;
}
.app-shell.collapsed { grid-template-columns: var(--sidebar-width-collapsed) minmax(0, 1fr); }

.sidebar {
  position: sticky;
  top: 0;
  height: 100vh;
  display: flex;
  flex-direction: column;
  background: var(--surface);
  border-right: 1px solid var(--border);
  padding: var(--space-6) var(--space-4);
  z-index: 200;
}

.sidebar-top {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: var(--space-2);
  padding-bottom: var(--space-6);
}

.sidebar-brand {
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
  padding: 0 var(--space-3);
  min-width: 0;
  overflow: hidden;
  white-space: nowrap;
}

.brand-mark {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 32px;
  height: 32px;
  border-radius: var(--radius-sm);
  background: var(--accent);
  color: #fff;
  font-weight: 700;
}

.sidebar-toggle {
  flex-shrink: 0;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: var(--space-2);
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  color: var(--text-muted);
  cursor: pointer;
}
.sidebar-toggle:hover { background: var(--accent-faint); color: var(--accent-strong); }
.sidebar-toggle:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; box-shadow: var(--focus-ring); }

.brand-name {
  font-size: var(--font-lg);
  font-weight: 700;
  color: var(--text);
  letter-spacing: -0.025em;
}

.brand-subtitle {
  font-size: var(--font-sm);
  color: var(--text-muted);
}

.sidebar-nav {
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
  flex: 1;
  overflow-y: auto;
}

.sidebar-nav a {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  white-space: nowrap;
  padding: var(--space-2) var(--space-3);
  border-radius: var(--radius-sm);
  color: var(--text-muted);
  font-size: var(--font-md);
  font-weight: 500;
  text-decoration: none;
  transition: background-color 0.15s ease, color 0.15s ease;
}

.sidebar-nav a:hover { background: var(--accent-faint); color: var(--accent-strong); }
.sidebar-nav a.active { background: var(--accent-soft); color: var(--accent-strong); font-weight: 600; }

.sidebar-nav a:focus-visible { outline: 2px solid var(--accent); outline-offset: -2px; box-shadow: var(--focus-ring); }
.nav-icon { flex-shrink: 0; }

/* Collapsed icon rail (never applied in drawer mode: collapsed is false there) */
.app-shell.collapsed .sidebar { padding-left: var(--space-3); padding-right: var(--space-3); }
.app-shell.collapsed .sidebar-top { flex-direction: column; align-items: center; }
.app-shell.collapsed .sidebar-brand { padding: 0; }
.app-shell.collapsed .sidebar-nav a { justify-content: center; padding: var(--space-3) 0; }
.app-shell.collapsed .nav-label {
  /* visually hidden; the link carries aria-label */
  position: absolute;
  width: 1px;
  height: 1px;
  overflow: hidden;
  clip: rect(0 0 0 0);
}

.sidebar-footer {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
  padding-top: var(--space-4);
  border-top: 1px solid var(--border);
}

.app-main { min-width: 0; }

.content {
  max-width: 1600px;
  margin: 0 auto;
  padding: var(--space-6) var(--space-8) var(--space-8);
  display: flex;
  flex-direction: column;
  gap: var(--space-6);
}

.main-content { flex: 1; min-width: 0; }

.mobile-bar, .sidebar-backdrop { display: none; }

.menu-button {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: var(--space-2);
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  color: var(--text-body);
  cursor: pointer;
}

@media (max-width: 900px) {
  .app-shell { grid-template-columns: minmax(0, 1fr); }
  .sidebar {
    position: fixed;
    inset: 0 auto 0 0;
    width: var(--sidebar-width);
    transform: translateX(-100%);
    transition: transform 0.2s ease;
  }
  .sidebar.open { transform: none; box-shadow: var(--shadow-lg); }
  .sidebar-toggle { display: none; }
  .sidebar-backdrop {
    display: block;
    position: fixed;
    inset: 0;
    background: rgba(15, 23, 42, 0.4);
    z-index: 150;
  }
  .mobile-bar {
    display: flex;
    align-items: center;
    gap: var(--space-3);
    padding: var(--space-3) var(--space-4);
    background: var(--surface);
    border-bottom: 1px solid var(--border);
    position: sticky;
    top: 0;
    z-index: 100;
  }
  .content { padding: var(--space-4); gap: var(--space-4); }
}

/* Page header */
.page-header { margin-bottom: var(--space-6); }
.page-header h2 {
  font-size: var(--font-xl);
  font-weight: 700;
  color: var(--text);
  margin-bottom: var(--space-1);
  letter-spacing: -0.025em;
}
.page-header p { color: var(--text-muted); font-size: var(--font-md); }

/* Stat cards */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: var(--space-6);
  margin-bottom: var(--space-6);
}

.stat-card {
  background: var(--surface);
  padding: var(--space-6);
  border-radius: var(--radius-md);
  border: 1px solid var(--border);
  box-shadow: var(--shadow-sm);
  transition: box-shadow 0.2s ease, border-color 0.2s ease;
}
.stat-card:hover { border-color: var(--border-strong); box-shadow: var(--shadow-md); }

.stat-label {
  color: var(--text-muted);
  font-size: var(--font-sm);
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  margin-bottom: var(--space-2);
}

.stat-value {
  font-size: 2rem;
  font-weight: 700;
  color: var(--text);
  letter-spacing: -0.025em;
}
.stat-card.warning .stat-value { color: #ea580c; }
.stat-card.success .stat-value { color: var(--accent-strong); }
.stat-card.danger .stat-value { color: #dc2626; }
.stat-card.info .stat-value { color: #2563eb; }

/* Cards */
.card {
  background: var(--surface);
  border-radius: var(--radius-md);
  padding: var(--space-6);
  border: 1px solid var(--border);
  box-shadow: var(--shadow-sm);
  margin-bottom: var(--space-6);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: var(--space-4);
  padding-bottom: var(--space-4);
  border-bottom: 1px solid var(--border);
}

.card-title {
  font-size: var(--font-md);
  font-weight: 700;
  color: var(--text);
  letter-spacing: -0.025em;
}

/* Tables */
.table-container { overflow-x: auto; }
table { width: 100%; border-collapse: collapse; }
thead { background: var(--surface-muted); border-top: 1px solid var(--border); border-bottom: 1px solid var(--border); }

th {
  text-align: left;
  padding: var(--space-3) var(--space-4);
  font-weight: 600;
  color: var(--text-muted);
  font-size: var(--font-xs);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

td {
  padding: var(--space-3) var(--space-4);
  border-top: 1px solid var(--border);
  color: var(--text-body);
  font-size: var(--font-sm);
}

tbody tr { transition: background-color 0.15s ease; }
tbody tr:hover { background: var(--accent-faint); }

/* Badges */
.badge {
  display: inline-block;
  padding: var(--space-1) var(--space-3);
  border-radius: var(--radius-sm);
  font-size: var(--font-xs);
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.025em;
}
.badge.success, .badge.increasing { background: var(--success-bg); color: var(--success-text); }
.badge.warning, .badge.medium { background: var(--warning-bg); color: var(--warning-text); }
.badge.danger, .badge.decreasing, .badge.high { background: var(--danger-bg); color: var(--danger-text); }
.badge.info, .badge.low { background: var(--info-bg); color: var(--info-text); }
.badge.stable { background: #e0e7ff; color: #3730a3; }

/* Buttons and inputs */
.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: var(--space-2);
  padding: var(--space-2) var(--space-4);
  background: var(--accent);
  color: #fff;
  border: 1px solid var(--accent);
  border-radius: var(--radius-sm);
  font: inherit;
  font-size: var(--font-sm);
  font-weight: 600;
  cursor: pointer;
}
.btn:hover { background: var(--accent-strong); border-color: var(--accent-strong); }
.btn.secondary { background: var(--surface); color: var(--text-body); border-color: var(--border-strong); }
.btn.secondary:hover { background: var(--surface-muted); }

input[type="text"], input[type="search"], input[type="number"], input[type="date"], input[type="email"], select, textarea {
  font-family: inherit;
  font-size: var(--font-sm);
  color: var(--text);
  background: var(--surface);
  border: 1px solid var(--border-strong);
  border-radius: var(--radius-sm);
  padding: var(--space-2) var(--space-3);
}
input:focus, select:focus, textarea:focus {
  outline: none;
  border-color: var(--accent);
  box-shadow: var(--focus-ring);
}

.loading { text-align: center; padding: var(--space-12); color: var(--text-muted); font-size: var(--font-md); }

.error {
  background: #fef2f2;
  border: 1px solid var(--danger-bg);
  color: var(--danger-text);
  padding: var(--space-4);
  border-radius: var(--radius-sm);
  margin: var(--space-4) 0;
  font-size: var(--font-md);
}
</style>
