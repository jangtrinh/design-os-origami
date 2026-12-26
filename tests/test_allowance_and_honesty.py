"""Tests for bend allowance physics, partial-lock honesty, and phased fold metadata."""
import contextlib
import io
import math
from pathlib import Path
import re
import tempfile
import unittest
from unittest import mock

from origami_cad.artifact_topology import violations
from origami_cad.artifact_workflow import blanks_for_spec, normalize_spec
from origami_cad.cli import create_parser, generate_blanks, main
from origami_cad.figurative import generate_deer_bird_base
from origami_cad.fold_continuity import _seams
from origami_cad.fold_coordinated import build_coordinated_fold_model
from origami_cad.fold_faces import build_fold_model
from origami_cad.fold_kinematics import identity, multiply, rotation_about_axis
from origami_cad.geometry import OrigamiCreasePattern
from origami_cad.packaging import generate_miura_ori_sleeve
from origami_cad.preview_model import build_preview_model
from origami_cad.product_registry import PRODUCTS, catalog_blanks, product_blanks
from origami_cad.specimen_catalog import SPECIMEN_MAP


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


def _lines(cp):
    return [(c.crease_type.value, c.label, c.p1.x, c.p1.y, c.p2.x, c.p2.y) for c in cp.creases]


def _cli_blanks(*argv):
    return generate_blanks(create_parser().parse_args(list(argv)))


class TestAllowanceModeReachesTheDieline(unittest.TestCase):
    """The chosen mode must move real score lines, not only the label in the manifest."""

    # These nets carry no bend-allowance term, so no mode can change them.
    WITHOUT_ALLOWANCE = {"hex-petal", "diamond-box", "zero-glue-tray", "rigid-2piece-box"}

    def panel_spans(self, cp):
        xs = sorted(c.p1.x for c in cp.creases
                    if c.crease_type.value == "CREASE" and abs(c.p1.x - c.p2.x) < 1e-9 and c.length > 100)
        return [b - a for a, b in zip(xs, xs[1:])]

    def test_tuck_box_panels_follow_the_requested_formula(self):
        # 0.45 * 0.5 = 0.225 mm; quarter-turn arc = pi/2 * 0.225 = 0.353429 mm.
        for mode, extra in (("heuristic_045t", 0.225), ("neutral_axis_arc", 0.353429)):
            with self.subTest(mode=mode):
                flags = ("--width", "80", "--depth", "50", "--height", "120", "--thickness", "0.5")
                cp, = _cli_blanks("generate", "--type", "tuck-box", *flags, "--allowance-mode", mode)
                spec = normalize_spec({"schema_version": 1, "type": "tuck-box", "allowance_mode": mode})
                declared, = blanks_for_spec(spec)
                for blank in (cp, declared):
                    self.assertEqual(blank.allowance_mode, mode)
                    for span, nominal in zip(self.panel_spans(blank), (50.0, 80.0, 50.0), strict=True):
                        self.assertAlmostEqual(span, nominal + extra, places=5)

    def test_every_product_moves_unless_it_has_no_allowance_term(self):
        unchanged = set()
        for slug, _, _ in PRODUCTS:
            base = _cli_blanks("generate", "--type", slug)
            arc = _cli_blanks("generate", "--type", slug, "--allowance-mode", "neutral_axis_arc")
            for before, after in zip(base, arc, strict=True):
                self.assertEqual(after.allowance_mode, "neutral_axis_arc")
                self.assertFalse(any(violations(after).values()), after.name)
                if _lines(before) == _lines(after):
                    unchanged.add(slug)
        self.assertEqual(unchanged, self.WITHOUT_ALLOWANCE)

    def test_specimens_move_in_both_entry_points(self):
        for slug in ("obelisk-box", "display-box", "purse-box", "pleated-shopping-bag", "simplex-gift-card-carrier"):
            self.assertIn(slug, SPECIMEN_MAP)
            with self.subTest(slug=slug):
                base, = _cli_blanks("specimen", "--slug", slug)
                arc, = _cli_blanks("specimen", "--slug", slug, "--allowance-mode", "neutral_axis_arc")
                declared, = blanks_for_spec(normalize_spec(
                    {"schema_version": 1, "type": slug, "allowance_mode": "neutral_axis_arc"}))
                self.assertNotEqual(_lines(base), _lines(arc))
                self.assertEqual(_lines(declared), _lines(arc))
                self.assertFalse(any(violations(arc).values()))

    def test_no_generator_computes_its_own_allowance(self):
        # A net that hard-codes 0.9 * caliper, or asks for the default formula, ignores the requested mode.
        private = re.compile(r"0\.9 ?\* ?(cal\b|float\(thickness\)|thickness)|\.calculate_score_allowance\(")
        source = Path(__file__).resolve().parents[1] / "src/origami_cad"
        found = [f"{p.name}: {line.strip()[:80]}" for p in sorted(source.glob("*.py")) for line in p.read_text().splitlines()
                 if private.search(line)]
        self.assertEqual(found, [])

    def test_mode_that_makes_a_tight_net_legal_exports_cleanly(self):
        # 14.2 mm + 1.06 mm holds the 15 mm glue flap; 14.2 mm + 0.675 mm does not.
        with tempfile.TemporaryDirectory() as tmp:
            argv = ["origami-cad", "generate", "--type", "tuck-box", "--width", "14.2", "--depth", "14", "--thickness", "1.5",
                    "--allowance-mode", "neutral_axis_arc", "--output-dir", tmp]
            output, errors = io.StringIO(), io.StringIO()
            with mock.patch("sys.argv", argv), contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors):
                main()
            self.assertEqual(errors.getvalue(), "")
            self.assertIn("TuckBox_14.2x14x120.svg", output.getvalue())

    def test_requested_mode_does_not_leak_into_the_next_blank(self):
        base = _lines(product_blanks("tuck-box")[0])
        _cli_blanks("generate", "--type", "tuck-box", "--allowance-mode", "neutral_axis_arc")
        self.assertEqual(_lines(product_blanks("tuck-box")[0]), base)
        with self.assertRaises(ValueError):
            _cli_blanks("generate", "--type", "origami-envelope", "--width", "-1", "--allowance-mode", "neutral_axis_arc")
        self.assertEqual(OrigamiCreasePattern("After", 0.5).allowance_mode, "heuristic_045t")
        self.assertEqual(_lines(product_blanks("tuck-box")[0]), base)

    def test_cli_says_when_the_mode_cannot_change_the_net(self):
        for slug, silent in (("hex-petal", False), ("tuck-box", True)):
            with self.subTest(slug=slug), tempfile.TemporaryDirectory() as tmp:
                errors = io.StringIO()
                argv = ["origami-cad", "generate", "--type", slug, "--allowance-mode", "neutral_axis_arc", "--output-dir", tmp]
                with mock.patch("sys.argv", argv), contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(errors):
                    main()
                self.assertRegex(errors.getvalue(), r"\A\Z" if silent else "does not change this net; OrigamiHexPetal")
                self.assertEqual(len(list(Path(tmp).glob("*.svg"))), 1)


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
