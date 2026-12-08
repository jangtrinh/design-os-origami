---
id: "kinematic-continuity-and-honesty-gates"
title: "Rigid Kinematic Continuity, 3D Non-Piercing Gates, and Partial-Seam Honesty"
object_type: "guide"
status: "active"
canonical_pack: "origami-packaging-cad"
domain: "origami-kinematics"
description: "Documents rigid-motion constraints, strict non-adjacent 3D facet-piercing audits across all 102 specimens, and honest locked-seams-partial status disclosure."
when:
  - "Verifying 3D folding continuity before shipping new packaging templates"
  - "Validating zero facet piercing and closed tube seam gaps"
  - "Configuring locked-seams-partial disclosure on multi-parent lock/glue structures"
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "https://arxiv.org/html/1808.06013"
    sha256: "81f40262ee78c2184ed1b0bdaf4cfb11a6d110ca3268d54588000407ddf63ab6"
  - uri: "https://origami.c.u-tokyo.ac.jp/~tachi/software/"
    sha256: "56641c5c96da2f18e481a9ccc1ce53965e04b6bcb1a1264413e57413563c2638"
  - uri: "https://arxiv.org/html/1601.02727"
    sha256: "df774aad0f65837ebad6a7c6867b709eb45e224307dfd50d77f1420012d1959e"
  - uri: "https://raw.githubusercontent.com/shaise/FreeCAD_SheetMetal/master/SheetMetalUnfolder.py"
    sha256: "dc801b45ddd30c616ab887e96738ed4bccd1bccdfd651dc0256268e784722d81"
link_types:
  - link_type: "cites"
    target_id: "rigid-foldability-continuous-motion"
  - link_type: "cites"
    target_id: "specimen-zero-piercing-and-gap-gate"
  - link_type: "cites"
    target_id: "honest-locked-seams-and-dual-mode-viewer"
  - link_type: "cites"
    target_id: "fm-freeform-unfolded-and-piercing-risks"
  - link_type: "about"
    target_id: "folding-cartons"
  - link_type: "about"
    target_id: "corrugated-mailers"
  - link_type: "about"
    target_id: "retail-shopping-bags"
  - link_type: "about"
    target_id: "origami-card-envelopes"
  - link_type: "about"
    target_id: "gate-runtime1-cad"
---

## Purpose

Defines the 3D kinematic validation gates inside `origami_cad`: continuous rigid-panel hinging, strict segment-triangle non-piercing verification across all `102` catalog specimens, closed-tube seam gap limits, and transparent `locked-seams-partial` reporting.

## When to Use / When NOT

- **Use**: gating every template addition or geometry edit before Studio export or prepress output.
- **Do NOT use**: overriding `locked-seams-partial` labels on closed tubes (`diamond-box`, `crash-lock-box`, `zero-glue-tray`) with fabricated tree closure claims.

## Core Knowledge Content

1. **Continuous Rigid Motion Without Facet Bending**: True rigid origami requires facets to move continuously along crease hinges from flat to folded states without bending or twisting facets mid-motion, enabling interactive crease-pattern exploration while preserving developability.

<!-- ease:claim id=rigid-foldability-continuous-motion -->

2. **All-102 Specimen Non-Piercing & Test Suite Gate**: Automated audits verify all `102` catalog specimens at `fold_t=1.0` with `0` non-adjacent strict segment-triangle 3D piercings (`_seg_tri_strict`), `0.0000 mm` worst hinge gap, and `366` passing unit tests (`tests/`), directly enforcing self-intersection-free folding.

<!-- ease:claim id=specimen-zero-piercing-and-gap-gate -->

3. **Honest `locked-seams-partial` Disclosure**: Closed-loop boxes and gusseted trays (`diamond-box` with 8 locked hinges, `zero-glue-tray` with 4, `crash-lock-box` with 4) retain near-machine-epsilon tree hinge precision while explicitly surfacing `locked-seams-partial` continuity status instead of pretending tree kinematics solved over-constrained loops.

<!-- ease:claim id=honest-locked-seams-and-dual-mode-viewer -->

## Failure Modes (Mandatory)

1. **Multi-Child Branch Limits, Missing Neighbor Faces & Tube Seam Gaps**: Kinematic tree unfolders fail when encountering multi-branch bend children or missing adjacent faces, and gusseted bags/tubes develop seam gaps or facet collisions unless verified directly by closed-prism seam distance and 3D piercing tests.

<!-- ease:claim id=fm-freeform-unfolded-and-piercing-risks -->
