#!/usr/bin/env python3
"""Runtime 2 Blender 5.2+ Studio Bridge for DESIGN:OS Origami CAD cartons.

Imports caliper-extruded `.obj`/`.mtl` + `studio_manifest.json` packages emitted
by `origami_cad.studio_export.export_studio_obj()`, enforces deterministic vertex
SHA-256 verification before and after shader assignment, builds calibrated
Principled BSDF paperboard materials (with `ShaderNodeBevel` micro-edge normal
softening and `Thin Wall`), stages an AgX Cycles studio cyclorama with
3-point softbox lighting and `product_80mm` camera framing, optionally exports
`.glb`, and automatically sanitizes every output PNG/GLB.

Run inside Blender 5.2+:
    blender --background --factory-startup --python-exit-code 1 \\
      --python scripts/studio_bridge/render_carton.py -- \\
      --obj path/to/model.obj --out path/to/render.png

Check CLI help under standard Python:
    python3 scripts/studio_bridge/render_carton.py --help
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Any, Optional, Sequence

try:
    import bpy  # type: ignore
    from mathutils import Vector  # type: ignore
except ImportError:
    bpy = None  # type: ignore
    Vector = None  # type: ignore

_BRIDGE_DIR = Path(__file__).resolve().parent
if str(_BRIDGE_DIR) not in sys.path:
    sys.path.insert(0, str(_BRIDGE_DIR))

import sanitize_delivery_assets as sanitizer  # noqa: E402


# Calibrated linear-space paperboard substrate definitions (tuned for Cycles + AgX).
SUBSTRATE_RECIPES: dict[str, dict[str, dict[str, Any]]] = {
    "folding-boxboard-fbb": {
        "Paper_Face_Print": {
            "color": (0.85, 0.84, 0.81),
            "color_var": 0.045,
            "roughness": (0.40, 0.50),
            "diffuse_roughness": 0.68,
            "specular": 0.22,
            "ior": 1.48,
            "sss_weight": 0.0,
            "sss_radius": (0.85, 0.78, 0.65),
            "sss_scale": 0.0010,
            "coat_weight": 0.0,
            "coat_roughness": 0.12,
            "sheen_weight": 0.04,
            "sheen_roughness": 0.55,
            "bump_strength": 0.055,
            "bevel_radius": 0.00007,
            "fiber_scale": (220.0, 480.0, 220.0),
        },
        "Paper_Back_Liner": {
            "color": (0.60, 0.55, 0.46),
            "color_var": 0.08,
            "roughness": (0.76, 0.88),
            "diffuse_roughness": 0.86,
            "specular": 0.15,
            "ior": 1.48,
            "sss_weight": 0.0,
            "sss_radius": (0.78, 0.68, 0.52),
            "sss_scale": 0.0010,
            "coat_weight": 0.0,
            "coat_roughness": 0.2,
            "sheen_weight": 0.10,
            "sheen_roughness": 0.62,
            "bump_strength": 0.12,
            "bevel_radius": 0.00007,
            "fiber_scale": (260.0, 520.0, 260.0),
        },
        "CutEdge_Board": {
            "color": (0.46, 0.39, 0.30),
            "color_var": 0.12,
            "roughness": (0.86, 0.96),
            "diffuse_roughness": 0.92,
            "specular": 0.12,
            "ior": 1.48,
            "sss_weight": 0.0,
            "sss_radius": (0.65, 0.52, 0.38),
            "sss_scale": 0.0010,
            "coat_weight": 0.0,
            "coat_roughness": 0.25,
            "sheen_weight": 0.14,
            "sheen_roughness": 0.70,
            "bump_strength": 0.22,
            "bevel_radius": 0.00007,
            "fiber_scale": (450.0, 450.0, 650.0),
        },
    },
    "kraft-unbleached": {
        "Paper_Face_Print": {
            "color": (0.31, 0.185, 0.095),
            "color_var": 0.14,
            "roughness": (0.76, 0.88),
            "diffuse_roughness": 0.86,
            "specular": 0.15,
            "ior": 1.48,
            "sss_weight": 0.0,
            "sss_radius": (0.72, 0.48, 0.26),
            "sss_scale": 0.0010,
            "coat_weight": 0.0,
            "coat_roughness": 0.2,
            "sheen_weight": 0.15,
            "sheen_roughness": 0.58,
            "bump_strength": 0.18,
            "bevel_radius": 0.00007,
            "fiber_scale": (240.0, 560.0, 240.0),
        },
        "Paper_Back_Liner": {
            "color": (0.25, 0.15, 0.075),
            "color_var": 0.15,
            "roughness": (0.82, 0.92),
            "diffuse_roughness": 0.89,
            "specular": 0.13,
            "ior": 1.48,
            "sss_weight": 0.0,
            "sss_radius": (0.65, 0.42, 0.22),
            "sss_scale": 0.0010,
            "coat_weight": 0.0,
            "coat_roughness": 0.2,
            "sheen_weight": 0.16,
            "sheen_roughness": 0.62,
            "bump_strength": 0.20,
            "bevel_radius": 0.00007,
            "fiber_scale": (280.0, 560.0, 280.0),
        },
        "CutEdge_Board": {
            "color": (0.18, 0.105, 0.05),
            "color_var": 0.18,
            "roughness": (0.88, 0.96),
            "diffuse_roughness": 0.92,
            "specular": 0.10,
            "ior": 1.48,
            "sss_weight": 0.0,
            "sss_radius": (0.55, 0.35, 0.18),
            "sss_scale": 0.0008,
            "coat_weight": 0.0,
            "coat_roughness": 0.25,
            "sheen_weight": 0.18,
            "sheen_roughness": 0.68,
            "bump_strength": 0.25,
            "bevel_radius": 0.00007,
            "fiber_scale": (480.0, 480.0, 680.0),
        },
    },
    "spot-uv-coated": {
        "Paper_Face_Print": {
            "color": (0.88, 0.88, 0.87),
            "color_var": 0.03,
            "roughness": (0.26, 0.36),
            "diffuse_roughness": 0.45,
            "specular": 0.35,
            "ior": 1.51,
            "sss_weight": 0.0,
            "sss_radius": (0.88, 0.85, 0.80),
            "sss_scale": 0.0010,
            "coat_weight": 0.65,
            "coat_roughness": 0.06,
            "sheen_weight": 0.0,
            "sheen_roughness": 0.4,
            "bump_strength": 0.025,
            "bevel_radius": 0.00007,
            "fiber_scale": (220.0, 480.0, 220.0),
        },
        "Paper_Back_Liner": {
            "color": (0.65, 0.62, 0.56),
            "color_var": 0.06,
            "roughness": (0.76, 0.86),
            "diffuse_roughness": 0.84,
            "specular": 0.15,
            "ior": 1.48,
            "sss_weight": 0.0,
            "sss_radius": (0.78, 0.72, 0.62),
            "sss_scale": 0.0010,
            "coat_weight": 0.0,
            "coat_roughness": 0.2,
            "sheen_weight": 0.08,
            "sheen_roughness": 0.58,
            "bump_strength": 0.10,
            "bevel_radius": 0.00007,
            "fiber_scale": (260.0, 520.0, 260.0),
        },
        "CutEdge_Board": {
            "color": (0.55, 0.52, 0.45),
            "color_var": 0.10,
            "roughness": (0.85, 0.94),
            "diffuse_roughness": 0.90,
            "specular": 0.12,
            "ior": 1.48,
            "sss_weight": 0.0,
            "sss_radius": (0.70, 0.64, 0.54),
            "sss_scale": 0.0010,
            "coat_weight": 0.0,
            "coat_roughness": 0.25,
            "sheen_weight": 0.12,
            "sheen_roughness": 0.65,
            "bump_strength": 0.18,
            "bevel_radius": 0.00007,
            "fiber_scale": (450.0, 450.0, 650.0),
        },
    },
    "greyboard-wrap": {
        "Paper_Face_Print": {
            "color": (0.70, 0.69, 0.66),
            "color_var": 0.06,
            "roughness": (0.64, 0.76),
            "diffuse_roughness": 0.80,
            "specular": 0.18,
            "ior": 1.48,
            "sss_weight": 0.0,
            "sss_radius": (0.76, 0.74, 0.70),
            "sss_scale": 0.0010,
            "coat_weight": 0.0,
            "coat_roughness": 0.2,
            "sheen_weight": 0.08,
            "sheen_roughness": 0.55,
            "bump_strength": 0.09,
            "bevel_radius": 0.00007,
            "fiber_scale": (280.0, 460.0, 280.0),
        },
        "Paper_Back_Liner": {
            "color": (0.24, 0.24, 0.25),
            "color_var": 0.14,
            "roughness": (0.82, 0.92),
            "diffuse_roughness": 0.88,
            "specular": 0.14,
            "ior": 1.48,
            "sss_weight": 0.0,
            "sss_radius": (0.4, 0.4, 0.4),
            "sss_scale": 0.0008,
            "coat_weight": 0.0,
            "coat_roughness": 0.25,
            "sheen_weight": 0.12,
            "sheen_roughness": 0.64,
            "bump_strength": 0.16,
            "bevel_radius": 0.00007,
            "fiber_scale": (360.0, 360.0, 360.0),
        },
        "CutEdge_Board": {
            "color": (0.17, 0.17, 0.18),
            "color_var": 0.16,
            "roughness": (0.88, 0.96),
            "diffuse_roughness": 0.92,
            "specular": 0.10,
            "ior": 1.48,
            "sss_weight": 0.0,
            "sss_radius": (0.3, 0.3, 0.3),
            "sss_scale": 0.0006,
            "coat_weight": 0.0,
            "coat_roughness": 0.25,
            "sheen_weight": 0.14,
            "sheen_roughness": 0.70,
            "bump_strength": 0.22,
            "bevel_radius": 0.00007,
            "fiber_scale": (480.0, 480.0, 680.0),
        },
    },
    "fbb-250gsm-coated": {
        "Paper_Face_Print": {
            "color": (0.88, 0.87, 0.84),
            "color_var": 0.035,
            "roughness": (0.34, 0.44),
            "diffuse_roughness": 0.58,
            "specular": 0.25,
            "ior": 1.49,
            "sss_weight": 0.0,
            "sss_radius": (0.86, 0.80, 0.68),
            "sss_scale": 0.0010,
            "coat_weight": 0.12,
            "coat_roughness": 0.14,
            "sheen_weight": 0.02,
            "sheen_roughness": 0.50,
            "bump_strength": 0.040,
            "bevel_radius": 0.00007,
            "fiber_scale": (220.0, 480.0, 220.0),
        },
        "Paper_Back_Liner": {
            "color": (0.62, 0.57, 0.48),
            "color_var": 0.075,
            "roughness": (0.74, 0.86),
            "diffuse_roughness": 0.84,
            "specular": 0.15,
            "ior": 1.48,
            "sss_weight": 0.0,
            "sss_radius": (0.78, 0.68, 0.52),
            "sss_scale": 0.0010,
            "coat_weight": 0.0,
            "coat_roughness": 0.20,
            "sheen_weight": 0.09,
            "sheen_roughness": 0.60,
            "bump_strength": 0.11,
            "bevel_radius": 0.00007,
            "fiber_scale": (260.0, 520.0, 260.0),
        },
        "CutEdge_Board": {
            "color": (0.48, 0.41, 0.32),
            "color_var": 0.11,
            "roughness": (0.85, 0.95),
            "diffuse_roughness": 0.91,
            "specular": 0.12,
            "ior": 1.48,
            "sss_weight": 0.0,
            "sss_radius": (0.66, 0.54, 0.40),
            "sss_scale": 0.0010,
            "coat_weight": 0.0,
            "coat_roughness": 0.25,
            "sheen_weight": 0.13,
            "sheen_roughness": 0.68,
            "bump_strength": 0.20,
            "bevel_radius": 0.00007,
            "fiber_scale": (450.0, 450.0, 650.0),
        },
    },
    "rigid-greyboard-plus-wrap": {
        "Paper_Face_Print": {
            "color": (0.73, 0.72, 0.69),
            "color_var": 0.05,
            "roughness": (0.56, 0.68),
            "diffuse_roughness": 0.74,
            "specular": 0.20,
            "ior": 1.49,
            "sss_weight": 0.0,
            "sss_radius": (0.78, 0.76, 0.72),
            "sss_scale": 0.0010,
            "coat_weight": 0.04,
            "coat_roughness": 0.18,
            "sheen_weight": 0.06,
            "sheen_roughness": 0.52,
            "bump_strength": 0.075,
            "bevel_radius": 0.00007,
            "fiber_scale": (270.0, 450.0, 270.0),
        },
        "Paper_Back_Liner": {
            "color": (0.22, 0.22, 0.23),
            "color_var": 0.14,
            "roughness": (0.83, 0.93),
            "diffuse_roughness": 0.89,
            "specular": 0.13,
            "ior": 1.48,
            "sss_weight": 0.0,
            "sss_radius": (0.38, 0.38, 0.38),
            "sss_scale": 0.0008,
            "coat_weight": 0.0,
            "coat_roughness": 0.25,
            "sheen_weight": 0.12,
            "sheen_roughness": 0.65,
            "bump_strength": 0.17,
            "bevel_radius": 0.00007,
            "fiber_scale": (360.0, 360.0, 360.0),
        },
        "CutEdge_Board": {
            "color": (0.15, 0.15, 0.16),
            "color_var": 0.16,
            "roughness": (0.89, 0.97),
            "diffuse_roughness": 0.93,
            "specular": 0.10,
            "ior": 1.48,
            "sss_weight": 0.0,
            "sss_radius": (0.28, 0.28, 0.28),
            "sss_scale": 0.0006,
            "coat_weight": 0.0,
            "coat_roughness": 0.25,
            "sheen_weight": 0.14,
            "sheen_roughness": 0.72,
            "bump_strength": 0.23,
            "bevel_radius": 0.00007,
            "fiber_scale": (480.0, 480.0, 680.0),
        },
    },
    "uncoated-cotton-cover-300gsm": {
        "Paper_Face_Print": {
            "color": (0.89, 0.85, 0.78),
            "color_var": 0.065,
            "roughness": (0.82, 0.92),
            "diffuse_roughness": 0.90,
            "specular": 0.12,
            "ior": 1.47,
            "sss_weight": 0.01,
            "sss_radius": (0.90, 0.82, 0.70),
            "sss_scale": 0.0012,
            "coat_weight": 0.0,
            "coat_roughness": 0.25,
            "sheen_weight": 0.22,
            "sheen_roughness": 0.62,
            "bump_strength": 0.16,
            "bevel_radius": 0.00007,
            "fiber_scale": (300.0, 340.0, 300.0),
        },
        "Paper_Back_Liner": {
            "color": (0.83, 0.78, 0.70),
            "color_var": 0.075,
            "roughness": (0.84, 0.94),
            "diffuse_roughness": 0.91,
            "specular": 0.10,
            "ior": 1.47,
            "sss_weight": 0.01,
            "sss_radius": (0.86, 0.78, 0.66),
            "sss_scale": 0.0012,
            "coat_weight": 0.0,
            "coat_roughness": 0.25,
            "sheen_weight": 0.24,
            "sheen_roughness": 0.66,
            "bump_strength": 0.18,
            "bevel_radius": 0.00007,
            "fiber_scale": (320.0, 360.0, 320.0),
        },
        "CutEdge_Board": {
            "color": (0.74, 0.68, 0.58),
            "color_var": 0.11,
            "roughness": (0.88, 0.97),
            "diffuse_roughness": 0.93,
            "specular": 0.09,
            "ior": 1.47,
            "sss_weight": 0.0,
            "sss_radius": (0.76, 0.68, 0.56),
            "sss_scale": 0.0010,
            "coat_weight": 0.0,
            "coat_roughness": 0.25,
            "sheen_weight": 0.20,
            "sheen_roughness": 0.70,
            "bump_strength": 0.22,
            "bevel_radius": 0.00007,
            "fiber_scale": (450.0, 450.0, 620.0),
        },
    },
}


# ---------------------------------------------------------------------------
# Pure-Python OBJ SHA-256 & Socket Utilities
# ---------------------------------------------------------------------------

def _q(val: float) -> float:
    r = round(float(val), 6)
    return 0.0 if abs(r) < 5e-7 else r


def compute_obj_vertex_sha256(obj_text: str) -> str:
    """Compute quantized SHA-256 over `v x y z` lines matching `origami_cad.studio_export`."""
    triples = [
        f"{_q(float(p[1])):.6f},{_q(float(p[2])):.6f},{_q(float(p[3])):.6f}"
        for line in obj_text.splitlines()
        if line.startswith("v ") and len(p := line.split()) >= 4
    ]
    return hashlib.sha256("\n".join(triples).encode("ascii")).hexdigest()


def compute_blender_mesh_sha256(obj: Any) -> str:
    """Lock Blender-side mesh vertex coordinates across shader/camera operations."""
    hasher = hashlib.sha256()
    for v in obj.data.vertices:
        hasher.update(f"{v.co.x:.7f},{v.co.y:.7f},{v.co.z:.7f};".encode("ascii"))
    return hasher.hexdigest()


def _ensure_node_tree(id_block: Any) -> Any:
    if getattr(id_block, "node_tree", None) is None and hasattr(id_block, "use_nodes"):
        id_block.use_nodes = True
    return id_block.node_tree


def find_socket(node: Any, *candidates: str, inputs: bool = True) -> Any:
    """Version-safe socket resolver across Blender 4.x/5.x Principled BSDF & Mix nodes."""
    coll = node.inputs if inputs else node.outputs
    by_name = {s.name.lower(): s for s in coll if not getattr(s, "is_unavailable", False)}
    for cand in candidates:
        sock = by_name.get(cand.lower())
        if sock is not None:
            return sock
    for cand in candidates:
        for sock in coll:
            if not getattr(sock, "is_unavailable", False) and sock.name.lower().startswith(cand.lower()):
                return sock
    return None


def find_mix_rgba_socket(sockets: Any, name: str) -> Any:
    """Resolve the active RGBA socket on Blender 4/5 `ShaderNodeMix`."""
    for sock in sockets:
        if sock.name == name and sock.type == "RGBA" and not getattr(sock, "is_unavailable", False):
            return sock
    return sockets[name]


# ---------------------------------------------------------------------------
# Cycles + AgX + GPU/CPU Configuration
# ---------------------------------------------------------------------------

def configure_studio_render(
    scene: Any,
    *,
    width: int = 1440,
    height: int = 1080,
    samples: int = 96,
    look: str = "AgX - Medium High Contrast",
) -> str:
    """Configure Cycles (Metal/GPU with CPU fallback), adaptive sampling, OIDN, and AgX."""
    scene.render.engine = "CYCLES"
    scene.render.resolution_x = int(width)
    scene.render.resolution_y = int(height)
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.color_depth = "8"
    scene.render.use_stamp = False
    scene.render.film_transparent = False

    cycles = scene.cycles
    cycles.samples = int(samples)
    cycles.preview_samples = min(int(samples), 32)
    cycles.use_adaptive_sampling = True
    cycles.adaptive_threshold = 0.015
    cycles.use_denoising = True
    if hasattr(cycles, "denoiser"):
        cycles.denoiser = "OPENIMAGEDENOISE"
    if hasattr(cycles, "denoising_input_passes"):
        try:
            cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
        except Exception:
            pass
    cycles.max_bounces = 8
    cycles.diffuse_bounces = 4
    cycles.glossy_bounces = 4
    cycles.transmission_bounces = 6

    backend = "CPU"
    addons = bpy.context.preferences.addons
    if "cycles" in addons:
        cprefs = addons["cycles"].preferences
        for cand in ("METAL", "OPTIX", "CUDA", "HIP", "ONEAPI"):
            try:
                devs = [d for d in cprefs.get_devices_for_type(cand) if d.type == cand]
            except Exception:
                devs = []
            if devs:
                cprefs.compute_device_type = cand
                for d in cprefs.devices:
                    d.use = (d.type == cand)
                cycles.device = "GPU"
                backend = cand
                break
    if backend == "CPU":
        cycles.device = "CPU"

    scene.view_settings.view_transform = "AgX"
    for cand_look in (look, "AgX - Medium High Contrast", "AgX - Punchy", "None"):
        try:
            scene.view_settings.look = cand_look
            break
        except Exception:
            continue
    scene.view_settings.exposure = 0.0
    return backend


# ---------------------------------------------------------------------------
# Verified .obj Import & Geometry Lockdown
# ---------------------------------------------------------------------------

def load_verified_studio_obj(
    obj_path: Path,
    manifest_path: Optional[Path] = None,
    *,
    name: Optional[str] = None,
    scale_mm_to_m: float = 0.001,
) -> tuple[Any, dict[str, Any], str]:
    """Verify `.obj` vertex SHA-256 against `studio_manifest.json` and import cleanly."""
    resolved_obj = obj_path.resolve()
    if not resolved_obj.is_file():
        raise FileNotFoundError(f"OBJ file not found: {resolved_obj}")

    resolved_man = (manifest_path or resolved_obj.with_name("studio_manifest.json")).resolve()
    if not resolved_man.is_file():
        raise FileNotFoundError(f"studio_manifest.json not found: {resolved_man}")

    manifest = json.loads(resolved_man.read_text(encoding="utf-8"))
    expected_sha = manifest.get("mesh_vertex_sha256")
    if not expected_sha:
        raise ValueError(f"Manifest {resolved_man} missing 'mesh_vertex_sha256'")

    obj_text = resolved_obj.read_text(encoding="utf-8")
    actual_sha = compute_obj_vertex_sha256(obj_text)
    if actual_sha != expected_sha:
        raise RuntimeError(
            f"Vertex SHA-256 drift detected for {resolved_obj.name}: "
            f"expected {expected_sha}, got {actual_sha}"
        )

    mtl_name = manifest.get("mtl_file")
    if mtl_name:
        mtl_path = resolved_obj.with_name(mtl_name)
        if not mtl_path.is_file():
            raise FileNotFoundError(f"Referenced MTL file not found: {mtl_path}")

    existing = set(bpy.data.objects)
    bpy.ops.wm.obj_import(
        filepath=str(resolved_obj),
        global_scale=float(scale_mm_to_m),
        forward_axis="NEGATIVE_Z",
        up_axis="Y",
        validate_meshes=False,
    )
    new_meshes = [o for o in bpy.data.objects if o not in existing and o.type == "MESH"]
    if len(new_meshes) != 1:
        raise RuntimeError(f"Expected 1 imported mesh from {resolved_obj}, got {len(new_meshes)}")

    obj = new_meshes[0]
    if name:
        obj.name = name

    exp_v = manifest.get("vertex_count")
    exp_f = manifest.get("face_count")
    if exp_v is not None and len(obj.data.vertices) != int(exp_v):
        raise RuntimeError(
            f"Vertex count mismatch after OBJ import: expected {exp_v}, got {len(obj.data.vertices)}"
        )
    if exp_f is not None and len(obj.data.polygons) != int(exp_f):
        raise RuntimeError(
            f"Polygon count mismatch after OBJ import: expected {exp_f}, got {len(obj.data.polygons)}"
        )

    pre_sha = compute_blender_mesh_sha256(obj)
    return obj, manifest, pre_sha


# ---------------------------------------------------------------------------
# Paperboard OpenPBR / Principled BSDF Shaders
# ---------------------------------------------------------------------------

def build_paperboard_material(
    mat_name: str,
    slot_name: str,
    substrate: str = "folding-boxboard-fbb",
    *,
    artwork_path: Optional[Path] = None,
    crease_bump_path: Optional[Path] = None,
    use_uv_color_texture: bool = True,
) -> Any:
    """Create a Blender 5.2 Principled BSDF paperboard shader with ShaderNodeBevel & cellulose grain."""
    if substrate not in SUBSTRATE_RECIPES:
        raise ValueError(f"Unknown substrate {substrate!r}; expected one of {sorted(SUBSTRATE_RECIPES)}")
    spec = SUBSTRATE_RECIPES[substrate].get(slot_name, SUBSTRATE_RECIPES[substrate]["Paper_Face_Print"])

    mat = bpy.data.materials.new(name=mat_name)
    nt = _ensure_node_tree(mat)
    nodes = nt.nodes
    links = nt.links
    nodes.clear()

    out = nodes.new("ShaderNodeOutputMaterial")
    out.location = (820, 0)

    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (480, 0)
    if hasattr(bsdf, "subsurface_method"):
        bsdf.subsurface_method = "RANDOM_WALK"
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    # Solid caliper-extruded paperboard (keep Thin Wall disabled per knowledge gate)
    if (sock := find_socket(bsdf, "Thin Wall")) is not None:
        sock.default_value = False
    if (sock := find_socket(bsdf, "IOR")) is not None:
        sock.default_value = float(spec["ior"])
    if (sock := find_socket(bsdf, "Specular IOR Level", "Specular")) is not None:
        sock.default_value = float(spec["specular"])
    if (sock := find_socket(bsdf, "Diffuse Roughness")) is not None:
        sock.default_value = float(spec["diffuse_roughness"])
    if (sock := find_socket(bsdf, "Metallic")) is not None:
        sock.default_value = 0.0
    if (sock := find_socket(bsdf, "Coat Weight")) is not None:
        sock.default_value = float(spec["coat_weight"])
    if (sock := find_socket(bsdf, "Coat Roughness")) is not None:
        sock.default_value = float(spec["coat_roughness"])
    if (sock := find_socket(bsdf, "Sheen Weight")) is not None:
        sock.default_value = float(spec["sheen_weight"])
    if (sock := find_socket(bsdf, "Sheen Roughness")) is not None:
        sock.default_value = float(spec["sheen_roughness"])
    if (sock := find_socket(bsdf, "Sheen Tint")) is not None:
        c = spec["color"]
        sock.default_value = (min(1.0, c[0] * 1.08), min(1.0, c[1] * 1.06), min(1.0, c[2] * 1.02), 1.0)
    if (sock := find_socket(bsdf, "Subsurface Weight", "Subsurface")) is not None:
        sock.default_value = float(spec["sss_weight"])
    if (sock := find_socket(bsdf, "Subsurface Radius")) is not None:
        sock.default_value = tuple(float(v) for v in spec["sss_radius"])
    if (sock := find_socket(bsdf, "Subsurface Scale")) is not None:
        sock.default_value = float(spec["sss_scale"])

    # Micro-bevel normal node for crisp die-cut & crease edge highlights
    bevel = nodes.new("ShaderNodeBevel")
    bevel.location = (-180, -320)
    bevel.samples = 6
    bevel.inputs["Radius"].default_value = float(spec["bevel_radius"])

    # Object-space cellulose fiber + pulp tooth coordinates
    tc = nodes.new("ShaderNodeTexCoord")
    tc.location = (-1080, 120)

    mapping = nodes.new("ShaderNodeMapping")
    mapping.location = (-860, 120)
    mapping.inputs["Scale"].default_value = tuple(float(v) for v in spec["fiber_scale"])
    links.new(tc.outputs["Object"], mapping.inputs["Vector"])

    fiber_noise = nodes.new("ShaderNodeTexNoise")
    fiber_noise.location = (-640, 180)
    fiber_noise.inputs["Scale"].default_value = 1.0
    fiber_noise.inputs["Detail"].default_value = 6.0
    fiber_noise.inputs["Roughness"].default_value = 0.62
    links.new(mapping.outputs["Vector"], fiber_noise.inputs["Vector"])

    pulp_noise = nodes.new("ShaderNodeTexNoise")
    pulp_noise.location = (-640, -60)
    pulp_noise.inputs["Scale"].default_value = 3.2
    pulp_noise.inputs["Detail"].default_value = 8.0
    pulp_noise.inputs["Roughness"].default_value = 0.72
    links.new(mapping.outputs["Vector"], pulp_noise.inputs["Vector"])

    fiber_fac = find_socket(fiber_noise, "Factor", "Fac", inputs=False)
    pulp_fac = find_socket(pulp_noise, "Factor", "Fac", inputs=False)

    grain_mix = nodes.new("ShaderNodeMath")
    grain_mix.operation = "MULTIPLY_ADD"
    grain_mix.location = (-400, 60)
    grain_mix.inputs[1].default_value = 0.55
    links.new(fiber_fac, grain_mix.inputs[0])

    pulp_scale = nodes.new("ShaderNodeMath")
    pulp_scale.operation = "MULTIPLY"
    pulp_scale.location = (-460, -80)
    pulp_scale.inputs[1].default_value = 0.45
    links.new(pulp_fac, pulp_scale.inputs[0])
    links.new(pulp_scale.outputs["Value"], grain_mix.inputs[2])

    # Subtle paper roughness variation
    rough_lo, rough_hi = spec["roughness"]
    rough_ramp = nodes.new("ShaderNodeValToRGB")
    rough_ramp.location = (-120, 260)
    rough_ramp.color_ramp.elements[0].position = 0.25
    rough_ramp.color_ramp.elements[0].color = (rough_lo, rough_lo, rough_lo, 1.0)
    rough_ramp.color_ramp.elements[1].position = 0.78
    rough_ramp.color_ramp.elements[1].color = (rough_hi, rough_hi, rough_hi, 1.0)
    links.new(grain_mix.outputs["Value"], find_socket(rough_ramp, "Fac", "Factor"))
    if (sock := find_socket(bsdf, "Roughness")) is not None:
        links.new(rough_ramp.outputs["Color"], sock)

    # Bump chain: Bevel -> Fiber Bump -> optional Crease Score Bump -> BSDF Normal
    fiber_bump = nodes.new("ShaderNodeBump")
    fiber_bump.location = (60, -240)
    fiber_bump.inputs["Strength"].default_value = float(spec["bump_strength"])
    fiber_bump.inputs["Distance"].default_value = 0.0004
    links.new(bevel.outputs["Normal"], fiber_bump.inputs["Normal"])
    links.new(grain_mix.outputs["Value"], fiber_bump.inputs["Height"])
    current_normal_out = fiber_bump.outputs["Normal"]

    if crease_bump_path is not None and slot_name == "Paper_Face_Print":
        score_tex = nodes.new("ShaderNodeTexImage")
        score_tex.location = (-400, -440)
        score_tex.extension = "EXTEND"
        score_img = bpy.data.images.load(str(crease_bump_path.resolve()), check_existing=True)
        score_img.colorspace_settings.name = "Non-Color"
        score_tex.image = score_img
        links.new(tc.outputs["UV"], score_tex.inputs["Vector"])

        score_bump = nodes.new("ShaderNodeBump")
        score_bump.location = (250, -320)
        score_bump.inputs["Strength"].default_value = 0.45
        score_bump.inputs["Distance"].default_value = 0.00035
        links.new(current_normal_out, score_bump.inputs["Normal"])
        links.new(score_tex.outputs["Color"], score_bump.inputs["Height"])
        current_normal_out = score_bump.outputs["Normal"]

    if (sock := find_socket(bsdf, "Normal")) is not None:
        links.new(current_normal_out, sock)

    # Base color with subtle fibrous tone variation + optional UV artwork overlay
    base_c = spec["color"]
    var = float(spec["color_var"])
    dark_c = (max(0.0, base_c[0] * (1.0 - var)), max(0.0, base_c[1] * (1.0 - var)), max(0.0, base_c[2] * (1.0 - var)), 1.0)
    light_c = (min(1.0, base_c[0] * (1.0 + var * 0.45)), min(1.0, base_c[1] * (1.0 + var * 0.45)), min(1.0, base_c[2] * (1.0 + var * 0.45)), 1.0)

    tone_ramp = nodes.new("ShaderNodeValToRGB")
    tone_ramp.location = (-120, 40)
    tone_ramp.color_ramp.elements[0].position = 0.20
    tone_ramp.color_ramp.elements[0].color = dark_c
    tone_ramp.color_ramp.elements[1].position = 0.82
    tone_ramp.color_ramp.elements[1].color = light_c
    links.new(grain_mix.outputs["Value"], find_socket(tone_ramp, "Fac", "Factor"))
    color_socket_out = tone_ramp.outputs["Color"]

    if artwork_path is not None and slot_name == "Paper_Face_Print" and use_uv_color_texture:
        art_tex = nodes.new("ShaderNodeTexImage")
        art_tex.location = (-140, -140)
        art_tex.extension = "EXTEND"
        art_img = bpy.data.images.load(str(artwork_path.resolve()), check_existing=True)
        art_img.colorspace_settings.name = "sRGB"
        art_tex.image = art_img
        links.new(tc.outputs["UV"], art_tex.inputs["Vector"])

        art_mul = nodes.new("ShaderNodeMix")
        art_mul.location = (180, 40)
        art_mul.data_type = "RGBA"
        art_mul.blend_type = "MULTIPLY"
        art_mul.inputs["Factor"].default_value = 1.0
        links.new(color_socket_out, find_mix_rgba_socket(art_mul.inputs, "A"))
        links.new(art_tex.outputs["Color"], find_mix_rgba_socket(art_mul.inputs, "B"))
        color_socket_out = find_mix_rgba_socket(art_mul.outputs, "Result")

    if (sock := find_socket(bsdf, "Base Color")) is not None:
        links.new(color_socket_out, sock)

    return mat


def assign_paperboard_materials(
    obj: Any,
    substrate: str,
    *,
    artwork_path: Optional[Path] = None,
    crease_bump_path: Optional[Path] = None,
    prefix: str = "",
) -> None:
    """Assign calibrated paperboard shaders onto the 3 imported `.obj` slots without mutating geometry."""
    mesh = obj.data
    slot_names = [m.name if m else "Paper_Face_Print" for m in mesh.materials]
    if not slot_names:
        slot_names = ["Paper_Face_Print"]
        mesh.materials.append(None)

    for idx, raw_name in enumerate(slot_names):
        base_slot = "Paper_Face_Print"
        for cand in ("Paper_Face_Print", "Paper_Back_Liner", "CutEdge_Board"):
            if cand.lower() in raw_name.lower():
                base_slot = cand
                break
        mat_name = f"{prefix}{obj.name}_{base_slot}_{substrate}"
        mat = build_paperboard_material(
            mat_name,
            base_slot,
            substrate=substrate,
            artwork_path=artwork_path,
            crease_bump_path=crease_bump_path,
        )
        mesh.materials[idx] = mat


# ---------------------------------------------------------------------------
# Studio Stage: Cyclorama Sweep + studio_softbox_360 World + 3-Point Rig
# ---------------------------------------------------------------------------

def create_warm_studio_cyclorama(
    name: str = "Studio_Cyclorama",
    *,
    width: float = 3.2,
    depth: float = 3.0,
    height: float = 1.6,
    curve_radius: float = 0.55,
    curve_segments: int = 28,
) -> Any:
    """Create a smooth C1-continuous matte warm-studio cyclorama (`#F4F2ED` -> `#EAE6DE`)."""
    r = max(0.05, min(curve_radius, depth * 0.65, height * 0.65))
    pts_yz: list[tuple[float, float]] = []
    n_floor = 10
    for k in range(n_floor):
        y = -(depth - r) + (depth - r) * (k / float(n_floor))
        pts_yz.append((y, 0.0))
    for k in range(curve_segments + 1):
        alpha = (0.5 * math.pi) * (k / float(curve_segments))
        pts_yz.append((r * math.sin(alpha), r * (1.0 - math.cos(alpha))))
    n_wall = 6
    for k in range(1, n_wall + 1):
        z = r + (height - r) * (k / float(n_wall))
        pts_yz.append((r, z))

    s_vals = [0.0]
    for idx in range(1, len(pts_yz)):
        s_vals.append(s_vals[-1] + math.hypot(pts_yz[idx][0] - pts_yz[idx - 1][0], pts_yz[idx][1] - pts_yz[idx - 1][1]))
    s_total = max(s_vals[-1], 1e-6)
    v_vals = [s / s_total for s in s_vals]

    nx = 16
    ny = len(pts_yz)
    verts: list[tuple[float, float, float]] = []
    for ix in range(nx + 1):
        x = -0.5 * width + width * (ix / float(nx))
        for y, z in pts_yz:
            verts.append((x, y, z))

    faces: list[tuple[int, int, int, int]] = []
    uvs: list[tuple[float, float]] = []
    for ix in range(nx):
        u0, u1 = ix / float(nx), (ix + 1) / float(nx)
        for iy in range(ny - 1):
            i00 = ix * ny + iy
            i10 = (ix + 1) * ny + iy
            i11 = (ix + 1) * ny + (iy + 1)
            i01 = ix * ny + (iy + 1)
            faces.append((i00, i10, i11, i01))
            v0, v1 = v_vals[iy], v_vals[iy + 1]
            uvs.extend([(u0, v0), (u1, v0), (u1, v1), (u0, v1)])

    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    uv_layer = mesh.uv_layers.new(name="UVMap")
    for loop_idx, uv in enumerate(uvs):
        uv_layer.data[loop_idx].uv = uv
    mesh.update()
    if hasattr(mesh, "shade_smooth"):
        mesh.shade_smooth()

    mat = bpy.data.materials.new(name=f"{name}_Mat")
    nt = _ensure_node_tree(mat)
    nodes = nt.nodes
    links = nt.links
    nodes.clear()

    out = nodes.new("ShaderNodeOutputMaterial")
    out.location = (520, 0)
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (220, 0)
    bsdf.inputs["Roughness"].default_value = 0.88
    if (sock := find_socket(bsdf, "Diffuse Roughness")) is not None:
        sock.default_value = 0.72
    if (sock := find_socket(bsdf, "Specular IOR Level", "Specular")) is not None:
        sock.default_value = 0.12

    tc = nodes.new("ShaderNodeTexCoord")
    tc.location = (-520, 0)
    sep = nodes.new("ShaderNodeSeparateXYZ")
    sep.location = (-320, 0)
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.location = (-80, 0)
    # Calibrated warm-stone studio sweep albedo so white FBB carton & dieline sheet separate crisply.
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (0.76, 0.74, 0.70, 1.0)
    ramp.color_ramp.elements[1].position = 0.85
    ramp.color_ramp.elements[1].color = (0.64, 0.62, 0.58, 1.0)

    links.new(tc.outputs["UV"], sep.inputs["Vector"])
    links.new(sep.outputs["Y"], find_socket(ramp, "Fac", "Factor"))
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    mesh.materials.append(mat)
    cyc_obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(cyc_obj)
    return cyc_obj


def setup_studio_softbox_world(scene: Any, *, strength: float = 0.26) -> Any:
    """Create procedural `studio_softbox_360` World shader for soft wrap illumination."""
    world = bpy.data.worlds.get("studio_softbox_360") or bpy.data.worlds.new("studio_softbox_360")
    scene.world = world
    nt = _ensure_node_tree(world)
    nodes = nt.nodes
    links = nt.links
    nodes.clear()

    tc = nodes.new("ShaderNodeTexCoord")
    tc.location = (-680, 0)
    sep = nodes.new("ShaderNodeSeparateXYZ")
    sep.location = (-480, 0)
    links.new(tc.outputs["Generated"], sep.inputs["Vector"])

    # Gentle zenith warm softbox dome -> neutral studio walls -> muted floor bounce
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.location = (-240, 0)
    elems = ramp.color_ramp.elements
    elems[0].position = 0.35
    elems[0].color = (0.34, 0.33, 0.31, 1.0)
    elems[1].position = 0.88
    elems[1].color = (0.94, 0.93, 0.91, 1.0)
    mid = elems.new(0.55)
    mid.color = (0.74, 0.74, 0.76, 1.0)

    bg = nodes.new("ShaderNodeBackground")
    bg.location = (60, 0)
    bg.inputs["Strength"].default_value = float(strength)
    out = nodes.new("ShaderNodeOutputWorld")
    out.location = (300, 0)

    links.new(sep.outputs["Z"], find_socket(ramp, "Fac", "Factor"))
    links.new(ramp.outputs["Color"], bg.inputs["Color"])
    links.new(bg.outputs["Background"], out.inputs["Surface"])
    return world


def _build_feathered_softbox_light(
    name: str,
    location: tuple[float, float, float],
    target: tuple[float, float, float],
    *,
    energy: float,
    size_x: float,
    size_y: float,
    tint: tuple[float, float, float],
    spread_deg: float = 82.0,
) -> Any:
    """Create an aimed Cycles Area Light with parametric softbox diffuser falloff."""
    ldata = bpy.data.lights.new(name=name, type="AREA")
    ldata.shape = "RECTANGLE"
    ldata.size = float(size_x)
    ldata.size_y = float(size_y)
    ldata.energy = float(energy)
    ldata.color = tuple(float(c) for c in tint)
    if hasattr(ldata, "spread"):
        ldata.spread = math.radians(float(spread_deg))

    nt = _ensure_node_tree(ldata)
    nodes = nt.nodes
    links = nt.links
    emission = next((n for n in nodes if n.type == "EMISSION"), None)
    if emission is not None:
        geom = nodes.new("ShaderNodeNewGeometry")
        geom.location = (-760, 0)
        sub = nodes.new("ShaderNodeVectorMath")
        sub.operation = "SUBTRACT"
        sub.inputs[1].default_value = (0.5, 0.5, 0.0)
        sub.location = (-560, 0)
        length = nodes.new("ShaderNodeVectorMath")
        length.operation = "LENGTH"
        length.location = (-380, 0)

        ramp = nodes.new("ShaderNodeValToRGB")
        ramp.location = (-180, 0)
        ramp.color_ramp.interpolation = "EASE"
        ramp.color_ramp.elements[0].position = 0.05
        ramp.color_ramp.elements[0].color = (tint[0] * 1.15, tint[1] * 1.15, tint[2] * 1.15, 1.0)
        ramp.color_ramp.elements[1].position = 0.62
        ramp.color_ramp.elements[1].color = (tint[0] * 0.45, tint[1] * 0.45, tint[2] * 0.45, 1.0)

        links.new(geom.outputs["Parametric"], sub.inputs[0])
        links.new(sub.outputs["Vector"], length.inputs[0])
        links.new(length.outputs["Value"], find_socket(ramp, "Fac", "Factor"))
        links.new(ramp.outputs["Color"], emission.inputs["Color"])

    lobj = bpy.data.objects.new(name, ldata)
    bpy.context.scene.collection.objects.link(lobj)
    lobj.location = Vector(location)

    tgt_empty = bpy.data.objects.new(f"{name}_Target", None)
    tgt_empty.location = Vector(target)
    bpy.context.scene.collection.objects.link(tgt_empty)

    track = lobj.constraints.new(type="TRACK_TO")
    track.target = tgt_empty
    track.track_axis = "TRACK_NEGATIVE_Z"
    track.up_axis = "UP_Y"
    return lobj


def setup_three_point_softbox_rig(center: Any, radius: float) -> list[Any]:
    """Create Key softbox + Cool fill strip bank + Crisp rim backlight scaled to subject bounds."""
    d = max(radius * 3.2, 0.48)
    target = (center.x, center.y, center.z * 0.9)
    scale_e = (d / 0.65) ** 2

    # Warm grazing key softbox front-left to sculpt bevel highlights & panel contrast
    key = _build_feathered_softbox_light(
        "Key_Softbox_Panel",
        (center.x - d * 0.92, center.y - d * 0.65, center.z + d * 0.56),
        target,
        energy=6.5 * scale_e,
        size_x=d * 0.72,
        size_y=d * 0.52,
        tint=(1.04, 0.98, 0.91),
        spread_deg=72.0,
    )

    # Soft cool-neutral fill strip on opposite front-right
    fill = _build_feathered_softbox_light(
        "Fill_Strip_Bank",
        (center.x + d * 0.98, center.y - d * 0.62, center.z + d * 0.42),
        target,
        energy=2.6 * scale_e,
        size_x=d * 0.52,
        size_y=d * 0.95,
        tint=(0.90, 0.95, 1.04),
        spread_deg=88.0,
    )

    # Elevated narrow strip rim backlight to carve paperboard edges from sweep
    rim = _build_feathered_softbox_light(
        "Rim_Strip_Backlight",
        (center.x + d * 0.25, center.y + d * 0.95, center.z + d * 0.65),
        target,
        energy=5.8 * scale_e,
        size_x=d * 0.28,
        size_y=d * 0.88,
        tint=(0.96, 0.99, 1.05),
        spread_deg=60.0,
    )
    return [key, fill, rim]


# ---------------------------------------------------------------------------
# Camera Rig (`product_80mm`) & Analytical Projection Framing
# ---------------------------------------------------------------------------

def world_bounds(objects: Sequence[Any]) -> tuple[Any, float, Any, Any]:
    """Compute world-space center, bounding radius, min corner, and max corner."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    pts: list[Any] = []
    for ob in objects:
        ev = ob.evaluated_get(dg)
        mw = ev.matrix_world
        pts.extend(mw @ Vector(c) for c in ev.bound_box)
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    center = (lo + hi) * 0.5
    radius = max((p - center).length for p in pts)
    return center, max(radius, 1e-4), lo, hi


