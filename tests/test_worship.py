import copy
import unittest

import faith


class WorshipTests(unittest.TestCase):
    def setUp(self):
        self.data = faith.load()
        # Synthetic fixtures only; never inserted into live registries.
        self.base = dict(status="proposed", sources=[], evidence_ids=[], reviewer=None)
        self.data["deities"].append(dict(self.base, id="test-deity", name="Test deity", intro=None, tradition=None))
        self.data["deity_aliases"].append(dict(self.base, id="test-alias", deity_id="test-deity", name="Test alias", locale=None))
        self.data["halls"].append(dict(self.base, id="test-hall", temple_id="taiwan-pingdong_pingdong-cifeng-gong", name="Test hall", floor=None))
        self.data["enshrinements"].append(dict(self.base, id="test-enshrinement", temple_id="taiwan-pingdong_pingdong-cifeng-gong", hall_id="test-hall", deity_id="test-deity", role=None))
        self.data["incense_burners"].append(dict(self.base, id="test-burner", temple_id="taiwan-pingdong_pingdong-cifeng-gong", hall_id="test-hall", name="Test burner", number=None))
        self.data["worship_flows"].append(dict(self.base, id="test-flow", temple_id="taiwan-pingdong_pingdong-cifeng-gong", name="Test flow",
            steps=[dict(order=1, hall_id="test-hall", enshrinement_ids=["test-enshrinement"],
                        incense_burner_ids=["test-burner"], instruction="Synthetic instruction")]))
        self.flow = self.data["worship_flows"][-1]

    def test_valid(self):
        self.assertEqual(faith.validate(self.data), [])

    def test_registry_required(self):
        del self.data["deities"]
        self.assertTrue(faith.validate(self.data))

    def test_unknown_deity(self):
        self.data["deity_aliases"][-1]["deity_id"] = "unknown"
        self.assertTrue(faith.validate(self.data))

    def test_cross_temple_hall(self):
        self.data["halls"][-1]["temple_id"] = "taiwan-pingdong_pingdong-yuhuang-gong"
        self.assertTrue(faith.validate(self.data))

    def test_cross_temple_burner(self):
        self.data["incense_burners"][-1]["temple_id"] = "taiwan-pingdong_pingdong-yuhuang-gong"
        self.assertTrue(faith.validate(self.data))

    def test_unknown_enshrinement(self):
        self.flow["steps"][0]["enshrinement_ids"] = ["unknown"]
        self.assertTrue(faith.validate(self.data))

    def test_bad_step_order(self):
        self.flow["steps"][0]["order"] = 2
        self.assertTrue(faith.validate(self.data))

    def test_duplicate_target(self):
        self.flow["steps"][0]["incense_burner_ids"] *= 2
        self.assertTrue(faith.validate(self.data))

    def test_malformed_target(self):
        self.flow["steps"][0]["enshrinement_ids"] = [{}]
        self.assertTrue(faith.validate(self.data))

    def test_verified_requires_review(self):
        self.flow["status"] = "verified"
        self.assertTrue(faith.validate(self.data))

    def test_verified_requires_verified_targets(self):
        self.flow.update(status="verified", reviewer="reviewer", sources=["https://example.org/?page=flow"])
        self.assertTrue(faith.validate(self.data))

    def test_verified_flow(self):
        for name in ("deities", "halls", "enshrinements", "incense_burners", "worship_flows"):
            self.data[name][-1].update(status="verified", reviewer="reviewer", sources=["https://example.org/?page=flow"])
        self.assertEqual(faith.validate(self.data), [])

    def test_empty_draft(self):
        self.flow["steps"] = []
        self.assertEqual(faith.validate(self.data), [])
        self.flow.update(status="verified", reviewer="reviewer", sources=["https://example.org/flow"])
        self.assertTrue(faith.validate(self.data))

    def test_unknown_evidence(self):
        self.flow["evidence_ids"] = ["unknown"]
        self.assertTrue(faith.validate(self.data))

    def test_observation_target(self):
        visit = self.data["visits"][0]
        visit.update(status="completed", actual_date=visit["planned_date"])
        self.data["media"].append(dict(id="test-media", visit_id=visit["id"], captured_date=visit["actual_date"],
            public_url="https://example.org/test.jpg", sha256="a"*64, bytes=1, mime_hint="image/jpeg",
            license="CC-BY-4.0", rights_confirmed=True, privacy_reviewed=True))
        self.data["observations"].append(dict(id="test-observation", evidence_ids=["test-media"], kind="transcription",
            text="Synthetic", method="Synthetic", status="proposed", reviewer=None, sources=[], uncertainty=None,
            targets=[dict(registry="halls", id="test-hall")]))
        self.assertEqual(faith.validate(self.data), [])
        self.data["observations"][-1]["targets"] = [dict(registry="temples", id="taiwan-pingdong_pingdong-yuhuang-gong")]
        self.assertTrue(faith.validate(self.data))
