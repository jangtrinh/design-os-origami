# Workflow: Clean-Room New Packaging Style Addition

1. **Verify Clean-Room Scope**:
   - Synthesize geometry strictly from parametric dimensions, score allowances (`cp.compute_crease_allowance()`), and open FEFCO/ECMA structural conventions.
   - Never copy, trace, or quote proprietary book illustrations or third-party dielines.

2. **Implement Generator Module (`<= 200` lines, pure stdlib)**:
   - Create `src/origami_cad/packaging_<slug>.py` using only Python >= 3.10 standard library.
   - Validate inputs (reject non-finite, boolean, non-positive dimensions, negative caliper) and declare any cut slits on `cp.cut_slits`.
   - Export each physical blank as an independent `OrigamiCreasePattern` with distinct `cp.name` (multi-piece styles return a tuple of blanks).

3. **Register Product & CLI Dispatch**:
   - Export generator in `src/origami_cad/packaging.py`.
   - Add entry to `PRODUCTS` (and multi-part naming in `catalog_blanks()`) inside `src/origami_cad/product_registry.py`.
   - Add `--type` choice in `src/origami_cad/cli.py`.

4. **Verify Topology, Fold Continuity & Printer Exchange**:
   - Confirm `validate_topology()` / `dieline_topology.violations(cp)` returns zero violations across default, asymmetric, and zero-caliper cases.
   - Confirm `build_preview_model(cp)` qualifies honestly (`rigid-tree` or `locked-seams-partial`) and passes `test_stdlib_runtime`, `test_production_dieline_topology`, and printer PDF/R2000 DXF checks.

5. **Sync Contracts, Host Bundles, Docs & Public Snapshot**:
   ```bash
   python3 -B scripts/skill_contract.py
   python3 -B scripts/sync_host_bundles.py
   python3 scripts/self_check.py
   PYTHONPATH=src:tests python3 -B -m unittest discover -s tests -v
   ```
   Update docs assets (`docs/assets/catalog.json`, `docs/assets/source-manifest.json`, `docs/demo/*.html`), `README.md`, `llms.txt`, `docs/llms.txt`, and `scripts/public_manifest.txt`, then run snapshot closure checks.
