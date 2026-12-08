import copy
import hashlib
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
import faith


class RegistryTests(unittest.TestCase):
    def setUp(self):
        self.data = faith.load()
        self.visit = self.data["visits"][0]
        self.visit.update(status="completed", actual_date=self.visit["planned_date"])
        self.media = {"id": "media-test", "visit_id": self.visit["id"],
                      "captured_date": self.visit["actual_date"], "public_url": "https://example.org/photo.jpg",
                      "sha256": "a" * 64, "bytes": 12, "mime_hint": "image/jpeg", "license": "CC-BY-4.0",
                      "rights_confirmed": True, "privacy_reviewed": True}
        self.obs = {"id": "obs-test", "evidence_ids": ["media-test"], "kind": "transcription",
                    "text": "synthetic test", "method": "synthetic", "status": "proposed",
                    "reviewer": None, "sources": [], "uncertainty": "synthetic"}

    def test_seed(self):
        self.assertEqual(faith.validate(faith.load()), [])

    def test_valid_evidence(self):
        self.data["media"].append(self.media)
        self.data["observations"].append(self.obs)
        self.assertEqual(faith.validate(self.data), [])

    def test_unapproved_media(self):
        self.media["privacy_reviewed"] = False
        self.data["media"].append(self.media)
        self.assertTrue(faith.validate(self.data))

    def test_no_completed_visit(self):
        self.visit.update(status="planned", actual_date=None)
        self.data["media"].append(self.media)
        self.assertTrue(faith.validate(self.data))

    def test_missing_evidence(self):
        self.data["observations"].append(self.obs)
        self.assertTrue(faith.validate(self.data))

    def test_verified_requires_reviewer(self):
        self.data["media"].append(self.media)
        self.obs["status"] = "verified"
        self.data["observations"].append(self.obs)
        self.assertTrue(faith.validate(self.data))

    def test_history_requires_sources(self):
        self.data["media"].append(self.media)
        self.obs.update(status="verified", reviewer="consenting-reviewer", kind="historical_claim")
        self.data["observations"].append(self.obs)
        self.assertTrue(faith.validate(self.data))

    def test_duplicate(self):
        self.data["temples"].append(copy.deepcopy(self.data["temples"][0]))
        self.assertTrue(faith.validate(self.data))

    def test_public_url(self):
        for url in ["http://example.org/x", "https://u:p@example.org/x", "https://example.org/x?token=secret", "https://example.org/x#token", None]:
            self.assertFalse(faith.public_url(url))
        self.assertTrue(faith.public_url("https://example.org/x"))

    def test_hash_and_link(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "synthetic.jpg"
            path.write_bytes(b"synthetic fixture, not a real photograph")
            meta = faith.inspect_file(path)
            self.assertEqual(meta["sha256"], hashlib.sha256(path.read_bytes()).hexdigest())
            args = SimpleNamespace(path=path, id="media-test", visit_id=self.visit["id"], captured_date=self.visit["actual_date"],
                                   url="https://example.org/synthetic.jpg", license="CC-BY-4.0", rights_confirmed=True, privacy_reviewed=True)
            updated = faith.link_media(self.data, args)
            self.assertEqual(updated["media"][-1]["sha256"], meta["sha256"])
            self.assertEqual(faith.validate(updated), [])
            args.rights_confirmed = False
            with self.assertRaises(ValueError):
                faith.link_media(self.data, args)

    def test_report(self):
        self.assertIn("屏東慈鳳宮", faith.report(self.data))
