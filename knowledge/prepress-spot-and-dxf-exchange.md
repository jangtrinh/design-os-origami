---
id: "prepress-spot-and-dxf-exchange"
title: "Prepress Named Spot Separations, ISO PDF/X Exchange, and DXF R2000 $INSUNITS"
object_type: "guide"
status: "active"
canonical_pack: "origami-packaging-cad"
domain: "packaging-engineering"
description: "Specifies technical spot separation plates (CutContour, CreaseLine, Perforation, Bleed, GlueArea), reserved colorant protection, ISO 15930 PDF/X constraints, and DXF $INSUNITS=4."
when:
  - "Exporting production dielines via --profile printer"
  - "Configuring custom CAD/RIP spot plates without overwriting CMYK process inks"
  - "Checking metric millimeter header declarations ($INSUNITS=4) in ASCII DXF outputs"
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "https://ghostscript.com/docs/9.54.0/Devices.htm"
    sha256: "18b0ad1bf3290bbfca9e0fbf2f65012a8103001e3f3fe6d6a45ae90a41ae0542"
  - uri: "https://www.loc.gov/preservation/digital/formats/fdd/fdd000124.shtml"
    sha256: "e32e843aa67c0bdba99a7adc0296c12760c5f91b8ccca4ed95652052d267cd99"
  - uri: "https://www.loc.gov/preservation/digital/formats/fdd/fdd000030.shtml"
    sha256: "9864ad85596605fb1755e76ed781f25fef412f54566ab32793cee4573659b24d"
  - uri: "https://www.loc.gov/preservation/digital/formats/fdd/fdd000446.shtml"
    sha256: "fac70716d8bd2f345782666b55ca709ed5d8e4511a785b01a09a666cbe680d93"
  - uri: "https://ezdxf.readthedocs.io/en/stable/concepts/units.html"
    sha256: "03ce88d163445b8b72ec626a737d3efabd004a87d809c1ddd9982e7f1e85df3e"
  - uri: "https://raw.githubusercontent.com/scribusproject/scribus/master/doc/en/color2.html"
    sha256: "ef29fae70e3d6d1f0516e2b7edd06022a9fc3e46697001257e29423c0c46b8d9"
  - uri: "https://raw.githubusercontent.com/scribusproject/scribus/master/doc/en/print2.html"
    sha256: "4e4b49636a313a29e5a638bc7323d08461673531343a0b1a01cc799a73e795e5"
  - uri: "https://en.wikipedia.org/wiki/Spot_color"
    sha256: "4ae6cb4275c139518cf430b93d209737233e8154e69e139a9b860f142477acf4"
link_types:
  - link_type: "cites"
    target_id: "spot-separation-prepress"
  - link_type: "cites"
    target_id: "pdfx-blind-exchange-boxes"
  - link_type: "cites"
    target_id: "dxf-insunits-millimeter-contract"
  - link_type: "cites"
    target_id: "fm-spot-name-collision-and-version-loss"
  - link_type: "about"
    target_id: "folding-cartons"
  - link_type: "about"
    target_id: "corrugated-mailers"
  - link_type: "about"
    target_id: "gate-physical-sample"
  - link_type: "about"
    target_id: "gate-runtime1-cad"
  - link_type: "depends-on"
    target_id: "caliper-allowance-and-substrate-anisotropy"
---

## Purpose

Documents the production prepress contract for `origami_cad --profile printer`: technical named spot separations alongside CMYK/ISO PDF/X blind-exchange rules and plain-text ASCII DXF `$INSUNITS = 4` millimeter interoperability.

## When to Use / When NOT

- **Use**: exporting press-ready dieline PDFs (`%PDF-1.4` `Separation` color spaces) and CAD cutter DXF (`$INSUNITS` millimeter) files.
- **Do NOT use**: using presentation screen-preview layers (`--profile presentation`) for automated die-making or press-plate proofing.

## Core Knowledge Content

1. **Named Technical Spot Separations & Reserved Colorant Guard**: Commercial offset/prepress RIPs (including PDF/X and Ghostscript `tiffsep`) separate dedicated single-ink spot planes from CMYK via `Separation` and `DeviceN` tint transforms. `origami_cad` assigns technical plates (`CutContour`, `CreaseLine`, `Perforation`, `Bleed`, `GlueArea`) while reserving `all`, `black`, `cyan`, `magenta`, `none`, and `yellow` to prevent accidental process plate overwrites.

<!-- ease:claim id=spot-separation-prepress -->

2. **PDF/X Blind Exchange Boxes & Preflight**: ISO 15930 PDF/X workflows require explicitly defined trim/bleed boxes, embedded fonts/color definitions, and active preflight verification against unprintable or hidden layer mistakes before plate imaging.

<!-- ease:claim id=pdfx-blind-exchange-boxes -->

3. **ASCII DXF Tagged Groups & `$INSUNITS = 4` Millimeters**: Because plain-text ASCII DXF stores tagged group-code tuples (`group code` integer + value line) with intrinsically unitless coordinates, CAD/plotter exchange relies on setting Header `$INSUNITS` to `4` (`Millimeters, units.MM`).

<!-- ease:claim id=dxf-insunits-millimeter-contract -->

## Failure Modes (Mandatory)

1. **Spot Name Collisions & Stale DXF Compatibility**: Changing or colliding proprietary spot names corrupts downstream press separation mapping, while mismatched or outdated DXF schema variants lose object and unit semantics across CAD tools.

<!-- ease:claim id=fm-spot-name-collision-and-version-loss -->
