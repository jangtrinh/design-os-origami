---
id: "caliper-allowance-and-substrate-anisotropy"
title: "Caliper Score Allowances, Neutral-Axis Arc, and Substrate Anisotropy"
domain: "packaging-engineering"
description: "Compares the legacy 0.45*t carton allowance heuristic against neutral-axis arc geometry, board caliper limits, bending stiffness scaling, and corrugated flute anisotropy."
when:
  - "Computing crease bend allowances"
  - "Selecting SBS/FBB versus E-flute caliper rules"
  - "Checking flute or grain orientation before scoring"
quarantine: false
version: "1.0.0"
---

## Purpose
Documents how folding boxboard and corrugated fiberboard compensate for substrate thickness during creasing, and compares the backwards-compatible `0.45*t` carton heuristic against standard neutral-axis bend-allowance geometry.

## When to Use / When NOT
- **ALLOWED**: sizing panel widths, dust-flap reliefs, and mailer rollovers across SBS/FBB (`0.3–0.81 mm`) or micro-flute corrugated (`1.2–1.8 mm`, e.g., E-flute) blanks.
- **NOT ALLOWED**: applying single-ply folding carton allowances to two-ply wrapped rigid greyboard cores (see `rigid-greyboard-and-wrap-architecture`).

## Core Knowledge Content
1. **Neutral-Axis Bend Allowance**: Physical bend allowance measures arc length along the unstretched neutral plane between bend tangent points rather than outer surface arc length:
   $$L_{\text{arc}}(\theta, R, K, t) = \theta_{\text{rad}} \cdot (R + K \cdot t)$$
   For a $90^\circ$ ($\pi/2$ rad) fold with internal bend radius $R$ and K-factor $K$, this evaluates to $\frac{\pi}{2}(R + K \cdot t)$.
2. **Legacy `0.45*t` Heuristic vs. Neutral-Axis Arc (`57.1%` Variance)**:
   - `src/origami_cad/geometry.py` (`calculate_score_allowance(angle_deg=90.0, k_factor=0.45, allowance_mode="heuristic_045t", bend_radius_mm=0.0)` and `compute_crease_allowance(...)`) and `src/origami_cad/cli.py` (`--allowance-mode` `heuristic_045t` | `neutral_axis_arc`, plus `--substrate`) now implement both modes explicitly.
   - At $t = 0.5\text{ mm}$, $K = 0.45$, and $R = 0$: `heuristic_045t` returns `0.2250 mm`, whereas `neutral_axis_arc` ($\pi(R + K \cdot t)/2$) returns `0.3534 mm` — a `+57.1%` difference (`(0.3534 - 0.2250) / 0.2250`).
   - `heuristic_045t` remains the backwards-compatible default for baseline folding-carton generators, while customer CAD specs keyed to bend-radius neutral-axis arc geometry opt into `--allowance-mode neutral_axis_arc` with explicit `57.1%` variance disclosure on handover rather than silently altering existing defaults.
3. **Single-Ply Folding Carton Caliper Cap**: Rotary and flatbed folding-carton converting typically limits standard single-ply folding boxboard (SBS/FBB) thickness to roughly `0.81 mm` (`32 pt`). Thicker structures transition to micro-flute corrugated or rigid board cores.
4. **Substrate Anisotropy and Flute Orientation**: Paperboard machine/cross direction (MD/CD) and corrugated flute orientation directly govern compression resistance, crush strength, and hinge cracking. Load-bearing vertical panels require coordinating board grade, box style, flute direction, and internal supports.
5. **Super-Linear Stiffness Scaling**: Sheet bending stiffness scales super-linearly with caliper (approximately $t^{1.6}$ in standard board mechanics), so small caliper errors compound rapidly into under- or over-stiff carton walls and closure torque mismatches.

## Failure Modes (Mandatory)
1. **Uncompensated Zero-Thickness Net**: Setting `thickness_mm = 0` on E-flute or heavy carton mailers causes panel binding, bowed walls, and popped tuck flaps.
2. **Cross-Flute Hinge Cracking**: Scoring perpendicular to paperboard grain or flute direction without appropriately widened creasing channels fractures coated outer liners.
3. **Silent Heuristic Mismatch**: Mixing `0.45*t` blanks with neutral-axis arc customer CAD tolerances without explicit `57.1%` variance disclosure breaks fit tolerances at assembly.

## References
- Standard sheet-metal/paperboard neutral-axis bend allowance mechanics ($L = \theta (R + K t)$).
- Folding carton and corrugated fiberboard converting practice (FEFCO / ECMA board caliper ranges and flute anisotropy).
- `src/origami_cad/geometry.py` (`OrigamiCreasePattern.calculate_score_allowance`).
