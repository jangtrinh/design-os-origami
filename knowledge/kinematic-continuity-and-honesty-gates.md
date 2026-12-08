---
id: "kinematic-continuity-and-honesty-gates"
title: "Local Foldability Theorems, Kinematic Continuity, and Honesty Gates"
domain: "origami-kinematics"
description: "Separates local vertex theorems (Kawasaki/Maekawa/BLB) from global NP-hard foldability, temporal fold sequencing, and locked-seam honesty disclosures."
when:
  - "Auditing 3D fold previews and kinematic animations"
  - "Reporting verification limits on faceted or multi-flap packaging"
quarantine: false
version: "1.0.0"
---

## Purpose
Prevents false certification by strictly separating what local vertex checks, sampled 3D continuity checks, and partial-lock coordinate schedules can and cannot prove.

## When to Use / When NOT
- **ALLOWED**: auditing what a 3D fold preview badge or CAD verification report is allowed to claim.
- **NOT ALLOWED**: treating passing local vertex checks or small static seam-gap tolerances (`<= 0.5 mm`) as proof of collision-free continuous motion or physical carton closure.

## Core Knowledge Content
1. **Local vs. Global Foldability (Hull, Demaine & O'Rourke, Bern & Hayes)**:
   - Kawasaki's theorem (alternating sector angles sum to $180^\circ$) and Maekawa's theorem ($|M - V| = 2$), together with the Big-Little-Big Lemma, evaluate isolated interior vertices locally.
   - Satisfying these local conditions is strictly necessary, never sufficient: global flat foldability across multi-vertex crease patterns is NP-hard in general (Bern & Hayes, SODA 1996), with no universal polynomial-time verifier.
2. **Temporal Fold-Order Choreography (Lang / Tachi)**: A static flat crease pattern omits fold-order timing. Multi-flap cartons and polyhedral blanks require explicit sequential fold schedules so inner dust flaps tuck before outer walls close.
3. **Rigid-Origami Joint Constraints & `locked-seams` Honesty**:
   - Rigid-origami simulators (Tachi) require explicit hinge angle constraints and collision awareness.
   - When a candidate model (such as `locked-seams` in `fold_coordinated.py` / `viewer_html.py`) clamps oblique or diagonal creases to `0.0°` so primary walls can articulate without geometric tearing, reports and previews must transparently disclose those frozen hinges rather than claiming a fully articulated polyhedral fold.

## Failure Modes (Mandatory)
1. **Silent Partial-Lock Pretense**: Presenting a `locked-seams` model with frozen `0.0°` oblique creases as an unconstrained full polyhedral fold without explicit disclosure.
2. **Simultaneous Flap Collision**: Driving all `hinge.angle_deg` values at a uniform normalized parameter `t` lets inner dust flaps sweep straight through outer body walls.
3. **Static Seam-Gap Overclaiming**: Treating a closed-state seam tolerance (`<= 0.5 mm`) as proof that intermediate folding states are intersection-free.

## References
- Hull, T. — *The Combinatorics of Flat Folds: A Survey* (arXiv:1601.02727), citing Demaine & O'Rourke (2007).
- Bern, M., & Hayes, B. (1996) — *The Complexity of Flat Origami*, SODA '96, pp. 175–183.
- Tachi, T. — rigid-origami kinematic simulation and hinge coordination.
- Lang, R. J. — *Origami Design Secrets* / TreeMaker crease-pattern theory.
- Cross-reference: `crease-pattern-verification-limits`.