def _collect_world_vertices(objects: Sequence[Any]) -> list[Any]:
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    pts: list[Any] = []
    for ob in objects:
        ev = ob.evaluated_get(dg)
        mw = ev.matrix_world
        pts.extend(mw @ v.co for v in ev.data.vertices)
    return pts


def fit_80mm_camera_distance(
    objects: Sequence[Any],
    target: tuple[float, float, float],
    view_dir: tuple[float, float, float],
    aspect: float,
    *,
    lens: float = 80.0,
    fill_x: float = 0.80,
    fill_y: float = 0.78,
) -> float:
    """Compute exact distance along `view_dir` so all subject vertices fit `(fill_x, fill_y)`."""
    pts = _collect_world_vertices(objects)
    tgt = Vector(target)
    # `view_dir` points from target toward camera
    cam_back = Vector(view_dir).normalized()
    fwd = -cam_back
    world_up = Vector((0.0, 0.0, 1.0))
    right = fwd.cross(world_up)
    if right.length < 1e-6:
        right = Vector((1.0, 0.0, 0.0))
    right.normalize()
    up = right.cross(fwd).normalized()

    tan_h = (18.0 / float(lens)) * float(fill_x)
    tan_v = ((18.0 / float(aspect)) / float(lens)) * float(fill_y)

    required_d = 0.25
    for p in pts:
        rel = p - tgt
        u = abs(rel.dot(right))
        v = abs(rel.dot(up))
        w = rel.dot(cam_back)  # positive when closer to camera than target
        required_d = max(required_d, w + u / tan_h, w + v / tan_v)
    return required_d


