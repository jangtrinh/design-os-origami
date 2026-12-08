# Workflow: Generate & Validate Origami CAD Dieline

1. **Choose Concept & Parameters**:
   - Inspect `skills/es-origami-cad/contract.md` and `skills/es-origami-cad/concepts.md` for supported family slugs, parameters, and defaults (15 packaging products / 17 blanks, plus `miura-ori` and `deer-base` research patterns).
   - Pick an existing JSON template in `skills/es-origami-cad/examples/` or create a bounded declarative JSON spec (`<= 200` lines, `<= 64 KiB`).

2. **Build Artifacts**:
   - Declarative workflow build (atomic receipt + `presentation`/`printer` profiles):
     ```bash
     python3 skills/es-origami-cad/build.py --repo-root . \
       --spec skills/es-origami-cad/examples/tuck-box-printer.json \
       --output-dir /tmp/origami-run-01
     ```
   - Or direct CLI when specifying `--allowance-mode`, `--substrate`, `--studio-obj`, or exporting one of the 102 clean-room specimens (`specimen --slug <slug>`):
     ```bash
     PYTHONPATH=src python3 -P -B -m origami_cad.cli generate \
       --type fefco-0427 --width 200 --depth 150 --height 60 --thickness 1.5 \
       --allowance-mode neutral_axis_arc --substrate kraft-unbleached \
       --studio-obj --output-dir /tmp/origami-run-02
     ```

3. **Run 13-Check Mechanical Validation**:
   ```bash
   python3 skills/es-origami-cad/validate.py --repo-root . --output-dir /tmp/origami-run-01
   ```
   Confirm exit `0` (`ok`). Exit `1` lists `<check>: <what to fix>`; exit `2` indicates unavailable checkout/runtime.

4. **Run Visual Inspection (or Record Without-Browser Clause)**:
   - With a prepared Playwright + pinned Three.js r128 cache:
     ```bash
     python3 skills/es-origami-cad/look.py --repo-root . --output-dir /tmp/origami-run-01 \
       --browser-cache /path/to/browser-cache --sheet /tmp/origami-run-01/evidence/look-sheet.png
     ```
     Inspect `look-sheet.png` for human items `L1–L3` alongside measured `L4–L12`.
   - Without a browser/cache, record verbatim:
     `LOOK: NOT RUN — browser runtime or pinned cache is unavailable.`

5. **Hand Over with Explicit Limits**:
   - Always report `OUTPUT`, `BUILD`, `VALIDATE`, `LOOK`, `PHYSICAL_FOLD_FIT: NOT VERIFIED.`, `RECIPIENT_IMPORT: NOT VERIFIED.`, and `LIMITS` (including `--allowance-mode` used).
