# Creative catalogue: ideas versus generators

The legacy taxonomy contains 305 application ideas across five structural
families. They are not 305 independently validated CAD models. Executable types,
parameters and defaults are owned by [contract.md](../contract.md). Currently 15
packaging products (17 physical blanks) plus 2 research patterns (`miura-ori`,
`deer-base`) are implemented.

| Concept family | Legacy idea count | Implemented starting point | Trade-off |
| --- | --- | --- | --- |
| Blooming petal/flower closures | 65 | `hex-petal` | No arbitrary polygon/petal generator implied |
| Polyhedral/diamond facets | 62 | `diamond-box` | `locked-seams-partial` (8 frozen hinges) disclosed |
| Twist/spiral closures | 58 | Research concept | No implemented twist carton implied |
| Zero-glue interlocks | 64 | `zero-glue-tray`, `origami-envelope` | Closure idea does not establish physical locking |
| Kinetic tessellations | 56 | `miura-ori` research CLI | Presentation-only; no cushioning/load certification |

## Select a buildable concept

Right: select an implemented family such as `hex-petal` or `origami-envelope` with
applicable parameters from [contract.md](../contract.md), then build
[hex-petal-presentation.json](../examples/hex-petal-presentation.json) or
[origami-envelope-presentation.json](../examples/origami-envelope-presentation.json).
Wrong: translate “octagonal rose box” into `--type octagonal-rose` when that
choice is absent from the executable contract, or pass `depth` to `origami-envelope`.

```json
{"type":"origami-envelope","parameters":{"width":110,"height":75,"thickness":0.35}}
```

This fragment explains family selection; use the complete example's schema,
profiles and preview requirement when building. Application ideas may require
new topology research rather than a relabelled existing net.

## Implemented carton choices (15 products / 17 blanks)

- **Single-blank cartons (13)**: `tuck-box`, `hex-petal`, `diamond-box`,
  `zero-glue-tray`, `gable-box`, `pillow-box`, `crash-lock-box`, `fefco-0201`,
  `fefco-0427`, `food-box`, `euro-shopping-bag`, `origami-envelope`,
  `tuck-123-bottom`.
- **Two-piece products (2 products / 4 blanks)**: `sleeve-tray` (`-sleeve`,
  `-tray`) and `rigid-2piece-box` (`-base`, `-lid`). Each delivers two separately
  named blanks; never merge parts or imply sheet nesting/assembly acceptance.
- **Research patterns (2, presentation-only)**: `miura-ori` and `deer-base`.

See [tuck-box-printer.json](../examples/tuck-box-printer.json),
[fefco-0427-corrugated.json](../examples/fefco-0427-corrugated.json),
[sleeve-tray-two-piece.json](../examples/sleeve-tray-two-piece.json),
[euro-shopping-bag-presentation.json](../examples/euro-shopping-bag-presentation.json),
[rigid-2piece-box-printer.json](../examples/rigid-2piece-box-printer.json), and
[tuck-123-bottom-printer.json](../examples/tuck-123-bottom-printer.json).

| Need | Decision | When NOT to use |
| --- | --- | --- |
| Known family with new dimensions | Parameterize a registered generator | When new hinge/lock topology is required |
| New aesthetic/application | Record concept, inspect generator limits | Never invent supported flags |
| Two-piece assembly | Preserve each named blank and outputs | Not a combined mesh or nested sheet |
| Catalogue reproduction | Use its recorded inputs before comparison | Not unrelated custom dimensions |

## Common pitfalls and diagnostics

| Failure | Action | Home |
| --- | --- | --- |
| Unknown family/ignored parameter | Use contract choices and applicability | `input` |
| Missing second blank | Deliver each requested named artifact | `artifact-files` |
| Catalogue mismatch | Regenerate the actual recorded inputs | `catalog-consistency` |
| Unavailable preview | Preserve its explicit status and 2D exports | `preview-status` |

When NOT to use: a concept entry as proof of fit, load capacity, food-contact
compliance, global foldability, recipient approval or collision-free motion.
