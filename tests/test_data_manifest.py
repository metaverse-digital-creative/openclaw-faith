import json
import shutil
import tempfile
import unittest
from pathlib import Path

import faith
from scripts import inventory_data


class DataManifestTests(unittest.TestCase):
    def test_inventory_matches_canonical_registries_and_is_deterministic(self):
        result = inventory_data.inventory(faith.ROOT)
        self.assertEqual(result, inventory_data.inventory(faith.ROOT))
        self.assertEqual([r["name"] for r in result["registries"]], list(faith.NAMES))
        for r in result["registries"]:
            self.assertEqual(r["count"], len(faith.load()[r["name"]]))
            self.assertEqual(sum(r["statuses"].values()), r["count"])
            self.assertRegex(r["sha256"], r"^[a-f0-9]{64}$")
            self.assertEqual(set(r), {"name", "path", "count", "statuses", "sha256"})

    def copy_fixture(self, root):
        for name in ("data", "docs", "prompts"):
            shutil.copytree(faith.ROOT / name, root / name)
        for name in ("faith.py", "data-manifest.json"):
            shutil.copyfile(faith.ROOT / name, root / name)

    def test_wrong_registry_path_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.copy_fixture(root)
            path = root / "data-manifest.json"
            manifest = json.loads(path.read_text())
            manifest["registries"][0]["path"] = "../private.json"
            path.write_text(json.dumps(manifest))
            with self.assertRaisesRegex(ValueError, "invalid registry path"):
                inventory_data.inventory(root)

    def test_unknown_reference_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.copy_fixture(root)
            path = root / "data/halls.json"
            rows = json.loads(path.read_text())
            rows[0]["temple_id"] = "missing_temple"
            path.write_text(json.dumps(rows))
            with self.assertRaisesRegex(ValueError, "canonical validation failed"):
                inventory_data.inventory(root)

    def test_manifest_missing_registry_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.copy_fixture(root)
            path = root / "data-manifest.json"
            manifest = json.loads(path.read_text())
            manifest["registries"].pop()
            path.write_text(json.dumps(manifest))
            with self.assertRaisesRegex(ValueError, "registry list"):
                inventory_data.inventory(root)
