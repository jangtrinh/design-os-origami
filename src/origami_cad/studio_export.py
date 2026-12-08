"""Caliper-extruded Studio .obj/.mtl exporter with glTF +Y up transform and tamper manifest."""
import hashlib
import json
import math
from pathlib import Path

from origami_cad.fold_faces import _extract_fold_model
from origami_cad.fold_kinematics import identity, multiply, rotation_about_axis
from origami_cad.geometry import ALLOWANCE_MODES
from origami_cad.preview_model import build_preview_model

# Material tuple per group: (Kd RGB, Ks RGB, Ns specular exponent)
SUBSTRATE_MATERIALS = {
    "folding-boxboard-fbb": {"Paper_Face_Print": ((0.94, 0.94, 0.92), (0.12, 0.12, 0.12), 28.0), "Paper_Back_Liner": ((0.86, 0.83, 0.77), (0.06, 0.06, 0.06), 10.0), "CutEdge_Board": ((0.78, 0.72, 0.62), (0.03, 0.03, 0.03), 6.0)},
    "kraft-unbleached": {"Paper_Face_Print": ((0.64, 0.50, 0.35), (0.04, 0.04, 0.04), 8.0), "Paper_Back_Liner": ((0.58, 0.45, 0.31), (0.03, 0.03, 0.03), 6.0), "CutEdge_Board": ((0.50, 0.38, 0.26), (0.02, 0.02, 0.02), 4.0)},
    "spot-uv-coated": {"Paper_Face_Print": ((0.96, 0.96, 0.96), (0.35, 0.35, 0.35), 96.0), "Paper_Back_Liner": ((0.88, 0.86, 0.82), (0.06, 0.06, 0.06), 12.0), "CutEdge_Board": ((0.82, 0.80, 0.76), (0.04, 0.04, 0.04), 8.0)},
    "greyboard-wrap": {"Paper_Face_Print": ((0.85, 0.84, 0.82), (0.08, 0.08, 0.08), 14.0), "Paper_Back_Liner": ((0.52, 0.52, 0.53), (0.03, 0.03, 0.03), 5.0), "CutEdge_Board": ((0.44, 0.44, 0.45), (0.02, 0.02, 0.02), 4.0)},
    "fbb-250gsm-coated": {"Paper_Face_Print": ((0.95, 0.95, 0.93), (0.14, 0.14, 0.14), 32.0), "Paper_Back_Liner": ((0.87, 0.84, 0.78), (0.06, 0.06, 0.06), 10.0), "CutEdge_Board": ((0.79, 0.73, 0.63), (0.03, 0.03, 0.03), 6.0)},
    "rigid-greyboard-plus-wrap": {"Paper_Face_Print": ((0.86, 0.85, 0.83), (0.08, 0.08, 0.08), 14.0), "Paper_Back_Liner": ((0.51, 0.51, 0.52), (0.03, 0.03, 0.03), 5.0), "CutEdge_Board": ((0.43, 0.43, 0.44), (0.02, 0.02, 0.02), 4.0)},
    "uncoated-cotton-cover-300gsm": {"Paper_Face_Print": ((0.96, 0.94, 0.90), (0.03, 0.03, 0.03), 5.0), "Paper_Back_Liner": ((0.93, 0.90, 0.85), (0.02, 0.02, 0.02), 4.0), "CutEdge_Board": ((0.89, 0.85, 0.78), (0.02, 0.02, 0.02), 4.0)},
}


def _q(val: float) -> float:
    r = round(float(val), 6)
    return 0.0 if abs(r) < 5e-7 else r


def _to_yup(matrix, x: float, y: float, z: float):
    """Transform source Z-up (x, y, z) by facet matrix and convert to glTF right-handed +Y up (x, z, -y)."""
    pt = (x, y, z, 1.0)
    wx, wy, wz = (sum(matrix[row][j] * pt[j] for j in range(4)) for row in range(3))
    return (_q(wx), _q(wz), _q(-wy))


def _sarea(ring):
    return 0.5 * sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, ring[1:] + ring[:1]))


