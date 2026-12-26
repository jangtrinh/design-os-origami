# Changelog (`design-os-origami`)

All notable changes to `design-os-origami` are documented in this file.

## [Unreleased] - 2026-12-08

### Added & Changed
- **102 Clean-Room Packaging Specimens & Interactive Gallery**: Added Series I (`50`) & Series II (`52`) across 4 families (`13` shopping bags, `24` rigid boxes, `56` folding boxes, `9` gift card carriers), `origami_cad.cli specimen` (`--list`, `--slug`, `--profile`, `--allowance-mode`, `--substrate`, `--studio-obj`), MCP `origami_describe` (`specimen_count`, `specimen_slugs`), and interactive gallery (`docs/demo/gallery.html`, `docs/demo/specimen.html`).
- **Dual-Mode 3D Viewer & Blender 5.2+ Studio Bridge**: Added CAD | Studio switcher with UV artwork, `7/7` substrate recipes (`SUBSTRATE_RECIPES == SUBSTRATE_MATERIALS`, `Thin Wall = False`), portable `es-origami-studio` skill mirrored across all 4 host bundles (`bundles/{claude-code,codex,gemini,grok-build}`), and 2 role agents (`origami-cad-engineer`, `origami-studio-director`).
- **Geometry & Hygiene Hardening**: Verified `0/102` Möller tri-tri self-piercing and `54/54` glued-tube closure (`0.000 mm`), `5/5` gable ridge clearance, `102/102` distinct exact topologies, modularized `src/origami_cad/` (`68/68` modules `<= 200` lines), `python3 -P -B` standardization, and `395`-test suite.
- **Ontology v2 Knowledge Sync & Site Updates**: Synced all `10` `knowledge/*.md` docs and `knowledge/index.json` (`36` multi-publisher claims across `22` publishers, independent R12 audit `STOP_SUFFICIENT`), plus updated `README.md`, GitHub Pages (`docs/index.html`, `docs/assets/site.css`, `docs/sitemap.xml`), and `llms.txt`.

### Fixed
- **`--allowance-mode neutral_axis_arc` now moves the score lines.** It used to change only the label in the manifest, and the lines stayed on `heuristic_045t`. For files exported with this mode before this release:
  - Keep a die that is already cut or approved. Use `--allowance-mode heuristic_045t` to reproduce it.
  - For a new die, choose the mode, export again and cut a sample. The same command now gives different score lines.
- Sizes that no board can have, and nets with crossing or overlapping cuts, make the CLI exit `2` with an error that names the problem. No file is written.
- A printer export whose PDF would need a page over `5080 mm` (`14,400 pt`) on a side is refused, and its printer DXF is not written either.
- File names keep the fraction of a size, so `80.4 mm` and `80.9 mm` boxes no longer overwrite each other. Whole sizes keep their old names.
- Each piece of a two-piece box keeps its own `*_studio_manifest.json`.
- The 3D preview opens from the same face on Python older than 3.12 as on newer versions. The die-cut files were already the same.

### Added
- Warnings on stderr when a size looks like a unit mistake, when a size flag has no effect on the model, and when an export replaces a file that held a different result. The MCP build returns the unit warnings in `warnings`.

## [1.0.0] - 2026-10-14

### Added
- Standardized **AI-Ready Repository Delivery Package** (`.claude-plugin`, `.codex-plugin`, `.agents/plugins`, `.factory-plugin`).
- Added `/doctor` diagnostic command (`commands/doctor.md`, `prompts/doctor.md`) and offline `scripts/self_check.py`.
- Added 12-Section Editorial `README.md`, `PRIVACY.md`, `docs/cookbook.md`, and 13-engine `DESIGN:OS` ecosystem cross-links.
