---
name: saas-redesign
description: Redesign a Vue 3 application's UI into a modern SaaS-style interface, replacing the top navigation bar with a vertical sidebar on the left, with consistent spacing and a polished professional look. Use this skill whenever the user asks to modernize, restyle, redesign, or "make it look like a SaaS app / dashboard", wants a left sidebar or side navigation instead of a top nav, asks for consistent spacing or a design system pass, or says the UI looks dated or unpolished, even if they never say "SaaS" or "sidebar".
---

# SaaS-style redesign for a Vue 3 app

Goal: turn an app with a top nav bar into a modern SaaS layout (fixed left sidebar, clean content area, consistent spacing and type) without changing behaviour. A redesign that breaks routing, data loading or filters is worse than no redesign, so treat this as a visual refactor.

## 1. Understand before changing

Read these first, because the layout lives in a few places and the rest of the app should inherit it:
- The root component (usually `src/App.vue`): the top nav markup, global styles, and the `<router-view>` wrapper.
- The router file (`main.js` or `router/index.js`): the routes become the sidebar items.
- Two or three views and shared components: note how they size cards, tables, headers and filter bars, and whether they hard-code colors or spacing.
- Project rules (`CLAUDE.md`, client `CLAUDE.md`): follow them. For example, the project may require delegating `.vue` edits to a specialist agent, forbid emojis, or define a color palette. Where a rule conflicts with the redesign (such as a documented palette), keep the rule unless the user says to change it.
- The i18n setup, if any: sidebar labels must use the same translation keys as the old nav.

Take a "before" screenshot or note of the current look if a browser is available, so you can compare afterwards.

## 2. Define design tokens first

Put tokens in one place (CSS variables in the global styles of the root component or a `styles/tokens.css`) and make the layout use them. Consistency comes from reusing a small set of values instead of picking a number each time. See [references/tokens-and-layout.md](references/tokens-and-layout.md) for a ready starting set (spacing scale, radii, shadows, type scale, neutral plus one accent color) and the sidebar markup and CSS.

Rules that keep the result coherent:
- Spacing only from the scale (4, 8, 12, 16, 24, 32, 48). No one-off values like 13px or 1.3rem.
- One accent color for active and primary states, neutrals for everything else, and semantic colors (green, amber, red) only for status. Reuse the app's existing accent if it has one.
- Two or three font sizes for body text, one weight for emphasis. Don't invent a new heading style per page.
- One card style (border, radius, padding) and one table style used everywhere.

## 3. Build the sidebar layout

- Replace the top nav with a fixed-width left sidebar (about 240px) containing: brand at the top, nav links built from the existing routes, and secondary items (language switcher, profile) at the bottom.
- Wrap the app in a two-column grid: sidebar plus a scrolling main area. Keep the page header and global filter bar inside the main area, at the top of the content, not in the sidebar.
- Use `router-link` with its active class for the current-page highlight. Keep every existing route and label, and keep translation keys.
- Make it responsive: below roughly 900px, collapse the sidebar into an off-canvas drawer opened by a menu button. A sidebar that eats a phone screen makes the app unusable.
- Add accessible basics: a `<nav>` with an `aria-label`, visible focus rings, sufficient contrast, and `aria-current="page"` on the active link.
- Icons are optional. If the project forbids emojis or has no icon library, use simple inline SVGs or none; do not add a new dependency without asking.

## 4. Apply consistency to the pages

Do this after the shell works, in small passes, since it touches many files:
1. Replace hard-coded colors, paddings and radii in shared components and views with tokens.
2. Give every page the same header pattern (title, one-line description, actions on the right).
3. Normalize cards, tables, buttons, inputs and badges to single shared styles, adjusting global CSS first and only touching a view when it overrides the global style.
4. Check empty, loading and error states still look right.

Prefer editing shared and global styles over editing each view. Fewer edits means fewer regressions.

## 5. Verify

- Run the build (`npm run build`) and fix any errors.
- Open every route in a browser at desktop and narrow widths. Check that navigation, active highlighting, filters, modals and tables work and that nothing is clipped or overflows horizontally.
- Compare with the "before" state and confirm that only presentation changed.

## 6. Report

Tell the user what changed (shell, tokens, shared styles), which files were touched, what you verified and what you could not, and any rule or palette decision you kept. Mention the choices that are easy to adjust, such as sidebar width and accent color.
