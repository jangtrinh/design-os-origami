# One buildable packaging concept

| Request field | Record before building | Do not substitute |
| --- | --- | --- |
| Family | Implemented type in [contract](contract.md) (15 products / 17 blanks) | An application idea from the taxonomy |
| Dimensions | Applicable millimetre parameters | Screen pixels or unrelated family defaults |
| Caliper | Explicit `thickness` in mm | A generic material name as measured caliper |
| Allowance | `heuristic_045t` default or `--allowance-mode neutral_axis_arc` (CLI) | Silent K-factor edits |
| Outputs | `presentation`, optionally `printer` (and `--studio-obj` via CLI) | A preview screenshot as cutter geometry |
| Recipient | Requested spot names, bleed, units and approval limits | Local display colors as their tooling contract |
| Preview | `available` or `allow-unavailable` | Fabricated geometry for unsupported motion |

## Known-good starting requests

Eight declarative examples cover single- and two-piece cartons, corrugated mailers,
bags, rigid boxes, and zero-glue envelopes:
- [tuck-box-printer.json](examples/tuck-box-printer.json) — tuck carton (both profiles)
- [hex-petal-presentation.json](examples/hex-petal-presentation.json) — hexagonal petal (presentation)
- [fefco-0427-corrugated.json](examples/fefco-0427-corrugated.json) — E-flute mailer (1.5 mm caliper, both profiles)
- [sleeve-tray-two-piece.json](examples/sleeve-tray-two-piece.json) — two-piece sleeve + tray (both profiles)
- [euro-shopping-bag-presentation.json](examples/euro-shopping-bag-presentation.json) — gusseted Euro shopping bag (presentation)
- [rigid-2piece-box-printer.json](examples/rigid-2piece-box-printer.json) — two-piece rigid greyboard + wrap (both profiles)
- [origami-envelope-presentation.json](examples/origami-envelope-presentation.json) — interlocking envelope, no `depth` (presentation)
- [tuck-123-bottom-printer.json](examples/tuck-123-bottom-printer.json) — 1-2-3 snap-lock bottom carton (both profiles)

Resolved defaults and parameter applicability come from the generated contract.
Research `miura-ori` and `deer-base` requests are presentation-only; printer rejects a
research pattern as a closed-carton request. Two-piece `sleeve-tray` and
`rigid-2piece-box` emit two separately named blanks (`-sleeve`/`-tray`, `-base`/`-lid`).

Right: `{"width":110,"height":75,"thickness":0.35}` for `origami-envelope`.
Wrong: add `depth` to `origami-envelope` or `radius` to `tuck-box`; `input`
rejects unsupported/ignored parameters. Never insert shell commands into JSON.

Input is limited to 200 lines and 64 KiB. This bounds declarative requests and
review cost, not the size of generated geometry. Reject non-finite numbers,
unknown keys, non-positive dimensions/caliper and incompatible profiles.

## Weak concepts to resolve

| Weak request | Resolve | When NOT to use the shortcut |
| --- | --- | --- |
| “A luxury box” | Pick one family (`rigid-2piece-box`, `tuck-box`, `hex-petal`) and dimensions | When opening/closing requirements differ |
| “Exactly like this photo” | Distinguish style from implemented topology | When the image hides hinges or locks |
| “Printer-ready” | Record recipient import and sample approval | When no recipient requirements exist |
| “Guaranteed flat-foldable” | Scope the mathematical condition | For a volumetric carton or global motion |
| “Zero-glue food box” | Separate closure from food-contact qualification | For certified food-contact claims |

Select one concept. Changing family is a new request/run. Do not carry incompatible
parameters forward; preserve the old run, regenerate, validate and inspect.
