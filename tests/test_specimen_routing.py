"""End-to-end routing tests for the 102-specimen CLI, contract, workflow, validation, and MCP tools."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from origami_cad.artifact_validation import DIAGNOSTICS, validate
from origami_cad.artifact_workflow import build, normalize_spec
from origami_cad.cli import create_parser
from origami_cad.cli_contract import SKILL, contract_data, digest
from origami_cad.mcp_tools import ToolService
from origami_cad.specimen_catalog import SPECIMEN_MAP
from skill_fixture import ROOT, SkillFixture


def _run_cli(*args):
    env = dict(os.environ, PYTHONPATH=str(ROOT / "src"), PYTHONDONTWRITEBYTECODE="1")
    return subprocess.run(
        [sys.executable, "-B", "-m", "origami_cad.cli", *args],
        cwd=ROOT, env=env, capture_output=True, text=True,
    )


class TestSpecimenCLIRouting(unittest.TestCase):
    def test_generate_type_choices_unchanged(self):
        parser = create_parser()
        sub = next(a for a in parser._actions if a.dest == "command").choices
        gen_type = next(a for a in sub["generate"]._actions if a.dest == "type")
        self.assertEqual(len(gen_type.choices), 17)
        self.assertNotIn("obelisk-box", gen_type.choices)
        spec_slug = next(a for a in sub["specimen"]._actions if a.dest == "slug")
        self.assertEqual(len(spec_slug.choices), 102)

    def test_specimen_list_prints_102_sorted_specimens(self):
        res = _run_cli("specimen", "--list")
        self.assertEqual(res.returncode, 0, res.stderr)
        rows = json.loads(res.stdout)
        self.assertEqual(len(rows), 102)
        slugs = [r["slug"] for r in rows]
        self.assertEqual(slugs, sorted(SPECIMEN_MAP))
        self.assertTrue(all({"slug", "label", "family", "family_label", "series"} <= set(r) for r in rows))

    def test_specimen_exports_presentation_printer_studio_and_overrides(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            res_pres = _run_cli(
                "specimen", "--slug", "obelisk-box", "--profile", "presentation",
                "--allowance-mode", "neutral_axis_arc", "--substrate", "kraft-unbleached",
                "--studio-obj", "--output-dir", str(out),
            )
            self.assertEqual(res_pres.returncode, 0, res_pres.stderr)
            res_prt = _run_cli(
                "specimen", "--slug", "obelisk-box", "--profile", "printer",
                "--output-dir", str(out),
            )
            self.assertEqual(res_prt.returncode, 0, res_prt.stderr)

            name = "ObeliskPillarRigidBox"
            expected_files = [
                f"{name}.svg", f"{name}.dxf", f"{name}_viewer.html",
                f"{name}_printer.pdf", f"{name}_printer.dxf",
                f"{name}_studio.obj", f"{name}_studio.mtl", "studio_manifest.json",
            ]
            for fname in expected_files:
                self.assertTrue((out / fname).is_file(), f"missing {fname}")

            manifest = json.loads((out / "studio_manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["blank_name"], name)
            self.assertEqual(manifest["allowance_mode"], "neutral_axis_arc")
            self.assertEqual(manifest["substrate"], "kraft-unbleached")
            self.assertGreater(manifest["vertex_count"], 0)
            self.assertGreater(manifest["face_count"], 0)

    def test_invalid_or_missing_specimen_slug_exits_nonzero(self):
        bad = _run_cli("specimen", "--slug", "not-a-real-specimen")
        self.assertNotEqual(bad.returncode, 0)
        missing = _run_cli("specimen")
        self.assertNotEqual(missing.returncode, 0)

    def test_pillow_box_routes_distinctly_in_generate_vs_specimen(self):
        with tempfile.TemporaryDirectory() as tmp:
            gen_dir, spec_dir = Path(tmp) / "gen", Path(tmp) / "spec"
            self.assertEqual(_run_cli("generate", "--type", "pillow-box", "--output-dir", str(gen_dir)).returncode, 0)
            self.assertEqual(_run_cli("specimen", "--slug", "pillow-box", "--output-dir", str(spec_dir)).returncode, 0)
            self.assertTrue((gen_dir / "PillowBox_90x40x110.svg").is_file())
            self.assertTrue((spec_dir / "PillowBox_115x38x130.svg").is_file())

    def test_contract_metadata_exposes_bool_and_specimen_fields(self):
        data = contract_data(ROOT)
        studio_arg = next(a for a in data["arguments"] if "--studio-obj" in a["flags"])
        self.assertEqual(studio_arg["type"], "bool")
        self.assertEqual(data["specimen_command"], "specimen")
        self.assertEqual(data["specimen_count"], 102)


class TestSpecimenWorkflowAndMCP(SkillFixture):
    def setUp(self):
        super().setUp()
        (self.repo / SKILL / "SKILL.md").write_text("Canonical workflow")
        self.service = ToolService(self.repo, self.base / "workspace")

    def test_workflow_build_and_validate_with_specimen_and_studio_obj(self):
        spec = {
            "schema_version": 1,
            "type": "obelisk-box",
            "profiles": ["presentation", "printer"],
            "preview_requirement": "available",
            "allowance_mode": "neutral_axis_arc",
            "substrate": "spot-uv-coated",
            "studio_obj": True,
        }
        receipt = build(self.repo, spec, self.output)
        name = receipt["blanks"][0]["name"]
        self.assertEqual(name, "ObeliskPillarRigidBox")
        self.assertEqual(len(receipt["files"]), 8)
        self.assertIn(f"{name}_studio.obj", receipt["files"])
        self.assertIn(f"{name}_studio.mtl", receipt["files"])
        self.assertIn(f"{name}_studio_manifest.json", receipt["files"])
        self.assertEqual(validate(self.repo, self.output), [])

        manifest = json.loads((self.output / f"{name}_studio_manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["allowance_mode"], "neutral_axis_arc")
        self.assertEqual(manifest["substrate"], "spot-uv-coated")

        # Tampering with .obj even after rehashing artifact.json must fail studio-obj check.
        obj_path = self.output / f"{name}_studio.obj"
        obj_path.write_text(obj_path.read_text(encoding="utf-8") + "# tamper\n", encoding="utf-8")
        artifact_path = self.output / "artifact.json"
        data = json.loads(artifact_path.read_text(encoding="utf-8"))
        data["files"][obj_path.name] = digest(obj_path.read_bytes())
        artifact_path.write_text(json.dumps(data), encoding="utf-8")
        self.assertEqual(validate(self.repo, self.output), [f"studio-obj: {DIAGNOSTICS['studio-obj']}"])

    def test_normalize_spec_rejects_invalid_specimen_and_studio_options(self):
        bad_cases = [
            {"schema_version": 1, "type": "obelisk-box", "parameters": {"width": 100}},
            {"schema_version": 1, "type": "obelisk-box", "allowance_mode": "bogus"},
            {"schema_version": 1, "type": "obelisk-box", "substrate": "titanium"},
            {"schema_version": 1, "type": "obelisk-box", "studio_obj": "yes"},
            {"schema_version": 1, "type": "miura-ori", "studio_obj": True},
            {"schema_version": 1, "type": "deer-base", "studio_obj": True},
        ]
        for bad in bad_cases:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                normalize_spec(bad)

    def test_mcp_service_build_validate_and_read_specimen_studio_artifacts(self):
        desc = self.service.call("origami_describe", {})
        self.assertEqual(desc["contract"]["specimen_command"], "specimen")
        self.assertEqual(desc["contract"]["specimen_count"], 102)
        built = self.service.call(
            "origami_build",
            {
                "run_id": "obelisk-run",
                "spec": {
                    "schema_version": 1,
                    "type": "obelisk-box",
                    "profiles": ["presentation", "printer"],
                    "allowance_mode": "neutral_axis_arc",
                    "substrate": "spot-uv-coated",
                    "studio_obj": True,
                },
            },
        )
        self.assertEqual(len(built["artifacts"]), 8)
        checked = self.service.call("origami_validate", {"run_id": "obelisk-run"})
        self.assertTrue(checked["ok"], checked["diagnostics"])

        for suffix in ("_studio.obj", "_studio.mtl", "_studio_manifest.json"):
            read = self.service.call(
                "origami_read_artifact",
                {"run_id": "obelisk-run", "filename": f"ObeliskPillarRigidBox{suffix}"},
            )
            self.assertEqual(read["encoding"], "utf-8")
            self.assertGreater(len(read["data"]), 0)

    def test_all_four_specimen_families_build_and_validate(self):
        samples = (
            "euro-style-shopping-bag",
            "obelisk-box",
            "curved-corner-box",
            "tri-fold-gift-card-carrier",
        )
        for slug in samples:
            with self.subTest(slug=slug):
                target = self.base / f"run-{slug}"
                receipt = build(
                    self.repo,
                    {"schema_version": 1, "type": slug, "studio_obj": True},
                    target,
                )
                self.assertEqual(len(receipt["files"]), 6)
                self.assertEqual(validate(self.repo, target), [])


if __name__ == "__main__":
    unittest.main()
