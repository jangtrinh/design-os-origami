# `design-os-origami` Prompt & CLI Cookbook

Copy-paste recipes for **DESIGN:OS Origami CAD** (`skills/es-origami-cad/SKILL.md`)
and the optional **Runtime 2 Studio Bridge** (`skills/es-origami-studio/SKILL.md`).

---

## 1. Generate & Scaffold (15 Products / 17 Blanks + 102 Specimens)

> "Generate a 1-2-3 snap-lock bottom carton (80x60x110mm, 0.5mm FBB) with print bleed, spot-color PDF/DXF dielines, and dual-mode CAD | Studio 3D preview."

> "Generate a two-piece rigid greyboard box (100x80x50mm, 1.5mm caliper) keeping base and lid blanks separated with printer exchange files."

> "Generate an E-flute FEFCO 0427 mailer (200x150x60mm, 1.5mm caliper) using `--allowance-mode neutral_axis_arc` and disclose the allowance choice."

## 2. Audit & Verify

> "Validate this packaging output directory across all 13 mechanical checks (contract, input, topology, Kawasaki/Maekawa, DXF layers, and printer spots)."

## 3. Inspect & Studio Render

> "Render the 12-checkpoint visual inspection sheet (`L1`–`L12`) for our sleeve-and-tray spec, checking M/V contrast, `375x812` mobile zero-overflow, and Studio Material shading."

> "Export `--studio-obj` for a Euro shopping bag (`220x100x280mm`, `fbb-250gsm-coated`) and verify zero PNG metadata/path leaks before handover."

---

## 4. CLI & Diagnostic Commands

```bash
# Pure-stdlib Runtime 1 CLI generation with neutral-axis arc allowance + studio OBJ
PYTHONPATH=src python3 -P -B -m origami_cad.cli generate \
  --type fefco-0427 --width 200 --depth 150 --height 60 --thickness 1.5 \
  --allowance-mode neutral_axis_arc --substrate kraft-unbleached \
  --studio-obj --output-dir /tmp/fefco-0427-studio

# Export any of the 102 clean-room specimens (see docs/demo/gallery.html)
PYTHONPATH=src python3 -P -B -m origami_cad.cli specimen \
  --slug euro-style-shopping-bag --profile printer --output-dir /tmp/specimen-bag

# Declarative workflow build + 13-check offline validation
python3 skills/es-origami-cad/build.py --repo-root . \
  --spec skills/es-origami-cad/examples/tuck-123-bottom-printer.json \
  --output-dir /tmp/tuck-123-run
python3 skills/es-origami-cad/validate.py --repo-root . --output-dir /tmp/tuck-123-run

# Optional Runtime 2 Blender 5.2+ Cycles render (when studio bridge is installed) + asset sanitization
# blender --background --factory-startup --python-exit-code 1 \
#   --python scripts/studio_bridge/render_carton.py -- \
#   --obj /tmp/fefco-0427-studio/FEFCO0427_200x150x60_studio.obj \
#   --out /tmp/fefco-0427-studio/render.png
python3 scripts/studio_bridge/sanitize_delivery_assets.py --verify /tmp/fefco-0427-studio

# Repository health, contract parity, and full test suite
python3 scripts/self_check.py
python3 -B scripts/skill_contract.py --check && python3 -B scripts/sync_host_bundles.py --check
PYTHONPATH=src:tests python3 -P -B -m unittest discover -s tests -v
```

> Honest limits: `PHYSICAL_FOLD_FIT: NOT VERIFIED.` and `RECIPIENT_IMPORT: NOT VERIFIED.` until physically sampled and tested in the recipient's RIP/CAD software.
