import unittest
from contributions.github_activity import ROOT, SNAPSHOT, normalize, summarize, render, replace_block
import json


class GitHubActivityTests(unittest.TestCase):
    def test_counts_and_identity(self):
        source = [
            {"number": 1, "state": "closed", "merged_at": "date",
             "user": {"type": "User", "login": "alice", "id": 1}},
            {"number": 2, "state": "open", "merged_at": None,
             "user": {"type": "User", "login": "alice", "id": 1}},
            {"number": 3, "state": "closed", "merged_at": None,
             "user": {"type": "User", "login": "bob", "id": 2}},
            {"number": 4, "state": "open", "merged_at": None,
             "user": {"type": "Bot", "login": "robot", "id": 3}},
        ]
        snapshot = normalize(source, "2026-12-08")
        self.assertEqual(summarize(snapshot), [{"login": "alice", "merged": [1], "open": [2]}])
        self.assertIn("1 PR authors · 1 merged PRs · 1 open PRs", render(snapshot))
        self.assertIn("[@alice]", render(snapshot))

    def test_duplicate_rejected(self):
        row = {"number": 1, "login": "alice", "id": 1, "status": "open"}
        with self.assertRaises(ValueError):
            summarize({"as_of": "2026-12-08", "pulls": [row, row]})

    def test_snapshot_readme(self):
        original = (ROOT / "README.md").read_text(encoding="utf-8")
        snapshot = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
        self.assertEqual(original, replace_block(original, render(snapshot)))

    def test_no_activity(self):
        self.assertIn("0 merged PRs", render({"as_of": "2026-12-08", "pulls": []}))