def create_product_80mm_camera(
    location: tuple[float, float, float],
    target: tuple[float, float, float],
    *,
    lens: float = 80.0,
    dof_fstop: Optional[float] = 13.0,
) -> Any:
    """Create and aim the canonical `product_80mm` studio camera."""
    cam_data = bpy.data.cameras.new("product_80mm")
    cam_data.type = "PERSP"
    cam_data.lens = float(lens)
    cam_data.sensor_fit = "HORIZONTAL"
    cam_data.sensor_width = 36.0
    cam_data.clip_start = 0.005
    cam_data.clip_end = 100.0

    loc_v = Vector(location)
    tgt_v = Vector(target)
    if dof_fstop is not None:
        cam_data.dof.use_dof = True
        cam_data.dof.focus_distance = max(0.05, (tgt_v - loc_v).length)
        cam_data.dof.aperture_fstop = float(dof_fstop)

    cam_obj = bpy.data.objects.new("product_80mm", cam_data)
    bpy.context.scene.collection.objects.link(cam_obj)
    cam_obj.location = loc_v

    tgt_empty = bpy.data.objects.new("product_80mm_Target", None)
    tgt_empty.location = tgt_v
    bpy.context.scene.collection.objects.link(tgt_empty)

    track = cam_obj.constraints.new(type="TRACK_TO")
    track.target = tgt_empty
    track.track_axis = "TRACK_NEGATIVE_Z"
    track.up_axis = "UP_Y"

    bpy.context.scene.camera = cam_obj
    return cam_obj


