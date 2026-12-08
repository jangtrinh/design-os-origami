"""Bundle generation fails closed on byte/path drift, links and staging conflicts."""
from pathlib import Path
import json
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import sync_host_bundles as sync


class TestHostBundleSync(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='origami thư mục ')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / 'checkout with spaces'
        self.root.mkdir()
        source = Path(__file__).resolve().parents[1]
        shutil.copytree(source / 'skills/es-origami-cad', self.root / sync.SKILL)
        if (source / sync.STUDIO_SKILL).is_dir():
            shutil.copytree(source / sync.STUDIO_SKILL, self.root / sync.STUDIO_SKILL)
        for name in sync.REQUIRED:
            path = self.root / sync.SKILL / name
            if not path.exists():
                path.write_text('integration fixture\n')
        shutil.copyfile(source / 'pyproject.toml', self.root / 'pyproject.toml')
        (self.root / 'scripts').mkdir()
        (self.root / 'scripts/run_mcp.py').write_text('')
        self.expected = sync.expected_files(self.root)
        sync.write_files(self.root, self.expected)

    def test_exact_byte_copies_and_version_from_metadata(self):
        self.assertEqual(sync.drift(self.root, self.expected), [])
        for host in sync.HOSTS:
            for base in (sync.SKILL, sync.STUDIO_SKILL):
                if not (self.root / base).is_dir():
                    continue
                for path in (self.root / base).rglob('*'):
                    if path.is_file():
                        rel = path.relative_to(self.root / base)
                        self.assertEqual(path.read_bytes(), (self.root / 'bundles' / host /
                                                             base / rel).read_bytes())
        gemini_md = (self.root / 'bundles/gemini/GEMINI.md').read_text(encoding='utf-8')
        self.assertIn('skills/es-origami-cad/SKILL.md', gemini_md)
        self.assertIn('skills/es-origami-studio/SKILL.md', gemini_md)
        metadata = self.root / 'pyproject.toml'
        metadata.write_text(metadata.read_text().replace('version = "0.1.0"', 'version = "0.2.7"'))
        updated = sync.expected_files(self.root)
        self.assertTrue(sync.drift(self.root, updated))
        plugin = json.loads(updated[Path('bundles/codex/plugin.json')])
        self.assertEqual(plugin['version'], '0.2.7')

    def test_changed_missing_extra_manifest_and_links_each_detected(self):
        path = self.root / 'bundles/codex/skills/es-origami-cad/SKILL.md'
        original = path.read_bytes()
        path.write_bytes(original + b'changed')
        self.assertIn('changed: bundles/codex/skills/es-origami-cad/SKILL.md', sync.drift(self.root, self.expected))
        path.unlink()
        self.assertIn('missing: bundles/codex/skills/es-origami-cad/SKILL.md', sync.drift(self.root, self.expected))
        path.write_bytes(original)
        extra = self.root / 'bundles/codex/extra.txt'
        extra.write_text('unexpected')
        self.assertIn('extra: bundles/codex/extra.txt', sync.drift(self.root, self.expected))
        extra.unlink()
        manifest = self.root / '.agents/plugins/marketplace.json'
        manifest.write_text('{}')
        self.assertIn('changed: .agents/plugins/marketplace.json', sync.drift(self.root, self.expected))
        manifest.write_bytes(self.expected[Path('.agents/plugins/marketplace.json')])
        studio_path = self.root / 'bundles/codex/skills/es-origami-studio/SKILL.md'
        if studio_path.is_file():
            studio_orig = studio_path.read_bytes()
            studio_path.write_bytes(studio_orig + b'changed')
            self.assertIn('changed: bundles/codex/skills/es-origami-studio/SKILL.md',
                          sync.drift(self.root, self.expected))
            studio_path.write_bytes(studio_orig)
        path.unlink()
        path.symlink_to(self.root / sync.SKILL / 'SKILL.md')
        with self.assertRaises(ValueError):
            sync.drift(self.root, self.expected)
        with self.assertRaises(ValueError):
            sync.write_files(self.root, self.expected)

    def test_linked_source_directory_rejected(self):
        target = self.root / sync.SKILL / 'linked'
        target.symlink_to(self.root / 'scripts', target_is_directory=True)
        with self.assertRaises(ValueError):
            sync.expected_files(self.root)

    def test_staging_json_and_mirror_are_exact_and_refuse_overwrite(self):
        stage = Path(self.temp.name) / 'local staging 日本語'
        sync.stage(self.root, 'grok-build', stage, stage.parent / 'runs', sys.executable)
        config = json.loads((stage / '.mcp.json').read_text())
        self.assertEqual(config['mcpServers']['origami-cad']['args'][1],
                         str(self.root.resolve() / 'scripts/run_mcp.py'))
        self.assertFalse((stage.parent / 'runs').exists())
        with self.assertRaises(ValueError):
            sync.stage(self.root, 'grok-build', stage, stage.parent / 'runs', sys.executable)
        mirror = Path(self.temp.name) / 'generated mirror'
        skill = sync.skill_files(self.root)
        sync.write_files(mirror, skill, fresh=True)
        self.assertEqual(sync.drift(mirror, skill, roots=(Path('.'),)), [])

    def test_extra_hidden_file_and_linked_bundle_parent_rejected(self):
        hidden = self.root / 'bundles/codex/.unexpected'
        hidden.write_text('unexpected')
        self.assertTrue(any('extra:' in line for line in sync.drift(self.root, self.expected)))
        hidden.unlink()
        target = self.root / 'bundles/codex'
        shutil.rmtree(target)
        target.symlink_to(self.root / 'scripts', target_is_directory=True)
        with self.assertRaises(ValueError):
            sync.drift(self.root, self.expected)

    def test_fixture_without_studio_skill_syncs_cleanly(self):
        shutil.rmtree(self.root / sync.STUDIO_SKILL)
        shutil.rmtree(self.root / 'bundles')
        expected = sync.expected_files(self.root)
        self.assertFalse(any('es-origami-studio' in p.as_posix() for p in expected))
        sync.write_files(self.root, expected)
        self.assertEqual(sync.drift(self.root, expected), [])
