"""Tests for Studio .obj/.mtl/manifest caliper exporter."""
import json
from pathlib import Path
import tempfile
import unittest

from origami_cad.figurative import generate_deer_bird_base
from origami_cad.geometry import OrigamiCreasePattern
from origami_cad.packaging import generate_gable_handle_box, generate_miura_ori_sleeve, generate_tuck_box
from origami_cad.product_registry import product_blanks
from origami_cad.studio_export import SUBSTRATE_MATERIALS, compute_obj_vertex_sha256, export_studio_obj


def _parse_obj(text):
    verts, uvs, groups = [], [], {}
    current = None
    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith("v "):
            verts.append(tuple(float(x) for x in line.split()[1:4]))
        elif line.startswith("vt "):
            uvs.append(tuple(float(x) for x in line.split()[1:3]))
        elif line.startswith("usemtl "):
            current = line.split(None, 1)[1]
            groups.setdefault(current, [])
        elif line.startswith("f "):
            groups[current].append([int(tok.split("/")[0]) for tok in line.split()[1:]])
    return verts, uvs, groups


class TestStudioExport(unittest.TestCase):
    def test_flat_and_folded_exports_with_groups_uvs_yup_and_sha256(self):
        cp = generate_tuck_box(width=80.0, depth=50.0, height=120.0, thickness=0.5)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for fold_t in (0.0, 0.5, 1.0):
                obj_path = root / f"tuck_{fold_t}.obj"
                man_path = root / f"manifest_{fold_t}.json"
                manifest = export_studio_obj(cp, obj_path, fold_t=fold_t, manifest_path=man_path)
                mtl_path = obj_path.with_suffix(".mtl")
                self.assertTrue(obj_path.is_file())
                self.assertTrue(mtl_path.is_file())
                self.assertTrue(man_path.is_file())
                self.assertEqual(json.loads(man_path.read_text(encoding="utf-8")), manifest)
                self.assertEqual(manifest["blank_name"], cp.name)
                self.assertEqual(manifest["thickness_mm"], 0.5)
                self.assertEqual(manifest["substrate"], "folding-boxboard-fbb")
                self.assertEqual(manifest["allowance_mode"], "heuristic_045t")
                self.assertEqual(manifest["fold_t"], fold_t)
                self.assertEqual(manifest["fold_mode"], "rigid-tree")
                self.assertEqual(manifest["locked_hinges"], 0)

                obj_text = obj_path.read_text(encoding="utf-8")
                verts, uvs, groups = _parse_obj(obj_text)
                self.assertEqual(manifest["vertex_count"], len(verts))
                self.assertEqual(manifest["face_count"], sum(len(f) for f in groups.values()))
                self.assertEqual(set(groups), {"Paper_Face_Print", "Paper_Back_Liner", "CutEdge_Board"})
                self.assertTrue(all(len(f) > 0 for f in groups.values()))
                self.assertGreater(len(uvs), 0)
                for u, v in uvs:
                    self.assertTrue(0.0 <= u <= 1.0 and 0.0 <= v <= 1.0)
                for tris in groups.values():
                    for tri in tris:
                        self.assertTrue(all(1 <= idx <= len(verts) for idx in tri))
                if fold_t == 0.0:
                    ys = {round(v[1], 6) for v in verts}
                    self.assertEqual(ys, {-0.25, 0.25})
                else:
                    y_span = max(v[1] for v in verts) - min(v[1] for v in verts)
                    self.assertGreater(y_span, 10.0)
                self.assertEqual(manifest["mesh_vertex_sha256"], compute_obj_vertex_sha256(obj_text))

    def test_reproducibility_and_tamper_detection(self):
        cp = product_blanks("diamond-box")[0]
        with tempfile.TemporaryDirectory() as tmp:
            a, b = Path(tmp) / "a" / "model.obj", Path(tmp) / "b" / "model.obj"
            ma = export_studio_obj(cp, a, fold_t=1.0)
            mb = export_studio_obj(cp, b, fold_t=1.0)
            self.assertEqual(ma["mesh_vertex_sha256"], mb["mesh_vertex_sha256"])
            self.assertEqual(ma["fold_mode"], "locked-seams-partial")
            self.assertEqual(ma["locked_hinges"], 8)
            self.assertTrue((a.parent / "studio_manifest.json").is_file())
            lines = a.read_text(encoding="utf-8").splitlines()
            for idx, line in enumerate(lines):
                if line.startswith("v "):
                    parts = line.split()
                    parts[1] = f"{float(parts[1]) + 0.01:.6f}"
                    lines[idx] = " ".join(parts)
                    break
            self.assertNotEqual(ma["mesh_vertex_sha256"], compute_obj_vertex_sha256("\n".join(lines)))

    def test_all_catalog_blanks_export_watertight_closed_shells(self):
        from origami_cad.product_registry import catalog_blanks
        with tempfile.TemporaryDirectory() as tmp:
            for entry in catalog_blanks():
                with self.subTest(slug=entry["slug"]):
                    obj_path = Path(tmp) / f"{entry['slug']}.obj"
                    manifest = export_studio_obj(entry["cp"], obj_path, fold_t=1.0)
                    _, _, groups = _parse_obj(obj_path.read_text(encoding="utf-8"))
                    directed = {}
                    for tris in groups.values():
                        for a, b, c in tris:
                            for u, v in ((a, b), (b, c), (c, a)):
                                directed[(u, v)] = directed.get((u, v), 0) + 1
                    self.assertTrue(all(directed.get((v, u), 0) == count for (u, v), count in directed.items()))
                    self.assertGreater(manifest["face_count"], 0)

    def test_holes_and_substrates_and_unavailable_handling(self):
        gable = generate_gable_handle_box()
        with tempfile.TemporaryDirectory() as tmp:
            for sub in SUBSTRATE_MATERIALS:
                obj_path = Path(tmp) / f"{sub}.obj"
                manifest = export_studio_obj(gable, obj_path, fold_t=1.0, substrate=sub, allowance_mode="neutral_axis_arc")
                self.assertEqual(manifest["substrate"], sub)
                self.assertEqual(manifest["allowance_mode"], "neutral_axis_arc")
                mtl_text = obj_path.with_suffix(".mtl").read_text(encoding="utf-8")
                for mat in ("Paper_Face_Print", "Paper_Back_Liner", "CutEdge_Board"):
                    self.assertIn(f"newmtl {mat}", mtl_text)

            for bad_cp in (generate_miura_ori_sleeve(), generate_deer_bird_base(200.0)):
                flat = export_studio_obj(bad_cp, Path(tmp) / f"{bad_cp.name}_flat.obj", fold_t=0.0)
                self.assertEqual(flat["fold_mode"], "unavailable")
                self.assertGreater(flat["vertex_count"], 0)
                with self.assertRaises(ValueError):
                    export_studio_obj(bad_cp, Path(tmp) / f"{bad_cp.name}_fold.obj", fold_t=1.0)

            with self.assertRaises(ValueError):
                export_studio_obj(gable, Path(tmp) / "bad_t.obj", fold_t=1.2)
            with self.assertRaises(ValueError):
                export_studio_obj(gable, Path(tmp) / "bad_sub.obj", substrate="titanium-foil")
            with self.assertRaises(ValueError):
                export_studio_obj(OrigamiCreasePattern("Empty"), Path(tmp) / "empty.obj", fold_t=0.0)


if __name__ == "__main__":
    unittest.main()
