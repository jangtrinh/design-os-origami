---
id: "crease-pattern-verification-limits"
title: "Complexity Limits: Why Local Vertex Theorems Cannot Guarantee Global Flat-Foldability"
object_type: "concept"
status: "active"
canonical_pack: "origami-packaging-cad"
domain: "origami-kinematics"
description: "Documents why Kawasaki, Maekawa, and Big-Little-Big remain only locally necessary, explains Bern & Hayes NP-hardness, and maps downstream 3D verification requirements."
when:
  - "Auditing multi-vertex crease patterns for global layer collision risks"
  - "Explaining why local angle checks cannot substitute for full folded-state geometry tests"
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "https://arxiv.org/html/1601.02727"
    sha256: "df774aad0f65837ebad6a7c6867b709eb45e224307dfd50d77f1420012d1959e"
  - uri: "https://arxiv.org/html/1307.1065"
    sha256: "b316a9103aad862621b82cd5679c716b31a50ac03a21460ffb8415178456f9a4"
  - uri: "https://arxiv.org/html/1808.06013"
    sha256: "81f40262ee78c2184ed1b0bdaf4cfb11a6d110ca3268d54588000407ddf63ab6"
  - uri: "https://raw.githubusercontent.com/oripa/oripa/master/documents/algorithms.md"
    sha256: "54174153a41f9cedb3c58595d5e4b18ef0ff4b77d39cbbe127a47bde99a4c713"
link_types:
  - link_type: "cites"
    target_id: "flat-fold-local-not-global"
  - link_type: "cites"
    target_id: "fm-big-little-big-and-zero-thickness-idealization"
  - link_type: "about"
    target_id: "polyhedral-tessellations"
  - link_type: "about"
    target_id: "folding-cartons"
  - link_type: "about"
    target_id: "gate-runtime1-cad"
  - link_type: "depends-on"
    target_id: "tree-theory-uniaxial-bases"
---

## Purpose

Establishes the theoretical verification boundary separating fast local vertex theorems from NP-hard global self-intersection testing in multi-vertex crease patterns.

## When to Use / When NOT

- **Use**: designing geometric validation pipelines (`ORIPA` state enumeration, strict 3D segment-triangle checks) instead of trusting vertex angle checks alone.
- **Do NOT use**: assuming every pattern passing Kawasaki and Maekawa at every interior vertex folds globally without collision.

## Core Knowledge Content

1. **Local Necessary != Global Sufficient (Bern & Hayes NP-Hardness)**: Combining Kawasaki's theorem, Maekawa's theorem, and the Big-Little-Big lemma checks only local single-vertex foldability and never guarantees global foldability; Bern and Hayes (1996) proved global flat-foldability decision is NP-hard even when full mountain-valley assignments are given.

<!-- ease:claim id=flat-fold-local-not-global -->

## Failure Modes (Mandatory)

1. **Big-Little-Big Sector Collision & Zero-Thickness Idealization**: Equal parity (`M,M` or `V,V`) flanking a smaller interior angle forces adjacent flaps onto the same side to pierce or crease anew, while mathematical zero-thickness theorems ignore caliper binding—requiring exhaustive folded-state enumeration (`ORIPA`) or explicit 3D strict facet-piercing audits (`_seg_tri_strict`).

<!-- ease:claim id=fm-big-little-big-and-zero-thickness-idealization -->