def _cross2(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def _in_tri(p, a, b, c):
    return p not in (a, b, c) and min(_cross2(a, b, p), _cross2(b, c, p), _cross2(c, a, p)) >= -1e-10


def _bridge_hole(outer, hole):
    hi = max(range(len(hole)), key=lambda i: (hole[i][0], -hole[i][1]))
    mx, my = hole[hi][:2]
    best_x, best_edge, n = float("inf"), 0, len(outer)
    for i in range(n):
        a, b = outer[i], outer[(i + 1) % n]
        if (a[1] > my) != (b[1] > my) or (abs(a[1] - my) < 1e-12 and a[0] >= mx) or (abs(b[1] - my) < 1e-12 and b[0] >= mx):
            ix = (min(p[0] for p in (a, b) if p[0] >= mx) if max(a[0], b[0]) >= mx else float("inf")) if abs(a[1] - b[1]) < 1e-12 else (
                a[0] + (my - a[1]) * (b[0] - a[0]) / (b[1] - a[1]))
            if mx - 1e-12 <= ix < best_x:
                best_x, best_edge = ix, i
    a, b = outer[best_edge], outer[(best_edge + 1) % n]
    pi = best_edge if a[0] >= b[0] else (best_edge + 1) % n
    reflex = [(abs(math.atan2(outer[i][1] - my, outer[i][0] - mx)), (outer[i][0] - mx) ** 2 + (outer[i][1] - my) ** 2, i)
              for i in range(n) if i != pi and _cross2(outer[i - 1], outer[i], outer[(i + 1) % n]) <= 0
              and _in_tri(outer[i][:2], (mx, my), (best_x, my), outer[pi][:2])]
    if reflex:
        pi = min(reflex)[2]
    return outer[:pi + 1] + hole[hi:] + hole[:hi + 1] + outer[pi:]


def _triangulate_nodes(outer, holes):
    """Ear-clip simple polygon with holes; nodes are (x, y, top_vi, bot_vi, uv_i)."""
    ring = list(outer) if _sarea(outer) >= 0 else list(reversed(outer))
    for _, hr in sorted(((max(p[0] for p in h), list(h) if _sarea(h) <= 0 else list(reversed(h))) for h in holes), reverse=True):
        ring = _bridge_hole(ring, hr)
    idx, tris, guard = list(range(len(ring))), [], 0
    while len(idx) > 3 and guard < len(ring) * len(ring) + 10:
        guard, m, clipped = guard + 1, len(idx), False
        for k in range(m):
            ia, ib, ic = idx[k - 1], idx[k], idx[(k + 1) % m]
            a, b, c = ring[ia][:2], ring[ib][:2], ring[ic][:2]
            if _cross2(a, b, c) > 1e-11 and not any(_in_tri(ring[j][:2], a, b, c) for j in idx if j not in (ia, ib, ic)):
                tris.append((ring[ia], ring[ib], ring[ic]))
                idx.pop(k); clipped = True; break
        if not clipped:
            for k in range(m):
                if abs(_cross2(ring[idx[k - 1]][:2], ring[idx[k]][:2], ring[idx[(k + 1) % m]][:2])) <= 1e-9:
                    idx.pop(k); clipped = True; break
        if not clipped:
            break
    if len(idx) == 3:
        tris.append((ring[idx[0]], ring[idx[1]], ring[idx[2]]))
    return tris


def _phased_matrices(model, faces, fold_t: float):
    if fold_t == 0.0 or not model.get("available"):
        return {f["id"]: identity() for f in faces}
    matrices = {model["root"]: identity()}
    phases = model.get("fold_phases") or [[0.0, 1.0]] * len(model["hinges"])
    for h, (s, e) in zip(model["hinges"], phases):
        u = 0.0 if fold_t <= s else (1.0 if fold_t >= e else (fold_t - s) / (e - s))
        matrices[h["child"]] = multiply(matrices[h["parent"]], rotation_about_axis(h["axis"], u * h["angle_deg"]))
    return matrices


def _resolve_faces(cp, model, fold_t: float):
    if not model["available"] and fold_t > 0.0:
        raise ValueError(model.get("status") or "3D fold preview not available for this pattern")
    if model.get("faces"):
        return model["faces"]
    extracted = _extract_fold_model(cp)
    if extracted.get("faces"):
        return extracted["faces"]
    if cp.facets:
        return [{"id": i, "vertices": [[p.x, p.y] for p in f.vertices]} for i, f in enumerate(cp.facets)]
    x0, y0, x1, y1 = cp.bounding_box()
    if x1 <= x0 or y1 <= y0:
        raise ValueError("Cannot export empty geometry")
    return [{"id": 0, "vertices": [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]}]


def compute_obj_vertex_sha256(obj_text: str) -> str:
    """Compute exact SHA-256 over quantized vertex triples in a Wavefront .obj string."""
    triples = [f"{_q(float(p[1])):.6f},{_q(float(p[2])):.6f},{_q(float(p[3])):.6f}"
               for line in obj_text.splitlines() if line.startswith("v ") and len(p := line.split()) >= 4]
    return hashlib.sha256("\n".join(triples).encode("ascii")).hexdigest()


def _format_mtl(substrate: str) -> str:
    lines = [f"# DESIGN:OS Origami Studio MTL ({substrate})"]
    for name, (kd, ks, ns) in SUBSTRATE_MATERIALS[substrate].items():
        lines.append(f"newmtl {name}\nKa {kd[0]*.2:.4f} {kd[1]*.2:.4f} {kd[2]*.2:.4f}\n"
                     f"Kd {kd[0]:.4f} {kd[1]:.4f} {kd[2]:.4f}\nKs {ks[0]:.4f} {ks[1]:.4f} {ks[2]:.4f}\nNs {ns:.2f}\nd 1.0\nillum 2\n")
    return "\n".join(lines)


def export_studio_obj(cp, out_obj_path, fold_t: float = 1.0, substrate: str = None,
                      allowance_mode: str = None, manifest_path=None) -> dict:
    """Export caliper-extruded closed facet shells (.obj + .mtl + studio_manifest.json) in glTF +Y up."""
    if isinstance(fold_t, bool) or not math.isfinite(fold_t) or not 0.0 <= fold_t <= 1.0:
        raise ValueError(f"fold_t must be finite within [0.0, 1.0], got {fold_t!r}")
    if isinstance(cp.thickness_mm, bool) or not isinstance(cp.thickness_mm, (int, float)) or not math.isfinite(cp.thickness_mm) or float(cp.thickness_mm) <= 0.0:
        raise ValueError("thickness_mm must be > 0 for studio OBJ extrusion")
    resolved_sub = cp.substrate if substrate is None else substrate
    resolved_mode = cp.allowance_mode if allowance_mode is None else allowance_mode
    if resolved_sub not in SUBSTRATE_MATERIALS:
        raise ValueError(f"Unknown substrate: {resolved_sub!r}")
    if resolved_mode not in ALLOWANCE_MODES:
        raise ValueError(f"Unknown allowance_mode: {resolved_mode!r}")

    model = build_preview_model(cp)
    faces = _resolve_faces(cp, model, float(fold_t))
    matrices = _phased_matrices(model, faces, float(fold_t))
    x0, y0, x1, y1 = cp.bounding_box()
    span_x, span_y, half_t = max(x1 - x0, 1e-6), max(y1 - y0, 1e-6), float(cp.thickness_mm) * 0.5
    verts, uvs, groups = [], [], {"Paper_Face_Print": [], "Paper_Back_Liner": [], "CutEdge_Board": []}

    def add_ring(ring, mat):
        nodes = []
        for px, py in ring:
            if nodes and math.hypot(px - nodes[-1][0], py - nodes[-1][1]) <= 1e-9:
                continue
            verts.extend((_to_yup(mat, px, py, half_t), _to_yup(mat, px, py, -half_t)))
            uvs.append((min(1.0, max(0.0, (px - x0) / span_x)), min(1.0, max(0.0, (py - y0) / span_y))))
            nodes.append((px, py, len(verts) - 1, len(verts), len(uvs)))
        return nodes

    for f in faces:
        mat = matrices[f["id"]]
        outer, holes = add_ring(f["vertices"], mat), [add_ring(h, mat) for h in f.get("holes", [])]
        for a, b, c in _triangulate_nodes(outer, holes):
            groups["Paper_Face_Print"].append((f"{a[2]}/{a[4]}", f"{b[2]}/{b[4]}", f"{c[2]}/{c[4]}"))
            groups["Paper_Back_Liner"].append((f"{a[3]}/{a[4]}", f"{c[3]}/{c[4]}", f"{b[3]}/{b[4]}"))
        for r in [outer, *holes]:
            for p, q in zip(r, r[1:] + r[:1]):
                groups["CutEdge_Board"].append((f"{p[2]}/{p[4]}", f"{p[3]}/{p[4]}", f"{q[3]}/{q[4]}"))
                groups["CutEdge_Board"].append((f"{p[2]}/{p[4]}", f"{q[3]}/{q[4]}", f"{q[2]}/{q[4]}"))

    obj_path = Path(out_obj_path)
    obj_path.parent.mkdir(parents=True, exist_ok=True)
    mtl_path = obj_path.with_suffix(".mtl")
    man_path = obj_path.with_name("studio_manifest.json") if manifest_path is None else Path(manifest_path)
    man_path.parent.mkdir(parents=True, exist_ok=True)
    obj_lines = [f"# DESIGN:OS Origami Studio OBJ | glTF +Y up (x, z, -y) | {cp.name}", f"mtllib {mtl_path.name}"]
    obj_lines.extend(f"v {x:.6f} {y:.6f} {z:.6f}" for x, y, z in verts)
    obj_lines.extend(f"vt {u:.6f} {v:.6f}" for u, v in uvs)
    for mat_name, tris in groups.items():
        obj_lines.extend([f"g {mat_name}", f"usemtl {mat_name}", *(f"f {a} {b} {c}" for a, b, c in tris)])
    obj_text = "\n".join(obj_lines) + "\n"
    obj_path.write_text(obj_text, encoding="utf-8")
    mtl_path.write_text(_format_mtl(resolved_sub), encoding="utf-8")
    manifest = {
        "blank_name": cp.name, "thickness_mm": float(cp.thickness_mm), "substrate": resolved_sub,
        "allowance_mode": resolved_mode, "fold_t": float(fold_t), "fold_mode": model["fold_mode"],
        "locked_hinges": int(model["locked_hinges"]), "vertex_count": len(verts),
        "face_count": sum(len(t) for t in groups.values()), "mesh_vertex_sha256": compute_obj_vertex_sha256(obj_text),
        "obj_file": obj_path.name, "mtl_file": mtl_path.name,
    }
    man_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest
