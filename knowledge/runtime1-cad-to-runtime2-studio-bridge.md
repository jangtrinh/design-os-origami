---
id: "runtime1-cad-to-runtime2-studio-bridge"
title: "ADR: Pure-Stdlib Runtime 1 CAD Core and Isolated Runtime 2 Studio Bridge"
object_type: "decision-record"
status: "active"
canonical_pack: "origami-packaging-cad"
domain: "packaging-architecture"
description: "Records the strict isolation boundary between Runtime 1 pure-stdlib CAD export (--studio-obj mm, +Y up) and Runtime 2 OpenPBR/Blender Cycles look-dev (0.001 mm-to-m scale)."
when:
  - "Adding new CAD exporters or modifying studio_export / render_carton"
  - "Auditing stdlib-only isolation under python3 -I"
  - "Mapping glTF +Y-up OpenPBR/MaterialX parameters into Blender Cycles recipes"
trust_tier: "draft"
version: "1.0.0"
source_attribution:
  - uri: "https://docs.python.org/3/using/cmdline.html"
    sha256: "90d2f8424fb62d93bc4987f9c5447f39b93b8807b6d51987df82f947e5832b6c"
  - uri: "https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html"
    sha256: "62efc57bb2f2720d998b1012b930204070c1a047e37118f8a8b62a5de499d7c3"
  - uri: "https://materialx.org/"
    sha256: "e42393b7d359d07bbc4b65bfb702c89f8dd6c5ffcb1ee18c0d24a4ce15f55845"
  - uri: "https://docs.blender.org/manual/en/latest/render/shader_nodes/shader/principled.html"
    sha256: "d12d9db7e2bef322ee2e785d5b3682bf39ad886758ef8eb763f3602b2f9d7d62"
link_types:
  - link_type: "cites"
    target_id: "runtime1-stdlib-isolation"
  - link_type: "cites"
    target_id: "studio-obj-gltf-coordinate-scale-contract"
  - link_type: "cites"
    target_id: "openpbr-principled-substrate-mapping"
  - link_type: "cites"
    target_id: "fm-runtime-bleed-and-thinwall-mismatch"
  - link_type: "about"
    target_id: "folding-cartons"
  - link_type: "about"
    target_id: "rigid-set-up-boxes"
  - link_type: "about"
    target_id: "sbs-fbb-cartonboard"
  - link_type: "about"
    target_id: "gate-runtime1-cad"
  - link_type: "about"
    target_id: "gate-runtime2-studio"
  - link_type: "depends-on"
    target_id: "kinematic-continuity-and-honesty-gates"
  - link_type: "depends-on"
    target_id: "prepress-spot-and-dxf-exchange"
---

## Purpose

Captures the architectural boundary dividing Runtime 1 (`src/origami_cad`, deterministic zero-dependency stdlib CAD and HTML viewer) from Runtime 2 (`scripts/studio_bridge/render_carton.py`, Blender Cycles / OpenPBR physical look-development).

## When to Use / When NOT

- **Use**: implementing new Runtime 1 geometry/prepress modules, exporting `--studio-obj` verified meshes, or extending `SUBSTRATE_MATERIALS` and `SUBSTRATE_RECIPES` in lockstep.
- **Do NOT use**: importing `bpy`, `pxr`, `numpy`, `OpenImageIO`, `ezdxf`, or external native packages anywhere inside `src/origami_cad`.

## Core Knowledge Content

1. **Pure-Stdlib Runtime 1 Isolation (`68` Modules, Zero Third-Party Deps)**: Under Python's `-I` isolated execution mode (excluding current-dir and user site-packages), all `68` `origami_cad` modules load cleanly with zero third-party packages imported (`third_party_loaded=[]`, `<= 200` lines per module).

<!-- ease:claim id=runtime1-stdlib-isolation -->

2. **Coordinate System & `0.001` Millimeter-to-Meter Contract**: Whereas glTF 2.0 defines `+Y` up in linear meter units, `origami_cad --studio-obj` writes millimeter caliper-extruded `.obj`/`.mtl` geometry and `studio_manifest.json` (`fold_mode=rigid-tree`, vertex digest), which Runtime 2 ingests at `scale_mm_to_m = 0.001`.

<!-- ease:claim id=studio-obj-gltf-coordinate-scale-contract -->

3. **OpenPBR / Principled BSDF 7-Substrate Lockstep**: MaterialX and Blender Principled BSDF align on OpenPBR Surface layering (`Coat` varnish gloss and `Sheen` uncoated fiber fuzz), letting `SUBSTRATE_MATERIALS` (7 substrates in `studio_export.py`) match `SUBSTRATE_RECIPES` (7 Cycles Principled BSDF recipes in `render_carton.py`) 1:1 alongside Dual-Mode `cad`/`studio` Three.js previewing.

<!-- ease:claim id=openpbr-principled-substrate-mapping -->

## Failure Modes (Mandatory)

1. **Runtime Coupling, Thin-Wall Mode, and Scale Drift**: Leaking Cycles/`bpy` dependencies into Runtime 1 breaks reproducible zero-dependency CAD generation, while enabling `Thin Wall Mode` (zero-thickness surface assumption) or skipping `0.001` scaling corrupts extruded board edges and look-dev portability.

<!-- ease:claim id=fm-runtime-bleed-and-thinwall-mismatch -->
