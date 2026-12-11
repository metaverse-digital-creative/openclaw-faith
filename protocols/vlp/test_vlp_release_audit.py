import unittest

from vlp_release_audit import audit, canonical, sha


def row(day="2026-01-01", mean="70"):
    return dict(date=day, metric="synthetic.weight", unit="kg",
                sample_count=1, min=mean, max=mean, mean=mean, sample_sum=mean)


def release(rows):
    data = b"".join(canonical(r) for r in rows)
    manifest = canonical({"schema": "justwaynebeing.health.daily.v1",
                          "files": {"daily.jsonl": sha(data)},
                          "row_count": len(rows)})
    return manifest, data, sha(manifest)


class TestAudit(unittest.TestCase):
    def setUp(self):
        self.rows = [row(), row("2026-01-02")]
        self.manifest, self.data, self.anchor = release(self.rows)

    def check(self, rows):
        return audit(self.manifest, self.data, canonical(rows), self.anchor)

    def test_valid_and_reordered(self):
        self.assertEqual(self.check(self.rows), 2)
        self.assertEqual(self.check(self.rows[::-1]), 2)

    def test_changed_value_and_type(self):
        for changed in [row(mean="71"), dict(row(), sample_count=True)]:
            with self.assertRaises(ValueError):
                self.check([changed, self.rows[1]])

    def test_missing_extra_duplicate(self):
        for rows in [self.rows[:1], self.rows + [row("2026-01-03")],
                     self.rows + [self.rows[0]]]:
            with self.assertRaises(ValueError):
                self.check(rows)

    def test_unexpected_fields(self):
        with self.assertRaises(ValueError):
            self.check([dict(row(), gps="synthetic"), self.rows[1]])

    def test_changed_data_even_if_rehashed(self):
        changed = [row(mean="71"), self.rows[1]]
        manifest, data, _ = release(changed)
        with self.assertRaises(ValueError):
            audit(manifest, data, canonical(changed), self.anchor)

    def test_changed_daily_bytes(self):
        with self.assertRaises(ValueError):
            audit(self.manifest, self.data + b"\n", canonical(self.rows), self.anchor)

    def test_invalid_anchor(self):
        with self.assertRaises(ValueError):
            audit(self.manifest, self.data, canonical(self.rows), "")

    def test_duplicate_json_key(self):
        with self.assertRaises(ValueError):
            audit(self.manifest, self.data, b'[{"date":"x","date":"y"}]', self.anchor)

    def test_duplicate_anchored_rows(self):
        manifest, data, anchor = release([row(), row()])
        with self.assertRaises(ValueError):
            audit(manifest, data, canonical([row(), row()]), anchor)


if __name__ == "__main__":
    unittest.main()
