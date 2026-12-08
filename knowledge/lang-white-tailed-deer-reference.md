---
id: "lang-white-tailed-deer-reference"
title: "White-Tailed Deer (Opus 550) as Uniaxial Research Reference vs Packaging CAD"
object_type: "concept"
status: "active"
canonical_pack: "origami-packaging-cad"
domain: "origami-kinematics"
description: "Documents Lang's White-Tailed Deer Opus 550 origin, TreeMaker CFSQP optimization, manual MV assignment, and the deer-base 36-crease benchmark in origami_cad."
when:
  - "Testing figurative uniaxial crease-pattern export via --type deer-base"
  - "Contrasting pure square-sheet mathematical origami with die-cut caliper cartons"
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "https://langorigami.com/artwork/white-tailed-deer-opus-550/"
    sha256: "defff5600ac765da80515e4aa0d7dd719f7efc9e7b1ac6e83ffd1b86222ad20d"
  - uri: "https://langorigami.com/article/treemaker/"
    sha256: "e5b517481b52011efe757c705b4e2664e5c8adb559c1e31092481e9e7539ea0c"
  - uri: "https://arxiv.org/html/1808.06013"
    sha256: "81f40262ee78c2184ed1b0bdaf4cfb11a6d110ca3268d54588000407ddf63ab6"
  - uri: "https://arxiv.org/html/1307.1065"
    sha256: "b316a9103aad862621b82cd5679c716b31a50ac03a21460ffb8415178456f9a4"
link_types:
  - link_type: "cites"
    target_id: "lang-opus550-treemaker-reference"
  - link_type: "cites"
    target_id: "deer-base-zero-thickness-vs-packaging-cad"
  - link_type: "cites"
    target_id: "fm-unassigned-cp-and-complex-assembly"
  - link_type: "about"
    target_id: "polyhedral-tessellations"
  - link_type: "about"
    target_id: "gate-runtime1-cad"
  - link_type: "depends-on"
    target_id: "tree-theory-uniaxial-bases"
  - link_type: "depends-on"
    target_id: "crease-pattern-verification-limits"
---

## Purpose

Documents how Robert J. Lang's White-Tailed Deer, Opus 550 (2008) motivated uniaxial tree theory and serves in `origami_cad` as the canonical pure-origami `deer-base` reference contrasted against multi-blank packaging CAD.

## When to Use / When NOT

- **Use**: exercising uniaxial multi-flap geometry (`generate_deer_bird_base`) and demonstrating zero-thickness reference benchmarks alongside industrial dielines.
- **Do NOT use**: applying decorative washi figurative crease-pattern conventions directly to coated cartonboard packaging tooling.

## Core Knowledge Content

1. **Opus 550 Origin & Manual Crease Assignment**: Created from a single uncut square of itajime washi paper, White-Tailed Deer (Opus 550) directly motivated TreeMaker's underlying theory and numerical optimization, leaving final mountain/valley assignment to rule-guided designer exploration.

<!-- ease:claim id=lang-opus550-treemaker-reference -->

2. **Graph Connectivity vs `deer-base` Fixture (`36` Creases)**: Mathematical flat-folding graphs require 2-vertex and 4-edge boundary connectivity; inside `origami_cad`, `generate_deer_bird_base` provides a deterministic `36`-crease square-sheet uniaxial fixture cleanly separated from die-cut packaging blanks.

<!-- ease:claim id=deer-base-zero-thickness-vs-packaging-cad -->

## Failure Modes (Mandatory)

1. **Unsequenced Numerical Solutions & Unpressed New Creases**: Numerical `CFSQP` optimization yields dense crease graphs without sequential folding order, causing unpressed buckling or unintended extra creases outside ideal zero-thickness assumptions.

<!-- ease:claim id=fm-unassigned-cp-and-complex-assembly -->
