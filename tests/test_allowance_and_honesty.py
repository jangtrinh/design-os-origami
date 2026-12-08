"""Tests for bend allowance physics, partial-lock honesty, and phased fold metadata."""
import math
import unittest

from origami_cad.figurative import generate_deer_bird_base
from origami_cad.fold_continuity import _seams
from origami_cad.fold_coordinated import build_coordinated_fold_model
from origami_cad.fold_faces import build_fold_model
from origami_cad.fold_kinematics import identity, multiply, rotation_about_axis
from origami_cad.geometry import OrigamiCreasePattern
from origami_cad.packaging import generate_miura_ori_sleeve
from origami_cad.preview_model import build_preview_model
from origami_cad.product_registry import catalog_blanks, product_blanks


class TestAllowancePhysics(unittest.TestCase):
    def test_heuristic_vs_neutral_axis_arc_values(self):
        cp = OrigamiCreasePattern("AllowanceTest", thickness_mm=0.5)
        heuristic = cp.calculate_score_allowance(90.0, k_factor=0.45)
        arc = cp.calculate_score_allowance(90.0, k_factor=0.45, allowance_mode="neutral_axis_arc", bend_radius_mm=0.0)
        self.assertAlmostEqual(heuristic, 0.2250, places=4)
        self.assertAlmostEqual(arc, 0.3534, places=4)
        self.assertAlmostEqual(arc / heuristic, math.pi / 2.0, places=6)
        arc_r = cp.calculate_score_allowance(90.0, k_factor=0.45, allowance_mode="neutral_axis_arc", bend_radius_mm=0.25)
        self.assertAlmostEqual(arc_r, math.radians(90.0) * (0.25 + 0.45 * 0.5), places=6)

    def test_constructor_defaults_backward_compat_and_compute_helper(self):
        positional = OrigamiCreasePattern("Legacy", 0.6)
        self.assertEqual(positional.thickness_mm, 0.6)
        self.assertEqual(positional.substrate, "folding-boxboard-fbb")
        self.assertEqual(positional.allowance_mode, "heuristic_045t")
        self.assertEqual(positional.grain_direction, "cross-crease")
        self.assertAlmostEqual(positional.compute_crease_allowance(90.0), 0.27, places=6)

        arc_cp = OrigamiCreasePattern(
            "ArcBox", 0.5, substrate="kraft-unbleached", allowance_mode="neutral_axis_arc", grain_direction="parallel"
        )
        self.assertEqual(arc_cp.substrate, "kraft-unbleached")
        self.assertEqual(arc_cp.grain_direction, "parallel")
        self.assertAlmostEqual(arc_cp.compute_crease_allowance(90.0), 0.35342917, places=6)

    def test_unknown_allowance_mode_raises_value_error(self):
        cp = OrigamiCreasePattern("ErrTest", 0.5)
        with self.assertRaises(ValueError):
            cp.calculate_score_allowance(90.0, allowance_mode="bogus_mode")
        with self.assertRaises(ValueError):
            OrigamiCreasePattern("BadCtor", 0.5, allowance_mode="bogus_mode")


class TestFoldHonestyAndPhases(unittest.TestCase):
    def test_fold_mode_and_locked_hinge_counts(self):
        expected = {
            "tuck-box": ("rigid-tree", 0),
            "gable-box": ("rigid-tree", 0),
            "fefco-0201": ("rigid-tree", 0),
            "fefco-0427": ("rigid-tree", 0),
            "food-box": ("rigid-tree", 0),
            "diamond-box": ("locked-seams-partial", 8),
            "zero-glue-tray": ("locked-seams-partial", 4),
            "crash-lock-box": ("locked-seams-partial", 4),
        }
        for slug, (mode, locks) in expected.items():
            with self.subTest(slug=slug):
                cp = product_blanks(slug)[0]
                model = build_preview_model(cp)
                self.assertTrue(model["available"])
                self.assertEqual(model["fold_mode"], mode)
                self.assertEqual(model["locked_hinges"], locks)

    def test_unavailable_models_report_unavailable_mode(self):
        for cp in (generate_miura_ori_sleeve(), generate_deer_bird_base(200.0), OrigamiCreasePattern("Empty")):
            for fn in (build_fold_model, build_coordinated_fold_model, build_preview_model):
                model = fn(cp)
                self.assertFalse(model["available"])
                self.assertEqual(model["fold_mode"], "unavailable")
                self.assertEqual(model["fold_phases"], [])

    def test_fold_phases_ordering_endpoints_and_seam_continuity(self):
        for entry in catalog_blanks():
            with self.subTest(slug=entry["slug"]):
                model = build_preview_model(entry["cp"])
                phases = model["fold_phases"]
                self.assertEqual(len(phases), len(model["hinges"]))
                for start_t, end_t in phases:
                    self.assertGreaterEqual(start_t, 0.0)
                    self.assertLess(start_t, end_t)
                    self.assertEqual(end_t, 1.0)
                if entry["slug"] in ("tuck-box", "zero-glue-tray", "fefco-0201"):
                    starts = [s for s, _ in phases]
                    self.assertEqual(min(starts), 0.0)
                    self.assertGreater(max(starts), 0.0)
                seams = _seams(model)
                for step in (0, 25, 50, 75, 100):
                    t = step / 100.0
                    matrices = {model["root"]: identity()}
                    for h, (s, e) in zip(model["hinges"], phases):
                        u = 0.0 if t <= s else (1.0 if t >= e else (t - s) / (e - s))
                        if step == 100:
                            self.assertEqual(u, 1.0)
                        matrices[h["child"]] = multiply(
                            matrices[h["parent"]], rotation_about_axis(h["axis"], u * h["angle_deg"])
                        )
                    for a, b, axis in seams:
                        for pt in axis:
                            pa = [sum(matrices[a][i][j] * v for j, v in enumerate([*pt, 0.0, 1.0])) for i in range(3)]
                            pb = [sum(matrices[b][i][j] * v for j, v in enumerate([*pt, 0.0, 1.0])) for i in range(3)]
                            self.assertLessEqual(math.dist(pa, pb), 0.5)


if __name__ == "__main__":
    unittest.main()
