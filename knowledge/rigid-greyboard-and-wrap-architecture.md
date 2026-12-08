---
id: "rigid-greyboard-and-wrap-architecture"
title: "Two-Ply Rigid Greyboard Core, Overwrap Turn-In, and Single-Blank Disclosure"
object_type: "concept"
status: "active"
canonical_pack: "origami-packaging-cad"
domain: "packaging-engineering"
description: "Defines two-piece V-grooved rigid greyboard core architecture, lid clearance expansion, overwrap turn-in cues, and single-blank honesty boundaries."
when:
  - "Generating rigid-2piece-box base and telescoping lid blanks"
  - "Inspecting single-blank rigid specimens vs companion two-piece assemblies"
  - "Sizing greyboard V-groove miters and overwrap turn-in glue margins"
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "https://en.wikipedia.org/wiki/Paperboard"
    sha256: "72c8adaec9c2d03a50908944925223d4c42f3a58c3a7a59d761eaa3ce9c7c873"
  - uri: "https://www.sonoco.com/na/products/industrial-paper-packaging/uncoated-recycled-paperboard/flatstack-paperboard-sheets"
    sha256: "ddd33fc5dc6bf4faaf79574415a44c4150b9b52fd42671e1076677dc69424721"
  - uri: "https://www.metsagroup.com/metsaboard/explore-paperboard/paperboard-as-packaging-material/folding-boxboard/"
    sha256: "057834061ae8627ca8fa87b6a0c49f92c7229fcca2933889ca0e79708de7bf62"
  - uri: "https://www.fefco.org/about-fefco/what-is-corrugated"
    sha256: "32b6f7099215902a674d7ebb91a23e920515cf58c9278e4c718705084564239a"
link_types:
  - link_type: "cites"
    target_id: "rigid-greyboard-two-ply"
  - link_type: "cites"
    target_id: "single-blank-core-honesty-boundary"
  - link_type: "cites"
    target_id: "fm-single-ply-score-on-rigid-core"
  - link_type: "about"
    target_id: "rigid-set-up-boxes"
  - link_type: "about"
    target_id: "greyboard-plus-wrap"
  - link_type: "about"
    target_id: "kraft-unbleached-chipboard"
  - link_type: "about"
    target_id: "gate-runtime1-cad"
  - link_type: "depends-on"
    target_id: "caliper-allowance-and-substrate-anisotropy"
---

## Purpose

Separates dual-ply rigid set-up box engineering (thick V-grooved recycled greyboard core + printed overwrap paper) from single-ply folding boxboard mechanics, documenting two-piece lid clearance rules and honest single-blank disclosures.

## When to Use / When NOT

- **Use**: sizing rigid gift boxes (`rigid-2piece-box`), calculating telescoping lid expansion (`width + 2*t + clearance`), and marking `Overwrap_*` turn-in adhesive cues.
- **Do NOT use**: sending rigid greyboard specs through thin folding-boxboard rotary crease dies without V-grooving miter geometry.

## Core Knowledge Content

1. **Two-Ply Core + Overwrap Construction (`100x80x50` Base -> `104x84x22.5` Lid)**: Unlike monolithic cartonboard, rigid set-up boxes laminate flexible printed wrap plies over thick structural recycled paperboard cores. `generate_rigid_2piece_box` produces a `1.5 mm` V-grooved `100.0x80.0x50.0 mm` base tray with `4` `Overwrap_*` glue cues (`15.0 mm` turn-in) and expands the telescoping lid interior to `104.0x84.0x22.5 mm` (`+2*thickness + 1.0 mm` clearance) on `rigid-greyboard-plus-wrap`.

<!-- ease:claim id=rigid-greyboard-two-ply -->

2. **Honest Single-Blank Core Boundary**: Single-blank rigid specimens export only the structural V-grooved tray/core net and explicitly disclose that companion telescoping lids, sleeves, or inserts are specified by dimension rather than forged inside one flat sheet.

<!-- ease:claim id=single-blank-core-honesty-boundary -->

## Failure Modes (Mandatory)

1. **Board Misclassification & Uncompensated Core Thickness**: Treating rigid laminated greyboard as generic "cardboard" or single-ply boxboard causes cracked miters and undersized lids unable to telescope over core thickness plus wrap plies.

<!-- ease:claim id=fm-single-ply-score-on-rigid-core -->
