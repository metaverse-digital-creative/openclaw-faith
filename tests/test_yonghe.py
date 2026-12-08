import unittest
import faith


class YongheContributionTests(unittest.TestCase):
    def test_yonghe_references_and_order(self):
        data = faith.load()
        ident = "china-beijing_yonghe-gong"
        self.assertEqual(faith.validate(data), [])
        self.assertIn(ident, {t["id"] for t in data["temples"]})
        halls = {h["id"]: h for h in data["halls"]}
        for flow in data["worship_flows"]:
            if flow["temple_id"] != ident:
                continue
            self.assertEqual([s["order"] for s in flow["steps"]],
                             list(range(1, len(flow["steps"]) + 1)))
            for step in flow["steps"]:
                if step["hall_id"] is not None:
                    self.assertEqual(halls[step["hall_id"]]["temple_id"], ident)

    def test_yonghe_enshrinements_use_local_halls(self):
        data = faith.load()
        ident = "china-beijing_yonghe-gong"
        local_halls = {h["id"] for h in data["halls"] if h["temple_id"] == ident}
        deities = {d["id"] for d in data["deities"]}
        for row in data["enshrinements"]:
            if row["temple_id"] == ident:
                self.assertIn(row["hall_id"], local_halls)
                self.assertIn(row["deity_id"], deities)
