import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "contributions"))
from github_identity import verify_award, verify_ledger, preview, REPO


def event(**kwargs):
    return dict({"type": "award", "pr": 12, "alias": "example-user",
                 "github_user_id": 101}, **kwargs)


def pull(**kwargs):
    return dict({"number": 12, "merged": True, "base": {"repo": {"full_name": REPO}},
                 "user": {"id": 101, "login": "Example-User", "type": "User"}}, **kwargs)


class GitHubIdentityTests(unittest.TestCase):
    def test_valid_author(self):
        verify_award(event(), pull())

    def test_unmerged(self):
        with self.assertRaises(ValueError):
            verify_award(event(), pull(merged=False))

    def test_wrong_id_or_name(self):
        for change in ({"github_user_id": 102}, {"alias": "different-user"}):
            with self.assertRaises(ValueError):
                verify_award(event(**change), pull())

    def test_bot(self):
        with self.assertRaises(ValueError):
            verify_award(event(), pull(user={"id": 101, "login": "example-user", "type": "Bot"}))

    def test_wrong_repo_or_number(self):
        for response in (pull(number=13), pull(base={"repo": {"full_name": "other/repo"}})):
            with self.assertRaises(ValueError):
                verify_award(event(), response)

    def test_cache(self):
        calls = []
        def fetch(number):
            calls.append(number)
            return pull()
        verify_ledger([event(), event(), {"type": "reversal"}], fetch)
        self.assertEqual(calls, [12])

    def test_preview_uses_pr_author_not_sender(self):
        result = preview({"pull_request": pull(), "sender": {"login": "maintainer"}},
                         {"ranks": []})
        self.assertIn("@Example-User", result)
        self.assertNotIn("maintainer", result)
        self.assertIn("does not award points", result)

    def test_preview_existing_rank(self):
        result = preview({"pull_request": pull()},
                         {"ranks": [{"alias": "example-user", "rank": 1,
                                     "points": 30, "level": "Explorer"}]})
        self.assertIn("#1 · 30 XP · Explorer", result)

    def test_no_pr(self):
        self.assertIn("No pull request", preview({}, {}))
