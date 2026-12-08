"""Studio Bridge, sanitizer, marketplace parity, and documentation hygiene checks."""
import ast
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT / "src"), str(ROOT / "scripts")):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from host_config import product_version  # noqa: E402
from origami_cad.studio_export import SUBSTRATE_MATERIALS  # noqa: E402
import public_snapshot_policy  # noqa: E402


def _tracked_markdown_targets() -> list[Path]:
    if (ROOT / ".git").is_dir():
        try:
            raw = subprocess.check_output(
                ["git", "-C", str(ROOT), "ls-files", "-z", "--", "README.md", "docs", "skills", ".agents"],
                stderr=subprocess.DEVNULL,
            )
            return [
                ROOT / os.fsdecode(item)
                for item in raw.split(b"\0")
                if item and os.fsdecode(item).endswith(".md") and (ROOT / os.fsdecode(item)).is_file()
            ]
        except (OSError, subprocess.CalledProcessError):
            pass
    targets = [ROOT / "README.md"]
    for base in ("docs", "skills", ".agents"):
        folder = ROOT / base
        if folder.is_dir():
            targets.extend(sorted(folder.rglob("*.md")))
    return targets


class TestStudioBridgeHygiene(unittest.TestCase):
    def test_render_carton_substrate_recipes_match_studio_export(self):
        source = (ROOT / "scripts" / "studio_bridge" / "render_carton.py").read_text(encoding="utf-8")
        tree = ast.parse(source, filename="render_carton.py")
        recipes_node = None
        for node in tree.body:
            if isinstance(node, ast.AnnAssign) and getattr(node.target, "id", None) == "SUBSTRATE_RECIPES":
                recipes_node = node.value
                break
        self.assertIsNotNone(recipes_node, "SUBSTRATE_RECIPES definition missing in render_carton.py")
        recipes = ast.literal_eval(recipes_node)
        self.assertEqual(set(recipes), set(SUBSTRATE_MATERIALS))
        self.assertEqual(len(recipes), 7)
        expected_slots = {"Paper_Face_Print", "Paper_Back_Liner", "CutEdge_Board"}
        for substrate, slots in recipes.items():
            with self.subTest(substrate=substrate):
                self.assertEqual(set(slots), expected_slots)

    def test_sanitize_delivery_assets_passes_on_docs(self):
        proc = subprocess.run(
            [sys.executable, "-B", str(ROOT / "scripts" / "studio_bridge" / "sanitize_delivery_assets.py"),
             "--verify", str(ROOT / "docs")],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + "\n" + proc.stderr)

    def test_self_check_passes(self):
        proc = subprocess.run(
            [sys.executable, "-B", str(ROOT / "scripts" / "self_check.py")],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + "\n" + proc.stderr)

    def test_no_broken_isolated_python_flag_in_tracked_markdown(self):
        forbidden = "python3 " + "-I"
        offenders = []
        for path in _tracked_markdown_targets():
            text = path.read_text(encoding="utf-8")
            if forbidden in text:
                offenders.append(path.relative_to(ROOT).as_posix())
        self.assertEqual(offenders, [], f"Found {forbidden!r} in: {offenders}")

    def test_promo_sitemap_manifests_and_viewer_hint_hygiene(self):
        promo = (ROOT / "docs" / "assets" / "origami-cad-promo.html").read_text(encoding="utf-8")
        self.assertNotIn("12 " + "BLANKS", promo)

        sitemap = (ROOT / "docs" / "sitemap.xml").read_text(encoding="utf-8")
        self.assertIn("gallery.html", sitemap)
        self.assertIn("specimen.html", sitemap)

        factory_plugin = json.loads((ROOT / ".factory-plugin" / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(factory_plugin["version"], product_version(ROOT))

        llms_root = (ROOT / "llms.txt").read_text(encoding="utf-8")
        self.assertNotIn("(ai-hosts/", llms_root)

        build_docs = (ROOT / "scripts" / "build_docs_assets.py").read_text(encoding="utf-8")
        self.assertIn("origami_cad.cli specimen --slug", build_docs)

        render_src = (ROOT / "scripts" / "studio_bridge" / "render_carton.py").read_text(encoding="utf-8")
        self.assertNotIn('find_socket(bsdf, "Thin Wall")) is not None:\n        sock.default_value = True', render_src)

        self.assertEqual(public_snapshot_policy.scan_bytes(Path(__file__).read_bytes()), [])


if __name__ == "__main__":
    unittest.main()
