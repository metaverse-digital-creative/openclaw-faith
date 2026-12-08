import unittest
import faith


class TranslationTests(unittest.TestCase):
    def setUp(self):
        self.data = faith.load()
        self.temple = self.data["temples"][0]

    def test_supported_languages(self):
        self.assertEqual(faith.LANGUAGES, ("zh-TW", "en", "ja"))
        self.assertEqual(faith.validate(self.data), [])

    def test_original(self):
        self.assertEqual(faith.localized(self.temple, "name"), (self.temple["name"], "zh-TW", "original"))

    def test_explicit_fallback(self):
        self.assertEqual(faith.localized(self.temple, "name", "en"), (self.temple["name"], "zh-TW", "fallback"))

    def test_draft_preview(self):
        self.assertEqual(faith.localized(self.temple, "name", "en", True)[1:], ("en", "proposed"))
        self.assertEqual(faith.localized(self.temple, "name", "ja", True)[1:], ("ja", "proposed"))

    def test_verified_review(self):
        entry = self.temple["translations"]["name"]["en"]
        entry["status"] = "verified"
        self.assertTrue(faith.validate(self.data))
        entry["reviewer"] = "synthetic-reviewer"
        self.assertEqual(faith.validate(self.data), [])
        self.assertEqual(faith.localized(self.temple, "name", "en")[1:], ("en", "verified"))

    def test_rejected_never_selected(self):
        self.temple["translations"]["name"]["en"]["status"] = "rejected"
        self.assertEqual(faith.localized(self.temple, "name", "en", True)[2], "fallback")

    def test_unsupported_language(self):
        self.temple["translations"]["name"]["fr"] = self.temple["translations"]["name"]["en"]
        self.assertTrue(faith.validate(self.data))

    def test_id_cannot_be_translated(self):
        self.temple["translations"]["id"] = self.temple["translations"]["name"]
        self.assertTrue(faith.validate(self.data))

    def test_source_language_translation_invalid(self):
        self.temple["translations"]["name"]["zh-TW"] = self.temple["translations"]["name"]["en"]
        self.assertTrue(faith.validate(self.data))

    def test_report(self):
        self.assertIn("Fieldwork status", faith.report(self.data, "en", True))
        self.assertIn("訪問記録", faith.report(self.data, "ja", True))
        self.assertIn("走訪進度", faith.report(self.data))
        self.assertIn("proposed", faith.report(self.data, "en", True))
        self.assertIn("fallback", faith.report(self.data, "en"))

    def test_step_translation(self):
        flow = dict(id="synthetic-flow", temple_id=self.temple["id"], name="測試", status="proposed",
                    sources=[], evidence_ids=[], reviewer=None, steps=[dict(order=1, hall_id=None,
                    enshrinement_ids=[], incense_burner_ids=[], instruction="測試",
                    translations={"instruction":{"ja":{"text":"テスト", "status":"proposed",
                    "method":"synthetic", "reviewer":None}}})])
        self.data["worship_flows"].append(flow)
        self.assertEqual(faith.validate(self.data), [])
        flow["steps"][0]["translations"]["instruction"]["ja"]["status"] = "verified"
        self.assertTrue(faith.validate(self.data))