def ground_and_center_object(
    obj: Any,
    *,
    upright: bool = False,
    yaw_deg: float = 0.0,
    offset_xy: tuple[float, float] = (0.0, 0.0),
) -> None:
    """Orient object (optionally upright along +Z), center X/Y, and rest min_z cleanly on Z=0."""
    if upright:
        obj.rotation_euler = (0.0, 0.0, math.radians(yaw_deg))
    else:
        obj.rotation_euler = (math.pi * 0.5, 0.0, math.radians(yaw_deg))
    obj.location = Vector((0.0, 0.0, 0.0))
    center, _, lo, _ = world_bounds([obj])
    obj.location = Vector((offset_xy[0] - center.x, offset_xy[1] - center.y, -lo.z))
    bpy.context.view_layer.update()


# ---------------------------------------------------------------------------
# Dieline Technical Ink + Crease-Score Bump Rasterizer (for Hero Flat Blank)
# ---------------------------------------------------------------------------

def _draw_aa_segment(
    buf: Any,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    radius: float,
    color: tuple[float, ...],
    dashed: Optional[tuple[float, float]] = None,
) -> None:
    """Rasterize an antialiased line segment into an HxWxC float32 buffer."""
    import numpy as np

    h, w = buf.shape[:2]
    dx, dy = x1 - x0, y1 - y0
    seg_len = math.hypot(dx, dy)
    if seg_len < 1e-6:
        return

    ux, uy = dx / seg_len, dy / seg_len
    pad = radius + 1.5
    min_ix = max(0, int(math.floor(min(x0, x1) - pad)))
    max_ix = min(w - 1, int(math.ceil(max(x0, x1) + pad)))
    min_iy = max(0, int(math.floor(min(y0, y1) - pad)))
    max_iy = min(h - 1, int(math.ceil(max(y0, y1) + pad)))
    if min_ix > max_ix or min_iy > max_iy:
        return

    yy, xx = np.mgrid[min_iy : max_iy + 1, min_ix : max_ix + 1]
    vx = xx.astype(np.float32) - np.float32(x0)
    vy = yy.astype(np.float32) - np.float32(y0)
    proj = vx * np.float32(ux) + vy * np.float32(uy)
    t_clamped = np.clip(proj, 0.0, np.float32(seg_len))
    dist = np.hypot(vx - t_clamped * np.float32(ux), vy - t_clamped * np.float32(uy))

    alpha = np.clip(1.0 - (dist - (radius - 0.6)) / 1.2, 0.0, 1.0)
    if dashed is not None:
        dash_on, dash_off = dashed
        period = dash_on + dash_off
        phase = np.mod(proj, np.float32(period))
        dash_mask = np.clip(1.0 - np.maximum(phase - dash_on, 0.0), 0.0, 1.0)
        dash_mask *= np.clip(proj + 1.0, 0.0, 1.0) * np.clip(seg_len - proj + 1.0, 0.0, 1.0)
        alpha *= dash_mask

    col_arr = np.array(color, dtype=np.float32)
    patch = buf[min_iy : max_iy + 1, min_ix : max_ix + 1]
    a_exp = alpha[..., None]
    buf[min_iy : max_iy + 1, min_ix : max_ix + 1] = patch * (1.0 - a_exp) + col_arr * a_exp


