# 17 blanks. 17 with 3D.

### DESIGN:OS Origami CAD (`design-os-origami`)

**Parametric packaging dielines, Kawasaki/Maekawa foldability verification, spot-color print PDFs/DXFs, and source-derived 3D fold previews.**

Generate 15 parametric packaging products (17 physical blanks), 102 clean-room specimens (`specimen` CLI + [specimen gallery](docs/demo/gallery.html)), and 2 research crease patterns with zero third-party Python dependencies (`dependencies = []`, `python3 -P -B`) and a 13-check mechanical validation gate.

<p align="center">
  <img src="docs/images/cover.png" alt="DESIGN:OS Origami CAD — 2:1 Axonometric Technical Architecture" width="840">
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-PolyForm_Shield_1.0.0-202020?style=flat-square&labelColor=202020&color=444444" alt="PolyForm Shield 1.0.0 License"></a>
  <img src="https://img.shields.io/badge/Claude_Code_%C2%B7_Codex_%C2%B7_Gemini_%C2%B7_Antigravity-skill-202020?style=flat-square&labelColor=202020&color=444444" alt="Compatible agents">
  <a href="commands/doctor.md"><img src="https://img.shields.io/badge/diagnostics-%2Fdoctor-202020?style=flat-square&labelColor=202020&color=444444" alt="Doctor command"></a>
  <a href="https://jangtrinh.github.io/design-os-origami/"><img src="https://img.shields.io/badge/live_docs-GitHub_Pages-202020?style=flat-square&labelColor=202020&color=444444" alt="Live GitHub Pages"></a>
  <a href="https://design-os-origami-web.vercel.app/blank/tuck-box"><img src="https://img.shields.io/badge/live_studio-Vercel_App-202020?style=flat-square&labelColor=202020&color=444444" alt="Live Vercel Studio"></a>
  <a href="https://buymeacoffee.com/jangtrinh"><img src="https://img.shields.io/badge/Buy_Me_a_Coffee-FFDD00?style=flat-square&logo=buy-me-a-coffee&logoColor=black" alt="Buy Me a Coffee"></a>
</p>

<p align="center">
  <strong>Vercel Web Studio (TS7 + Three.js 0.187):</strong>
  <a href="https://design-os-origami-web.vercel.app/blank/tuck-box">Interactive CAD Studio (Tuck Box)</a> ·
  <a href="https://design-os-origami-web.vercel.app/">Live Web App &amp; 17-Blank Workbench</a><br>
  <strong>Live Interactive Pages (GitHub Pages):</strong>
  <a href="https://jangtrinh.github.io/design-os-origami/">Landing Page &amp; 17-Blank Explorer</a> ·
  <a href="https://jangtrinh.github.io/design-os-origami/demo/index.html">Dual-Mode 2D/3D Switcher</a> ·
  <a href="https://jangtrinh.github.io/design-os-origami/demo/gallery.html">102-Specimen Interactive Gallery</a>
</p>

<p align="center">
  <a href="#quickstart">Quickstart</a> · <a href="#what-it-makes">What it makes</a> · <a href="#102-specimen-clean-room-library">102 Specimens</a> · <a href="#ontology-v2-knowledge-base-agents--portable-skills">Knowledge &amp; Skills</a> · <a href="#two-runtime-architecture">Architecture</a> · <a href="#installation">Install</a> · <a href="#commands--diagnostics">Commands</a> · <a href="#quality-bar--limitations">Limits</a>
</p>

---

## Why this exists

Asking a general LLM to draw a packaging dieline produces disconnected SVG lines that cannot fold in 3D, ignore paperboard caliper allowances, and fail commercial die-cutting separation checks. **`design-os-origami`** pairs a pure-stdlib Python parametric CAD engine (Runtime 1) with an optional Blender 5.2+ Cycles / MaterialX studio bridge (Runtime 2).

