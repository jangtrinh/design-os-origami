---
id: "tree-theory-uniaxial-bases"
title: "Uniaxial Tree Theory, Circle-River Packing, and Vertex Degree Conditions"
object_type: "concept"
status: "active"
canonical_pack: "origami-packaging-cad"
domain: "origami-kinematics"
description: "Synthesizes tree-graph flap synthesis, circle-and-river packing, even-degree tree realization theorems, and Kawasaki/Maekawa local vertex laws."
when:
  - "Designing uniaxial bases whose flaps project onto a metric tree"
  - "Checking necessary local vertex degree and MV parity constraints on crease graphs"
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "https://langorigami.com/article/treemaker/"
    sha256: "e5b517481b52011efe757c705b4e2664e5c8adb559c1e31092481e9e7539ea0c"
  - uri: "https://arxiv.org/html/1808.06013"
    sha256: "81f40262ee78c2184ed1b0bdaf4cfb11a6d110ca3268d54588000407ddf63ab6"
  - uri: "https://arxiv.org/html/1601.02727"
    sha256: "df774aad0f65837ebad6a7c6867b709eb45e224307dfd50d77f1420012d1959e"
  - uri: "https://arxiv.org/html/1307.1065"
    sha256: "b316a9103aad862621b82cd5679c716b31a50ac03a21460ffb8415178456f9a4"
  - uri: "https://raw.githubusercontent.com/oripa/oripa/master/documents/algorithms.md"
    sha256: "54174153a41f9cedb3c58595d5e4b18ef0ff4b77d39cbbe127a47bde99a4c713"
link_types:
  - link_type: "cites"
    target_id: "tree-maker-circle-river-packing"
  - link_type: "cites"
    target_id: "kawasaki-maekawa-vertex-laws"
  - link_type: "cites"
    target_id: "fm-uniaxial-folding-sequence-omission"
  - link_type: "about"
    target_id: "polyhedral-tessellations"
  - link_type: "about"
    target_id: "gate-runtime1-cad"
---

## Purpose

Documents the mathematical foundations of uniaxial origami base synthesis (`TreeMaker`), linking stick-figure metric trees, circle-and-river packing, planar tree graph realization criteria, and classical single-vertex theorems.

## When to Use / When NOT

- **Use**: reasoning about figurative multi-flap bases (`deer-base`), metric projection bounds, and local vertex crease degree requirements.
- **Do NOT use**: applying uniaxial tree-packing heuristics directly to thick finite-caliper packaging mailers or two-piece rigid boxes.

## Core Knowledge Content

1. **Circle-River Packing & Even-Degree Tree Realization**: Lang's tree-theory synthesis maps each stick in a metric tree onto a paper flap via circle packing and molecule infills, while Eppstein proves a planar tree draws as a flat-folding graph if and only if all internal vertices have even degree greater than two.

<!-- ease:claim id=tree-maker-circle-river-packing -->

2. **Maekawa (`M - V = +/-2`), Kawasaki, and Shadow Projection**: Tree optimization produces a full crease pattern whose folded shadow matches the metric tree; locally every flat-foldable vertex satisfies Maekawa's parity difference (`M - V = +/-2`, e.g., 3M/1V at degree 4) alongside linear-time local foldability tests (`ORIPA`).

<!-- ease:claim id=kawasaki-maekawa-vertex-laws -->

## Failure Modes (Mandatory)

1. **Missing Folding Sequence & Invalid MV Collapses**: Tree generators output flat crease geometry without step-by-step folding order or valid mountain-valley assignments, risking self-intersecting collapses when an invalid MV assignment is attempted physically.

<!-- ease:claim id=fm-uniaxial-folding-sequence-omission -->
