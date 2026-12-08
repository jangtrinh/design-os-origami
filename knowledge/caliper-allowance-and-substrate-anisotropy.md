---
id: "caliper-allowance-and-substrate-anisotropy"
title: "Caliper Score Allowances, Neutral-Axis Arc, and Substrate Anisotropy"
object_type: "guide"
status: "active"
canonical_pack: "origami-packaging-cad"
domain: "packaging-engineering"
description: "Compares the 0.45*t carton heuristic against neutral-axis arc geometry pi*(R+K*t)/2, multi-layer FBB lightweighting, and corrugated flute anisotropy."
when:
  - "Computing crease bend allowances across SBS/FBB and corrugated blanks"
  - "Choosing between --allowance-mode heuristic_045t and neutral_axis_arc"
  - "Aligning grain direction and flute orientation before die-line generation"
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "https://raw.githubusercontent.com/shaise/FreeCAD_SheetMetal/master/SheetMetalUnfolder.py"
    sha256: "dc801b45ddd30c616ab887e96738ed4bccd1bccdfd651dc0256268e784722d81"
  - uri: "https://raw.githubusercontent.com/shaise/FreeCAD_SheetMetal/master/README.md"
    sha256: "aca1ce1e14bbd1c8766f733f8617de7be4d697226341c418feb2840cbcc36f6b"
  - uri: "https://www.metsagroup.com/metsaboard/explore-paperboard/paperboard-as-packaging-material/folding-boxboard/"
    sha256: "057834061ae8627ca8fa87b6a0c49f92c7229fcca2933889ca0e79708de7bf62"
  - uri: "https://www.fefco.org/about-fefco/what-is-corrugated"
    sha256: "32b6f7099215902a674d7ebb91a23e920515cf58c9278e4c718705084564239a"
  - uri: "https://www.fibrebox.org/what-is-corrugated/"
    sha256: "70c3c880d3abbb30b866826057dbc172005ca54dbfbb4c86ee7769b1545bab15"
  - uri: "https://en.wikipedia.org/wiki/Bending_(metalworking)"
    sha256: "c9c65985aeaac50df1930440d754275ccbfeb1f76efcf1f0c4faec7ed4ed417e"
  - uri: "https://en.wikipedia.org/wiki/Paperboard"
    sha256: "72c8adaec9c2d03a50908944925223d4c42f3a58c3a7a59d761eaa3ce9c7c873"
link_types:
  - link_type: "cites"
    target_id: "bend-allowance-neutral-axis"
  - link_type: "cites"
    target_id: "k-factor-bend-allowance-variance"
  - link_type: "cites"
    target_id: "contradict-045t-vs-arc"
  - link_type: "cites"
    target_id: "paperboard-caliper-and-lightweighting"
  - link_type: "cites"
    target_id: "corrugated-flute-anisotropy"
  - link_type: "cites"
    target_id: "fm-unvisual-kfactor-and-springback"
  - link_type: "about"
    target_id: "folding-cartons"
  - link_type: "about"
    target_id: "corrugated-mailers"
  - link_type: "about"
    target_id: "sbs-fbb-cartonboard"
  - link_type: "about"
    target_id: "micro-flute-corrugate"
  - link_type: "about"
    target_id: "gate-runtime1-cad"
  - link_type: "depends-on"
    target_id: "kinematic-continuity-and-honesty-gates"
---

## Purpose

Documents how folding boxboard and corrugated fiberboard compensate for sheet caliper during creasing, reconciling the backwards-compatible `0.45*t` carton heuristic with physical neutral-axis arc geometry `theta * (R + K * t)`.

## When to Use / When NOT

- **Use**: sizing panel allowances, dust-flap reliefs, and mailer rollovers on SBS/FBB (`0.3-0.81 mm`) and micro-flute corrugated (`1.2-1.8 mm`, e.g., E-flute) blanks via `src/origami_cad/geometry.py`.
- **Do NOT use**: applying single-ply folding allowances to two-ply V-grooved rigid greyboard cores; see [rigid-greyboard-and-wrap-architecture](rigid-greyboard-and-wrap-architecture.md).

## Core Knowledge Content

1. **Neutral-Axis Arc Bend Allowance**: Physical bend allowance computes the unstretched neutral-plane arc between bend tangent points as $L_{\text{arc}} = \theta_{\text{rad}} (R + K \cdot t)$, incorporating internal radius $R$, K-factor $K$, and board thickness $t$.

<!-- ease:claim id=bend-allowance-neutral-axis -->

2. **Dual `--allowance-mode` CLI & `+57.1%` Variance**: `src/origami_cad/geometry.py` (`OrigamiCreasePattern.calculate_score_allowance`) and `src/origami_cad/cli.py` expose both `heuristic_045t` (backwards-compatible default) and `neutral_axis_arc` (`--allowance-mode` option across the 68-module stdlib package). At `t=0.5 mm`, `K=0.45`, and `R=0`, `heuristic_045t` computes `0.2250 mm` whereas `neutral_axis_arc` computes `0.3534 mm` (`+57.1%`).

<!-- ease:claim id=k-factor-bend-allowance-variance -->

3. **Reconciled Formula Divergence**: Both formulas serve distinct regimes—empirically tuned 1D folding-carton score reliefs (`heuristic_045t`) versus curved neutral-line arc geometry (`neutral_axis_arc`). Retaining `heuristic_045t` as default while allowing explicit `neutral_axis_arc` opt-in prevents silent fit drift across customer CAD specs.

<!-- ease:claim id=contradict-045t-vs-arc -->

4. **Multi-Ply Boxboard and ISO Paperboard Thresholds**: Three-layer folding boxboard (`FBB`) uses outer chemical-pulp plies and a bleached chemi-thermomechanical pulp (`BCTMP`) core to preserve stiffness at reduced grammage, while ISO classifies paperboard above `250 g/m^2`.

<!-- ease:claim id=paperboard-caliper-and-lightweighting -->

5. **Corrugated Liner-Medium Anisotropy**: Corrugated board laminates liners onto fluted medium (`A`, `B`, `C`, and `~90 flutes/ft` micro `E`-flute profiles) with starch adhesive, making structural compression and hinge stiffness strongly directional along the flute axis.

<!-- ease:claim id=corrugated-flute-anisotropy -->

## Failure Modes (Mandatory)

1. **Invisible K-Factor & Springback Drift**: Flat 2D dieline checks cannot visually inspect K-factor or springback errors; mismatches remain silent until scoring/folding fractures liners or misses final fold angles on press.

<!-- ease:claim id=fm-unvisual-kfactor-and-springback -->