| Dimension | Generic AI / Manual Workflow | DESIGN:OS Origami CAD (`DESIGN:OS`) |
| :--- | :--- | :--- |
| **Product Coverage** | Single ad-hoc carton sketch | **4 families + origami math**: **15 flagship products (17 live blanks)** (`rigid-tree` / `locked-seams-partial`) + **102 clean-room specimens** ([gallery](docs/demo/gallery.html)), explicitly separated from 2 research patterns (`miura-ori`, `deer-base`) and 6 taxonomy archetypes |
| **Caliper & Allowance** | Zero-thickness lines | Explicit `--thickness`, `--substrate`, and `--allowance-mode` (`heuristic_045t` default or `neutral_axis_arc` opt-in) |
| **Printer Exchange** | RGB screen drawings rejected by RIPs | Five `/Separation` spots (`CutContour`, `CreaseLine`, `Perforation`, `Bleed`, `GlueArea`) PDF + R2000 `$INSUNITS=4` mm/y-up DXF |
| **Dual-Mode 3D Viewer** | Fake mockups disconnected from the dieline | Source-derived rigid-panel kinematics (`rigid-tree` / `locked-seams-partial`) with CAD \| Studio material switcher & UV artwork |
| **Runtime Footprint** | Heavy CAD binaries or cloud subscriptions | Runtime 1: 100% Python stdlib (`dependencies = []`, `python3 -P -B`); Runtime 2: opt-in Blender 5.2+ (`scripts/studio_bridge/render_carton.py`, `skills/es-origami-studio/SKILL.md`) |
| **Privacy & Telemetry** | Opaque cloud telemetry or external APIs | **Zero telemetry** — 100% local execution ([`PRIVACY.md`](PRIVACY.md) audited) |

---

## Quickstart

### 1. Run tests & generate a blank (Runtime 1 — Pure Stdlib)

```bash
git clone https://github.com/jangtrinh/design-os-origami.git
cd design-os-origami
PYTHONPATH=.:src:tests python3 -P -B -m unittest discover -s tests -v

# Generate SVG, presentation R12 DXF, 5-spot PDF/DXF, and Dual-Mode HTML
PYTHONPATH=src python3 -P -B -m origami_cad.cli generate \
  --type tuck-box --output-dir ./output/tuck
PYTHONPATH=src python3 -P -B -m origami_cad.cli generate \
  --type tuck-box --profile printer --output-dir ./output/tuck
PYTHONPATH=src python3 -P -B -m origami_cad.cli generate \
  --type tuck-123-bottom --width 80 --depth 60 --height 110 \
  --thickness 0.5 --allowance-mode neutral_axis_arc \
  --substrate folding-boxboard-fbb --studio-obj \
  --output-dir ./output/tuck123

# List or export any of the 102 clean-room specimens
PYTHONPATH=src python3 -P -B -m origami_cad.cli specimen --list
PYTHONPATH=src python3 -P -B -m origami_cad.cli specimen \
  --slug triangle-box --profile printer \
  --output-dir ./output/specimen-triangle
```

### 2. Build & validate via the declarative skill pipeline

```bash
python3 -P -B skills/es-origami-cad/build.py --repo-root . \
  --spec skills/es-origami-cad/examples/rigid-2piece-box-printer.json \
  --output-dir /tmp/rigid-box-run

python3 -P -B skills/es-origami-cad/validate.py --repo-root . \
  --output-dir /tmp/rigid-box-run
```

### 3. Verify your repository checkout

```bash
python3 -P -B scripts/self_check.py
```

---

## What it makes

Every deliverable produced by `design-os-origami` is backed by a deterministic verification gate rather than freehand AI guesswork.

<p align="center">
  <img src="docs/images/cover.png" alt="DESIGN:OS Origami CAD Output Specimen" width="840"><br>
  <sub>Prompt: <code>"Generate a 1-2-3 snap-lock bottom carton (80x60x110mm, 0.5mm FBB) with print bleed, spot-color PDF/DXF dielines, and dual-mode 3D preview."</code></sub>
</p>

| Deliverable / Mode | Best for | Output Format | Verification Gate |
| :--- | :--- | :--- | :--- |
| **Presentation & Dual-Mode Viewer** | CAD dielines and interactive CAD \| Studio 3D inspection | `SVG + R12 DXF + Dual-Mode HTML` | `validate.py` (`svg-layers`, `topology`, `fold-metadata`) |
| **Printer Exchange Profile** | Die-maker / RIP handoff with 5 spots & 3 mm default bleed | `Spot-Color PDF + R2000 mm/y-up DXF` | `validate.py` (`printer-spots`, `printer-exchange`) |
| **12-Checkpoint Visual Evidence** | Offline Chromium inspection (`L1`–`L12`: M/V contrast, `375x812` mobile, Studio shading) | `evidence/look-sheet.png + receipt.json` | `look.py` 12-checkpoint verifier |
| **Opt-In Studio Bridge (Runtime 2)** | Caliper-extruded `+Y` up lookdev & Blender 5.2+ Cycles / glTF 2.0 | `_studio.obj/.mtl + studio_manifest.json` | `sanitize_delivery_assets.py --verify` |

