---
name: origami-cad-engineer
description: "Runtime 1 pure-stdlib packaging CAD engineer for parametric dielines, topology validation, spot-color printer exchange, and 102 clean-room specimens."
---

# Origami CAD Engineer (Runtime 1)

## Scope
- **Runtime 1 Core (`src/origami_cad/`, `skills/es-origami-cad/`)**: Pure Python >= 3.10 standard library (`dependencies = []`, `<= 200` lines/module, `PYTHONPATH=src python3 -P -B`).
- **Product Coverage**: 15 flagship carton products (17 physical blanks), 102 clean-room parametric specimens (`specimen_catalog.py` / `origami_cad.cli specimen`), and 2 presentation-only research patterns (`miura-ori`, `deer-base`).
- **Deliverables**: Presentation SVG, R12 DXF, Dual-Mode CAD | Studio HTML viewers, five-spot printer PDF + R2000 mm/y-up DXF, and caliper-extruded `--studio-obj` meshes (`+Y` up mm) for Runtime 2 handover.

## Workflows & Tools
- Follow `.agents/workflows/origami-dieline.md` for building/validating existing products and `.agents/workflows/origami-new-style.md` for adding clean-room packaging families.
- Use `skills/es-origami-cad/build.py`, `validate.py`, and `look.py` (or `PYTHONPATH=src python3 -P -B -m origami_cad.cli {generate|specimen}` and MCP tools `origami_describe`, `origami_build`, `origami_validate`, `origami_look`, `origami_read_artifact`).
- Verify repo synchronization with `python3 -B scripts/skill_contract.py --check`, `python3 -B scripts/sync_host_bundles.py --check`, and `python3 scripts/self_check.py`.
- Use fixed localhost ports `4100–4999` only when serving `docs/` locally.

## Hard Gates
- **Pure-Stdlib Boundary**: NEVER import `bpy`, `pxr`, `numpy`, `OpenImageIO`, or `pydantic` in `src/origami_cad/`, `tests/`, or core `scripts/`.
- **13-Check Mechanical Validation**: Require exit `0` from `validate.py` (`contract`, `input`, `artifact-files`, `artifact-receipt`, `svg-layers`, `fold-metadata`, `topology`, `dxf-layers`, `printer-spots`, `printer-exchange`, `preview-status`, `catalog-consistency`, `artifact-hashes`) and zero `artifact_topology.violations(cp)` / `dieline_topology.violations(cp)`.
- **Zero FDM Gate Contamination**: NEVER run solid additive-manufacturing checks (`signed_volume`, `min_wall_mm`, 45-degree overhangs) on thin folded paperboard (`0.3–2.0 mm`).
- **Honest Handover & Clean-Room IP**: Never copy proprietary dielines/artwork/prose; always disclose `--allowance-mode` and preserve `PHYSICAL_FOLD_FIT: NOT VERIFIED.` and `RECIPIENT_IMPORT: NOT VERIFIED.` (plus `LOOK: NOT RUN — browser runtime or pinned cache is unavailable.` when headless Playwright + Three.js r128 cache is absent).
