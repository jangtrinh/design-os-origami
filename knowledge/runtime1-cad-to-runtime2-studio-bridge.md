---
id: "runtime1-cad-to-runtime2-studio-bridge"
title: "Runtime 1 Stdlib CAD Core vs Optional Runtime 2 Blender/MaterialX Studio Bridge"
domain: "packaging-architecture"
description: "Enforces strict stdlib isolation in Runtime 1 CAD/MCP while defining coordinate, MaterialX, and OpenPBR/glTF 2.0 contracts for optional Runtime 2 studio rendering."
when:
  - "Integrating 3D paper materials, glTF exports, or Blender studio renders"
  - "Enforcing zero FDM 3D-print gate leakage onto sheet blanks"
quarantine: false
version: "1.0.0"
---

## Purpose
Formalizes the two-runtime separation between the pure-stdlib CAD/MCP core (Runtime 1) and optional studio lookdev/rendering pipelines using MaterialX, Blender Principled BSDF, and Khronos glTF 2.0 (Runtime 2), while blocking invalid FDM 3D-printing checks on thin sheet packaging.

## When to Use / When NOT
- **ALLOWED**: bridging folded CAD meshes into PBR paper shaders, glTF 2.0 web previews, or Cycles studio renders, and gating packaging validators properly.
- **NOT ALLOWED**: importing `bpy`, `pxr`, `numpy`, or `OpenImageIO` into Runtime 1 CAD modules, or applying FDM additive-manufacturing gates (`min_wall_mm`, watertight `signed_volume`, $45^\circ$ overhangs) to thin folded paperboard blanks.

## Core Knowledge Content
1. **Runtime 1 Pure-Stdlib Isolation**:
   - Runtime 1 executes CAD geometry, dieline exports, and the MCP server in isolated `python3 -I` with zero third-party binary dependencies (`dependencies = []`).
   - Top-level `src/origami_cad/` modules must never import `bpy`, `pxr`, `numpy`, or `OpenImageIO`.
2. **Coordinate Frame Handover (CAD Z-up to Khronos glTF 2.0 Y-up)**:
   - Khronos glTF 2.0 specifies a right-handed coordinate system with `+Y` up, `+Z` forward, and meters as linear units.
   - Exporting folded packaging meshes from Runtime 1 (millimeter CAD coordinates, `+Z` up) to Runtime 2 web/glTF pipelines requires an explicit axis rotation and millimeter-to-meter unit conversion.
3. **MaterialX Lookdev & Blender Principled BSDF (OpenPBR)**:
   - **MaterialX** provides portable node-graph definitions so paper roughness, fiber normal maps, and metallic foil attributes transfer consistently between offline baking and web viewers.
   - **Blender Principled BSDF** aligns with OpenPBR Surface parameters and maps cleanly to glTF 2.0 PBR extensions:
     - **Coat layer** (`KHR_materials_clearcoat`) models selective Spot-UV gloss varnish over matte stock.
     - **Sheen layer** (`KHR_materials_sheen`) models fibrous uncoated paperboard and matte laminate grazing-angle highlights.
4. **Domain Gate Separation (No FDM Gate Contamination)**:
   - Additive manufacturing (FDM/SLA) geometry gates enforce closed watertight `signed_volume`, minimum solid wall thickness (`min_wall_mm`), and $45^\circ$ overhang limits.
   - Folded packaging blanks are thin (`0.3–1.8 mm`) open shells or zero-thickness mid-surface meshes; applying FDM watertight or overhang gates rejects valid carton dielines.

## Failure Modes (Mandatory)
1. **Top-Level `bpy` / `numpy` Import Leak**: Importing Blender or NumPy inside `src/origami_cad/` immediately breaks pure-stdlib CLI and MCP execution.
2. **FDM Gate Contamination**: Running 3D-printing watertight volume or $45^\circ$ overhang checks against `0.4 mm` open-shell carton blanks produces false rejections on every valid blank.
3. **Unconverted Axis/Unit Export**: Passing millimeter Z-up CAD coordinates directly into glTF 2.0 without Y-up rotation and $0.001\times$ scaling renders giant tilted boxes in web viewers.

## References
- Khronos Group — *glTF 2.0 Specification* (right-handed `+Y` up coordinate system, `KHR_materials_clearcoat`, `KHR_materials_sheen`).
- Academy Software Foundation (ASWF) — *MaterialX Specification* & *OpenPBR Surface*.
- Blender Foundation — *Principled BSDF* shader documentation.
- Cross-references: `prepress-spot-and-dxf-exchange`, `kinematic-continuity-and-honesty-gates`.