def render_dieline_uv_maps(
    dieline_json_path: Path,
    ink_out_path: Path,
    bump_out_path: Path,
    *,
    long_edge_px: int = 2400,
) -> tuple[Path, Path]:
    """Rasterize CAD dieline segments into UV-aligned ink albedo & crease score bump maps."""
    import numpy as np

    spec = json.loads(dieline_json_path.read_text(encoding="utf-8"))
    x0, y0, x1, y1 = [float(v) for v in spec["bbox"]]
    span_x = max(x1 - x0, 1e-6)
    span_y = max(y1 - y0, 1e-6)
    if span_x >= span_y:
        w_px = int(long_edge_px)
        h_px = max(256, int(round(long_edge_px * (span_y / span_x))))
    else:
        h_px = int(long_edge_px)
        w_px = max(256, int(round(long_edge_px * (span_x / span_y))))

    ink_buf = np.ones((h_px, w_px, 3), dtype=np.float32)
    bump_buf = np.full((h_px, w_px, 1), 0.5, dtype=np.float32)
    px_per_mm = (w_px - 1) / span_x

    def to_px(px: float, py: float) -> tuple[float, float]:
        u = (px - x0) / span_x
        v = (py - y0) / span_y
        return u * (w_px - 1), (1.0 - v) * (h_px - 1)

    for seg in spec["segments"]:
        kind = seg["type"]
        ax, ay = to_px(float(seg["x1"]), float(seg["y1"]))
        bx, by = to_px(float(seg["x2"]), float(seg["y2"]))
        if kind == "CUT":
            _draw_aa_segment(
                ink_buf, ax, ay, bx, by,
                radius=max(2.6, 0.88 * px_per_mm),
                color=(0.62, 0.11, 0.09),
            )
        elif kind in ("CREASE", "MOUNTAIN", "VALLEY"):
            dash = (max(10.0, 3.8 * px_per_mm), max(6.5, 2.4 * px_per_mm))
            _draw_aa_segment(
                ink_buf, ax, ay, bx, by,
                radius=max(2.2, 0.62 * px_per_mm),
                color=(0.07, 0.30, 0.22),
                dashed=dash,
            )
            _draw_aa_segment(bump_buf, ax, ay, bx, by, radius=max(2.8, 0.78 * px_per_mm), color=(0.08,))
        elif kind == "PERFORATE":
            dash = (max(5.0, 1.8 * px_per_mm), max(5.0, 1.8 * px_per_mm))
            _draw_aa_segment(
                ink_buf, ax, ay, bx, by,
                radius=max(1.8, 0.45 * px_per_mm),
                color=(0.14, 0.28, 0.60),
                dashed=dash,
            )
        elif kind == "GLUE":
            dash = (max(3.4, 1.3 * px_per_mm), max(4.0, 1.6 * px_per_mm))
            _draw_aa_segment(
                ink_buf, ax, ay, bx, by,
                radius=max(1.8, 0.45 * px_per_mm),
                color=(0.46, 0.16, 0.42),
                dashed=dash,
            )

    def _save_png(arr: Any, out_file: Path, *, is_srgb: bool) -> None:
        img = bpy.data.images.new(out_file.stem, width=w_px, height=h_px, alpha=False)
        img.colorspace_settings.name = "sRGB" if is_srgb else "Non-Color"
        flipped = arr[::-1]
        rgb = np.repeat(flipped, 3, axis=2) if flipped.shape[2] == 1 else flipped
        rgba = np.concatenate([rgb, np.ones((h_px, w_px, 1), dtype=np.float32)], axis=2)
        img.pixels.foreach_set(rgba.ravel())
        img.filepath_raw = str(out_file)
        img.file_format = "PNG"
        img.save()
        bpy.data.images.remove(img)

    _save_png(ink_buf, ink_out_path, is_srgb=True)
    _save_png(bump_buf, bump_out_path, is_srgb=False)
    return ink_out_path, bump_out_path


