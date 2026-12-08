---
colors:
  canvas: "#09090b"
  surface: "#121215"
  raised: "#18181b"
  border: "#27272a"
  border-strong: "#303036"
  shape: "#3f3f46"
  text: "#f4f4f5"
  text-2: "#a1a1aa"
  text-3: "#8a8a93"
  accent: "#fca849"
  accent-fg: "#09090b"
  paper: "#ffffff"
  paper-surface: "#f4f4f6"
  paper-border: "#e0e0e4"
  paper-ink: "#232327"
  paper-secondary: "#55555e"
  mountain: "#c81e1e"
  valley: "#1e40af"
typography:
  sans:
    family: "Be Vietnam Pro"
    source: self-hosted woff2 (docs/assets/fonts/)
    weights: [400, 600, 800]
  mono:
    - ui-monospace
    - SFMono-Regular
    - Menlo
    - Consolas
    - monospace
  scale: [13, 14, 16, 18, 20, 24, 30, 36, 48]
  body: 16px
  minimum-body: 14px
  minimum-label: 13px
rounded:
  finite: [8px, 12px, 16px]
  pill: 9999px
  concentric: "R_inner = max(0, R_outer - gap)"
spacing:
  scale: [4, 8, 12, 16, 24, 32, 48, 64, 96, 128]
---

# Public site design

Authority: DESIGN:OS Dark Drafting-Studio Canvas (`design-standard/02-ART-DIRECTION.md`
§2.1–2.7), `docs/assets/theme.css` as the single shared token stylesheet, and the
Paperboard CAD Stage contract for technical dieline and 3D viewer artifacts.

## Dark Drafting-Studio Canvas + Paperboard CAD Stage

The public site and gallery surfaces use the official DESIGN:OS monochrome dark
studio palette (`#09090b` canvas, `#121215` surface, `#18181b` raised surface,
`#27272a` hairline border, `#303036` strong border, `#3f3f46` shape-only zinc)
with primary ink `#f4f4f5`, secondary ink `#a1a1aa`, tertiary ink `#8a8a93`
(≥ 4.5:1 contrast floor for informative text on `#09090b`), and a single warm
amber-orange accent (`#fca849` with `#09090b` foreground ink) strictly scoped
to the 3D clay mark, primary CTAs, prose inline links, `pill-lock` warning pills,
the single `8×8` hero datum tick, and `:focus-visible` / `::selection`. Tab
selections use crisp neutral inverse fill (`#f4f4f5` on `#09090b`), and register
and link icons stay monochrome. Depth comes from surface luminance and solid
`1px` borders — no gradients, glow, dashed dividers, or drop shadows.

Technical packaging artifacts (dieline SVG plates, printer sheet previews, and
embedded CAD stages) sit inside dedicated **Paperboard CAD Stages** (`#ffffff`
paper, `#f4f4f6` surface, `#e0e0e4` border, `#232327` ink, `#55555e` secondary
ink) with technical crease semantics (`#c81e1e` mountain, `#1e40af` valley).
Exported SVG canvases preserve pure `#ffffff` paper and technical layer colours
with the complete blank uncropped and no baked title or legend text.

Generated standalone and embedded 2D/3D viewers (`src/origami_cad/viewer_html.py`
and `src/origami_cad/viewer_style.py`) intentionally remain on paper white
(`--paper: #FFFFFF`, `--ink: #232327`) for physical paperboard CAD legibility
when inspecting crease lines, fold kinematics, and cut profiles.

## Brand mark & iconography

- **Product mark (`docs/logo.png`)**: 3D matte soft clay mark rendered in the
  DESIGN:OS warm orange ramp (`#df5e18` / `#fca849` / `#fec75f`, 400×400 RGBA)
  with rasterized favicon/ICO outputs (`favicon.ico`, `favicon-16x16.png`,
  `favicon-32x32.png`, `apple-touch-icon.png`) and zero flat-vector fallback.
- **Icons**: Phosphor Regular inline SVG icons (`.ph`) strictly at `16px`
  (`--icon-16`) and `20px` (`--icon-20`); zero emoji or unicode glyph icons.

## Unified Dieline × Lit 3D Carton hero showcase

