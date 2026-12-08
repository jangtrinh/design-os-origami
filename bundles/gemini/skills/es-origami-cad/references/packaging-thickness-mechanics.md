# Caliper, allowance and export semantics

Material constants and tooling recommendations require measured evidence.
This package supplies experimental geometry, not a qualified material recipe.
See [rules.md](../rules.md) and [contract.md](../contract.md) for executable homes.

## Allowance modes (`heuristic_045t` vs `neutral_axis_arc`)

`OrigamiCreasePattern.calculate_score_allowance` and `compute_crease_allowance`
support two explicit `--allowance-mode` options in `src/origami_cad/geometry.py`
and `src/origami_cad/cli.py`:
- **`heuristic_045t`** (default, backwards-compatible): `(angle_deg / 180) * (K * 2 * t)`
  which yields `0.45 * t` (`0.2250 mm` at `t = 0.5 mm`, `K = 0.45`, `90°`).
- **`neutral_axis_arc`** (opt-in): `radians(angle_deg) * (R + K * t)` which yields
  `pi * (R + K * t) / 2` at `90°` (`0.3534 mm` at `t = 0.5 mm`, `K = 0.45`, `R = 0`) —
  a **+57.1%** difference relative to `heuristic_045t`.

Right: preserve explicit caliper (`--thickness`), `--substrate` metadata, and
disclose which `--allowance-mode` generated the blank.
Wrong: silently swap `0.45*t` and `neutral_axis_arc`, infer caliper from
grammage alone, or apply single-ply carton allowances to two-ply wrapped
rigid greyboard (`rigid-2piece-box`).

```python
# Right: delegate to the owning engine and preserve explicit inputs.
allowance_mm = cp.compute_crease_allowance(angle_deg=90.0)
# Wrong: allowance_mm = 0.5 * thickness_mm  # an unbound, undocumented constant
```

## Export decision matrix and runtime boundary

| Output | Semantics | When NOT to use |
| --- | --- | --- |
| SVG presentation | Source lines/layers with M/V `data-fold` where applicable | Not recipient-approved machine setup |
| R12 presentation DXF | CUT/CREASE/PERFORATE/GLUE; M/V collapsed into CREASE | Not a way to recover M/V assignments |
| Printer PDF | Five distinct named spot colorants, vector strokes/legend/bleed | Not recipient RIP acceptance |
| R2000 printer DXF | Millimetres, y-up orientation, printer layer/spot mapping (`$INSUNITS=4`) | Not proof of CAD/plotter import |
| Studio `.obj`/`.mtl` (`--studio-obj`) | Caliper-extruded `+Y` up lookdev mesh for optional Runtime 2 Blender bridge | Not a cutter blank or FDM 3D-print solid |

| Presentation layer | Exact local color | Meaning |
| --- | --- | --- |
| CUT | #FF0000 | Cut knife |
| CREASE | #00FF00 | Score/fold |
| PERFORATE | #0000FF | Perforated line |
| GLUE | #FF00FF | Adhesive area |

Only required/applicable emitted groups are checked. A closed geometric CUT
contour can consist of multiple SVG segments; never require one `<path>`.
Printer defaults are `CutContour`, `CreaseLine`, `Perforation`, `Bleed`, `GlueArea`.
Runtime 1 stdlib CAD never imports `bpy`/`numpy` and never applies FDM 3D-print
watertight/overhang gates to folded paperboard blanks.

## Common pitfalls and diagnostics

| Symptom | Evidence/action | Check home |
| --- | --- | --- |
| Fold line becomes a cut | Restore separate layer assignment | `svg-layers`, `dxf-layers` |
| Spots alias each other | Use five distinct valid recipient names | `printer-spots` |
| Scale/orientation/bleed wrong | Regenerate and inspect exchange metadata | `printer-exchange` |
| Caliper missing or invalid | Supply finite positive `thickness` | `input` |
| Flap fit/load/grain uncertain | Cut and fold a measured material sample | PHYSICAL_FOLD_FIT: NOT VERIFIED |

When NOT to use: food-contact, strength, moisture, grain, springback or automated
folder-gluer claims without material and recipient qualification. No fixed grain
clearance or score-depth percentage is established by this reference.