# ---------------------------------------------------------------------------
# Export .glb + Sanitization Helpers
# ---------------------------------------------------------------------------

def export_sanitized_glb(objects: Sequence[Any], glb_path: Path, *, skip_sanitize: bool = False) -> Path:
    """Export selected mesh object(s) cleanly as `.glb` and verify zero leaks."""
    glb_path = glb_path.resolve()
    glb_path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    for ob in objects:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]

    bpy.ops.export_scene.gltf(
        filepath=str(glb_path),
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_apply=True,
        export_materials="EXPORT",
        export_cameras=False,
        export_lights=False,
    )
    if not skip_sanitize:
        audit = sanitizer.verify_file(glb_path)
        if not audit.ok:
            raise RuntimeError(
                f"Sanitizer failed on exported GLB {glb_path}: "
                f"leaks={audit.banned_strings}, errors={audit.errors}"
            )
    return glb_path


def render_and_sanitize_png(scene: Any, out_path: Path, *, skip_sanitize: bool = False) -> Path:
    """Render active camera to PNG and strip metadata + verify zero leaks."""
    out_path = out_path.resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)
    if not skip_sanitize:
        audit = sanitizer.sanitize_png_file(out_path)
        if not audit.ok:
            raise RuntimeError(
                f"Sanitizer failed on rendered PNG {out_path}: "
                f"chunks={audit.banned_chunks}, leaks={audit.banned_strings}, errors={audit.errors}"
            )
    return out_path


