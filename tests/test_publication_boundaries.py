import unittest
import faith
from scripts import generate_guides as guides


class PublicationBoundaryTests(unittest.TestCase):
    def setUp(self):
        self.data = faith.load()
        self.temple = self.data["temples"][0]

    def test_rejected_contact_redacted_all_languages(self):
        self.temple["contact"].update(status="rejected", address="PRIVATE-ADDRESS",
            phone="PRIVATE-PHONE", website="https://example.org/?token=PRIVATE-TOKEN",
            source="PRIVATE-SOURCE")
        self.assertEqual(faith.validate(self.data), [])
        for lang in faith.LANGUAGES:
            with self.subTest(lang=lang):
                text = guides.render_guide(self.data, self.temple, lang)
                for marker in ("PRIVATE-ADDRESS", "PRIVATE-PHONE", "PRIVATE-TOKEN", "PRIVATE-SOURCE"):
                    self.assertNotIn(marker, text)

    def test_token_url_not_rendered(self):
        self.temple["contact"]["website"] = "https://example.org/?token=PRIVATE-TOKEN"
        self.assertIsNone(guides.source_link(self.temple["contact"]["website"]))
        self.assertNotIn("PRIVATE-TOKEN", guides.render_guide(self.data, self.temple, "en"))
        self.assertEqual(guides.source_link("https://example.org/?id=123"), "<https://example.org/?id=123>")

    def test_verified_flow_uses_only_verified_translation_or_original(self):
        translation = dict(text="DRAFT-INSTRUCTION", status="proposed", reviewer=None, method="synthetic")
        step = dict(order=1, hall_id=None, enshrinement_ids=[], incense_burner_ids=[],
            instruction="ORIGINAL-INSTRUCTION", translations={"instruction":{"en":translation}})
        self.data["worship_flows"].append(dict(id="synthetic-verified-flow", temple_id=self.temple["id"],
            name="Synthetic route", status="verified", sources=["https://example.org/source"],
            evidence_ids=[], reviewer="synthetic reviewer", steps=[step]))
        self.assertEqual(faith.validate(self.data), [])
        text = guides.render_guide(self.data, self.temple, "en")
        self.assertNotIn("DRAFT-INSTRUCTION", text)
        self.assertIn("ORIGINAL-INSTRUCTION", text)
        translation.update(text="VERIFIED-INSTRUCTION", status="verified", reviewer="synthetic reviewer")
        self.assertEqual(faith.validate(self.data), [])
        self.assertIn("VERIFIED-INSTRUCTION", guides.render_guide(self.data, self.temple, "en"))

    def test_complete_hall_provenance(self):
        p = dict(status="proposed", sources=["https://example.org/hall-source"], evidence_ids=[], reviewer=None)
        ident = self.temple["id"]
        self.data["halls"].append(dict(id="synthetic-hall", temple_id=ident, name="Hall", floor="SYNTHETIC-2F", **p))
        self.data["deities"].append(dict(id="synthetic-deity", name="Figure", intro=None, tradition=None, **p))
        self.data["enshrinements"].append(dict(id="synthetic-enshrinement", temple_id=ident,
            hall_id="synthetic-hall", deity_id="synthetic-deity", role="SYNTHETIC-ROLE", **p))
        self.data["incense_burners"].append(dict(id="synthetic-burner", temple_id=ident,
            hall_id="synthetic-hall", name="Burner", number="SYNTHETIC-NUMBER", **p))
        self.assertEqual(faith.validate(self.data), [])
        for lang in faith.LANGUAGES:
            text = guides.render_guide(self.data, self.temple, lang)
            for marker in ("SYNTHETIC-2F", "SYNTHETIC-ROLE", "SYNTHETIC-NUMBER", "https://example.org/hall-source"):
                self.assertIn(marker, text)
