import unittest
import faith


class YongheContributionTests(unittest.TestCase):
    def test_yonghe_proposed_route(self):
        data = faith.load()
        ident = "china-beijing_yonghe-gong"
        self.assertEqual(faith.validate(data), [])
        temple = next(t for t in data["temples"] if t["id"] == ident)
        self.assertIsNone(temple["geo"])
        flow = next(w for w in data["worship_flows"] if w["temple_id"] == ident)
        self.assertEqual(flow["status"], "proposed")
        self.assertEqual(len(flow["steps"]), 7)
        self.assertIsNone(flow["steps"][0]["hall_id"])
        self.assertNotIn(ident + "-shilun-dian", [s["hall_id"] for s in flow["steps"]])
        self.assertTrue(all(not s["incense_burner_ids"] for s in flow["steps"]))
        self.assertTrue(all(s["translations"]["instruction"]["ja"]["status"] == "proposed" for s in flow["steps"]))

    def test_yongyou_central_figure(self):
        data = faith.load()
        rows = [r for r in data["enshrinements"] if r["hall_id"] == "china-beijing_yonghe-gong-yongyou-dian"]
        self.assertEqual([r["deity_id"] for r in rows if r["role"] == "中央"], ["wuliangshou-fo"])
