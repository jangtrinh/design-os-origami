"""Comprehensive unit tests for Euro shopping bag, 2-piece rigid box, origami envelope, and 1-2-3 bottom."""
import copy
import math
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for path_entry in (str(ROOT / "src"), str(ROOT / "tests")):
    if path_entry not in sys.path:
        sys.path.insert(0, path_entry)

from dieline_topology import violations  # noqa: E402
from origami_cad.dieline_export import export_dxf, export_svg  # noqa: E402
from origami_cad.fold_kinematics import fold_vertices  # noqa: E402
from origami_cad.geometry import CreaseType  # noqa: E402
from origami_cad.packaging_origami_envelope import generate_origami_envelope  # noqa: E402
from origami_cad.packaging_rigid_box import generate_rigid_2piece_box  # noqa: E402
from origami_cad.packaging_shopping_bag import generate_euro_shopping_bag  # noqa: E402
from origami_cad.packaging_tuck_123 import generate_tuck_123_bottom  # noqa: E402
from origami_cad.preview_model import build_preview_model  # noqa: E402
from origami_cad.printer_profile_export import (  # noqa: E402
    DEFAULT_SPOTS,
    export_printer_dxf,
    export_printer_pdf,
)
from origami_cad.viewer_html import generate_viewer_html  # noqa: E402
from printer_dxf_structure import validate as validate_r2000  # noqa: E402

NEW_MODULES = (
    "src/origami_cad/packaging_shopping_bag.py",
    "src/origami_cad/packaging_rigid_box.py",
    "src/origami_cad/packaging_origami_envelope.py",
    "src/origami_cad/packaging_tuck_123.py",
)


def _blanks_from(result):
    return list(result) if isinstance(result, tuple) else [result]


