# Workflow: Opt-In Runtime 2 Blender Studio Render

1. **Export Caliper-Extruded Studio Mesh from Runtime 1**:
   ```bash
   PYTHONPATH=src python3 -P -B -m origami_cad.cli generate \
     --type rigid-2piece-box --width 100 --depth 80 --height 50 --thickness 1.5 \
     --substrate rigid-greyboard-plus-wrap --studio-obj --output-dir /tmp/studio-export
   ```
   Verify that `<blank>_studio.obj`, `<blank>_studio.mtl`, and `studio_manifest.json` exist with `+Y` up glTF orientation and `mesh_vertex_sha256`.

2. **Render in Runtime 2 (Blender 5.2+ Cycles / MaterialX)**:
   - Run the optional Runtime 2 render bridge (`scripts/studio_bridge/render_carton.py`) against the exported `.obj` + `studio_manifest.json` using Blender 5.2+ Principled BSDF / MaterialX paper shaders (`Paper_Face_Print`, `Paper_Back_Liner`, `CutEdge_Board`) and optional glTF 2.0 export (`0.001x` meter scaling, `KHR_materials_clearcoat`, `KHR_materials_sheen`):
     ```bash
     blender --background --factory-startup --python-exit-code 1 \
       --python scripts/studio_bridge/render_carton.py -- \
       --obj /tmp/studio-export/<blank>_studio.obj --out /tmp/studio-export/render.png
     ```
   - Do NOT import `bpy`, `pxr`, or `numpy` into `src/origami_cad/`, and do NOT run FDM 3D-print checks (`signed_volume`, `min_wall_mm`, 45-degree overhangs) on thin paperboard blanks.

3. **Sanitize & Verify Delivery Assets**:
   ```bash
   python3 scripts/studio_bridge/sanitize_delivery_assets.py --sanitize --repo-root . /tmp/studio-export
   python3 scripts/studio_bridge/sanitize_delivery_assets.py --verify /tmp/studio-export
   ```
   Confirm `PASS (0 banned chunks, 0 banned strings)` for every PNG, GLB, JSON, and OBJ/MTL deliverable.

4. **Hand Over Honestly**:
   - Report Studio renders as visual lookdev only; `PHYSICAL_FOLD_FIT: NOT VERIFIED.` and `RECIPIENT_IMPORT: NOT VERIFIED.` remain unchanged.
