# Repository Guidelines (`AGENTS.md`)

Read `.project-agent.md` first for binding runtime, port, and hygiene rules.

## Architecture & Scope
- **Runtime 1 (`src/origami_cad/`)**: Pure Python >= 3.10 stdlib (`dependencies = []`, `PYTHONPATH=src python3 -P -B`, `<= 200` lines/module). Generates 15 packaging/carton products (17 physical blanks), 102 clean-room parametric specimens (`origami_cad.cli specimen`), and 2 research patterns (`miura-ori`, `deer-base`), SVG/R12 DXF/HTML dual-mode viewers, spot-color printer PDF/R2000 DXF, and caliper-extruded `.obj`/`.mtl` (`--studio-obj`).
- **Runtime 2 (`scripts/studio_bridge/`, `skills/es-origami-studio/`)**: Optional Blender 5.2+ Cycles / MaterialX / glTF 2.0 studio rendering bridge. Never imported by Runtime 1.
- **Role Agents**: `.agents/agents/origami-cad-engineer.md` (Runtime 1) and `.agents/agents/origami-studio-director.md` (Runtime 2).
- **Allowance Modes**: `heuristic_045t` (`0.45 * t` at 90 deg) is the backwards-compatible default; `neutral_axis_arc` (`rad * (R + K * t)`, +57.1% at `t = 0.5 mm, R = 0`) is opt-in via `--allowance-mode`.

## Mandatory Checks Before Handover
1. `python3 scripts/self_check.py`
2. `python3 -B scripts/skill_contract.py --check`
3. `python3 -B scripts/sync_host_bundles.py --check`
4. `PYTHONPATH=src:tests python3 -B -m unittest discover -s tests -v`
5. `python3 scripts/studio_bridge/sanitize_delivery_assets.py --verify <modified-delivery-assets>`

## Hard Prohibitions
- Do NOT import `bpy`, `pxr`, `numpy`, `OpenImageIO`, or `pydantic` inside `src/origami_cad/`.
- Do NOT apply FDM 3D-print checks (watertight solid `signed_volume`, `min_wall_mm`, 45-degree overhangs) to paperboard blanks.
- Do NOT claim `PHYSICAL_FOLD_FIT` or `RECIPIENT_IMPORT` verified without physical sample testing or recipient RIP/CAD import confirmation.
- Do NOT hand-edit `skills/es-origami-cad/contract.md` or `bundles/*` directly; always regenerate with `scripts/skill_contract.py` and `scripts/sync_host_bundles.py`.
- Keep `skills/es-origami-studio/` outside `skills/es-origami-cad/` (both are mirrored cleanly into `bundles/<host>/skills/` by `scripts/sync_host_bundles.py`).
