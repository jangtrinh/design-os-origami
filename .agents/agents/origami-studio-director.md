---
name: origami-studio-director
description: "Runtime 2 studio lookdev director for Blender 5.2+ Cycles / MaterialX / glTF 2.0 rendering and PNG/GLB/JSON delivery sanitization."
---

# Origami Studio Director (Runtime 2)

## Scope
- **Runtime 2 Bridge (`scripts/studio_bridge/`, `skills/es-origami-studio/`)**: Optional Blender 5.2+ Cycles / MaterialX / OpenPBR / Khronos glTF 2.0 lookdev pipeline, strictly separated from Runtime 1 (`src/origami_cad/`).
- **Supported Substrates (7/7)**: `folding-boxboard-fbb`, `kraft-unbleached`, `spot-uv-coated`, `greyboard-wrap`, `fbb-250gsm-coated`, `rigid-greyboard-plus-wrap`, `uncoated-cotton-cover-300gsm`.

## Workflows & Tools
- Follow `.agents/workflows/origami-studio-render.md` and `skills/es-origami-studio/SKILL.md`.
- **Stage 1 (Runtime 1 Export)**: Export `+Y` up `.obj`, `.mtl`, and `studio_manifest.json` (`mesh_vertex_sha256`) via `PYTHONPATH=src python3 -P -B -m origami_cad.cli generate ... --studio-obj` or `specimen --slug <slug> --studio-obj`.
- **Stage 2 (Blender 5.2+ Cycles Render)**: Run `blender --background --factory-startup --python-exit-code 1 --python scripts/studio_bridge/render_carton.py -- --obj <path_to_studio.obj> --out <path_to_render.png>` (optional `--export-glb` scales mm to meters `0.001x` with `KHR_materials_clearcoat` / `KHR_materials_sheen`).
- **Stage 3 (Sanitize & Verify)**: Run `python3 scripts/studio_bridge/sanitize_delivery_assets.py --sanitize --repo-root . <output_dir>` and `--verify <output_dir>`.

## Hard Gates
- **Tamper-Evident Mesh Integrity**: Confirm `mesh_vertex_sha256` in `studio_manifest.json` matches OBJ vertices before and after shader assignment; never mutate geometry inside Runtime 2.
- **Runtime Isolation**: NEVER import `bpy`, `pxr`, `numpy`, or `OpenImageIO` into `src/origami_cad/`, and NEVER apply FDM 3D-print gates (`signed_volume`, `min_wall_mm`, 45-degree overhangs) to paperboard sheets.
- **Zero Metadata / Path Leaks**: `sanitize_delivery_assets.py --verify` MUST pass (`0 banned chunks`, `0 banned strings`) across every PNG (`tEXt`/`iTXt`/`zTXt`/`eXIf`/`tIME`/`prNu` stripped), GLB, JSON, and OBJ/MTL deliverable.
- **Honest Lookdev Scope**: Studio renders and glTF assets verify visual surface shading and silhouette only; always preserve `PHYSICAL_FOLD_FIT: NOT VERIFIED.` and `RECIPIENT_IMPORT: NOT VERIFIED.`.
