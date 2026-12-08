---
name: es-origami-studio
description: "Use when rendering caliper-extruded packaging meshes in Blender 5.2+ Cycles, converting CAD Z-up OBJ to glTF 2.0 +Y up, or sanitizing studio PNG/GLB deliverables."
metadata:
  author: DESIGN:OS
  runtime: runtime-2-optional
---

# DESIGN:OS Origami Studio (Runtime 2 Bridge)

Companion opt-in skill for Runtime 2 studio lookdev and asset sanitization.
Kept outside `skills/es-origami-cad/` so Runtime 1 host bundle sync remains
pure Python standard library (`dependencies = []`).

## 1. Runtime Boundary Rules

- **Runtime 1 (`src/origami_cad/`)**: Pure Python >= 3.10 stdlib (`dependencies = []`, `PYTHONPATH=src python3 -P -B`). Exports
  caliper-extruded `.obj`, `.mtl`, and tamper-evident `studio_manifest.json`
  (`mesh_vertex_sha256`, substrate preset, allowance mode, fold progress).
- **Runtime 2 (`scripts/studio_bridge/`)**: Optional Blender 5.2+ Cycles /
  MaterialX / glTF 2.0 pipeline. Never imported by `src/origami_cad/`.
- **Zero FDM Gate Contamination**: NEVER run additive-manufacturing checks
  (`min_wall_mm`, solid `signed_volume`, 45-degree overhangs) on folded sheet
  packaging (`0.3–2.0 mm`).

## 2. Export Studio Mesh from Runtime 1

```sh
PYTHONPATH=src python3 -P -B -m origami_cad.cli generate \
  --type euro-shopping-bag --width 220 --depth 100 --height 280 --thickness 0.45 \
  --substrate fbb-250gsm-coated --studio-obj --output-dir /tmp/studio-bag
```

Supported substrate presets in `src/origami_cad/studio_export.py`:
`folding-boxboard-fbb`, `kraft-unbleached`, `spot-uv-coated`, `greyboard-wrap`,
`fbb-250gsm-coated`, `rigid-greyboard-plus-wrap`, `uncoated-cotton-cover-300gsm`.

## 3. Coordinate & MaterialX / glTF 2.0 Contract

- `studio_export.py` writes right-handed `+Y` up coordinates in millimetres.
- For Khronos glTF 2.0 export, scale millimetres to metres (`0.001x`).
- Map material groups (`Paper_Face_Print`, `Paper_Back_Liner`, `CutEdge_Board`)
  to Blender Principled BSDF / MaterialX (`KHR_materials_clearcoat` for Spot-UV,
  `KHR_materials_sheen` for uncoated cotton/kraft fiber grazing response).
- Invoke optional Cycles renderer (`scripts/studio_bridge/render_carton.py` when
  installed in Runtime 2) only against verified `studio_manifest.json` exports.

## 4. Sanitize & Verify Delivery Assets

Always strip PNG metadata chunks (`tEXt`, `iTXt`, `zTXt`, `eXIf`, `tIME`) and
scan PNG, GLB, JSON, and OBJ/MTL outputs for path or internal name leaks:

```sh
python3 scripts/studio_bridge/sanitize_delivery_assets.py --sanitize --repo-root . /tmp/studio-bag
python3 scripts/studio_bridge/sanitize_delivery_assets.py --verify /tmp/studio-bag
```

## 5. Honest Limits

Studio renders and glTF previews verify surface shading and silhouette only.
Always preserve: `PHYSICAL_FOLD_FIT: NOT VERIFIED.` and `RECIPIENT_IMPORT: NOT VERIFIED.`