# ---------------------------------------------------------------------------
# Pipelines: Standard Single/Multi-Shot & Hero Cover Mode
# ---------------------------------------------------------------------------

def run_standard_render(args: argparse.Namespace) -> None:
    """Render 1 or N studio turntable shots of an exported origami_cad `.obj`."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    backend = configure_studio_render(
        scene,
        width=args.width,
        height=args.height,
        samples=args.samples,
        look=args.look,
    )

    obj_path = Path(args.obj)
    manifest_path = Path(args.manifest) if args.manifest else None
    carton, manifest, pre_sha = load_verified_studio_obj(obj_path, manifest_path, name="OrigamiCarton")

    substrate = args.substrate or manifest.get("substrate") or "folding-boxboard-fbb"
    artwork = Path(args.artwork) if args.artwork else None
    assign_paperboard_materials(carton, substrate, artwork_path=artwork)

    post_sha = compute_blender_mesh_sha256(carton)
    if post_sha != pre_sha:
        raise RuntimeError("CAD Geometry Lockdown failed: mesh altered during material slotting")

    ground_and_center_object(carton, upright=args.upright)
    center, radius, lo, hi = world_bounds([carton])

    cyc = create_warm_studio_cyclorama(
        width=max(3.2, radius * 18.0),
        depth=max(3.6, radius * 18.0),
        height=max(1.8, radius * 10.0),
        curve_radius=max(0.45, radius * 3.0),
    )
    cyc.location = Vector((center.x, hi.y + max(0.28, radius * 1.4), lo.z - 0.0002))

    setup_studio_softbox_world(scene, strength=0.28)
    setup_three_point_softbox_rig(center, radius)

    aspect = float(args.width) / float(args.height)
    turntable = [
        (34.0, 22.0),   # 01 Hero 3/4
        (0.0, 10.0),    # 02 Front
        (90.0, 12.0),   # 03 Right side
        (145.0, 20.0),  # 04 Rear 3/4
        (-90.0, 12.0),  # 05 Left side
        (42.0, 48.0),   # 06 Elevated overview
    ]

    shots = max(1, int(args.shots))
    out_target = Path(args.out)
    rendered: list[Path] = []
    cam = create_product_80mm_camera(
        (center.x, center.y - 1.0, center.z + 0.5),
        (center.x, center.y, center.z),
        lens=80.0,
        dof_fstop=11.0,
    )

    for idx in range(shots):
        if idx < len(turntable):
            az_deg, el_deg = turntable[idx]
        else:
            az_deg = 360.0 * (idx / float(shots))
            el_deg = 22.0
        az = math.radians(az_deg)
        el = math.radians(el_deg)
        vdir = (math.cos(el) * math.sin(az), -math.cos(el) * math.cos(az), math.sin(el))
        dist = fit_80mm_camera_distance([carton], tuple(center), vdir, aspect, lens=80.0, fill_x=0.72, fill_y=0.72)
        cam.location = Vector((center.x + dist * vdir[0], center.y + dist * vdir[1], center.z + dist * vdir[2]))
        cam.data.dof.focus_distance = max(0.05, (center - cam.location).length)

        if shots == 1:
            shot_path = out_target
        elif out_target.suffix.lower() == ".png":
            shot_path = out_target.with_name(f"{out_target.stem}_shot_{idx + 1:02d}.png")
        else:
            shot_path = out_target / f"shot_{idx + 1:02d}.png"

        render_and_sanitize_png(scene, shot_path, skip_sanitize=args.skip_sanitize)
        rendered.append(shot_path)

    glb_out = None
    if args.export_glb:
        glb_out = export_sanitized_glb([carton], Path(args.export_glb), skip_sanitize=args.skip_sanitize)

    print(
        json.dumps(
            {
                "status": "OK",
                "backend": backend,
                "blank_name": manifest.get("blank_name"),
                "substrate": substrate,
                "mesh_vertex_sha256": manifest["mesh_vertex_sha256"],
                "shots": [str(p) for p in rendered],
                "glb": str(glb_out) if glb_out else None,
            },
            indent=2,
        )
    )


def _auto_export_hero_blanks(hero_dir: Path) -> dict[str, Path]:
    """Export Runtime 1 hero blanks if `origami_cad` is importable on PYTHONPATH."""
    from origami_cad.packaging import generate_tuck_box  # type: ignore
    from origami_cad.product_registry import product_blanks  # type: ignore
    from origami_cad.studio_export import export_studio_obj  # type: ignore

    hero_dir.mkdir(parents=True, exist_ok=True)
    tuck_cp = generate_tuck_box(width=80.0, depth=50.0, height=120.0, thickness=0.5)
    tray_cp = product_blanks("sleeve-tray", width=62.0, depth=44.0, height=20.0, thickness=0.45)[1]

    flat_obj = hero_dir / "tuck_flat.obj"
    flat_man = hero_dir / "tuck_flat_manifest.json"
    folded_obj = hero_dir / "tuck_folded.obj"
    folded_man = hero_dir / "tuck_folded_manifest.json"
    insert_obj = hero_dir / "insert_folded.obj"
    insert_man = hero_dir / "insert_folded_manifest.json"
    dieline_json = hero_dir / "tuck_dieline.json"

    export_studio_obj(tuck_cp, flat_obj, fold_t=0.0, substrate="folding-boxboard-fbb", manifest_path=flat_man)
    export_studio_obj(tuck_cp, folded_obj, fold_t=1.0, substrate="folding-boxboard-fbb", manifest_path=folded_man)
    export_studio_obj(tray_cp, insert_obj, fold_t=1.0, substrate="kraft-unbleached", manifest_path=insert_man)

    segments = [
        {"type": c.crease_type.value, "x1": c.p1.x, "y1": c.p1.y, "x2": c.p2.x, "y2": c.p2.y}
        for c in tuck_cp.creases
    ]
    dieline_json.write_text(
        json.dumps({"bbox": list(tuck_cp.bounding_box()), "segments": segments}, indent=2) + "\n",
        encoding="utf-8",
    )
    return {
        "flat_obj": flat_obj,
        "flat_manifest": flat_man,
        "folded_obj": folded_obj,
        "folded_manifest": folded_man,
        "insert_obj": insert_obj,
        "insert_manifest": insert_man,
        "dieline_json": dieline_json,
    }


def run_hero_cover_render(args: argparse.Namespace) -> None:
    """Compose and render the Dieline x Lit 3D Carton hero image."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    backend = configure_studio_render(
        scene,
        width=args.width,
        height=args.height,
        samples=args.samples,
        look=args.look,
    )

    temp_dir: Optional[Path] = None
    try:
        if args.hero_dir:
            hdir = Path(args.hero_dir).resolve()
            paths = {
                "flat_obj": hdir / "tuck_flat.obj",
                "flat_manifest": hdir / "tuck_flat_manifest.json",
                "folded_obj": hdir / "tuck_folded.obj",
                "folded_manifest": hdir / "tuck_folded_manifest.json",
                "insert_obj": hdir / "insert_folded.obj",
                "insert_manifest": hdir / "insert_folded_manifest.json",
                "dieline_json": hdir / "tuck_dieline.json",
            }
            if not paths["flat_obj"].is_file():
                paths = _auto_export_hero_blanks(hdir)
        elif args.flat_obj and args.folded_obj:
            paths = {
                "flat_obj": Path(args.flat_obj),
                "flat_manifest": Path(args.flat_manifest) if args.flat_manifest else Path(args.flat_obj).with_name("studio_manifest.json"),
                "folded_obj": Path(args.folded_obj),
                "folded_manifest": Path(args.folded_manifest) if args.folded_manifest else Path(args.folded_obj).with_name("studio_manifest.json"),
            }
            if args.insert_obj:
                paths["insert_obj"] = Path(args.insert_obj)
                paths["insert_manifest"] = Path(args.insert_manifest) if args.insert_manifest else Path(args.insert_obj).with_name("studio_manifest.json")
            if args.dieline_json:
                paths["dieline_json"] = Path(args.dieline_json)
        else:
            temp_dir = Path(tempfile.mkdtemp(prefix="origami-hero-"))
            paths = _auto_export_hero_blanks(temp_dir)

        work_tex_dir = temp_dir or paths["flat_obj"].parent
        ink_path: Optional[Path] = None
        score_bump_path: Optional[Path] = None
        if "dieline_json" in paths and paths["dieline_json"].is_file():
            ink_path, score_bump_path = render_dieline_uv_maps(
                paths["dieline_json"],
                work_tex_dir / "dieline_ink.png",
                work_tex_dir / "dieline_score_bump.png",
                long_edge_px=2400,
            )
        elif args.artwork:
            ink_path = Path(args.artwork)

        # 1. Flat CAD dieline sheet on left-center studio table
        flat_obj, flat_man, flat_pre_sha = load_verified_studio_obj(
            paths["flat_obj"], paths["flat_manifest"], name="Hero_Flat_Dieline"
        )
        assign_paperboard_materials(
            flat_obj,
            flat_man.get("substrate", "folding-boxboard-fbb"),
            artwork_path=ink_path,
            crease_bump_path=score_bump_path,
            prefix="Flat_",
        )
        if compute_blender_mesh_sha256(flat_obj) != flat_pre_sha:
            raise RuntimeError("Flat dieline mesh altered during material assignment")
        ground_and_center_object(flat_obj, upright=False, yaw_deg=12.0, offset_xy=(-0.114, 0.015))

        # 2. Upright folded tuck-box on right-center showing seamless Front + Right + TopLid
        folded_obj, folded_man, folded_pre_sha = load_verified_studio_obj(
            paths["folded_obj"], paths["folded_manifest"], name="Hero_Folded_TuckBox"
        )
        assign_paperboard_materials(
            folded_obj,
            folded_man.get("substrate", "folding-boxboard-fbb"),
            prefix="Folded_",
        )
        if compute_blender_mesh_sha256(folded_obj) != folded_pre_sha:
            raise RuntimeError("Folded carton mesh altered during material assignment")
        ground_and_center_object(folded_obj, upright=True, yaw_deg=-34.0, offset_xy=(0.104, 0.036))

        subjects = [flat_obj, folded_obj]

        # 3. Smaller unbleached kraft open tray nestled in foreground-right for contrast
        if "insert_obj" in paths and paths["insert_obj"].is_file():
            insert_obj, insert_man, insert_pre_sha = load_verified_studio_obj(
                paths["insert_obj"], paths["insert_manifest"], name="Hero_Kraft_Insert"
            )
            assign_paperboard_materials(
                insert_obj,
                insert_man.get("substrate", "kraft-unbleached"),
                prefix="Insert_",
            )
            if compute_blender_mesh_sha256(insert_obj) != insert_pre_sha:
                raise RuntimeError("Insert tray mesh altered during material assignment")
            insert_obj.rotation_euler = (-math.pi * 0.5, 0.0, math.radians(118.0))
            insert_obj.location = Vector((0.0, 0.0, 0.0))
            icenter, _, ilo, _ = world_bounds([insert_obj])
            insert_obj.location = Vector((0.132 - icenter.x, -0.068 - icenter.y, -ilo.z))
            bpy.context.view_layer.update()
            subjects.append(insert_obj)

        # 4. Calibrated Cyclorama, World, and Grazing Chiaroscuro Softbox Rig
        center, _, lo, hi = world_bounds(subjects)
        cyc = create_warm_studio_cyclorama(width=4.0, depth=3.8, height=2.0, curve_radius=0.65)
        cyc.location = Vector((center.x, hi.y + 0.34, lo.z - 0.0001))

        setup_studio_softbox_world(scene, strength=0.25)

        # Warm raking key from front-left-side (creates rich panel contrast + crisp paper shadows)
        _build_feathered_softbox_light(
            "Hero_Key_Softbox",
            (center.x - 0.62, center.y - 0.34, 0.36),
            (center.x + 0.02, center.y, 0.045),
            energy=8.2,
            size_x=0.48,
            size_y=0.38,
            tint=(1.04, 0.98, 0.90),
            spread_deg=68.0,
        )
        # Cool soft fill bank on right (kept gentle so shadows stay defined & grounded)
        _build_feathered_softbox_light(
            "Hero_Fill_Strip",
            (center.x + 0.68, center.y - 0.45, 0.32),
            (center.x, center.y, 0.04),
            energy=2.8,
            size_x=0.45,
            size_y=0.65,
            tint=(0.88, 0.94, 1.05),
            spread_deg=85.0,
        )
        # Crisp rear-right rim strip to trace carton shoulders & cut-edge highlights
        _build_feathered_softbox_light(
            "Hero_Rim_Strip",
            (center.x + 0.22, center.y + 0.66, 0.40),
            (center.x + 0.05, center.y, 0.05),
            energy=6.5,
            size_x=0.20,
            size_y=0.68,
            tint=(0.96, 0.99, 1.05),
            spread_deg=55.0,
        )

        # 5. Analytical 80mm camera fit for crisp editorial hero framing
        aspect = float(args.width) / float(args.height)
        cam_target = (center.x + 0.006, center.y - 0.006, center.z * 0.72)
        view_dir = (0.04, -0.84, 0.54)
        dist = fit_80mm_camera_distance(subjects, cam_target, view_dir, aspect, lens=80.0, fill_x=0.84, fill_y=0.82)
        vd = Vector(view_dir).normalized()
        cam_loc = (
            cam_target[0] + dist * vd.x,
            cam_target[1] + dist * vd.y,
            cam_target[2] + dist * vd.z,
        )
        create_product_80mm_camera(cam_loc, cam_target, lens=80.0, dof_fstop=14.0)

        out_path = render_and_sanitize_png(scene, Path(args.out), skip_sanitize=args.skip_sanitize)
        glb_out = None
        if args.export_glb:
            glb_out = export_sanitized_glb(subjects, Path(args.export_glb), skip_sanitize=args.skip_sanitize)

        print(
            json.dumps(
                {
                    "status": "OK",
                    "mode": "hero-cover",
                    "backend": backend,
                    "out": str(out_path),
                    "resolution": [int(args.width), int(args.height)],
                    "glb": str(glb_out) if glb_out else None,
                },
                indent=2,
            )
        )
    finally:
        if temp_dir is not None and temp_dir.exists():
            shutil.rmtree(temp_dir, ignore_errors=True)


