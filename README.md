# 17 blanks. 17 with 3D.

### DESIGN:OS Origami CAD (`design-os-origami`)

**Parametric packaging dielines, Kawasaki/Maekawa foldability verification, spot-color print PDFs/DXFs, and source-derived 3D fold previews.**

Generate 15 parametric packaging products (17 physical blanks) plus 2 research crease patterns with zero third-party Python dependencies (`dependencies = []`, `python3 -I`) and a 13-check mechanical validation gate.

<p align="center">
  <img src="docs/images/cover.png" alt="DESIGN:OS Origami CAD — 2:1 Axonometric Technical Architecture" width="840">
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-PolyForm_Shield_1.0.0-202020?style=flat-square&labelColor=202020&color=444444" alt="PolyForm Shield 1.0.0 License"></a>
  <img src="https://img.shields.io/badge/Claude_Code_%C2%B7_Codex_%C2%B7_Gemini_%C2%B7_Antigravity-skill-202020?style=flat-square&labelColor=202020&color=444444" alt="Compatible agents">
  <a href="commands/doctor.md"><img src="https://img.shields.io/badge/diagnostics-%2Fdoctor-202020?style=flat-square&labelColor=202020&color=444444" alt="Doctor command"></a>
  <a href="https://jangtrinh.github.io/design-os-origami/"><img src="https://img.shields.io/badge/live_docs-GitHub_Pages-202020?style=flat-square&labelColor=202020&color=444444" alt="Live GitHub Pages"></a>
  <a href="https://buymeacoffee.com/jangtrinh"><img src="https://img.shields.io/badge/Buy_Me_a_Coffee-FFDD00?style=flat-square&logo=buy-me-a-coffee&logoColor=black" alt="Buy Me a Coffee"></a>
</p>

<p align="center">
  <a href="#quickstart">Quickstart</a> · <a href="#what-it-makes">What it makes</a> · <a href="#two-runtime-architecture">Architecture</a> · <a href="#installation">Install</a> · <a href="#commands--diagnostics">Commands</a> · <a href="#quality-bar--limitations">Limits</a>
</p>

---

## Why this exists

Asking a general LLM to draw a packaging dieline produces disconnected SVG lines that cannot fold in 3D, ignore paperboard caliper allowances, and fail commercial die-cutting separation checks. **`design-os-origami`** pairs a pure-stdlib Python parametric CAD engine (Runtime 1) with an optional Blender 5.2+ Cycles / MaterialX studio bridge (Runtime 2).

| Dimension | Generic AI / Manual Workflow | DESIGN:OS Origami CAD (`DESIGN:OS`) |
| :--- | :--- | :--- |
| **Product Coverage** | Single ad-hoc carton sketch | **15 products (17 blanks)**: tuck, hex-petal, diamond, zero-glue tray, gable, pillow, crash-lock, FEFCO 0201/0427, sleeve+tray, food-box, Euro shopping bag, rigid 2-piece box, origami envelope, 1-2-3 bottom |
| **Caliper & Allowance** | Zero-thickness lines | Explicit `--thickness`, `--substrate`, and `--allowance-mode` (`heuristic_045t` default or `neutral_axis_arc` opt-in) |
| **Printer Exchange** | RGB screen drawings rejected by RIPs | Five `/Separation` spots (`CutContour`, `CreaseLine`, `Perforation`, `Bleed`, `GlueArea`) PDF + R2000 `$INSUNITS=4` mm/y-up DXF |
| **Dual-Mode 3D Viewer** | Fake mockups disconnected from the dieline | Source-derived rigid-panel kinematics (`rigid-tree` / `locked-seams-partial`) with CAD \| Studio material switcher & UV artwork |
| **Runtime Footprint** | Heavy CAD binaries or cloud subscriptions | Runtime 1: 100% Python stdlib (`dependencies = []`, `python3 -I`); Runtime 2: opt-in Blender 5.2+ (`scripts/studio_bridge/render_carton.py`) |
| **Privacy & Telemetry** | Opaque cloud telemetry or external APIs | **Zero telemetry** — 100% local execution ([`PRIVACY.md`](PRIVACY.md) audited) |

---

## Quickstart

### 1. Run tests & generate a blank (Runtime 1 — Pure Stdlib)

```bash
git clone https://github.com/jangtrinh/design-os-origami.git
cd design-os-origami
PYTHONPATH=src:tests python3 -I -B -m unittest discover -s tests -v

# Generate SVG, R12 DXF, Dual-Mode CAD | Studio HTML viewer, and Studio .obj/.mtl
PYTHONPATH=src python3 -I -m origami_cad.cli generate \
  --type tuck-123-bottom --width 80 --depth 60 --height 110 --thickness 0.5 \
  --allowance-mode neutral_axis_arc --substrate folding-boxboard-fbb --studio-obj \
  --output-dir ./output/tuck123
```

### 2. Build & validate via the declarative skill pipeline

```bash
python3 skills/es-origami-cad/build.py --repo-root . \
  --spec skills/es-origami-cad/examples/rigid-2piece-box-printer.json \
  --output-dir /tmp/rigid-box-run

python3 skills/es-origami-cad/validate.py --repo-root . --output-dir /tmp/rigid-box-run
```

### 3. Verify your repository checkout

