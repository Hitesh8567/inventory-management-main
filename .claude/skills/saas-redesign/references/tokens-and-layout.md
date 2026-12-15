# Tokens and sidebar layout

Starting point. Adapt names and the accent color to the app; keep the structure.

## Design tokens

```css
:root {
  /* Spacing scale */
  --space-1: 4px;  --space-2: 8px;  --space-3: 12px;
  --space-4: 16px; --space-6: 24px; --space-8: 32px; --space-12: 48px;

  /* Neutrals */
  --bg: #f8fafc;          /* page background */
  --surface: #ffffff;     /* cards, sidebar */
  --border: #e2e8f0;
  --text: #0f172a;
  --text-muted: #64748b;

  /* Accent: use the app's existing one if it has one */
  --accent: #16a34a;
  --accent-strong: #15803d;
  --accent-soft: #dcfce7;

  /* Shape and depth */
  --radius-sm: 6px; --radius-md: 10px;
  --shadow-sm: 0 1px 2px rgba(15, 23, 42, 0.06);

  /* Type */
  --font-sm: 0.8125rem; --font-md: 0.9375rem; --font-lg: 1.25rem; --font-xl: 1.5rem;

  --sidebar-width: 240px;
}
```

## Shell markup (root component)

```vue
<div class="app-shell">
  <aside class="sidebar" :class="{ open: menuOpen }">
    <div class="sidebar-brand">{{ t('nav.companyName') }}</div>
    <nav class="sidebar-nav" aria-label="Main">
      <router-link v-for="item in navItems" :key="item.path" :to="item.path">
        {{ t(item.labelKey) }}
      </router-link>
    </nav>
    <div class="sidebar-footer"><!-- language switcher, profile --></div>
  </aside>
  <div class="app-main">
    <button class="menu-button" @click="menuOpen = !menuOpen" aria-label="Menu">Menu</button>
    <main class="content"><router-view /></main>
  </div>
</div>
```

Build `navItems` from the same routes and translation keys the old top nav used. Close the drawer on route change.

## Shell CSS

```css
.app-shell { display: grid; grid-template-columns: var(--sidebar-width) 1fr; min-height: 100vh; background: var(--bg); }
.sidebar { position: sticky; top: 0; height: 100vh; display: flex; flex-direction: column;
  background: var(--surface); border-right: 1px solid var(--border); padding: var(--space-6) var(--space-4); }
.sidebar-brand { font-size: var(--font-lg); font-weight: 700; padding: 0 var(--space-2) var(--space-6); }
.sidebar-nav { display: flex; flex-direction: column; gap: var(--space-1); flex: 1; }
.sidebar-nav a { padding: var(--space-2) var(--space-3); border-radius: var(--radius-sm);
  color: var(--text-muted); font-size: var(--font-md); font-weight: 500; text-decoration: none; }
.sidebar-nav a:hover { background: var(--bg); color: var(--text); }
.sidebar-nav a.router-link-exact-active { background: var(--accent-soft); color: var(--accent-strong); }
.sidebar-nav a:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
.sidebar-footer { padding-top: var(--space-4); border-top: 1px solid var(--border); }
.app-main { min-width: 0; }              /* lets wide tables scroll instead of stretching the grid */
.content { padding: var(--space-8); max-width: 1400px; }
.menu-button { display: none; }

@media (max-width: 900px) {
  .app-shell { grid-template-columns: 1fr; }
  .sidebar { position: fixed; inset: 0 auto 0 0; width: var(--sidebar-width); z-index: 200;
    transform: translateX(-100%); transition: transform 0.2s ease; }
  .sidebar.open { transform: none; box-shadow: var(--shadow-sm); }
  .menu-button { display: inline-flex; margin: var(--space-3) var(--space-4) 0; }
  .content { padding: var(--space-4); }
}
```

## Shared component styles

```css
.card { background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius-md);
  box-shadow: var(--shadow-sm); padding: var(--space-6); }
.page-header { margin-bottom: var(--space-6); }
.page-header h2 { font-size: var(--font-xl); margin: 0; }
.page-header p { color: var(--text-muted); margin: var(--space-1) 0 0; }
```

Point existing card, table and button classes at these tokens instead of adding parallel ones.