# ---------------------------------------------------------------------------
# CLI Entrypoint (Blender-aware `--` separator + plain Python `--help`)
# ---------------------------------------------------------------------------

def _extract_cli_args(raw_argv: Sequence[str]) -> list[str]:
    if "--" in raw_argv:
        return list(raw_argv[raw_argv.index("--") + 1 :])
    return list(raw_argv[1:])


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Render origami_cad studio OBJ/MTL/manifest packages in Blender 5.2+ Cycles (AgX)."
    )
    parser.add_argument("--obj", type=Path, default=None, help="Input Wavefront .obj exported by origami_cad.studio_export")
    parser.add_argument("--manifest", type=Path, default=None, help="Path to studio_manifest.json (defaults alongside .obj)")
    parser.add_argument("--substrate", choices=sorted(SUBSTRATE_RECIPES), default=None, help="Override paperboard substrate preset")
    parser.add_argument("--artwork", type=Path, default=None, help="Optional PNG/JPG texture mapped onto Paper_Face_Print UVs")
    parser.add_argument("--out", type=Path, default=Path("render.png"), help="Output PNG path (or directory for multi-shot)")
    parser.add_argument("--shots", type=int, default=1, help="Number of studio turntable views to render (e.g. 6)")
    parser.add_argument("--export-glb", type=Path, default=None, help="Optional glTF 2.0 .glb export path")
    parser.add_argument("--upright", action="store_true", help="Stand folded carton upright (+Z) on studio floor")
    parser.add_argument("--width", type=int, default=None, help="Render width in pixels")
    parser.add_argument("--height", type=int, default=None, help="Render height in pixels")
    parser.add_argument("--samples", type=int, default=None, help="Cycles max samples")
    parser.add_argument("--look", type=str, default="AgX - Medium High Contrast", help="AgX OCIO look preset")
    parser.add_argument("--skip-sanitize", action="store_true", help="Skip automatic PNG/GLB sanitization check")

    hero_grp = parser.add_argument_group("hero-cover composition")
    hero_grp.add_argument("--hero-cover", action="store_true", help="Render Dieline x Lit 3D Carton hero cover composition")
    hero_grp.add_argument("--hero-dir", type=Path, default=None, help="Directory holding pre-exported hero .obj/.json files")
    hero_grp.add_argument("--flat-obj", type=Path, default=None, help="Explicit flat dieline .obj (fold_t=0.0)")
    hero_grp.add_argument("--flat-manifest", type=Path, default=None, help="Manifest for --flat-obj")
    hero_grp.add_argument("--folded-obj", type=Path, default=None, help="Explicit folded carton .obj (fold_t=1.0)")
    hero_grp.add_argument("--folded-manifest", type=Path, default=None, help="Manifest for --folded-obj")
    hero_grp.add_argument("--insert-obj", type=Path, default=None, help="Optional secondary insert tray .obj")
    hero_grp.add_argument("--insert-manifest", type=Path, default=None, help="Manifest for --insert-obj")
    hero_grp.add_argument("--dieline-json", type=Path, default=None, help="Optional dieline bbox/segments JSON for crisp UV ink")
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    cli_args = _extract_cli_args(sys.argv if argv is None else ["render_carton.py", *argv])
    args = parser.parse_args(cli_args)

    if args.width is None:
        args.width = 1600 if args.hero_cover else 1440
    if args.height is None:
        args.height = 900 if args.hero_cover else 1080
    if args.samples is None:
        args.samples = 144 if args.hero_cover else 96

    if bpy is None:
        sys.stderr.write(
            "Error: Blender Python API (`bpy`) is not available in this interpreter.\n"
            "Run via Blender 5.2+:\n"
            "  /Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup "
            "--python-exit-code 1 --python scripts/studio_bridge/render_carton.py -- ...\n"
        )
        return 2

    if args.hero_cover:
        run_hero_cover_render(args)
        return 0

    if args.obj is None:
        parser.error("--obj is required unless --hero-cover is specified")

    run_standard_render(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