```bash
python3 scripts/self_check.py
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
  <sub><a href="docs/assets/origami-cad-promo.mp4"><b>Download 1080p 60fps Showreel (MP4)</b></a> · <a href="docs/assets/origami-cad-promo.html"><b>Open Pure-Time <code>window.seek(t)</code> HTML</b></a></sub>
</p>

---

## Two-Runtime Architecture

1. **Runtime 1 — Pure-Stdlib CAD & MCP Core (`src/origami_cad/`, `skills/es-origami-cad/`)**:
   Runs in `python3 -I` with `dependencies = []` (`<= 200` lines/module). Computes parametric nets, topology checks, `heuristic_045t` / `neutral_axis_arc` allowances, spot-color PDF/DXF exports, Dual-Mode CAD \| Studio HTML viewers, and `+Y` up `.obj`/`.mtl` exports (`--studio-obj`).
2. **Runtime 2 — Optional Studio Render Bridge (`scripts/studio_bridge/`, `skills/es-origami-studio/`)**:
   Kept outside `skills/es-origami-cad/` so portable host bundles remain pure stdlib. Renders `--studio-obj` outputs in Blender 5.2+ Cycles (`scripts/studio_bridge/render_carton.py`) with MaterialX / Principled BSDF (`KHR_materials_clearcoat`, `KHR_materials_sheen`) and sanitizes assets via `scripts/studio_bridge/sanitize_delivery_assets.py`. Never applies FDM 3D-print checks (`signed_volume`, `min_wall_mm`, 45-degree overhangs) to thin sheet packaging.

---

## Installation

Choose your AI coding agent. Every portable host bundle installs `skills/es-origami-cad/SKILL.md` and `/doctor`.

### Claude Code

```text
/plugin marketplace add jangtrinh/design-os-origami
/plugin install design-os-origami@design-os-origami
```

### OpenAI Codex, Gemini CLI, Antigravity & Other Harnesses

- **Codex**: copy `skills/es-origami-cad/*` to `~/.codex/skills/es-origami-cad/` and `prompts/doctor.md` to `~/.codex/prompts/es-origami-cad-doctor.md`.
- **Gemini CLI / Antigravity / Cursor**: copy `skills/es-origami-cad/*` to `~/.gemini/skills/es-origami-cad/` (or `~/.agents/skills/es-origami-cad/`). Optionally copy `skills/es-origami-studio/SKILL.md` for Runtime 2 studio rendering.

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
| `python3 scripts/self_check.py` | Terminal / CI | Deterministic offline verification of manifests, skill contracts, and governance files |
| `python3 -B scripts/skill_contract.py --check && python3 -B scripts/sync_host_bundles.py --check` | Terminal / CI | Verify canonical skill contract and portable host bundle synchronization |
| `python3 scripts/studio_bridge/sanitize_delivery_assets.py --verify <path>` | Terminal / CI | Verify PNG chunk cleanliness and zero path/internal leaks in delivery assets |

---

## Quality bar & Limitations

### It's working if...

- `python3 scripts/self_check.py` exits `0`.
- `PYTHONPATH=src:tests python3 -I -B -m unittest discover -s tests -v` passes with zero regressions.
- `python3 -B scripts/skill_contract.py --check && python3 -B scripts/sync_host_bundles.py --check` exit `0`.

### Honest limits & when not to use

- `PHYSICAL_FOLD_FIT: NOT VERIFIED.` and `RECIPIENT_IMPORT: NOT VERIFIED.` — sampled 3D continuity (`0.5 mm` seam tolerance) and studio renders never substitute for physical board sample cutting or recipient RIP/CAD import verification.
- `--allowance-mode` defaults to `heuristic_045t` (`0.45 * t` at 90 deg) for backwards compatibility; `neutral_axis_arc` (`rad * (R + K * t)`, `+57.1%` at `t = 0.5 mm, R = 0`) is opt-in and must be disclosed on handover.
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
| **Origami CAD** | [jangtrinh.github.io/design-os-origami](https://jangtrinh.github.io/design-os-origami/) | [`jangtrinh/design-os-origami`](https://github.com/jangtrinh/design-os-origami) | `packaging` |
| **Voice UX Architecture** | [jangtrinh.github.io/design-os-voice-ux](https://jangtrinh.github.io/design-os-voice-ux/) | [`jangtrinh/design-os-voice-ux`](https://github.com/jangtrinh/design-os-voice-ux) | `voice-ai` |
| **Code2Flow** | [jangtrinh.github.io/design-os-code2flow](https://jangtrinh.github.io/design-os-code2flow/) | [`jangtrinh/design-os-code2flow`](https://github.com/jangtrinh/design-os-code2flow) | `ast / audit` |
| **Generative UI** | [jangtrinh.github.io/design-os-generative-ui](https://jangtrinh.github.io/design-os-generative-ui/) | [`jangtrinh/design-os-generative-ui`](https://github.com/jangtrinh/design-os-generative-ui) | `runtime` |

---

## Author, Governance & License

Built by [Jang Trịnh](https://www.jang.work/?utm_source=github&utm_medium=readme&utm_campaign=design-os-origami). See [`CONTRIBUTING.md`](CONTRIBUTING.md), [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md), [`SECURITY.md`](SECURITY.md), [`PRIVACY.md`](PRIVACY.md), [`CHANGELOG.md`](CHANGELOG.md), and [`llms.txt`](llms.txt).

Licensed under [PolyForm Shield 1.0.0](LICENSE) © [Jang Trinh](https://github.com/jangtrinh).
