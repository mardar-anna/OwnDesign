# Design

Sources: Stitch project "AI Interior Design Platform" (reached through the Stitch MCP server),
`design/stitch/` (the pulled files), `frontend/css/app.css`.

## Design system

- Look of the public-domain Gigi template by Ty Hughey (`frontend/img/gigi/SOURCE.md`): warm grey paper
  (`#e9e8e4`), black text, Sentient light serif, pill buttons, 10 px cards, hairline dividers. JetBrains Mono
  for dimensions, Material Symbols icons. One brown accent (`--primary-bright`) for focus and canvas selection.
- App screens: tokens are CSS variables at the top of `frontend/css/app.css`. New UI uses them, not new colours.
- Public pages (home, portfolio, features, about, contact, example plans): `frontend/css/gigi.css` (the template's
  stylesheet, unused rules removed), `frontend/css/site.css` (Atelier's additions) and `frontend/js/site.js`
  (menu, loading screen, top-to-bottom reveals, room points). No Webflow script. The pages were generated
  once from the template and are now edited by hand; `site.js` builds the shared header, menu and footer
  (they need JavaScript), and `intro.js` decides about the loading screen before the first paint. Each page has one `h1`.
- Sentient loads from Fontshare and the other fonts from Google Fonts ([open-items.md](open-items.md)).
- Breakpoints: 1199 px and 767 px on app screens; 991 px, 767 px and 479 px on public pages.
- Phones: touch sizes (44 px targets, 16 px inputs) are under `(pointer: coarse)`; short landscape screens
  have their own block (`max-height: 500px`). Hover styles go inside `(hover: hover)`. The workspace tabs
  stay visible and scroll sideways. Tables that do not fit use `.stack-rows`.

## Screens

All eight Stitch screens are stored in `design/stitch/` (HTML plus a preview image each); the table
there lists the Stitch screen ids. Pulled 2026-11-19.

| Stitch screen | App page | State |
|---|---|---|
| Guided Room & Dimension Wizard | `frontend/wizard.html` | Built |
| 2D Floor Plan Canvas & Space Planner | `frontend/editor.html` | Built |
| Client Invitation & Guest Onboarding Portal | `frontend/entry.html` | Built |
| Studio Overview & Project Directory | `frontend/studio.html` | Built |
| Studio White-Label Branding & Atelier Settings | `frontend/branding.html` | Preview only: logo, colour presets and custom colours; nothing is saved |
| Client & Designer Project Dossier & Specs Export | none | Reference for the dossier and budget phase |
| Client AI Consultant & Spatial Advisor | `frontend/consultant.html` | Built (real data only; no credits, sample suggestions or action buttons) |
| 3D Render Views & Photorealistic Gallery | none | Reference for the renderings phase |

The Stitch screens now guide content and layout only; colours and type come from the Gigi look. `index.html` and the other public pages follow the template.

## Rules for turning a Stitch screen into a page

- Stitch HTML uses the Tailwind CDN and inline scripts. The app uses neither: plain CSS, ES modules,
  and a `script-src 'self'` policy on every page.
- Stitch screens are filled with sample data (credits, budgets, render queues, sign-off queues,
  compliance badges, people). A page shows only what the API returns; anything without a real source
  is left out until the phase that builds it ([decisions.md](decisions.md)).
- Entries for later phases may appear in navigation as disabled items titled "Coming in a later phase".
- Check whether a screen changed in Stitch before building from the stored copy: re-pull and compare.
