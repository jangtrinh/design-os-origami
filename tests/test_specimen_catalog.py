"""Full validation suite for the 102-specimen origami packaging catalog under python3 -I."""
import ast
from collections import Counter
import hashlib
import math
from pathlib import Path
import re
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT / "src"), str(ROOT / "tests"), str(ROOT / "scripts")):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from dieline_topology import violations  # noqa: E402
from origami_cad.dieline_export import export_dxf, export_svg  # noqa: E402
from origami_cad.fold_kinematics import fold_matrices, transform_point  # noqa: E402
from origami_cad.geometry import OrigamiCreasePattern  # noqa: E402
from origami_cad.preview_model import build_preview_model  # noqa: E402
from origami_cad.printer_profile_export import (  # noqa: E402
    DEFAULT_SPOTS,
    export_printer_dxf,
    export_printer_pdf,
)
from origami_cad.specimen_catalog import (  # noqa: E402
    FAMILY_LABELS,
    SPECIMEN_MAP,
    SPECIMENS,
    all_specimens,
    build_specimen,
    specimen_summary,
)
from origami_cad.studio_export import _triangulate_nodes, export_studio_obj  # noqa: E402
from printer_dxf_structure import validate as validate_r2000  # noqa: E402
import public_snapshot_policy  # noqa: E402

RIGID_NOTE_DISCLOSURE = (
    "Single-blank tray/core net; companion lid/sleeve/insert pieces are "
    "specified by dimension and omitted from this single-blank export."
)


def _parse_obj(text: str):
    verts, groups, current = [], {}, None
    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith("v "):
            verts.append(tuple(float(x) for x in line.split()[1:4]))
        elif line.startswith("usemtl "):
            current = line.split(None, 1)[1]
            groups.setdefault(current, [])
        elif line.startswith("f "):
            groups[current].append([int(tok.split("/")[0]) for tok in line.split()[1:]])
    return verts, groups


def _seg_pt_dist(p, a, b) -> float:
    ab = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
    l2 = sum(v * v for v in ab)
    if l2 <= 1e-12:
        return math.dist(p, a)
    t = max(0.0, min(1.0, sum((p[i] - a[i]) * ab[i] for i in range(3)) / l2))
    return math.dist(p, (a[0] + t * ab[0], a[1] + t * ab[1], a[2] + t * ab[2]))


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _seg_tri_strict(p0, p1, a, b, c, eps: float = 1e-4) -> bool:
    n = _cross(_sub(b, a), _sub(c, a))
    nlen2 = _dot(n, n)
    if nlen2 <= 1e-12:
        return False
    nlen = math.sqrt(nlen2)
    sd0, sd1 = _dot(_sub(p0, a), n) / nlen, _dot(_sub(p1, a), n) / nlen
    if (sd0 >= -eps and sd1 >= -eps) or (sd0 <= eps and sd1 <= eps):
        return False
    t = sd0 / (sd0 - sd1)
    if t <= eps or t >= 1.0 - eps:
        return False
    ip = tuple(p0[k] + t * (p1[k] - p0[k]) for k in range(3))
    for u, v in ((a, b), (b, c), (c, a)):
        inward = _cross(n, _sub(v, u))
        ilen = math.sqrt(_dot(inward, inward))
        if ilen <= 1e-9 or _dot(_sub(ip, u), inward) / ilen <= eps:
            return False
    return True


def _match_face_id(model, facet) -> int:
    cx = sum(v.x for v in facet.vertices) / len(facet.vertices)
    cy = sum(v.y for v in facet.vertices) / len(facet.vertices)
    return min(
        model["faces"],
        key=lambda f: math.hypot(
            sum(p[0] for p in f["vertices"]) / len(f["vertices"]) - cx,
            sum(p[1] for p in f["vertices"]) / len(f["vertices"]) - cy,
        ),
    )["id"]


