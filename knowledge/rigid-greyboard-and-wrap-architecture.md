---
id: "rigid-greyboard-and-wrap-architecture"
title: "Two-Ply Rigid Greyboard Core and Paper Wrap Architecture"
domain: "packaging-engineering"
description: "Separates rigid set-up box engineering (1.5-3.0 mm V-grooved greyboard core plus mitered outer paper wrap with turn-ins) from single-ply folding cartons."
when:
  - "Designing two-piece rigid set-up boxes (lid and base)"
  - "Modeling multi-blank greyboard core and paper wrap tolerances"
quarantine: false
version: "1.0.0"
---

## Purpose
Establishes why luxury rigid set-up boxes require two distinct physical blanks per box component—a heavy greyboard structural core and an oversized mitered paper wrap with turn-in margins—rather than a single folding carton dieline.

## When to Use / When NOT
- **ALLOWED**: telescoping lid-and-base set-up boxes, shoulder/neck/cuff boxes, and rigid drawer sleeves.
- **NOT ALLOWED**: single-sheet glue-less folding cartons or corrugated crash-lock shippers (see `carton-closure-and-lock-families`).

## Core Knowledge Content
1. **Two-Ply Structural Separation**: Industrial paperboard engineering strictly separates single-ply folding cartons (`<= 0.81 mm`) from multi-component rigid set-up boxes built from:
   - **Structural Greyboard Core** (`1.5–3.0 mm` thick chipboard/greyboard), typically formed via $90^\circ$ V-grooving (for sharp exterior corners) or die-scored corner stays.
   - **Outer Paper Wrap** (coated/uncoated specialty paper `0.12–0.25 mm`), laminated over the exterior core faces and folded over the rim as internal **turn-in** flaps.
2. **Distinct Drawing Legends**: Rigid box manufacturing drawings separate heavy greyboard core profiles, V-groove/fold scores, outer wrap trim contours, corner miter cuts, and full-surface adhesive/glue zones.
3. **Telescoping Lid Clearance Formula**: A lid sliding over a rigid base must compensate for both core walls and both wrap layers plus functional sliding clearance:
   $$W_{\text{lid,inner}} = W_{\text{base,outer}} + 2 \cdot t_{\text{wrap,base}} + 2 \cdot t_{\text{wrap,lid}} + c_{\text{slide}}$$
   (or from base core outer width: add $2 \cdot t_{\text{core}} + 2 \cdot t_{\text{wrap}} + c_{\text{slide}}$ when sizing lid core cavity relative to base core cavity).

## Failure Modes (Mandatory)
1. **Single-Caliper Lid Jamming**: Computing telescoping lid cavity dimensions without accounting for `2 * core_caliper + 2 * wrap_caliper + sliding_clearance` permanently locks the lid onto the base or leaves it too loose to stay closed.
2. **Untrimmed Wrap Corner Overlap**: Omitting $45^\circ$ corner miters on paper wrap turn-in tabs creates 4-ply paper bunching and rounded/bulging rim corners.
3. **Applying Folding-Carton `0.45*t` Allowances to V-Grooves**: Treating `2.0 mm` V-grooved greyboard as a creased SBS carton distorts outer box dimensions.

## References
- Standard rigid set-up box converting practice (greyboard core + laminated wrap turn-in architecture).
- Cross-reference: `caliper-allowance-and-substrate-anisotropy`.
