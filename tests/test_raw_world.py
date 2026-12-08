import copy
import unittest
import faith
from scripts import raw_world

class RawWorldTests(unittest.TestCase):
    def test_real_snapshot_preserves_geo_and_links(self):
        data=faith.load()
        s=raw_world.snapshot(data)
        self.assertEqual(s,raw_world.snapshot(data))
        for row in s["records"]["temples"]:
            original=next(t for t in data["temples"] if t["id"]==row["id"])
            if row["geo"]:
                self.assertEqual(row["geo"]["latitude"],original["geo"]["latitude"])
                self.assertEqual(row["geo"]["longitude"],original["geo"]["longitude"])
            self.assertNotIn("contact",row)
        hall_ids={h["id"] for h in s["records"]["halls"]}
        for e in s["records"]["enshrinements"]:
            self.assertIn(e["hall_id"],hall_ids)
    def test_invalid_geo_and_rejected_records_not_plotted(self):
        data=copy.deepcopy(faith.load())
        data["temples"][0]["geo"]["latitude"]=999
        data["temples"][1]["status"]="rejected"
        s=raw_world.snapshot(data)
        rows={t["id"]:t for t in s["records"]["temples"]}
        self.assertIsNone(rows[data["temples"][0]["id"]]["geo"])
        self.assertNotIn(data["temples"][1]["id"],rows)
    def test_empty_snapshot_and_escape(self):
        data={k:[] for k in raw_world.REGISTRIES}
        data["temples"]=[dict(id="test_record",name="</script><script>BAD</script>",region="屏東",status="candidate",private_health="PRIVATE-SECRET")]
        output=raw_world.render(data,faith.ROOT)
        self.assertNotIn("</script><script>BAD",output)
        self.assertNotIn("PRIVATE-SECRET",output)
        self.assertIn("world-data",output)
    def test_site_assets_and_entry(self):
        from scripts import build_site
        files=build_site.build(faith.ROOT)
        for rel in ("index.html","explorer.js","explorer.css","vendor/three.module.min.js","vendor/three.core.min.js","vendor/OrbitControls.js","vendor/LICENSE.txt"):
            self.assertIn(raw_world.PREFIX+rel,files)
        self.assertIn("world/explorer/index.html",files["index.html"])
