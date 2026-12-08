---
id: "curved-crease-and-nonrigid-surfaces"
title: "Curved Creases and Non-Rigid Surface Approximations"
domain: "origami-kinematics"
description: "Defines mathematical and physical limits when approximating curved-crease pillow boxes and pouches using piecewise-planar rigid-hinge meshes."
when:
  - "Building curved pillow box or pouch dielines"
  - "Auditing rigid-hinge 3D preview accuracy on curved profiles"
quarantine: false
version: "1.0.0"
---

## Purpose
Clarifies the mathematical boundary between rigid-foldable piecewise-planar facet meshes and curved-crease packaging forms such as pillow boxes and curved-gusset pouches.

## When to Use / When NOT
- **ALLOWED**: choosing between piecewise-planar rigid-hinge previewing and elastic shell disclaimers for curved packaging profiles.
- **NOT ALLOWED**: using linear planar-hinge interpolation as proof of curved-panel stress, elastic springback, or snap-closure engagement.

## Core Knowledge Content
1. **Coupled Bending-Crease Equilibrium (Demaine et al.)**: Curved-crease folding couples crease geometry directly with continuous elastic sheet bending along developable ruled surfaces. The resulting 3D geometry is governed by minimum-energy bending equilibria whose mechanics differ fundamentally from rigid planar hinge rotations.
2. **Piecewise-Planar Rigid-Origami Simulators (Tachi)**: Rigid-origami kinematics solvers operate strictly on piecewise-planar facet meshes (imported from DXF or OPX) where polygons rotate along straight crease segments without face bending, stretching, or Gaussian curvature change.
3. **Chordal Approximation Scope**: Approximating a curved pillow arc as a chain of straight chords allows a piecewise-planar 3D preview to rotate along discrete hinges, but it represents a purely geometric discretization rather than the physical elastic shell equilibrium of paperboard.

## Failure Modes (Mandatory)
1. **Chordal Approximation Illusion**: Discretizing curved pillow arcs as straight chords produces clean flat-hinge 3D previews while hiding real board springback, buckling, and crease-popping forces along curved gussets.
2. **Over-Constrained Rigid Solvers**: Applying zero-bend rigid-mesh constraints directly to developable curved pouches forces artificial facet locking and false infeasibility errors.

## References
- Demaine, E. D., Demaine, M. L., Huffman, D. A., Koschitz, D., & Tachi, T. — curved-crease folding and developable surface equilibria.
- Tachi, T. — *Rigid Origami Simulator* / simulation of rigid-foldable piecewise-planar crease patterns.
- Cross-reference: `kinematic-continuity-and-honesty-gates`.