This layout features the unified **Dieline × Lit 3D Carton** hero showcase
(`images/cover.png` inside `.capture-stage` inside `.hero-plate`) paired with
the source-bound proposition “17 blanks. 17 with 3D.” and one primary CTA (`Try
the 17 CAD Blanks`).

Instead of cutting a dark corner out of the card border, `.hero-plate` preserves
all four `1px` hairline corners (`16px` outer / `12px` inner `.capture-stage`)
and floats `.hero-overlay` (`#09090b` display type, `8×8px` `#fca849` datum
tick, `#232327` mono coordinates, and a `14×14px` `#c81e1e` corner reticle)
directly over the illuminated top-left studio floor at `>= 768px`, moving into
normal flow (`#f4f4f5` at `44px`) above a compact `210px` `.hero-plate` on
`<= 767px` mobile so primary CTAs sit completely inside the `812px` viewport.
Source-derived continuity metrics (15 parametric products, 17 blanks, 14
`rigid-tree` + 3 `locked-seams-partial`, ≤ 0.5 mm seam tolerance) sit directly
in the project facts register without implying physical qualification.

The scroll follows a clear sequence: unified hero showcase + primary CTA, facts
register, 3-step pipeline (`Dieline & Allowance` → `Printer Handoff` → `Dual-Mode
3D Fold & Studio`), **4-Family + Origami Math Specimen Explorer**, printer sheet
and five-spot register, collapsed `?embed=1` interactive viewer, static-poster
15s showreel with explicit `44px` `Play 15s Motion` toggle, workflow comparison
table, semantic FAQ, `<= 74`-char quickstart CLI commands, and explicit
verification limits.

## 4-Family + Origami Math Specimen Explorer

The catalogue section organizes all **15 parametric products (17 exported
blanks)** across four industrial packaging families plus origami math:

1. **Folding Cartons**: `tuck-box`, `tuck-123-bottom`, `crash-lock-box`,
   `gable-box`, `pillow-box`, `sleeve-tray` (2 separate blanks: `sleeve` + `tray`),
   and `food-box`.
2. **Corrugated & Mailers (FEFCO)**: `fefco-0201` (RSC) and `fefco-0427`
   (self-locking folder mailer).
3. **Retail Bags & Rigid Set-Up Boxes**: `euro-shopping-bag` and
   `rigid-2piece-box` (2 separate blanks: `base` + `lid` with greyboard wrap
   clearances).
4. **Zero-Glue & Origami Math**: `zero-glue-tray`, `origami-envelope`,
   `hex-petal`, `diamond-box`, plus the two CLI presentation-only research
   patterns (`miura-ori` and `deer-base`) and core mathematical contracts
   (Kawasaki’s theorem, Maekawa’s theorem, Bern–Hayes global NP-hardness
   boundary, and `0.45*t` vs `neutral_axis_arc` `+57.1%` bend allowance).

Interactive family filter tabs (`role="tablist"`, `aria-controls="cad-register-panel"`)
scope the `#cad-register-panel` (`role="tabpanel"`) specimen register using a
neutral inverse active state (`#f4f4f5` fill, `#09090b` ink) without JavaScript
dependencies for baseline readability (all specimens remain rendered in DOM when
scripts are disabled). Every specimen carries an honest provenance tag:

- **`[LIVE PARAMETRIC CAD]`** — backed by an executable generator in
  `src/origami_cad/`, `catalog.json`, downloadable SVG/PDF/DXF files, and its
  deep-linked 2D/3D viewer (`rigid-tree` or `locked-seams-partial`).
- **`[RESEARCH PATTERN · NO 3D PREVIEW]`** — `miura-ori` and `deer-base`,
  available via CLI `--profile presentation` SVG/R12 DXF only (`fold_mode:
  unavailable`, no printer spot profile).
- **`[REFERENCE ARCHETYPE · NO GENERATOR YET]`** — unimplemented structural
  archetypes shown strictly as non-executable taxonomy references with zero
  fake download buttons, zero synthetic thumbnails, and zero third-party
  trademarks.

## Type, radii, and interaction

