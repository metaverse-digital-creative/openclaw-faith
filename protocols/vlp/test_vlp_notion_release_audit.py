import copy
import unittest
from decimal import InvalidOperation
from pathlib import Path

from vlp_release_audit import load
from vlp_notion_projection import verify_fixture

FIXTURES = Path(__file__).parent / "fixtures"


class TestNotionProjection(unittest.TestCase):
    def setUp(self):
        self.fixture = load((FIXTURES / "notion-synthetic-revisions.json").read_bytes())
        self.rows = load((FIXTURES / "notion-synthetic-readback.json").read_bytes())

    def test_live_synthetic_readback(self):
        self.assertEqual(verify_fixture(self.fixture, self.rows), 2)
        self.assertEqual(verify_fixture(self.fixture, self.rows[::-1]), 2)

    def test_numeric_display_edit(self):
        self.rows[0]["Value"] = 71
        with self.assertRaises(ValueError):
            verify_fixture(self.fixture, self.rows)

    def test_exact_mean_edit(self):
        self.rows[0]["Mean (exact)"] = "71"
        self.rows[0]["Value"] = 71
        with self.assertRaises(ValueError):
            verify_fixture(self.fixture, self.rows)

    def test_payload_and_hash_replacement(self):
        for key in ("Value", "Min (exact)", "Max (exact)", "Mean (exact)",
                    "Sample sum (exact)", "SHA-256", "Manifest SHA-256"):
            self.rows[0][key] = self.rows[1][key]
        with self.assertRaises(ValueError):
            verify_fixture(self.fixture, self.rows)

    def test_missing_duplicate_unexpected(self):
        extra = dict(self.rows[0], Revision=3)
        for rows in (self.rows[:1], self.rows + self.rows[:1], self.rows + [extra]):
            with self.assertRaises(ValueError):
                verify_fixture(self.fixture, rows)

    def test_broken_previous_row_hash(self):
        self.rows[1]["Previous SHA-256"] = "0" * 64
        with self.assertRaises(ValueError):
            verify_fixture(self.fixture, self.rows)

    def test_missing_exact_field(self):
        del self.rows[0]["Mean (exact)"]
        with self.assertRaises(KeyError):
            verify_fixture(self.fixture, self.rows)

    def test_reject_non_synthetic(self):
        self.rows[0]["Evidence type"] = "Measured"
        with self.assertRaises(ValueError):
            verify_fixture(self.fixture, self.rows)

    def test_reject_nonfinite_and_nonexact(self):
        for value in ("NaN", 70.125):
            rows = copy.deepcopy(self.rows)
            rows[0]["Mean (exact)"] = value
            with self.assertRaises((ValueError, InvalidOperation)):
                verify_fixture(self.fixture, rows)

    def test_reject_datetime(self):
        self.rows[0]["date:Date:is_datetime"] = 1
        with self.assertRaises(ValueError):
            verify_fixture(self.fixture, self.rows)

    def test_changed_fixture_hash(self):
        self.fixture["releases"][0]["manifest_sha256"] = "0" * 64
        with self.assertRaises(ValueError):
            verify_fixture(self.fixture, self.rows)


if __name__ == "__main__":
    unittest.main()
