"""Every new product exports the actual source blanks through both CLI profiles."""
import contextlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from origami_cad.product_registry import product_blanks
from origami_cad.studio_export import compute_obj_vertex_sha256


def run_cli(*argv):
    """Exit code, stdout and stderr of one in-process CLI call; an unexpected exception still fails the test."""
    from origami_cad.cli import main
    out, err = io.StringIO(), io.StringIO()
    with mock.patch('sys.argv', ['origami-cad', *map(str, argv)]), contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            main()
        except SystemExit as stop:
            return stop.code, out.getvalue(), err.getvalue()
    return 0, out.getvalue(), err.getvalue()


class TestMoreProductsCLI(unittest.TestCase):
    def test_new_types_export_one_file_per_blank(self):
        from origami_cad.product_registry import product_blanks
        for slug in ('fefco-0201', 'fefco-0427', 'sleeve-tray', 'food-box', 'euro-shopping-bag', 'rigid-2piece-box', 'origami-envelope', 'tuck-123-bottom'):
            with self.subTest(slug=slug), tempfile.TemporaryDirectory() as directory:
                expected = product_blanks(slug, width=180, depth=125, height=65, thickness=.6)
                for profile, suffixes in (('presentation', ('.svg', '.dxf', '_viewer.html')),
                                           ('printer', ('_printer.pdf', '_printer.dxf'))):
                    result = subprocess.run([sys.executable, '-B', '-m', 'origami_cad.cli', 'generate',
                        '--type',slug,'--width','180','--depth','125','--height','65','--thickness','.6',
                        '--profile',profile,'--output-dir',directory],text=True,capture_output=True,
                        env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1'))
                    self.assertEqual(result.returncode,0,result.stderr)
                    for cp in expected:
                        for suffix in suffixes:
                            self.assertTrue((Path(directory)/(cp.name+suffix)).is_file())
                self.assertEqual(len(list(Path(directory).iterdir())),len(expected)*5)

    def test_sleeve_rejects_nonfinite_glue_flap_width(self):
        from origami_cad.packaging_sleeve_tray import generate_sleeve_tray
        for value in (float('inf'), float('nan'), '15'):
            with self.subTest(value=value), self.assertRaises(ValueError):
                generate_sleeve_tray(glue_flap_width=value)

    def test_two_piece_names_and_registered_counts(self):
        from origami_cad.product_registry import PRODUCTS, catalog_blanks, product_blanks
        self.assertEqual(len(PRODUCTS), 15)
        entries = catalog_blanks()
        self.assertEqual(len(entries), 17)
        self.assertEqual(len({e['slug'] for e in entries}), 17)
        self.assertEqual([e['part'] for e in entries if e['product'] == 'sleeve-tray'], ['sleeve', 'tray'])
        self.assertEqual(len(product_blanks('sleeve-tray')), 2)
        self.assertEqual([e['part'] for e in entries if e['product'] == 'rigid-2piece-box'], ['base', 'lid'])
        self.assertEqual(len(product_blanks('rigid-2piece-box')), 2)


class TestSizesThatLookLikeAUnitMistake(unittest.TestCase):
    """These nets can be drawn, so they are exported; the caller is told what looks wrong."""

    def warnings(self, *argv):
        with tempfile.TemporaryDirectory() as out:
            code, _, err = run_cli('generate', *argv, '--output-dir', out)
            self.assertEqual(code, 0, err)
            self.assertTrue(any(Path(out).iterdir()))
        return err

    def test_caliper_outside_the_documented_boards(self):
        for caliper in ('20', '3', '0.02'):
            for model in ('tuck-box', 'rigid-2piece-box'):
                with self.subTest(caliper=caliper, model=model):
                    self.assertRegex(self.warnings('--type', model, '--thickness', caliper),
                                     rf'warning: thickness {caliper} mm is outside the 0\.3 to 1\.8 mm .*20 pt')
        for caliper in ('0.3', '0.5', '1', '1.5', '1.8', '0'):
            with self.subTest(caliper=caliper):
                self.assertEqual(self.warnings('--type', 'tuck-box', '--thickness', caliper), '')

    def test_box_typed_in_centimetres_or_inches(self):
        for sizes in (('8', '5', '12'), ('3.15', '1.97', '4.72'), ('32', '12', '41')):
            with self.subTest(sizes=sizes):
                argv = [x for pair in zip(('--width', '--depth', '--height'), sizes) for x in pair]
                self.assertRegex(self.warnings('--type', 'rigid-2piece-box', *argv),
                                 rf'warning: the box is {sizes[2]} mm at its largest; .* cm .* 10 ')
        self.assertEqual(self.warnings('--type', 'zero-glue-tray', '--height', '12'), '', 'a low tray is not a mistake')
        self.assertEqual(self.warnings('--type', 'hex-petal', '--radius', '40', '--height', '40'), '', 'it is 80 mm across')
        self.assertRegex(self.warnings('--type', 'hex-petal', '--radius', '4', '--height', '5.5'), 'the box is 8 mm at its largest')

    def test_ranges_are_the_ones_the_knowledge_file_gives(self):
        from origami_cad.packaging_constraints import BOARD_CALIPERS_MM
        guide = Path(__file__).resolve().parents[1] / 'knowledge/caliper-allowance-and-substrate-anisotropy.md'
        for low, high in BOARD_CALIPERS_MM.values():
            self.assertIn(f'`{low}-{high} mm`', guide.read_text())

    def test_no_default_of_this_library_is_questioned(self):
        from origami_cad.cli_contract import model_parameters
        from origami_cad.packaging_constraints import size_warnings
        self.assertEqual({slug: size_warnings(sizes) for slug, sizes in model_parameters().items() if size_warnings(sizes)}, {})


class TestCLIRefusesWhatCannotBeCut(unittest.TestCase):
    """A die-cut file that cannot be made must not exist, and the exit code must say so."""

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.out = Path(temp.name) / 'run'

    def written(self):
        return sorted(p.name for p in self.out.iterdir()) if self.out.is_dir() else []

    def assert_refused(self, *argv, says):
        code, _, err = run_cli(*argv, '--output-dir', self.out)
        self.assertEqual(code, 2, err)
        self.assertRegex(err, says)
        self.assertEqual(self.written(), [])

    def test_impossible_sizes_name_the_argument_and_write_nothing(self):
        for model, flag, value in (('tuck-box', 'depth', '-50'), ('tuck-box', 'thickness', '-0.5'),
                                   ('tuck-box', 'width', 'nan'), ('tuck-box', 'height', 'inf'),
                                   ('pillow-box', 'height', '-120'), ('pillow-box', 'width', '0'),
                                   ('diamond-box', 'width', '-80'), ('zero-glue-tray', 'height', '0'),
                                   ('hex-petal', 'radius', '0'), ('deer-base', 'width', '-200')):
            for profile in ('presentation', 'printer'):
                with self.subTest(model=model, flag=flag, value=value, profile=profile):
                    self.assert_refused('generate', '--type', model, f'--{flag}={value}', '--profile', profile,
                                        says=f'{flag} must be .*{value.lstrip("-")}')

        for model, size in (('tuck-box', '1e160'), ('rigid-2piece-box', '1e308')):
            self.assert_refused('generate', '--type', model, '--width', size, says='too large or too small to draw')

    def test_blank_wider_than_a_pdf_page_can_be_is_refused(self):
        # PDF stops at 14,400 pt, 5,080 mm, on each side.
        big = ('generate', '--type', 'fefco-0201', '--depth', '1100', '--height', '900', '--thickness', '1.5')
        self.assert_refused('generate', '--type', 'fefco-0201', '--width', '1000', '--depth', '1000', '--height', '4200',
                            '--profile', 'printer', says=r'PDF page .*4\d{3} x 5\d{3} mm.*presentation files .*not for die-cutting')
        self.assert_refused(*big, '--width', '1500', '--profile', 'printer', says=r'PDF page .*5\d{3} x .*5080 mm')
        code, out, _ = run_cli(*big, '--width', '1300', '--profile', 'printer', '--output-dir', self.out)
        self.assertEqual((code, len(self.written())), (0, 2), out)
        code, _, _ = run_cli(*big, '--width', '1500', '--output-dir', self.out / 'screen')
        self.assertEqual(code, 0, 'the presentation profile has no page')

    def test_board_thicker_than_the_box_is_refused_as_a_unit_mistake(self):
        self.assert_refused('generate', '--type', 'tuck-box', '--thickness', '500', says='thickness .*500.*depth .*50')

    def test_net_that_crosses_itself_is_refused_in_both_profiles(self):
        for profile in ('presentation', 'printer'):
            with self.subTest(profile=profile):
                self.assert_refused('generate', '--type', 'tuck-box', '--height', '10', '--profile', profile,
                                    says='TuckBox_80x50x10 cannot be cut')

    def test_late_failure_leaves_no_partial_files(self):
        self.assert_refused('generate', '--type', 'tuck-box', '--substrate', 'cardbord', '--studio-obj', says='cardbord')
        self.assert_refused('generate', '--type', 'miura-ori', '--profile', 'printer', says='closed CUT')

    def test_unusable_output_directory_is_one_clear_line(self):
        self.out.write_text('not a directory')
        code, _, err = run_cli('generate', '--type', 'tuck-box', '--output-dir', self.out)
        self.assertEqual(code, 2)
        self.assertIn(str(self.out), err)
        self.assertEqual(self.out.read_text(), 'not a directory')

    def test_blocked_target_leaves_the_previous_set_untouched(self):
        run = ('generate', '--type', 'tuck-box', '--output-dir', self.out)
        run_cli(*run)
        svg, dxf = self.out / 'TuckBox_80x50x120.svg', self.out / 'TuckBox_80x50x120.dxf'
        svg.unlink()
        svg.mkdir()
        before = dxf.read_bytes()
        code, _, err = run_cli(*run, '--thickness', '1.5')
        self.assertEqual(code, 2)
        self.assertIn(str(svg), err)
        self.assertEqual(dxf.read_bytes(), before, 'a new DXF must not sit beside an old drawing')

    def test_link_in_the_output_directory_is_replaced_not_followed(self):
        self.out.mkdir()
        kept = self.out.parent / 'kept.svg'
        kept.write_text('approved')
        (self.out / 'TuckBox_80x50x120.svg').symlink_to(kept)
        code, _, err = run_cli('generate', '--type', 'tuck-box', '--output-dir', self.out)
        self.assertEqual(code, 0)
        self.assertRegex(err, r'warning: replaced 1 .*TuckBox_80x50x120\.svg')
        self.assertEqual(kept.read_text(), 'approved')

    def test_zero_caliper_and_open_research_patterns_still_export(self):
        for argv, files in ((('--type', 'tuck-box', '--thickness', '0'), 3), (('--type', 'miura-ori'), 3), (('--type', 'deer-base'), 3)):
            with self.subTest(argv=argv):
                before = len(self.written())
                code, _, err = run_cli('generate', *argv, '--output-dir', self.out)
                self.assertEqual((code, err), (0, ''))
                self.assertEqual(len(self.written()) - before, files)


class TestCLINamesAndWarnings(unittest.TestCase):
    """Two different boxes keep two files, and a flag that does nothing is never silent."""

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.out = Path(temp.name)

    def test_sizes_that_differ_by_a_fraction_keep_separate_files(self):
        for width in ('80', '80.0', '80.4', '80.9'):
            code, _, err = run_cli('generate', '--type', 'tuck-box', '--width', width, '--output-dir', self.out)
            self.assertEqual((code, err), (0, ''))
        self.assertEqual({p.name for p in self.out.glob('*.svg')},
                         {'TuckBox_80x50x120.svg', 'TuckBox_80.4x50x120.svg', 'TuckBox_80.9x50x120.svg'})

    def test_every_generator_keeps_the_fraction_in_its_name(self):
        from origami_cad.cli_contract import model_parameters
        from origami_cad.figurative import generate_deer_bird_base
        from origami_cad.product_registry import PRODUCTS
        whole, part = dict(width=200, depth=150, height=60, radius=40), dict(width=200.25, depth=150.5, height=60.75, radius=40.5)
        for slug, _, _ in PRODUCTS:
            with self.subTest(slug=slug):
                used = [str(part[size]) for size in model_parameters()[slug] if size != 'thickness']
                for a, b in zip(product_blanks(slug, **whole), product_blanks(slug, **part)):
                    self.assertNotIn('.', a.name)
                    self.assertEqual([size for size in used if size not in b.name], [])
        self.assertEqual(generate_deer_bird_base(200.5).name, 'DeerBirdBase_200.5')

    def test_replacing_a_different_file_is_reported(self):
        run = ('generate', '--type', 'tuck-box', '--output-dir', self.out)
        self.assertEqual(run_cli(*run)[2], '')
        self.assertEqual(run_cli(*run)[2], '', 'an identical rerun is not a loss')
        code, _, err = run_cli(*run, '--thickness', '1.5')
        self.assertEqual(code, 0)
        self.assertRegex(err, r'warning: replaced .*TuckBox_80x50x120\.svg')

    def test_size_flag_the_model_does_not_use_is_reported(self):
        for model, flag, used in (('hex-petal', 'width', 'height, radius, thickness'), ('diamond-box', 'depth', 'height, thickness, width'),
                                  ('tuck-box', 'radius', 'depth, height, thickness, width'), ('miura-ori', 'width', 'no size flags')):
            with self.subTest(model=model, flag=flag), tempfile.TemporaryDirectory() as out:
                code, _, err = run_cli('generate', '--type', model, f'--{flag}', '99', '--output-dir', out)
                self.assertEqual(code, 0)
                self.assertRegex(err, f'warning: --{flag} has no effect on {model}.*{used}')
                self.assertEqual(run_cli('generate', '--type', model, '--output-dir', out)[2], '')

    def test_two_piece_studio_export_keeps_a_manifest_for_each_piece(self):
        for model in ('rigid-2piece-box', 'sleeve-tray'):
            with self.subTest(model=model), tempfile.TemporaryDirectory() as out:
                code, _, err = run_cli('generate', '--type', model, '--thickness', '1.5', '--studio-obj', '--output-dir', out)
                self.assertEqual((code, err), (0, ''))
                objects = sorted(Path(out).glob('*_studio.obj'))
                self.assertEqual(len(objects), 2)
                for obj in objects:
                    manifest = json.loads(obj.with_name(obj.stem + '_manifest.json').read_text())
                    self.assertEqual(manifest['obj_file'], obj.name)
                    self.assertEqual(manifest['mesh_vertex_sha256'], compute_obj_vertex_sha256(obj.read_text()))
                latest = json.loads((Path(out) / 'studio_manifest.json').read_text())
                self.assertEqual(latest['blank_name'], product_blanks(model)[-1].name)


if __name__ == '__main__':
    unittest.main()
