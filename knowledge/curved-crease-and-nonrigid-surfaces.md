---
id: "curved-crease-and-nonrigid-surfaces"
title: "Curved-Crease Developability, Torsal Rulings, and Non-Rigid Equilibrium Surfaces"
object_type: "concept"
status: "active"
canonical_pack: "origami-packaging-cad"
domain: "origami-kinematics"
description: "Distinguishes developable curved-crease ruled isometries from planar rigid-tree kinematics used in standard origami_cad carton exporters."
when:
  - "Evaluating curved-crease sleeves, arches, or pillow-box arcs"
  - "Separating piecewise-smooth curved isometries from rigid planar-facet CAD trees"
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "https://arxiv.org/html/2310.08520"
    sha256: "6eb44059315cf5f10a7830dc1d0cdb0d6a15f467cb9185fa1312da3860eb9615"
  - uri: "https://erikdemaine.org/curved/"
    sha256: "117aee64b55a1070c99491e2acad6963e0d399f852d363ac158bfa94dd6ec0f1"
  - uri: "https://origami.c.u-tokyo.ac.jp/~tachi/software/"
    sha256: "56641c5c96da2f18e481a9ccc1ce53965e04b6bcb1a1264413e57413563c2638"
  - uri: "https://raw.githubusercontent.com/shaise/FreeCAD_SheetMetal/master/SheetMetalUnfolder.py"
    sha256: "dc801b45ddd30c616ab887e96738ed4bccd1bccdfd651dc0256268e784722d81"
link_types:
  - link_type: "cites"
    target_id: "curved-crease-developable-ruling"
  - link_type: "cites"
    target_id: "curved-crease-isometry-and-metamaterials"
  - link_type: "cites"
    target_id: "fm-curved-planarity-breakage"
  - link_type: "about"
    target_id: "polyhedral-tessellations"
  - link_type: "about"
    target_id: "folding-cartons"
  - link_type: "about"
    target_id: "gate-runtime1-cad"
  - link_type: "depends-on"
    target_id: "kinematic-continuity-and-honesty-gates"
---

## Purpose

Explains the differential geometry of curved-crease origami—torsal straight rulings on developable smooth surfaces and isometric one-parameter deformation families—and clarifies why curved panels differ fundamentally from piecewise-flat rigid kinematics.

## When to Use / When NOT

- **Use**: evaluating pillow-box arcs, curved-fold score sleeves, or continuous elastic equilibrium surfaces.
- **Do NOT use**: feeding continuously curved facets into a purely rigid-facet kinematic solver that forbids panel bending or non-planar facet twist.

## Core Knowledge Content

1. **Developable Torsal Ruling & Equilibrium**: Smooth developable paper panels bend without stretching along straight generators where the tangent plane stays constant along each torsal ruling segment; when folded along curved creases, the sheet settles into an energy-minimizing equilibrium geometry.

<!-- ease:claim id=curved-crease-developable-ruling -->

2. **Isometric Morphing Families & Engineering Scope**: Curved-crease Miura-ori tessellations admit explicit one-parameter isometric families applicable to foldcore sandwich panels and morphing mechanisms, though general equilibrium forms for arbitrary curved creases remain an active open research area.

<!-- ease:claim id=curved-crease-isometry-and-metamaterials -->

## Failure Modes (Mandatory)

1. **Planarity & Thickness Assumptions Break on Curved/Non-Solid Meshes**: Rigid origami tools enforce strict planar untwisted facets (`planarity of facets`), and volumetric sheet-metal unfolders reject zero-thickness non-solid shells—either freezing curved creases flat or aborting with thickness-volume errors unless ruled/segmented explicitly.

<!-- ease:claim id=fm-curved-planarity-breakage -->
