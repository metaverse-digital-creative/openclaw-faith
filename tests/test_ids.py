import unittest
import faith


class IdentifierTests(unittest.TestCase):
    def test_canonical_ids(self):
        data = faith.load()
        self.assertEqual(faith.validate(data), [])
        for row in data["temples"]:
            self.assertEqual(row["id"], row["location_slug"] + "_" + row["name_pinyin"])

    def test_full_name_preserved(self):
        row = next(t for t in faith.load()["temples"] if t["name"] == "屏東慈鳳宮")
        self.assertEqual(row["id"], "taiwan-pingdong_pingdong-cifeng-gong")

    def test_reject_mismatched_slug(self):
        data = faith.load()
        data["temples"][0]["name_pinyin"] = "cifeng"
        self.assertTrue(any("temple id must equal" in err for err in faith.validate(data)))

    def test_reject_old_reference(self):
        data = faith.load()
        data["visits"][0]["temple_id"] = "pt-cifeng"
        self.assertTrue(any("unknown temple" in err for err in faith.validate(data)))

    def test_reject_invalid_location(self):
        data = faith.load()
        data["temples"][0]["location_slug"] = "Taiwan_Pingtung"
        self.assertTrue(faith.validate(data))

    def test_visit_links(self):
        data = faith.load()
        ids = {row["id"] for row in data["temples"]}
        for visit in data["visits"]:
            self.assertIn(visit["temple_id"], ids)
            self.assertEqual(visit["id"], f"visit-{visit['planned_date']}-{visit['temple_id']}")