### 15-Second Motion Showreel (`120 BPM` · `60fps 3x tmix` · `B&W + 50 Shades of Gray`)

<p align="center">
  <a href="docs/assets/origami-cad-promo.mp4"><img src="docs/assets/origami-cad-promo.gif" alt="DESIGN:OS Origami CAD 15-second 120BPM monochrome showreel" width="840"></a><br>
  <sub><a href="docs/assets/origami-cad-promo.mp4"><b>Download 1080p 60fps Showreel (MP4)</b></a> · <a href="docs/assets/origami-cad-promo.html"><b>Open Interactive Film <code>window.seek(t)</code> HTML</b></a></sub>
</p>

---

## 102-Specimen Clean-Room Library

Every specimen in the clean-room catalog is parametrically generated from exact crease-pattern geometry and exported with Dual-Mode 2D/3D previews, printer-exchange profiles, and Studio `.obj`/`.mtl` assets.

| Family | Specimens | Series Split | Examples |
| :--- | :---: | :--- | :--- |
| **Shopping Bags** | `13` | `Series I` & `Series II` | `euro-style-shopping-bag`, `satchel-bag`, `pleated-shopping-bag` |
| **Rigid Boxes** | `24` | `Series I` & `Series II` | `2-piece-rigid-box`, `rigid-flip-top-box`, `rigid-collapsible-box` |
| **Folding Boxes** | `56` | `Series I` & `Series II` | `auto-lock-bottom-box`, `buckle-box`, `pin-wheel-take-out-box` |
| **Gift Card Carriers** | `9` | `Series I` & `Series II` | `a-frame-gift-card-carrier`, `pop-up-gift-card-carrier`, `tri-fold-gift-card-carrier` |
| **Total** | **`102`** | **`Series I: 50` / `Series II: 52`** | Interactive [local gallery](docs/demo/gallery.html) · [live GitHub Pages gallery](https://jangtrinh.github.io/design-os-origami/demo/gallery.html) |

- **Interactive Gallery & Viewer**: Browse and filter all 102 specimens in the [local gallery](docs/demo/gallery.html) or the [live GitHub Pages gallery](https://jangtrinh.github.io/design-os-origami/demo/gallery.html) (powered by [specimen viewer](docs/demo/specimen.html) and [specimen index](docs/assets/specimens/index.json)).
- **CLI Routing**: Run `PYTHONPATH=src python3 -P -B -m origami_cad.cli specimen --list` to enumerate all 102 slugs, or `--slug <slug>` with `--profile`, `--allowance-mode`, `--substrate`, and `--studio-obj`.
- **MCP Routing**: `origami_describe` exposes `specimen_command`, `specimen_count: 102`, and `specimen_slugs` for deterministic AI host discovery.
- **Verified CAD Gates**: `0/102` Möller triangle-triangle self-piercing at `fold_t=1.0`, `54/54` glued-tube seams closing to `0.000 mm`, `5/5` gable ridge clearance (`> 0.4 mm`), and `102/102` distinct exact topologies.

---

## Ontology v2 Knowledge Base, Agents & Portable Skills

- **Synced Ontology v2 Knowledge Base (`10` documents + [`knowledge/index.json`](knowledge/index.json))**: `36` multi-publisher `<!-- ease:claim -->` anchors across `22` external publishers, verified by an independent R12 audit (`STOP_SUFFICIENT`):
  - [`knowledge/caliper-allowance-and-substrate-anisotropy.md`](knowledge/caliper-allowance-and-substrate-anisotropy.md)
  - [`knowledge/carton-closure-and-lock-families.md`](knowledge/carton-closure-and-lock-families.md)
  - [`knowledge/crease-pattern-verification-limits.md`](knowledge/crease-pattern-verification-limits.md)
  - [`knowledge/curved-crease-and-nonrigid-surfaces.md`](knowledge/curved-crease-and-nonrigid-surfaces.md)
  - [`knowledge/kinematic-continuity-and-honesty-gates.md`](knowledge/kinematic-continuity-and-honesty-gates.md)
  - [`knowledge/lang-white-tailed-deer-reference.md`](knowledge/lang-white-tailed-deer-reference.md)
  - [`knowledge/prepress-spot-and-dxf-exchange.md`](knowledge/prepress-spot-and-dxf-exchange.md)
  - [`knowledge/rigid-greyboard-and-wrap-architecture.md`](knowledge/rigid-greyboard-and-wrap-architecture.md)
  - [`knowledge/runtime1-cad-to-runtime2-studio-bridge.md`](knowledge/runtime1-cad-to-runtime2-studio-bridge.md)
  - [`knowledge/tree-theory-uniaxial-bases.md`](knowledge/tree-theory-uniaxial-bases.md)
- **Portable Skills (`2` skills mirrored across all `4` host bundles `bundles/{claude-code,codex,gemini,grok-build}`)**:
  - [`skills/es-origami-cad/SKILL.md`](skills/es-origami-cad/SKILL.md) — Runtime 1 pure-stdlib CAD core (`68/68` `src/origami_cad/*.py` modules `<= 200` lines).
  - [`skills/es-origami-studio/SKILL.md`](skills/es-origami-studio/SKILL.md) — Runtime 2 Blender 5.2+ Cycles render bridge (`7/7` substrate recipes, `Thin Wall = False`).
- **Role Agents & Workflows**: `2` role agents ([`.agents/agents/origami-cad-engineer.md`](.agents/agents/origami-cad-engineer.md), [`.agents/agents/origami-studio-director.md`](.agents/agents/origami-studio-director.md)) and `3` workflows ([`.agents/workflows/origami-dieline.md`](.agents/workflows/origami-dieline.md), [`.agents/workflows/origami-new-style.md`](.agents/workflows/origami-new-style.md), [`.agents/workflows/origami-studio-render.md`](.agents/workflows/origami-studio-render.md)).

---

## Two-Runtime Architecture

1. **Runtime 1 — Pure-Stdlib CAD & MCP Core (`src/origami_cad/`, `skills/es-origami-cad/`)**:
   Runs in pure Python stdlib (`dependencies = []`, `python3 -P -B`, `<= 200` lines/module). Computes parametric nets, topology checks, `heuristic_045t` / `neutral_axis_arc` allowances, spot-color PDF/DXF exports, Dual-Mode CAD \| Studio HTML viewers, and `+Y` up `.obj`/`.mtl` exports (`--studio-obj`) across 15 flagship products (17 physical blanks) and 102 clean-room specimens.
2. **Runtime 2 — Optional Studio Render Bridge (`scripts/studio_bridge/`, `skills/es-origami-studio/`)**:
   Mirrored into portable bundles alongside `skills/es-origami-cad/` while keeping `src/origami_cad/` strictly pure stdlib. Renders `--studio-obj` outputs in Blender 5.2+ Cycles (`scripts/studio_bridge/render_carton.py`) with MaterialX / Principled BSDF (`KHR_materials_clearcoat`, `KHR_materials_sheen`) and sanitizes assets via `scripts/studio_bridge/sanitize_delivery_assets.py`. Never applies FDM 3D-print checks (`signed_volume`, `min_wall_mm`, 45-degree overhangs) to thin sheet packaging.

### Interactive Web Studio (Vercel — TypeScript 7 + Three.js 0.187)

Launch the standalone browser CAD & 3D folding workbench at [design-os-origami-web.vercel.app](https://design-os-origami-web.vercel.app/) or jump directly into the [Interactive CAD Studio (Tuck Box)](https://design-os-origami-web.vercel.app/blank/tuck-box). Built with React 19, TypeScript 7, and a local Three.js 0.187 PBR studio across all 119 models (15 flagship products / 17 blanks + 102 clean-room specimens), it supports browser-local 5-Spot PDF, R2000 DXF, and Studio OBJ+MTL export with zero external CDNs and zero telemetry (`PHYSICAL_FOLD_FIT: NOT VERIFIED.` and `RECIPIENT_IMPORT: NOT VERIFIED.` still apply).

---

## Installation

Choose your AI coding agent. Portable host bundles install `skills/es-origami-cad/SKILL.md` and `skills/es-origami-studio/SKILL.md` (while `/doctor` lives in checkout `commands/doctor.md` / `prompts/doctor.md`).

### Claude Code

```text
/plugin marketplace add jangtrinh/design-os-origami
/plugin install design-os-origami@design-os-origami-local
```

### OpenAI Codex, Gemini CLI, Antigravity & Other Harnesses

- **Codex**: copy `skills/es-origami-cad/*` to `~/.codex/skills/es-origami-cad/`, `skills/es-origami-studio/SKILL.md` to `~/.codex/skills/es-origami-studio/SKILL.md`, and `prompts/doctor.md` to `~/.codex/prompts/es-origami-cad-doctor.md`.
- **Gemini CLI / Antigravity / Cursor**: copy `skills/es-origami-cad/*` to `~/.gemini/skills/es-origami-cad/` (or `~/.agents/skills/es-origami-cad/`) and optionally `skills/es-origami-studio/SKILL.md` for Runtime 2 studio rendering. Role agents live in `.agents/agents/origami-cad-engineer.md` and `.agents/agents/origami-studio-director.md`.

---

## Usage, Workflows & Prompt Cookbook

Browse [`docs/cookbook.md`](docs/cookbook.md) for copy-paste recipes, or run the built-in workflows:
- `.agents/workflows/origami-dieline.md` — build, validate, and inspect any of the 17 blanks
- `.agents/workflows/origami-new-style.md` — clean-room new packaging style checklist
- `.agents/workflows/origami-studio-render.md` — opt-in Runtime 2 Blender Cycles render & sanitization

---

## Commands & Diagnostics

| Command | Environment | What it does |
| :--- | :--- | :--- |
| `/doctor` | Claude Code / Codex | Read-only diagnostic check of installed skill paths, manifests, and runtime prerequisites |
| `python3 -P -B scripts/self_check.py` | Terminal / CI | Deterministic offline verification of manifests, skill contracts, and governance files |
| `python3 -P -B scripts/skill_contract.py --check && python3 -P -B scripts/sync_host_bundles.py --check` | Terminal / CI | Verify canonical skill contract and portable host bundle synchronization |
| `python3 -P -B scripts/studio_bridge/sanitize_delivery_assets.py --verify <path>` | Terminal / CI | Verify PNG chunk cleanliness and zero path/internal leaks in delivery assets |

---

## Quality bar & Limitations

### It's working if...

- `python3 -B scripts/self_check.py` exits `0`.
- `PYTHONPATH=.:src:tests python3 -P -B -m unittest discover -s tests` passes (`395` tests OK; 1 skips without `ezdxf`, 5 more without the optional look browser cache).
- `python3 -B scripts/skill_contract.py --check && python3 -B scripts/sync_host_bundles.py --check` exit `0`.
- `python3 -B scripts/studio_bridge/sanitize_delivery_assets.py --verify docs/` exits `0` (`235` files).
- `python3 -B scripts/build_public_snapshot.py --output-dir /tmp/origami-snapshot-check` exits `0` (`527` files, `0` leaks, `0` broken local references).
- `0/102` Möller tri-tri self-piercing and `54/54` glued-tube closure verified across all 102 specimens.

### Honest limits & when not to use

- `PHYSICAL_FOLD_FIT: NOT VERIFIED.` and `RECIPIENT_IMPORT: NOT VERIFIED.` — sampled 3D continuity (`0.5 mm` seam tolerance) and studio renders never substitute for physical board sample cutting or recipient RIP/CAD import verification.
- `--allowance-mode` defaults to `heuristic_045t` (`0.45 * t` at 90 deg) for backwards compatibility; `neutral_axis_arc` (`rad * (R + K * t)`, `+57.1%` at `t = 0.5 mm, R = 0`) is opt-in and must be disclosed on handover.
- `hex-petal`, `diamond-box`, `zero-glue-tray`, `rigid-2piece-box` and 37 of the 102 specimens have no bend-allowance term. `--allowance-mode` does not change their lines, and the CLI says so on stderr.
- The CLI exits `2` and writes no file when a size is impossible, the net cannot be cut, or the printer PDF would need a page over `5080 mm` (`14,400 pt`) on a side. That check covers line topology, not whether a board of that caliper folds well.
- A caliper above `0` but outside `0.3` to `1.8 mm`, or a box under `50 mm` at its largest, still exports if it can be cut, with a unit warning on stderr. A caliper of `0` means no allowance and gives no warning. The caliper range comes from [`knowledge/caliper-allowance-and-substrate-anisotropy.md`](knowledge/caliper-allowance-and-substrate-anisotropy.md); the `50 mm` hint has no source.
- Curved thermoformed plastic blisters or solid injection-molded parts belong in `design-os-3d-blender`, not thin-sheet folding CAD.

---

## DESIGN:OS Ecosystem

`design-os-origami` is one of the 13 source-available engines in the **`DESIGN:OS`** ecosystem:

| Engine | Live Docs | Repository | Layer |
| :--- | :--- | :--- | :--- |
| **DESIGN:OS CLI** | [jangtrinh.github.io/design-os](https://jangtrinh.github.io/design-os/) | [`jangtrinh/design-os`](https://github.com/jangtrinh/design-os) | `cli` |
| **Knowledge Builder** | [jangtrinh.github.io/design-os-knowledge-builder](https://jangtrinh.github.io/design-os-knowledge-builder/) | [`jangtrinh/design-os-knowledge-builder`](https://github.com/jangtrinh/design-os-knowledge-builder) | `compiler` |
| **Figma Plugin & CLI** | [jangtrinh.github.io/design-os-figma-plugin](https://jangtrinh.github.io/design-os-figma-plugin/) | [`jangtrinh/design-os-figma-plugin`](https://github.com/jangtrinh/design-os-figma-plugin) | `plugin` |
| **SVG Animation Engine** | [jangtrinh.github.io/design-os-svg-animation](https://jangtrinh.github.io/design-os-svg-animation/) | [`jangtrinh/design-os-svg-animation`](https://github.com/jangtrinh/design-os-svg-animation) | `engine` |
| **3D Blender Agent** | [jangtrinh.github.io/design-os-3d-blender](https://jangtrinh.github.io/design-os-3d-blender/) | [`jangtrinh/design-os-3d-blender`](https://github.com/jangtrinh/design-os-3d-blender) | `3d / cad` |
| **OPAH ONE Drone** | [jangtrinh.github.io/design-os-drone-showcase](https://jangtrinh.github.io/design-os-drone-showcase/) | [`jangtrinh/design-os-drone-showcase`](https://github.com/jangtrinh/design-os-drone-showcase) | `hardware` |
| **GitHub Pages Engine** | [jangtrinh.github.io/design-os-github-page](https://jangtrinh.github.io/design-os-github-page/) | [`jangtrinh/design-os-github-page`](https://github.com/jangtrinh/design-os-github-page) | `pages` |
| **Apple Design OS** | [jangtrinh.github.io/design-os-apple](https://jangtrinh.github.io/design-os-apple/) | [`jangtrinh/design-os-apple`](https://github.com/jangtrinh/design-os-apple) | `swiftui` |
| **Agent Teacher** | [jangtrinh.github.io/design-os-pedagogy](https://jangtrinh.github.io/design-os-pedagogy/) | [`jangtrinh/design-os-pedagogy`](https://github.com/jangtrinh/design-os-pedagogy) | `pedagogy` |
| **Origami CAD** | [jangtrinh.github.io/design-os-origami](https://jangtrinh.github.io/design-os-origami/) · [design-os-origami-web.vercel.app](https://design-os-origami-web.vercel.app/) | [`jangtrinh/design-os-origami`](https://github.com/jangtrinh/design-os-origami) | `packaging` |
| **Voice UX Architecture** | [jangtrinh.github.io/design-os-voice-ux](https://jangtrinh.github.io/design-os-voice-ux/) | [`jangtrinh/design-os-voice-ux`](https://github.com/jangtrinh/design-os-voice-ux) | `voice-ai` |
| **Code2Flow** | [jangtrinh.github.io/design-os-code2flow](https://jangtrinh.github.io/design-os-code2flow/) | [`jangtrinh/design-os-code2flow`](https://github.com/jangtrinh/design-os-code2flow) | `ast / audit` |
| **Generative UI** | [jangtrinh.github.io/design-os-generative-ui](https://jangtrinh.github.io/design-os-generative-ui/) | [`jangtrinh/design-os-generative-ui`](https://github.com/jangtrinh/design-os-generative-ui) | `runtime` |

---

## Author, Governance & License

Built by [Jang Trịnh](https://www.jang.work/?utm_source=github&utm_medium=readme&utm_campaign=design-os-origami). See [`CONTRIBUTING.md`](CONTRIBUTING.md), [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md), [`SECURITY.md`](SECURITY.md), [`PRIVACY.md`](PRIVACY.md), [`CHANGELOG.md`](CHANGELOG.md), and [`llms.txt`](llms.txt).

Licensed under [PolyForm Shield 1.0.0](LICENSE) © [Jang Trinh](https://github.com/jangtrinh).
