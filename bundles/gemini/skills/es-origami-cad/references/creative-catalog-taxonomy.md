# Creative catalogue: flagship generators & 102 specimens

Executable types, parameters, and defaults for the 15 flagship carton products
(17 physical blanks) plus 2 research patterns (`miura-ori`, `deer-base`) are owned by
[contract.md](../contract.md). In addition, `src/origami_cad/specimen_catalog.py`
implements **102 clean-room parametric specimens** across 4 families (`Series I`: 50,
`Series II`: 52), reachable via `PYTHONPATH=src python3 -P -B -m origami_cad.cli specimen --slug <slug>`
and the searchable gallery (`docs/demo/gallery.html`).

## 102 Clean-Room Specimens (`specimen_catalog.py`)

| Family key | Family label | Count | Representative implemented slugs |
| --- | --- | --- | --- |
| `bags` | Shopping Bags | 13 | `euro-style-shopping-bag`, `diecut-handle-bag`, `pleated-shopping-bag` |
| `rigid` | Rigid Boxes | 24 | `2-piece-rigid-box`, `rigid-flip-top-box`, `drawer-box` |
| `folding` | Folding Boxes | 56 | `auto-lock-bottom-box`, `blooming-box`, `faceted-diamond-box`, `twist-top-gift-box` |
| `carriers` | Gift Card Carriers | 9 | `a-frame-gift-card-carrier`, `tri-fold-gift-card-carrier`, `pop-up-gift-card-carrier` |

## Structural Concept Mapping

| Structural family | Flagship starting point | Implemented specimen examples | Scope boundary |
| --- | --- | --- | --- |
| Blooming petal/flower closures | `hex-petal` | `blooming-box`, `pointed-cap-box` | Parametric fixed-family topologies only |
| Polyhedral/diamond facets | `diamond-box` | `faceted-diamond-box`, `hinged-pyramid` | `locked-seams-partial` frozen hinges disclosed |
| Twist/swirl closures | `specimen` CLI | `twist-top-gift-box`, `swirled-pouch` | Source-derived geometry; physical snap unverified |
| Zero-glue interlocks | `zero-glue-tray`, `origami-envelope` | `glue-less-frame-box`, `interlocking-envelope` | Closure geometry does not certify physical lock |
| Kinetic/modular folds | `miura-ori` research CLI | `polyomino-modular-box`, `zig-zag-box` | Presentation-only / no load certification |

## Select a buildable concept

Right: select an implemented flagship family (`generate --type hex-petal`) or any of the
102 registered specimen slugs (`specimen --slug twist-top-gift-box --profile printer`),
building from [contract.md](../contract.md) or [hex-petal-presentation.json](../examples/hex-petal-presentation.json).
Wrong: invent an unregistered CLI `--type` slug such as `--type octagonal-rose` or pass
`depth` to `origami-envelope` when that parameter is absent from its executable contract.

```json
{"type":"origami-envelope","parameters":{"width":110,"height":75,"thickness":0.35}}
```

This fragment explains family selection; use the complete example's schema,
profiles and preview requirement when building. New custom geometries outside the 15
flagship products and 102 specimens require explicit clean-room synthesis.

## Implemented flagship choices (15 products / 17 blanks)

- **Single-blank cartons (13)**: `tuck-box`, `hex-petal`, `diamond-box`,
  `zero-glue-tray`, `gable-box`, `pillow-box`, `crash-lock-box`, `fefco-0201`,
  `fefco-0427`, `food-box`, `euro-shopping-bag`, `origami-envelope`,
  `tuck-123-bottom`.
- **Two-piece products (2 products / 4 blanks)**: `sleeve-tray` (`-sleeve`,
  `-tray`) and `rigid-2piece-box` (`-base`, `-lid`). Each delivers two separately
  named blanks; never merge parts or imply sheet nesting/assembly acceptance.
- **Research patterns (2, presentation-only)**: `miura-ori` and `deer-base`.

See [tuck-box-printer.json](../examples/tuck-box-printer.json),
[origami-envelope-presentation.json](../examples/origami-envelope-presentation.json),
[fefco-0427-corrugated.json](../examples/fefco-0427-corrugated.json),
[sleeve-tray-two-piece.json](../examples/sleeve-tray-two-piece.json),
[euro-shopping-bag-presentation.json](../examples/euro-shopping-bag-presentation.json),
[rigid-2piece-box-printer.json](../examples/rigid-2piece-box-printer.json), and
[tuck-123-bottom-printer.json](../examples/tuck-123-bottom-printer.json).

| Need | Decision | When NOT to use |
| --- | --- | --- |
| Flagship family with custom dimensions | Parameterize a registered `generate --type` | When new hinge/lock topology is required |
| Registered catalog style | Export via `specimen --slug <slug>` | Never fabricate unverified custom parameters |
| Two-piece assembly | Preserve each named blank and outputs | Not a combined mesh or nested sheet |
| Catalogue reproduction | Use recorded inputs before comparison | Not unrelated custom dimensions |

## Common pitfalls and diagnostics

| Failure | Action | Home |
| --- | --- | --- |
| Unknown family/slug or ignored param | Use contract choices or `specimen_catalog.py` slugs | `input` |
| Missing second blank | Deliver each requested named artifact | `artifact-files` |
| Catalogue mismatch | Regenerate the actual recorded inputs | `catalog-consistency` |
| Unavailable preview | Preserve its explicit status and 2D exports | `preview-status` |

When NOT to use: a concept or specimen entry as proof of fit, load capacity, food-contact
compliance, global foldability, recipient approval or collision-free motion.
