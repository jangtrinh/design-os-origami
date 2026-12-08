---
id: "prepress-spot-and-dxf-exchange"
title: "Prepress PDF Separation Spots and Metric DXF CAD Exchange"
domain: "packaging-engineering"
description: "Specifies PDF /Separation colorant plates (CutContour, CreaseLine, Perforation, Bleed, GlueArea), vector content streams, and AutoCAD DXF $INSUNITS=4 millimeter hygiene."
when:
  - "Exporting printer-profile PDF or DXF deliverables"
  - "Verifying plotter, laser die, or RIP spot color separation"
quarantine: false
version: "1.0.0"
---

## Purpose
Defines the prepress vector and spot-color separation contracts required so print RIPs, sample plotters, die-makers, and recipient CAD tools distinguish cutting rules from creasing, perforation, bleed, glue, and Spot-UV plates without scale errors.

## When to Use / When NOT
- **ALLOWED**: generating or validating commercial print/die-cut PDF and DXF exports.
- **NOT ALLOWED**: substituting screen-only RGB presentation colors for unseparated production die plates.

## Core Knowledge Content
1. **PDF `/Separation` Color Space Plates (ISO 32000)**:
   - Prepress workflows map each non-process tooling or finishing operation to its own named `/Separation` colorant plate so printing inks and structural tooling stay strictly isolated.
   - Selective surface finishes (such as Spot-UV varnish) follow the exact same dedicated `/Separation` plate pattern as structural die rules.
2. **Five Standard Structural Spot Plates**: `src/origami_cad/printer_profile_export.py` (`DEFAULT_SPOTS`) standardizes five distinct separation channels:
   - `CutContour` (through-cut knife rules)
   - `CreaseLine` (scoring/creasing rules)
   - `Perforation` (tear/zipper perf rules)
   - `Bleed` (ink extension margin outside trim/cut)
   - `GlueArea` (unvarnished adhesive zones)
   - Reserved process/PDF names (`none`, `all`, `cyan`, `magenta`, `yellow`, `black`) are explicitly rejected as custom spot names.
3. **PDF Vector Content Streams**: Production vector paths are emitted inside stack-based PDF content streams preserving exact floating-point coordinates (converted via $72 / 25.4\text{ pt/mm}$) rather than rasterized screenshots.
4. **Metric AutoCAD DXF `$INSUNITS = 4`**: Because raw DXF entity coordinates are unitless by default, metric DXF exchange (`src/origami_cad/printer_r2000.py`) explicitly declares `$INSUNITS = 4` (millimeters) and `$MEASUREMENT = 1` (metric) in the DXF `HEADER` section to prevent inch/millimeter scaling errors.

## Failure Modes (Mandatory)
1. **Merged RGB Cut/Crease Layers**: Exporting cuts and creases on a single black or process RGB layer causes sample plotters and RIPs to slice directly through fold hinges.
2. **Missing `$INSUNITS = 4`**: Omitting millimeter header unit codes in DXF exports causes $25.4\times$ scaling distortion when imported into imperial-default CAD software.
3. **Reserved Spot Name Collision**: Naming a structural plate `Black` or `All` causes RIPs to merge die lines onto process ink or all plates simultaneously.

## References
- ISO 32000-1 / PDF 1.7 Specification (`/Separation` color spaces and vector content streams).
- Autodesk AutoCAD DXF Reference (`$INSUNITS = 4` millimeters, `$MEASUREMENT = 1` metric).
- `src/origami_cad/printer_profile_export.py` and `src/origami_cad/printer_r2000.py`.
