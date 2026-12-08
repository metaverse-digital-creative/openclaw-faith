import math
import unittest
import faith


class GeographyTests(unittest.TestCase):
    def test_seed(self):
        self.assertEqual(faith.validate(faith.load()), [])

    def test_same_point(self):
        self.assertEqual(faith.distance_km(22, 120, 22, 120), 0)

    def test_equator_degree(self):
        self.assertAlmostEqual(faith.distance_km(0, 0, 0, 1), 111.195, places=3)

    def test_antimeridian(self):
        self.assertAlmostEqual(faith.distance_km(0, 179, 0, -179), 222.390, places=3)

    def test_invalid_coordinates(self):
        for lat, lon in [(91, 0), (0, 181), (True, 0), (float("nan"), 0), (0, float("inf")), ("22", 120)]:
            with self.assertRaises(ValueError):
                faith.distance_km(lat, lon, 0, 0)

    def test_bad_crs(self):
        data = faith.load()
        data["temples"][0]["geo"]["crs"] = "EPSG:3857"
        self.assertTrue(faith.validate(data))

    def test_verified_needs_review(self):
        data = faith.load()
        data["temples"][0]["geo"]["status"] = "verified"
        self.assertTrue(faith.validate(data))

    def test_missing_source(self):
        data = faith.load()
        data["temples"][0]["geo"]["sources"] = []
        self.assertTrue(faith.validate(data))

    def test_draft_opt_in(self):
        data = faith.load()
        first, second = [t["id"] for t in data["temples"][:2]]
        with self.assertRaises(ValueError):
            faith.temple_distance(data, first, second)
        result = faith.temple_distance(data, first, second, True)
        self.assertAlmostEqual(result["distance_km"], 0.73, delta=0.1)
        self.assertEqual(result["coordinate_status"], ["proposed", "proposed"])

    def test_nearby_order_and_unknown(self):
        data = faith.load()
        geo = data["temples"][0]["geo"]
        result = faith.nearby(data, geo["latitude"], geo["longitude"], 5, True)
        rows = result["results"]
        self.assertEqual(rows[0]["id"], data["temples"][0]["id"])
        self.assertEqual(rows[0]["distance_km"], 0)
        self.assertEqual([r["distance_km"] for r in rows], sorted(r["distance_km"] for r in rows))
        self.assertEqual(set(result["skipped_ids"]), {t["id"] for t in data["temples"] if not t.get("geo") or t["geo"]["status"] == "rejected"})
        self.assertEqual(faith.nearby(data, geo["latitude"], geo["longitude"], 5)["results"], [])

    def test_radius_and_rejection(self):
        data = faith.load()
        g = data["temples"][0]["geo"]
        g["status"] = "rejected"
        self.assertIn(data["temples"][0]["id"], faith.nearby(data, g["latitude"], g["longitude"], 5, True)["skipped_ids"])
        with self.assertRaises(ValueError):
            faith.nearby(data, 22, 120, -1, True)
