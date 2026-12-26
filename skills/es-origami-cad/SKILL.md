---
name: es-origami-cad
description: "Use when generating parametric packaging dielines, preparing printer exchange files, validating exports, or inspecting source-derived fold previews."
metadata:
  author: DESIGN:OS
  qualification: experimental-unqualified
---

# DESIGN:OS Origami CAD

One workflow: Concept → Build → Check → Hand over → Adjust.
Use an existing checkout as `--repo-root`; installed skill copies contain entrypoints
and guidance, not the engine. Python ≥3.10; Runtime 1 uses stdlib only (`dependencies = []`).

## 1. Concept

Read [concepts.md](concepts.md) and choose from the 15 flagship carton products (17 physical blanks), 102 clean-room specimens (`specimen` CLI + `docs/demo/gallery.html`), or 2 research patterns. [contract.md](contract.md) owns choices, parameters, defaults and outputs; read [rules.md](rules.md) before editing inputs.

| Need | Choose | Limit |
| --- | --- | --- |
| Carton blank or dual-mode viewer | Presentation | SVG/R12 DXF/HTML; no recipient approval |
| Printer exchange | Presentation + printer | Five-spot PDF/R2000 DXF; recipient import unverified |
| Research (`miura-ori`, `deer-base`) | Presentation-only | No printer/physical acceptance |
| Unsupported 3D motion | Permit unavailable | Preserve 2D and honest `unavailable` status |

When NOT to use: production release without physical fold/fit and recipient approval,
food-contact or load certification, or unimplemented catalogue ideas. No FDM 3D-print gates.

## 2. Build

Start from [tuck-box-printer.json](examples/tuck-box-printer.json),
[hex-petal-presentation.json](examples/hex-petal-presentation.json),
[fefco-0427-corrugated.json](examples/fefco-0427-corrugated.json),
[sleeve-tray-two-piece.json](examples/sleeve-tray-two-piece.json),
[euro-shopping-bag-presentation.json](examples/euro-shopping-bag-presentation.json),
[rigid-2piece-box-printer.json](examples/rigid-2piece-box-printer.json),
[origami-envelope-presentation.json](examples/origami-envelope-presentation.json), or
[tuck-123-bottom-printer.json](examples/tuck-123-bottom-printer.json).

```sh
python3 skills/es-origami-cad/build.py --repo-root . \
  --spec skills/es-origami-cad/examples/tuck-box-printer.json \
  --output-dir /absolute/new-run
```

[build.py](build.py) delegates to the product, records hashes, and refuses existing outputs.
For `--allowance-mode` (`heuristic_045t` / `neutral_axis_arc`), `--substrate`, or `--studio-obj`,
invoke `PYTHONPATH=src python3 -P -B -m origami_cad.cli generate` (or `specimen --slug <slug>`
for the 102-specimen catalog). Route Runtime 2 Blender Cycles / MaterialX / glTF 2.0
renders to [es-origami-studio](../es-origami-studio/SKILL.md).

## 3. Check

Run offline [validate.py](validate.py) (13 checks), read [look.md](look.md), then run
[look.py](look.py) with an explicit Playwright + Three.js r128 cache (exit 0 ok, 1 reject, 2 unavailable):

```sh
python3 skills/es-origami-cad/validate.py --repo-root . --output-dir /absolute/new-run
python3 skills/es-origami-cad/look.py --repo-root . --output-dir /absolute/new-run \
  --browser-cache /absolute/user-cache --sheet /absolute/new-run/evidence/look-sheet.png
```

## 4. Hand over

Report these exact fields (without a browser use `LOOK: NOT RUN — browser runtime or pinned cache is unavailable.`):

```text
OUTPUT: <absolute run directory and artifact paths>
BUILD: <command, exit, any warning, source and contract hashes>
VALIDATE: <exit and actual diagnostics or ok>
LOOK: <exit, sheet path, L1–L12 observations>
PHYSICAL_FOLD_FIT: NOT VERIFIED.
RECIPIENT_IMPORT: NOT VERIFIED.
LIMITS: <preview availability, allowance-mode, checks not run, material assumptions>
```

## 5. Adjust

Edit the spec, build into a fresh directory, rerun checks, and inspect evidence.
Never hand-edit generated outputs, [contract.md](contract.md), or host bundles.

| What goes wrong | Fix via |
| --- | --- |
| `input` / `contract` / `artifact-receipt` | Applicable finite inputs; matching checkout (`rules` 1, 2, 4) |
| `svg-layers` / `dxf-layers` / `printer-spots` | Regenerate separated layers and 5 distinct spots (`rules` 5, 8, 9, 10) |
| `preview-status` | Preserve `rigid-tree`, `locked-seams-partial`, or `unavailable` (`rule` 11) |

## Knowledge routing

| Reference | Read when |
| --- | --- |
| [Origami mathematics](references/origami-mathematics.md) | Local vertex conditions and limits |
| [Thickness mechanics](references/packaging-thickness-mechanics.md) | Caliper, `--allowance-mode` and layer semantics |
| [Creative catalogue](references/creative-catalog-taxonomy.md) | Selecting from 15 products vs catalogue concepts |
| [Kinematic folding](references/kinematic-folding-3d.md) | Source-derived hinges, dual-mode viewer and L10–L12 |
| [Attribution](ATTRIBUTION.md) | Source provenance and permission boundaries |
