# Source-derived folding preview

The standalone dual-mode (CAD | Studio) viewer extracts panels and hinges from
generated crease geometry. All 17 carton catalogue blanks qualify for
source-derived rigid-panel motion under either `rigid-tree` or disclosed
`locked-seams-partial` continuity gates; `miura-ori` and `deer-base` retain
2D SVG and explicitly `unavailable` 3D status. No decorative fallback mesh is
evidence of a fold. Physical assembly and collisions remain unqualified.

## Hinge mathematics

For unit hinge axis u through p, rotate vertex v by angle ρ:

`v' = p + (v-p)cosρ + [u × (v-p)]sinρ + u[u·(v-p)](1-cosρ)`.

A child's transform composes with its parent's transform. Multi-flap and
tuck cartons use phased `fold_phases` (`[start_t, end_t]`) so parent panels
clear child flaps sequentially; the rooted spanning tree does not eliminate
constraints on remaining hinges, and loop closure needs its own checks.

Right: transform a child around its source hinge in its parent coordinate frame,
disclosing any frozen oblique hinges (`locked-seams-partial`).
Wrong: rotate every panel independently around an arbitrary world-space center
or conceal frozen hinges.

```text
right: T_child = T_parent × T_source_hinge(rotation)
wrong: T_child = decorative_animation(requested_family_label)
```

## Preview qualification decisions

| State | Display | When NOT to infer more |
| --- | --- | --- |
| `rigid-tree` (14 blanks) | Full spanning-tree hinges pass 0.5 mm seam gate | Not physical fit, collision freedom or continuous-time proof |
| `locked-seams-partial` (3 blanks: `diamond-box`, `zero-glue-tray`, `crash-lock-box`) | Coordinated motion with disclosed locked hinges (`8`, `4`, `4`) | Not unconstrained full polyhedral fold or arbitrary dimensions |
| `unavailable` (`miura-ori`, `deer-base`, empty CP) | SVG + explicit unavailable status | Never synthesize a substitute mesh |
| Browser/cache unavailable | LOOK NOT RUN | Unit tests or an old screenshot do not replace a capture |

Baseline seam tolerance (0.5 mm) and sample schedules (4 baseline / 101
coordinated) are the owning engine's contract, not constants to loosen. Studio
Material presets (`fbb`, `kraft`, `spot-uv`, `greyboard`) and artwork UVs alter
surface shading only; `#fold-model` JSON remains immutable.

## Common pitfalls and diagnostics

| Symptom | Evidence/action | Home |
| --- | --- | --- |
| Wrong M/V direction | Compare actual source segments with SVG metadata | `fold-metadata`, look L10 |
| Floating or torn panels | Inspect source hinge graph and sampled continuity | `preview-status`, look L7 |
| Canvas rectangle with no model | Measure pixels and source-model stability | Look L5, L6, L12 |
| Console/network failures | Keep error receipt and reject unexpected requests | Look L8 |
| “Available” on unsupported net | Restore honest unavailable state and SVG | `preview-status`, look L9 |

The generated HTML uses pinned Three.js r128. Offline look intercepts only that
exact request with checksum-verified cache bytes; every other external request
fails. No download occurs during look. [look.md](../look.md) owns fixed shots and
[ATTRIBUTION.md](../ATTRIBUTION.md) records renderer provenance.

When NOT to use: certifying mechanical locking, thickness-aware contact,
continuous collision avoidance, multi-sheet assembly, or recipient import.