class TestSpecimenCatalog(unittest.TestCase):
    def test_catalog_counts_order_and_lookup(self):
        self.assertEqual(len(SPECIMENS), 102)
        self.assertEqual(len(SPECIMEN_MAP), 102)
        self.assertEqual(
            FAMILY_LABELS,
            {
                "bags": "Shopping Bags",
                "rigid": "Rigid Boxes",
                "folding": "Folding Boxes",
                "carriers": "Gift Card Carriers",
            },
        )
        self.assertEqual(
            dict(Counter(family for _, _, family, _, _ in SPECIMENS)),
            {"bags": 13, "rigid": 24, "folding": 56, "carriers": 9},
        )
        self.assertEqual(
            dict(Counter(series for _, _, _, series, _ in SPECIMENS)),
            {"Series I": 50, "Series II": 52},
        )
        slugs = [slug for slug, _, _, _, _ in SPECIMENS]
        labels = [label.casefold() for _, label, _, _, _ in SPECIMENS]
        self.assertEqual(len(set(slugs)), 102)
        self.assertEqual(len(set(labels)), 102)

        family_order = []
        for _, _, family, _, _ in SPECIMENS:
            if not family_order or family_order[-1] != family:
                family_order.append(family)
        self.assertEqual(family_order, ["bags", "rigid", "folding", "carriers"])

        records = all_specimens()
        self.assertEqual(len(records), 102)
        self.assertEqual([r["slug"] for r in records], slugs)
        for rec, (slug, label, family, series, _) in zip(records, SPECIMENS):
            self.assertEqual(
                rec,
                {
                    "slug": slug,
                    "label": label,
                    "family": family,
                    "family_label": FAMILY_LABELS[family],
                    "series": series,
                },
            )

        for bad_slug in ("unknown-specimen", "", None):
            with self.subTest(bad_slug=bad_slug):
                with self.assertRaises(ValueError):
                    build_specimen(bad_slug)
                with self.assertRaises(ValueError):
                    specimen_summary(bad_slug)

    def test_specimen_modules_line_budget_stdlib_and_hygiene(self):
        specimen_files = sorted((ROOT / "src" / "origami_cad").glob("specimen_*.py"))
        self.assertGreaterEqual(len(specimen_files), 11)
        catalog_path = ROOT / "src" / "origami_cad" / "specimen_catalog.py"
        studio_path = ROOT / "src" / "origami_cad" / "studio_export.py"
        self.assertIn(catalog_path, specimen_files)

        banned_tokens = (
            "/Us" + "ers/",
            "tet" + "ris",
            "Design " + "Packaging",
            "py" + "dantic",
        )
        stdlib = sys.stdlib_module_names
        for path in [*specimen_files, studio_path, Path(__file__)]:
            raw = path.read_bytes()
            text = raw.decode("utf-8")
            lines = text.splitlines()
            with self.subTest(file=path.name):
                self.assertEqual(public_snapshot_policy.scan_bytes(raw), [])
                lowered = text.casefold()
                for token in banned_tokens:
                    self.assertNotIn(token.casefold(), lowered)
                if path == catalog_path:
                    self.assertLessEqual(len(lines), 180)
                elif path in specimen_files or path == studio_path:
                    self.assertLessEqual(len(lines), 200)
                if path in specimen_files or path == studio_path:
                    tree = ast.parse(text, filename=str(path))
                    imports = set()
                    for node in ast.walk(tree):
                        if isinstance(node, ast.Import):
                            imports.update(a.name.split(".")[0] for a in node.names)
                        elif isinstance(node, ast.ImportFrom) and node.module:
                            imports.add(node.module.split(".")[0])
                    non_stdlib = sorted(m for m in imports if m not in stdlib and m != "origami_cad")
                    self.assertEqual(non_stdlib, [])

    def test_all_102_topology_preview_and_2d_printer_exports(self):
        expected_spots = {name.encode() for name in DEFAULT_SPOTS.values()}
        expected_summary_keys = {
            "slug", "label", "family", "family_label", "series", "source_name",
            "substrate", "thickness_mm", "width_mm", "height_mm", "face_count",
            "hinge_count", "locked_hinges", "fold_mode", "preview_available",
            "max_gap_mm", "geometry_note",
        }
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for slug, label, family, series, _ in SPECIMENS:
                with self.subTest(slug=slug):
                    cp = build_specimen(slug)
                    self.assertIsInstance(cp, OrigamiCreasePattern)
                    errs = {k: v for k, v in violations(cp).items() if v}
                    self.assertEqual(errs, {})

                    model = build_preview_model(cp)
                    self.assertTrue(model["available"], model.get("status"))
                    self.assertTrue(model["continuity"]["valid"])
                    self.assertLessEqual(model["continuity"]["max_gap_mm"], 0.5)

                    summary = specimen_summary(slug)
                    self.assertEqual(set(summary), expected_summary_keys)
                    self.assertEqual(summary["slug"], slug)
                    self.assertEqual(summary["label"], label)
                    self.assertEqual(summary["family"], family)
                    self.assertEqual(summary["family_label"], FAMILY_LABELS[family])
                    self.assertEqual(summary["series"], series)
                    self.assertEqual(summary["source_name"], cp.name)
                    self.assertTrue(summary["preview_available"])
                    self.assertLessEqual(summary["max_gap_mm"], 0.5)
                    self.assertGreater(summary["width_mm"], 0.0)
                    self.assertGreater(summary["height_mm"], 0.0)
                    self.assertGreater(summary["face_count"], 0)
                    self.assertGreater(summary["hinge_count"], 0)
                    self.assertTrue(summary["geometry_note"].strip())
                    if family == "rigid":
                        self.assertIn(RIGID_NOTE_DISCLOSURE, summary["geometry_note"])

                    svg = export_svg(cp, str(root / f"{slug}.svg"))
                    self.assertIn('id="CUT"', svg)
                    self.assertIn('id="CREASE"', svg)
                    self.assertEqual(svg.count("<line"), len(cp.creases))

                    dxf = export_dxf(cp, str(root / f"{slug}.dxf"))
                    self.assertIn("AC1009", dxf)
                    self.assertIn("CUT", dxf)

                    pdf = export_printer_pdf(cp, root / f"{slug}.pdf")
                    self.assertTrue(pdf.startswith(b"%PDF-1.4"))
                    self.assertEqual(set(re.findall(rb"/Separation /([^ ]+)", pdf)), expected_spots)

                    r2000 = export_printer_dxf(cp, root / f"{slug}_r2000.dxf")
                    self.assertIn("$INSUNITS", r2000)
                    validate_r2000(r2000, DEFAULT_SPOTS)

    def test_all_102_pairwise_distinct_exact_topologies(self):
        svg_hashes, geom_sigs, exact_sigs = set(), set(), set()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for slug, _, family, _, _ in SPECIMENS:
                cp = build_specimen(slug)
                model = build_preview_model(cp)
                svg = export_svg(cp, str(root / f"{slug}.svg"))
                svg_hashes.add(hashlib.sha256(svg.encode("utf-8")).hexdigest())
                bbox = tuple(round(v, 4) for v in cp.bounding_box())
                geom_sigs.add((bbox, len(cp.creases), len(cp.facets)))
                exact_sigs.add((
                    family,
                    len(model["faces"]),
                    len(model["hinges"]),
                    tuple(sorted(len(f["vertices"]) for f in model["faces"])),
                    tuple(sorted(len(f.get("holes", [])) for f in model["faces"])),
                    tuple(sorted(round(abs(h["angle_deg"]), 2) for h in model["hinges"])),
                    tuple(sorted(h["crease_type"] for h in model["hinges"])),
                ))
        self.assertEqual(len(svg_hashes), 102)
        self.assertEqual(len(geom_sigs), 102)
        self.assertEqual(len(exact_sigs), 102)

    def test_closed_prism_bag_tube_seams_and_zero_3d_piercings(self):
        for slug, _, _, _, _ in SPECIMENS:
            with self.subTest(slug=slug):
                cp = build_specimen(slug)
                model = build_preview_model(cp)
                mats = fold_matrices(model, 1.0)
                hg = [c for c in cp.creases if c.label == "Hinge_Glue"]
                panels = [f for f in cp.facets if f.name.startswith("Panel_") or f.name in ("Front", "RightGussetR")]
                if hg and panels:
                    id0, id_last = _match_face_id(model, panels[0]), _match_face_id(model, panels[-1])
                    ga = transform_point(mats[id0], (hg[0].p1.x, hg[0].p1.y))
                    gb = transform_point(mats[id0], (hg[0].p2.x, hg[0].p2.y))
                    pts_last = [transform_point(mats[id_last], (v.x, v.y)) for v in panels[-1].vertices]
                    edges_last = list(zip(pts_last, [*pts_last[1:], pts_last[0]]))
                    gap = max(min(_seg_pt_dist(ga, u, v) for u, v in edges_last),
                              min(_seg_pt_dist(gb, u, v) for u, v in edges_last))
                    self.assertLessEqual(gap, 0.5, f"{slug} tube seam gap {gap:.4f} mm")
                    if slug == "triangle-box":
                        self.assertLess(gap, 0.01)

                adj = {tuple(sorted((h["parent"], h["child"]))) for h in model["hinges"] + model.get("non_tree_folds", [])}
                f_tris, f_segs = {}, {}
                for f in model["faces"]:
                    fid, mat = f["id"], mats[f["id"]]
                    outer = [(p[0], p[1], i, i, i) for i, p in enumerate(f["vertices"])]
                    holes = [[(p[0], p[1], i, i, i) for i, p in enumerate(h)] for h in f.get("holes", [])]
                    f_tris[fid] = [
                        (tuple(transform_point(mat, a[:2])),
                         tuple(transform_point(mat, b[:2])),
                         tuple(transform_point(mat, c[:2])))
                        for a, b, c in _triangulate_nodes(outer, holes)
                    ]
                    tri_segs = []
                    for ta, tb, tc in f_tris[fid]:
                        tri_segs.extend(((ta, tb), (tb, tc), (tc, ta)))
                    f_segs[fid] = tri_segs
                fids = [f["id"] for f in model["faces"]]
                for i, fa in enumerate(fids):
                    for fb in fids[i + 1:]:
                        if (min(fa, fb), max(fa, fb)) in adj:
                            continue
                        for eps in (1e-6, 1e-4, 1e-2):
                            hit = any(_seg_tri_strict(p0, p1, ta, tb, tc, eps=eps) for p0, p1 in f_segs[fa] for ta, tb, tc in f_tris[fb]) or \
                                  any(_seg_tri_strict(p0, p1, ta, tb, tc, eps=eps) for p0, p1 in f_segs[fb] for ta, tb, tc in f_tris[fa])
                            self.assertFalse(hit, f"{slug} 3D tri-tri piercing between faces {fa} and {fb} (eps={eps})")

    def test_specific_structural_fixes(self):
        # a-frame-gift-card-carrier BaseStrut closes to BackFace bottom edge
        af = build_specimen("a-frame-gift-card-carrier")
        af_m = build_preview_model(af)
        af_mats = fold_matrices(af_m, 1.0)
        af_by = {f.name: [transform_point(af_mats[_match_face_id(af_m, f)], (v.x, v.y)) for v in f.vertices] for f in af.facets}
        self.assertLess(math.dist(af_by["BaseStrut"][2], af_by["BackFace"][1]), 0.01)
        self.assertLess(math.dist(af_by["BaseStrut"][3], af_by["BackFace"][0]), 0.01)

        # pedestal-box honors explicit cuff_h=18.0 for Ledge_0 depth
        ped = build_specimen("pedestal-box")
        ledge = next(f for f in ped.facets if f.name == "Ledge_0")
        ys = [v.y for v in ledge.vertices]
        self.assertAlmostEqual(max(ys) - min(ys), 18.0, places=5)

        # polygonal segmented-flip lids match polygon perimeter rather than rectangles
        for slug, lid_counts in (("rotating-ring-box", (4, 4)), ("hinged-triangle-box", (4, 3))):
            cp = build_specimen(slug)
            m = build_preview_model(cp)
            mats = fold_matrices(m, 1.0)
            lid_main = next(f for f in cp.facets if f.name == "LidMain")
            lid_front = next(f for f in cp.facets if f.name == "LidFront")
            self.assertEqual((len(lid_main.vertices), len(lid_front.vertices)), lid_counts)
            lid_pts = {tuple(round(c, 3) for c in transform_point(mats[_match_face_id(m, f)], (v.x, v.y)))
                       for f in (lid_main, lid_front) for v in f.vertices}
            wall_pts = {tuple(round(c, 3) for c in transform_point(mats[_match_face_id(m, wf)], (v.x, v.y)))
                        for wf in cp.facets if wf.name.startswith("Wall_") for v in wf.vertices}
            floor_pts = {tuple(round(c, 3) for c in transform_point(mats[_match_face_id(m, next(f for f in cp.facets if f.name == "Floor"))], (v.x, v.y)))
                         for v in next(f for f in cp.facets if f.name == "Floor").vertices}
            top_ring = wall_pts - floor_pts
            self.assertTrue(top_ring.issubset(lid_pts), f"{slug} lid vertices {lid_pts} miss top ring {top_ring}")

        # gable ridge panels maintain positive 3D Z separation (no z-fighting collapse)
        for slug in ("house-box", "bottle-carrier", "double-pocket-ornament-box", "angled-side-box-handle", "purse-box"):
            cp = build_specimen(slug)
            m = build_preview_model(cp)
            mats = fold_matrices(m, 1.0)
            ridges = [f for f in cp.facets if f.name.endswith("_Ridge")]
            self.assertEqual(len(ridges), 2, f"{slug} expected 2 ridges, got {len(ridges)}")
            r1 = [transform_point(mats[_match_face_id(m, ridges[0])], (v.x, v.y)) for v in ridges[0].vertices]
            r3 = [transform_point(mats[_match_face_id(m, ridges[1])], (v.x, v.y)) for v in ridges[1].vertices]
            min_sep = min(math.dist(a, b) for a in r1 for b in r3)
            self.assertGreater(min_sep, 0.3, f"{slug} collapsed ridge separation {min_sep}")

    def test_studio_obj_watertight_and_zero_thickness_guard(self):
        expected_groups = {"Paper_Face_Print", "Paper_Back_Liner", "CutEdge_Board"}
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            sample = build_specimen("triangle-box")
            for bad_t in (0.0, -0.25, float("nan"), float("inf")):
                sample.thickness_mm = bad_t
                with self.assertRaisesRegex(ValueError, "thickness_mm must be > 0 for studio OBJ extrusion"):
                    export_studio_obj(sample, root / "bad_t.obj", fold_t=1.0)
            for slug, _, _, _, _ in SPECIMENS:
                with self.subTest(slug=slug):
                    cp = build_specimen(slug)
                    obj_path = root / f"{slug}.obj"
                    manifest = export_studio_obj(cp, obj_path, fold_t=1.0)
                    self.assertGreater(manifest["vertex_count"], 0)
                    self.assertGreater(manifest["face_count"], 0)

                    verts, groups = _parse_obj(obj_path.read_text(encoding="utf-8"))
                    self.assertEqual(len(verts), manifest["vertex_count"])
                    self.assertEqual(set(groups), expected_groups)
                    self.assertTrue(all(len(tris) > 0 for tris in groups.values()))

                    directed = {}
                    for tris in groups.values():
                        for a, b, c in tris:
                            for idx in (a, b, c):
                                self.assertTrue(1 <= idx <= len(verts))
                            for u, v in ((a, b), (b, c), (c, a)):
                                directed[(u, v)] = directed.get((u, v), 0) + 1
                    unmatched = [
                        (edge, count, directed.get((edge[1], edge[0]), 0))
                        for edge, count in directed.items()
                        if directed.get((edge[1], edge[0]), 0) != count
                    ]
                    self.assertEqual(unmatched, [], f"{slug} non-watertight edges: {unmatched[:6]}")


if __name__ == "__main__":
    unittest.main()
