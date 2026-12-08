---
id: "carton-closure-and-lock-families"
title: "Packaging Structural Families: FEFCO Codes, Tuck Closures, and 102-Specimen Taxonomy"
object_type: "comparison"
status: "active"
canonical_pack: "origami-packaging-cad"
domain: "packaging-engineering"
description: "Compares FEFCO corrugated standards, folding carton closures, rigid boxes, and carriers across origami_cad's 15 products, 17 blanks, and 102 verified specimens."
when:
  - "Selecting a structural blank across folding cartons, corrugated mailers, rigid boxes, bags, and carriers"
  - "Mapping packaging structures to FEFCO style codes and machine closure requirements"
  - "Auditing catalog coverage across Series I and Series II specimens"
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "https://www.fefco.org/technical-information/fefco-code"
    sha256: "9ef0492f66f424061115c34a5b038354c0c5b90ce1b00cdaebec80cad3fdca2a"
  - uri: "https://www.fibrebox.org/what-is-corrugated/"
    sha256: "70c3c880d3abbb30b866826057dbc172005ca54dbfbb4c86ee7769b1545bab15"
  - uri: "https://www.metsagroup.com/metsaboard/explore-paperboard/paperboard-as-packaging-material/folding-boxboard/"
    sha256: "057834061ae8627ca8fa87b6a0c49f92c7229fcca2933889ca0e79708de7bf62"
  - uri: "https://www.metsagroup.com/metsaboard/explore-paperboard/paperboard-as-packaging-material/white-krafliner/"
    sha256: "a74acd6afcfe39c272377b8c3cf00d347226190a63cd312dc19bc80cf1b65cb2"
  - uri: "https://en.wikipedia.org/wiki/Folding_carton"
    sha256: "6aa8060519514ce43cc1ee47eaa4e93067204096af8fd91e91969eb98f55020c"
  - uri: "https://en.wikipedia.org/wiki/Corrugated_box_design"
    sha256: "62b825b7b13e66449d31a12756f6e9d1ce886755ebe46b1e33d072862e886f70"
link_types:
  - link_type: "cites"
    target_id: "fefco-international-code-standard"
  - link_type: "cites"
    target_id: "carton-machinery-and-closure-modes"
  - link_type: "cites"
    target_id: "catalog-102-specimens-inventory"
  - link_type: "cites"
    target_id: "fm-closure-compression-and-flute-mismatch"
  - link_type: "about"
    target_id: "folding-cartons"
  - link_type: "about"
    target_id: "corrugated-mailers"
  - link_type: "about"
    target_id: "rigid-set-up-boxes"
  - link_type: "about"
    target_id: "retail-shopping-bags"
  - link_type: "about"
    target_id: "origami-card-envelopes"
  - link_type: "about"
    target_id: "polyhedral-tessellations"
  - link_type: "about"
    target_id: "sbs-fbb-cartonboard"
  - link_type: "about"
    target_id: "micro-flute-corrugate"
  - link_type: "about"
    target_id: "kraft-unbleached-chipboard"
  - link_type: "compares"
    target_id: "rigid-greyboard-and-wrap-architecture"
  - link_type: "compares"
    target_id: "caliper-allowance-and-substrate-anisotropy"
---

## Purpose

Compares structural box families, standardized corrugated FEFCO classifications, closure mechanisms, and substrate choices implemented in `origami_cad`'s `15`-product (`17`-blank) CLI catalog and `102`-specimen taxonomy.

## When to Use / When NOT

- **Use**: picking between glue-seam cartons, friction-tuck lids, crash-lock bases, self-locking corrugated mailers, gusseted bags, and V-grooved rigid boxes.
- **Do NOT use**: assuming rigid two-piece cores bend with folding carton creases or assuming uniaxial math bases serve shipping compression loads without caliper parameterization.

## Core Knowledge Content

1. **FEFCO Standard & Corrugated Combined Board**: FEFCO maintains the international numeric style system (expanded in its 12th edition with retail and e-commerce geometries) across liner-and-medium combined corrugated boards.

<!-- ease:claim id=fefco-international-code-standard -->

2. **Cartoner Machinery & Print Substrates**: Consumer folding cartons combine FBB/SBS boards with tuck flaps, locks, tear strips, or perforations tuned to cartoner machinery, while kraftliner corrugated boards run flexo pre/postprint, offset, silk screen, and digital print workflows.

<!-- ease:claim id=carton-machinery-and-closure-modes -->

3. **Full Catalog Coverage (`15` Products, `17` Blanks, `102` Specimens)**: Live catalog inspection verifies `15` flagship CLI products (`17` parameterized blanks) and `102` distinct specimen geometries split across Series I (`50`) and Series II (`52`)—comprising `56` folding, `24` rigid, `13` bag, and `9` carrier templates over `7` unified substrate recipes.

<!-- ease:claim id=catalog-102-specimens-inventory -->

## Failure Modes (Mandatory)

1. **Compression, Flute & Closure Mismatch**: Selecting low-load flute grades (`B`-flute intended for self-supporting cans) or misaligning flute direction, product load-sharing, and closure geometry collapses top-load stacking strength and jams automated erecting lines.

<!-- ease:claim id=fm-closure-compression-and-flute-mismatch -->