class NewPackagingFamiliesGates(unittest.TestCase):
    def test_new_modules_respect_line_budget_and_clean_room_hygiene(self):
        for rel in NEW_MODULES:
            path = ROOT / rel
            text = path.read_text(encoding="utf-8")
            lines = text.splitlines()
            with self.subTest(module=rel):
                self.assertLessEqual(len(lines), 200, f"{rel} has {len(lines)} lines (>200)")
                self.assertNotIn("/Us" + "ers/", text)
                self.assertNotIn(("tet" + "ris"), text.casefold())
                self.assertNotIn("pydantic", text.casefold())

    def test_topology_preview_and_exports_across_all_five_blanks(self):
        cases = [
            ("euro-shopping-bag", generate_euro_shopping_bag, {}),
            ("euro-shopping-bag-small", generate_euro_shopping_bag,
             {"width": 140.0, "depth": 70.0, "height": 180.0, "thickness": 0.4, "turn_top": 25.0}),
            ("euro-shopping-bag-zero-caliper", generate_euro_shopping_bag, {"thickness": 0.0}),
            ("rigid-2piece-box", generate_rigid_2piece_box, {}),
            ("rigid-2piece-box-custom", generate_rigid_2piece_box,
             {"width": 160.0, "depth": 120.0, "height": 70.0, "thickness": 2.0,
              "lid_height": 28.0, "clearance_mm": 1.5}),
            ("rigid-2piece-box-zero-caliper", generate_rigid_2piece_box, {"thickness": 0.0}),
            ("origami-envelope", generate_origami_envelope, {}),
            ("origami-envelope-small", generate_origami_envelope,
             {"width": 70.0, "height": 50.0, "thickness": 0.25}),
            ("origami-envelope-zero-caliper", generate_origami_envelope, {"thickness": 0.0}),
            ("tuck-123-bottom", generate_tuck_123_bottom, {}),
            ("tuck-123-bottom-wide", generate_tuck_123_bottom,
             {"width": 140.0, "depth": 45.0, "height": 90.0, "thickness": 0.7}),
            ("tuck-123-bottom-narrow", generate_tuck_123_bottom,
             {"width": 45.0, "depth": 80.0, "height": 120.0, "thickness": 0.35}),
            ("tuck-123-bottom-zero-caliper", generate_tuck_123_bottom, {"thickness": 0.0}),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for label, generator, kwargs in cases:
                blanks = _blanks_from(generator(**kwargs))
                for idx, cp in enumerate(blanks):
                    with self.subTest(case=label, blank=cp.name, index=idx):
                        errs = {k: v for k, v in violations(cp).items() if v}
                        self.assertEqual(errs, {})
                        self.assertGreater(len(cp.creases), 4)
                        self.assertGreater(len(cp.facets), 4)
                        min_x, min_y, max_x, max_y = cp.bounding_box()
                        self.assertGreater(max_x, min_x)
                        self.assertGreater(max_y, min_y)

                        before = copy.deepcopy(cp.creases)
                        model = build_preview_model(cp)
                        self.assertEqual(cp.creases, before)
                        self.assertTrue(model["available"], model["status"])
                        self.assertTrue(model["continuity"]["valid"])
                        self.assertLessEqual(model["continuity"]["max_gap_mm"], 0.5)

                        svg = export_svg(cp, str(root / f"{label}_{idx}.svg"))
                        self.assertIn('id="CUT"', svg)
                        self.assertIn('id="CREASE"', svg)
                        self.assertEqual(svg.count("<line"), len(cp.creases))

                        dxf = export_dxf(cp, str(root / f"{label}_{idx}.dxf"))
                        self.assertIn("AC1009", dxf)
                        self.assertIn("CUT", dxf)

                        html = generate_viewer_html(cp, str(root / f"{label}_{idx}.html"))
                        self.assertIn("fold-model", html)

                        pdf = export_printer_pdf(cp, root / f"{label}_{idx}.pdf")
                        self.assertTrue(pdf.startswith(b"%PDF-1.4"))
                        self.assertEqual(
                            set(re.findall(rb"/Separation /([^ ]+)", pdf)),
                            {name.encode() for name in DEFAULT_SPOTS.values()},
                        )

                        r2000 = export_printer_dxf(cp, root / f"{label}_{idx}_r2000.dxf")
                        self.assertIn("$INSUNITS", r2000)
                        validate_r2000(r2000, DEFAULT_SPOTS)


class EuroShoppingBagTests(unittest.TestCase):
    def test_substrate_turn_top_gussets_and_erect_silhouette(self):
        cp = generate_euro_shopping_bag(width=220.0, depth=100.0, height=280.0, thickness=0.45, turn_top=35.0)
        self.assertEqual(cp.substrate, "fbb-250gsm-coated")
        facet_names = {f.name for f in cp.facets}
        for required in ("GlueFlap", "Front", "LeftGussetL", "LeftGussetR", "Back", "RightGussetL", "RightGussetR"):
            self.assertIn(required, facet_names)
        self.assertTrue(any(f.name == "TurnTop_Front" for f in cp.facets))
        self.assertTrue(any(f.name == "Base_Front" for f in cp.facets))
        self.assertTrue(any(c.crease_type == CreaseType.GLUE for c in cp.creases))
        turn_hinges = [c for c in cp.creases if c.label.startswith("TurnTopHinge_")]
        self.assertEqual(len(turn_hinges), 6)
        self.assertTrue(all(c.target_angle_deg == 180.0 for c in turn_hinges))

        model = build_preview_model(cp)
        self.assertEqual(len(model["faces"]), 19)
        self.assertEqual(model["non_tree_folds"], [])
        folded = fold_vertices(model, 1.0)
        all_z = [pt[2] for pts in folded.values() for pt in pts]
        front_id = model["root"]
        front_z = folded[front_id][0][2]
        back_face = next(f for f in cp.facets if f.name == "Back")
        back_z = min(all_z)
        self.assertAlmostEqual(front_z, 0.0, places=5)
        self.assertLess(back_z, -90.0)
        self.assertGreater(back_face.vertices[1].x, back_face.vertices[0].x)
        # Base flaps and turn-top stay inside [back_z, front_z] and [0, height].
        self.assertGreaterEqual(min(all_z), back_z - 1e-6)
        self.assertLessEqual(max(all_z), front_z + 1e-6)
        all_y = [pt[1] for pts in folded.values() for pt in pts]
        self.assertGreaterEqual(min(all_y), -1e-6)
        self.assertLessEqual(max(all_y), 280.0 + 1e-6)

    def test_invalid_inputs_raise(self):
        for kwargs in (
            {"width": 0},
            {"depth": -10},
            {"height": float("nan")},
            {"thickness": -0.2},
            {"turn_top": 0},
            {"turn_top": 280.0},
            {"turn_top": "35"},
        ):
            with self.subTest(kwargs=kwargs), self.assertRaises((ValueError, TypeError)):
                generate_euro_shopping_bag(**kwargs)


class Rigid2PieceBoxTests(unittest.TestCase):
    def test_telescoping_lid_clearance_and_metadata(self):
        base_cp, lid_cp = generate_rigid_2piece_box(
            width=100.0, depth=80.0, height=50.0, thickness=1.5, clearance_mm=1.0
        )
        self.assertNotEqual(base_cp.name, lid_cp.name)
        for cp in (base_cp, lid_cp):
            self.assertEqual(cp.substrate, "rigid-greyboard-plus-wrap")
            self.assertEqual(cp.overwrap_turn_in_mm, 15.0)
            self.assertEqual(len(build_preview_model(cp)["faces"]), 5)

        base_floor = next(f for f in base_cp.facets if f.name == "Floor")
        lid_floor = next(f for f in lid_cp.facets if f.name == "Floor")
        base_w = max(v.x for v in base_floor.vertices) - min(v.x for v in base_floor.vertices)
        base_d = max(v.y for v in base_floor.vertices) - min(v.y for v in base_floor.vertices)
        lid_w = max(v.x for v in lid_floor.vertices) - min(v.x for v in lid_floor.vertices)
        lid_d = max(v.y for v in lid_floor.vertices) - min(v.y for v in lid_floor.vertices)
        self.assertGreater(lid_w, base_w)
        self.assertGreater(lid_d, base_d)
        self.assertAlmostEqual(lid_w, 100.0 + 2 * 1.5 + 1.0)
        self.assertAlmostEqual(lid_d, 80.0 + 2 * 1.5 + 1.0)
        self.assertAlmostEqual(lid_cp.inner_height_mm, max(18.0, round(50.0 * 0.45, 2)))

        _, custom_lid = generate_rigid_2piece_box(
            width=100.0, depth=80.0, height=50.0, thickness=1.0, lid_height=32.0, clearance_mm=2.0
        )
        self.assertEqual(custom_lid.overwrap_turn_in_mm, 12.0)
        self.assertAlmostEqual(custom_lid.inner_height_mm, 32.0)
        self.assertAlmostEqual(custom_lid.inner_width_mm, 104.0)

    def test_invalid_inputs_raise(self):
        for kwargs in (
            {"width": 0},
            {"clearance_mm": -0.5},
            {"lid_height": 0.0},
            {"lid_height": True},
        ):
            with self.subTest(kwargs=kwargs), self.assertRaises((ValueError, TypeError)):
                generate_rigid_2piece_box(**kwargs)


class OrigamiEnvelopeTests(unittest.TestCase):
    def test_zero_glue_interlocking_slot_and_tongue_engagement(self):
        cp = generate_origami_envelope(width=110.0, height=75.0, thickness=0.35)
        self.assertEqual(cp.substrate, "uncoated-cotton-cover-300gsm")
        self.assertEqual([c for c in cp.creases if c.crease_type == CreaseType.GLUE], [])
        slot_edges = [c for c in cp.creases if c.label == "InterlockSlot"]
        self.assertEqual(len(slot_edges), 4)
        self.assertGreater(cp.lock_slot_width, cp.tongue_width)

        model = build_preview_model(cp)
        self.assertEqual(len(model["faces"]), 5)
        folded = fold_vertices(model, 1.0)
        slot_y_2d = (slot_edges[0].p1.y + slot_edges[2].p1.y) * 0.5
        bed = next(f for f in cp.facets if f.name == "PocketBed")
        bed_h = max(v.y for v in bed.vertices)
        slot_y_folded = 2.0 * bed_h - slot_y_2d
        top_wing = next(f for f in model["faces"] if len(f["vertices"]) == 8)
        top_y_max = max(pt[1] for pt in folded[top_wing["id"]])
        self.assertGreater(top_y_max, slot_y_folded)

    def test_invalid_inputs_raise(self):
        for kwargs in (
            {"width": 0},
            {"height": -10},
            {"thickness": -0.1},
            {"width": 1.0, "height": 50.0, "thickness": 0.5},
        ):
            with self.subTest(kwargs=kwargs), self.assertRaises((ValueError, TypeError)):
                generate_origami_envelope(**kwargs)


class Tuck123BottomTests(unittest.TestCase):
    def test_panels_substrate_and_123_bottom_structure(self):
        cp = generate_tuck_123_bottom(width=80.0, depth=60.0, height=110.0, thickness=0.5)
        self.assertEqual(cp.substrate, "folding-boxboard-fbb")
        facet_names = {f.name for f in cp.facets}
        expected_facets = {
            "SideTab",
            "LeftPanel",
            "FrontPanel",
            "RightPanel",
            "BackPanel",
            "TopDust_Left",
            "TopDust_Right",
            "TopLid",
            "TopTuck",
            "BottomAnchor",
            "BottomEar_Left",
            "BottomEar_Right",
            "BottomWedge",
        }
        self.assertEqual(facet_names, expected_facets)
        self.assertTrue(any(c.crease_type == CreaseType.GLUE for c in cp.creases))

        model = build_preview_model(cp)
        self.assertEqual(len(model["faces"]), 13)
        self.assertEqual(model["non_tree_folds"], [])

    def test_invalid_inputs_raise(self):
        for kwargs in (
            {"width": 0},
            {"depth": float("inf")},
            {"height": -20},
            {"thickness": -0.5},
        ):
            with self.subTest(kwargs=kwargs), self.assertRaises((ValueError, TypeError)):
                generate_tuck_123_bottom(**kwargs)


if __name__ == "__main__":
    unittest.main(verbosity=2)
