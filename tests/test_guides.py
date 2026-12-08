import tempfile
import unittest
from pathlib import Path

import faith
from scripts import generate_guides as guides


class GuideTests(unittest.TestCase):
    def setUp(self):
        self.data = faith.load()

    def test_one_per_language(self):
        files = guides.expected_files(self.data)
        self.assertEqual(len(files), 1 + len(self.data["temples"]) * 3)
        for temple in self.data["temples"]:
            for filename in guides.FILES.values():
                self.assertIn(Path(temple["id"]) / filename, files)

    def test_deterministic(self):
        first = guides.expected_files(self.data)
        self.data["temples"].reverse()
        self.assertEqual(first, guides.expected_files(self.data))

    def test_draft_and_fallback_visible(self):
        temple = self.data["temples"][0]
        text = guides.render_guide(self.data, temple, "en")
        self.assertIn("Draft translation", text)
        self.assertIn("Original-language fallback", text)
        self.assertIn("not current worship instructions", text)

    def test_missing_and_stale_and_unexpected(self):
        with tempfile.TemporaryDirectory() as root:
            target = Path(root)
            self.assertTrue(guides.sync_guides(self.data, target, check=True))
            self.assertEqual(guides.sync_guides(self.data, target), [])
            self.assertEqual(guides.sync_guides(self.data, target, check=True), [])
            p = target / self.data["temples"][0]["id"] / "README.md"
            p.write_text("manual edit", encoding="utf-8")
            self.assertTrue(any("stale" in e for e in guides.sync_guides(self.data, target, check=True)))
            self.assertEqual(p.read_text(encoding="utf-8"), "manual edit")
            guides.sync_guides(self.data, target)
            (target / "obsolete.md").write_text("old", encoding="utf-8")
            self.assertTrue(any("unexpected" in e for e in guides.sync_guides(self.data, target, check=True)))

    def test_data_change_causes_drift(self):
        with tempfile.TemporaryDirectory() as root:
            guides.sync_guides(self.data, root)
            self.data["temples"][0]["research_topic"] = "Synthetic topic"
            self.assertTrue(guides.sync_guides(self.data, root, check=True))

    def test_proposed_flow_not_actionable(self):
        t = self.data["temples"][0]
        self.data["worship_flows"].append(dict(id="synthetic-flow", temple_id=t["id"], name="Synthetic flow",
            status="proposed", sources=[], evidence_ids=[], reviewer=None, steps=[dict(order=1, hall_id=None,
            enshrinement_ids=[], incense_burner_ids=[], instruction="Synthetic instruction")]))
        text = guides.render_guide(self.data, t, "en")
        self.assertIn("research only", text)
        self.assertNotIn("Synthetic instruction", text)

    def test_escaping(self):
        result = guides.esc("<script>**[x]**")
        self.assertIn("&lt;script&gt;", result)
        self.assertNotIn("<script>", result)

    def test_checked_in_guides(self):
        self.assertEqual(guides.sync_guides(self.data, faith.ROOT / "guides", check=True), [])
