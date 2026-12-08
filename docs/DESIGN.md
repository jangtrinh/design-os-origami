---
colors:
  paper: "#FFFFFF"
  ink: "#232327"
  secondary: "#55555E"
  hairline: "#A4A4AC"
  canvas: "#F4F4F6"
  viewer-border: "#E0E0E4"
  viewer-line: "#898992"
  viewer-back: "#EEF0F4"
  exported-svg-canvas: "#FFFFFF"
typography:
  fonts:
    - ui-sans-serif
    - system-ui
    - -apple-system
    - Segoe UI
    - sans-serif
    - ui-monospace
    - SFMono-Regular
    - Consolas
    - monospace
  body: 16px
  minimum-body: 14px
  minimum-label: 12px
rounded:
  card: 12px
  inset-card-edge: 11px
  viewer-control: 6px
  viewer-square-thumb: 50%
spacing:
  scale: [4, 8, 12, 16, 20, 24, 32, 40, 48, 64, 96]
---

# Public site design

Authority: accepted product brief and viewer reference tokens, then es-designer
floors. This is a static Persuade surface; the standalone viewer is an Operate
surface. The page inherits the light viewer’s paper, ink and secondary colours;
the brief selects the hairline colour (`#A4A4AC`), while `--secondary` uses
`#55555E` so supporting text maintains ≥4.5:1 WCAG AA contrast on both `#FFFFFF`
paper and `#F4F4F6` canvas surfaces. Exported SVG canvases use white and
technical layer colours, with the complete blank uncropped and no baked title or
legend text.

## Unified Dieline × Lit 3D Carton hero showcase

This layout **explicitly supersedes line 50’s legacy 32px separation rule**
(“The owner explicitly selected separation over the earlier default interlock”)
in favour of a unified **Dieline × Lit 3D Carton** hero showcase (`images/cover.png`)
paired with the source-bound proposition “17 blanks. 17 with 3D.” and **one
single primary CTA** (`Try the 17 CAD Blanks`).

Instead of splitting the above-the-fold hero into two disconnected thumbnail
columns around a middle gate table, the unified cover composes flat vector
dieline paths and lit folded carton geometry in a single framed visual plate
(`1px solid var(--hairline)`, `12px` radius). Source-derived continuity metrics
(15 parametric products, 17 blanks, 14 `rigid-tree` + 3 `locked-seams-partial`,
≤ 0.5 mm seam tolerance) sit directly in the project facts register without
implying physical qualification.

The scroll follows a clear sequence: unified hero showcase + primary CTA, facts
register, 3-step pipeline (`Dieline & Allowance` → `Printer Handoff` → `Dual-Mode
3D Fold & Studio`), **4-Family + Origami Math Specimen Explorer**, printer sheet
and five-spot register, collapsed `?embed=1` interactive viewer, workflow
comparison table, semantic FAQ, quickstart CLI commands, and explicit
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

Interactive family filter tabs (`role="tablist"`) allow scoping the specimen grid
without JavaScript dependencies for baseline readability (all specimens remain
rendered in DOM when scripts are disabled). Every specimen carries an honest
provenance tag:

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

## Type and interaction

System sans for prose and headings; monospace for commands, paths, badges and
measured dimensions. Body 16px; supporting prose 14px; labels 12px minimum.
Display type uses a 14.25vh desktop scale bounded at 64–120px, with a 40–56px
narrow-screen override. Reading containers are bounded at 58ch. Heading tracking
never exceeds -0.04em. All interactive targets (links, filter tabs, buttons, FAQ
summaries) maintain at least 44px target height.

Each interactive element has a visible keyboard focus ring (`2px solid var(--ink)`)
and hover/active feedback gated under `@media (hover: hover)`. FAQ uses native
semantic `<details>/<summary>`. Inline image-error handlers preserve the failed
source URL and prefix existing alt text with “Image unavailable”.

## Generated demo tokens & collapsed `?embed=1` framing

The generated demo inherits `viewer_style.py`: border `#E0E0E4`, line `#898992`,
back `#EEF0F4`, secondary `#55555E`, 12px card, 6px controls and a 50% radius on
a square 14px slider thumb.

When `docs/index.html` embeds the model switcher (`src="demo/index.html?embed=1"`),
both the catalog shell (`demo/index.html?embed=1`) and the selected blank viewer
(`<slug>.html?embed=1`) enter `body.embed` mode:

- Redundant inner navigation bars, repeated outer paddings, and inner `.pane`
  card borders (`border: 0; border-radius: 0`) collapse so the outer
  `iframe.demo` hairline card renders as **one clean container** rather than
  triple-nested borders (`iframe > iframe > .pane`).
- `demo/index.html` resets `#blank-viewer` baseline height before switching
  models and reports `<main>` bounding height via `ResizeObserver` +
  `postMessage('origami-catalog-height')` to `viewer-embed.js`, preventing both
  clipped viewports and inner double vertical scrollbars.

## Layout and motion

Cards and large media use a 12px radius (`11px` for inset borders). There is no
stacked border + drop shadow. No decorative animation or scroll conductor is
used on the landing page; reduced motion is respected across all CSS and
embedded viewer controls.

Breakpoints at `1024px` and `767px` (tested down to `375px` mobile viewport)
stack multi-column layouts cleanly with zero horizontal document overflow
(`scrollWidth <= 375`). Comparison tables remain inside a focusable horizontal
scroll region (`overflow-x: auto`).

Source of content values: [generated catalogue](assets/catalog.json),
[printer profile](printer-profile.md), [fold preview](fold-preview.md), and
[public overview](index.html). Preserve source/copy parity when updating either
the site or the repository README.
