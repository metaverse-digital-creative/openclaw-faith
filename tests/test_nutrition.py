import copy
import json
import math
import unittest
from pathlib import Path

import nutrition

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "nutrition-v0.1.json"


class NutritionTests(unittest.TestCase):
    def setUp(self):
        self.records = json.loads(FIXTURE.read_text(encoding="utf-8"))
        self.row = self.records[0]

    def test_cylinder(self):
        self.assertAlmostEqual(nutrition.volume_ml({
            "shape": "cylinder", "radius_bottom_cm": 4,
            "radius_top_cm": 4, "height_cm": 4}), 64*math.pi)

    def test_frustum(self):
        self.assertAlmostEqual(nutrition.volume_ml({
            "shape": "frustum", "radius_bottom_cm": 2,
            "radius_top_cm": 4, "height_cm": 3}), 28*math.pi)

    def test_fractional_servings_and_leftovers(self):
        point = nutrition.evaluate(self.row)["totals"]["point"]
        self.assertAlmostEqual(point["consumed_mass_g"], 128*math.pi)
        self.assertAlmostEqual(point["energy_kcal"], 51.2*math.pi)
        self.assertAlmostEqual(point["protein_g"], 3.84*math.pi)

    def test_revision(self):
        out = nutrition.replay(self.records)
        self.assertEqual(len(out["history"]), 2)
        self.assertEqual(len(out["active"]), 1)
        self.assertEqual(out["active"][0]["revision_id"], "synthetic-rev-2")
        self.assertAlmostEqual(out["active"][0]["totals"]["point"]["energy_kcal"], 44.8*math.pi)
        self.assertNotEqual(out["history"][0]["input_sha256"], out["history"][1]["input_sha256"])

    def test_replay_deterministic(self):
        self.assertEqual(nutrition.canonical(nutrition.replay(self.records)),
                         nutrition.canonical(nutrition.replay(copy.deepcopy(self.records))))

    def test_unknown_scale(self):
        self.row["portions"][0]["scenarios"]["point"]["geometry"] = None
        self.assertIsNone(nutrition.evaluate(self.row)["totals"]["point"]["energy_kcal"])

    def test_unknown_density(self):
        self.row["portions"][0]["scenarios"]["point"]["density_g_ml"] = None
        self.assertIsNone(nutrition.evaluate(self.row)["totals"]["point"]["consumed_mass_g"])

    def test_unknown_nutrient(self):
        self.row["portions"][0]["scenarios"]["point"]["per_100g"]["sodium_mg"] = None
        self.assertIsNone(nutrition.evaluate(self.row)["totals"]["point"]["sodium_mg"])

    def test_zero_is_not_unknown(self):
        for s in self.row["portions"][0]["scenarios"].values():
            s["leftover_fraction"] = 1
        self.assertEqual(nutrition.evaluate(self.row)["totals"]["point"]["energy_kcal"], 0)

    def test_bad_geometry(self):
        for value in (-1, 0, float("inf"), True):
            with self.subTest(value=value):
                g = {"shape": "cylinder", "radius_bottom_cm": 4,
                     "radius_top_cm": 4, "height_cm": value}
                with self.assertRaises(ValueError):
                    nutrition.volume_ml(g)

    def test_inconsistent_cylinder(self):
        with self.assertRaises(ValueError):
            nutrition.volume_ml({"shape": "cylinder", "radius_bottom_cm": 4,
                                 "radius_top_cm": 5, "height_cm": 3})

    def test_unordered_bounds(self):
        self.row["portions"][0]["scenarios"]["lower"]["servings"] = 99
        with self.assertRaises(ValueError):
            nutrition.evaluate(self.row)

    def test_leftover_out_of_range(self):
        self.row["portions"][0]["scenarios"]["point"]["leftover_fraction"] = 1.1
        with self.assertRaises(ValueError):
            nutrition.evaluate(self.row)

    def test_duplicate_evidence(self):
        self.row["evidence_ids"].append(self.row["evidence_ids"][0])
        with self.assertRaises(ValueError):
            nutrition.evaluate(self.row)

    def test_duplicate_portion(self):
        self.row["portions"].append(copy.deepcopy(self.row["portions"][0]))
        with self.assertRaises(ValueError):
            nutrition.evaluate(self.row)

    def test_multiple_views_not_servings(self):
        before = nutrition.evaluate(self.row)["totals"]
        self.row["evidence_ids"].append("synthetic-view-3")
        self.assertEqual(before, nutrition.evaluate(self.row)["totals"])

    def test_forbidden_fields(self):
        for field in ("gps", "restaurant", "photo", "timestamp", "exif"):
            with self.subTest(field=field):
                row = copy.deepcopy(self.row)
                row[field] = "forbidden"
                with self.assertRaises(ValueError):
                    nutrition.evaluate(row)

    def test_nested_forbidden_field(self):
        self.row["portions"][0]["scenarios"]["point"]["geometry"]["gps"] = [1, 2]
        with self.assertRaises(ValueError):
            nutrition.evaluate(self.row)

    def test_invalid_food_state(self):
        self.row["portions"][0]["food_state"] = "unknown"
        with self.assertRaises(ValueError):
            nutrition.evaluate(self.row)

    def test_missing_field(self):
        del self.row["portions"][0]["scenarios"]["point"]["density_g_ml"]
        with self.assertRaises(ValueError):
            nutrition.evaluate(self.row)

    def test_bad_revision_chain(self):
        with self.assertRaises(ValueError):
            nutrition.replay(self.records[::-1])
        with self.assertRaises(ValueError):
            nutrition.replay([self.row, self.row])

    def test_no_real_identifier(self):
        self.row["observation_id"] = "personal-meal"
        with self.assertRaises(ValueError):
            nutrition.evaluate(self.row)
