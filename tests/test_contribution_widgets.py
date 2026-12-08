import unittest
import xml.etree.ElementTree as ET
from contributions.generate_widgets import ROOT, generate, overview, ranks

NS = "{http://www.w3.org/2000/svg}"


class WidgetTests(unittest.TestCase):
    def test_generated_assets_current_and_xml(self):
        files = generate()
        self.assertEqual(len(files), 4)
        for name, source in files.items():
            self.assertEqual(source, (ROOT / "contributions/widgets" / name).read_text(encoding="utf-8"))
            node = ET.fromstring(source)
            self.assertEqual(node.tag, NS + "svg")
            self.assertIsNotNone(node.find(NS + "title"))
            self.assertIsNotNone(node.find(NS + "desc"))
            self.assertNotIn("<script", source)
            self.assertNotIn("href=", source)

    def test_zero_state(self):
        self.assertIn("first contribution", overview({"as_of": "2026-12-08", "pulls": []}, {"points": 0}, "light"))
        self.assertIn("first to contribute", ranks({"ranks": []}, "dark"))

    def test_ranked_user_and_points(self):
        value = ranks({"ranks": [{"rank": 1, "alias": "fixture-user", "points": 30, "level": "Explorer"}]}, "light")
        self.assertIn("@fixture-user", value)
        self.assertIn("30 XP", value)

    def test_theme_difference(self):
        self.assertNotEqual(ranks({"ranks": []}, "light"), ranks({"ranks": []}, "dark"))

    def test_readme_embeds_all_variants(self):
        content = (ROOT / "README.md").read_text(encoding="utf-8")
        for name in generate():
            self.assertIn("contributions/widgets/" + name, content)