- **Typography**: Self-hosted `"Be Vietnam Pro"` (`400`, `600`, `800` via
  `docs/assets/fonts/*.woff2`, `font-display: swap`, zero external font CDN
  requests) for prose and display headings; system monospace stack
  (`ui-monospace, SFMono-Regular, Menlo, Consolas, monospace`) for eyebrows,
  commands, paths, badges, and measured `tabular-nums` figures.
- **Type ladder**: `13`, `14`, `16`, `18`, `20`, `24`, `30`, `36`, `48` px.
  Body copy is `16px` (`line-height: 1.625`, max measure `68ch`); H1 display
  headings use weight `800` with tight tracking (`-0.035em` to `-0.045em`).
- **Radii & concentric nesting**: Strictly 3 finite radii (`--r-3: 8px`,
  `--r-4: 12px`, `--r-5: 16px`) plus `--r-pill: 9999px`. Nested panels obey
  concentric inner radius geometry: `R_inner = max(0, R_outer - gap)` (for
  example, a `16px` outer card with `4px` padding frames a `12px` inner stage,
  and a `12px` outer card with `4px` padding frames an `8px` inner element).
- **Focus, selection, and targets**: All interactive targets maintain at least
  `44px` hit target size. Keyboard focus uses `outline: 2px solid var(--c-accent)`
  with `outline-offset: 3px`; text selection uses `var(--c-accent)` background
  with `var(--c-accent-fg)` (`#09090b`) foreground; `.ds-skip-link` provides a
  keyboard bypass to main content; FAQ uses native semantic
  `<details>/<summary>`.

## Generated demo tokens & collapsed `?embed=1` framing

The generated standalone/embedded 2D/3D viewers (`viewer_html.py`,
`viewer_style.py`) intentionally use paper white (`--paper: #FFFFFF`,
`--ink: #232327`, `--border: #E0E0E4`, `--line: #898992`, `--back: #EEF0F4`,
`--secondary: #55555E`) for physical paperboard CAD legibility.

When `docs/index.html` embeds the model switcher (`src="demo/index.html?embed=1"`),
both the catalog shell (`demo/index.html?embed=1`) and the selected blank viewer
(`<slug>.html?embed=1`) enter `body.embed` mode inside `.demo-frame` (`1px solid
var(--c-border)`, `12px` radius, `3px` pad, `background: var(--c-surface)`)
enclosing `<iframe class="demo">` (`8px` concentric radius, `740px` baseline
height, `background: var(--c-canvas)`):

- Redundant inner navigation bars, repeated outer paddings, and inner `.pane`
  card borders (`border: 0; border-radius: 0`) collapse so the outer framed
  stage renders as **one clean container** rather than triple-nested borders
  (`iframe > iframe > .pane`).
- `demo/index.html` resets `#blank-viewer` baseline height before switching
  models and reports `<main>` bounding height via `ResizeObserver` +
  `postMessage('origami-catalog-height')` to `viewer-embed.js`, preventing both
  clipped viewports and inner double vertical scrollbars.

## Showreel poster & reduced-motion control

The `#showreel` band opens on the static `assets/tuck-fold-75.png` 3D carton
poster inside a concentric Paperboard CAD card (`.capture-card`, `16px` / `12px`)
and never auto-plays the animated GIF on page load. A `44px` `Play 15s Motion`
toggle (`aria-pressed`) switches between the static poster and
`assets/origami-cad-promo.gif` on user click alongside downloads for the 1080p60
MP4 master and `Interactive Film Player` HTML.

## Layout and motion

Spacing follows the 8 pt ladder (`4, 8, 12, 16, 24, 32, 48, 64, 96, 128` px).
There is no stacked border + drop shadow and no decorative animation or scroll
conductor on the landing page. Routine UI transitions (`150ms` / `200ms`
`cubic-bezier(0, 0, .2, 1)`) and all embedded viewer controls respect
`@media (prefers-reduced-motion: reduce)`.

Breakpoints stack multi-column layouts cleanly down to `375px` mobile viewports
with zero horizontal document overflow (`scrollWidth <= 375`). Comparison tables
remain inside a focusable horizontal scroll region (`overflow-x: auto`).

Source of content values: [generated catalogue](assets/catalog.json),
[printer profile](printer-profile.md), [fold preview](fold-preview.md), and
[public overview](index.html). Preserve source/copy parity when updating either
the site or the repository README.
