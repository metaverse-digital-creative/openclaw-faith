import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "contributions"))
from github_identity import verify_award, verify_ledger, verify_evidence, approval_body, preview, REPO, API_ROOT


def event(**kwargs):
    return dict({"type": "award", "pr": 12, "alias": "example-user",
                 "github_user_id": 101, "id": "award-one", "outcome": "example",
                 "reviewer": "trusted-reviewer", "review_ref": f"https://github.com/{REPO}/pull/12#issuecomment-456",
                 "points": 5, "policy": "0.1", "category": "correction", "opt_in": True,
                 "reason": "verified-correction"}, **kwargs)


def pull(**kwargs):
    return dict({"number": 12, "merged": True, "base": {"repo": {"full_name": REPO}},
                 "user": {"id": 101, "login": "Example-User", "type": "User"},
                 "head": {"sha": "a"*40}}, **kwargs)


def evidence(award=None, original=None, **kwargs):
    award = award or event()
    original = original or award
    return dict({"id": 456, "html_url": award["review_ref"],
                 "issue_url": f"{API_ROOT}/issues/12",
                 "user": {"id": 202, "login": "Trusted-Reviewer", "type": "User"},
                 "author_association": "MEMBER",
                 "body": approval_body(award, original)}, **kwargs)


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
        verify_ledger([event(), event()], fetch, lambda *args: evidence())
        self.assertEqual(calls, [12])

    def test_missing_review_fails(self):
        with self.assertRaises(ValueError):
            verify_ledger([event()], lambda n: pull(), lambda *args: None)

    def test_api_failure_fails_closed(self):
        def fail(*args):
            raise ValueError("GitHub evidence unavailable (404)")
        with self.assertRaisesRegex(ValueError, "404"):
            verify_ledger([event()], lambda n: pull(), fail)

    def test_wrong_reviewer_and_self_review(self):
        for user in ({"id": 303, "login": "forged-user", "type": "User"},
                     {"id": 101, "login": "trusted-reviewer", "type": "User"},
                     {"id": 202, "login": "trusted-reviewer", "type": "Bot"}):
            with self.subTest(user=user), self.assertRaises(ValueError):
                verify_evidence(event(), event(), pull(), evidence(user=user))

    def test_untrusted_association(self):
        with self.assertRaises(ValueError):
            verify_evidence(event(), event(), pull(), evidence(author_association="NONE"))

    def test_wrong_pr_or_comment_id(self):
        for invalid in (evidence(issue_url=f"{API_ROOT}/issues/13"),
                        evidence(id=457), evidence(html_url="https://github.com/other/repo"),
                        evidence(body="Looks good!")):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                verify_evidence(event(), event(), pull(), invalid)

    def test_cross_pr_reference_rejected(self):
        bad = event(review_ref=f"https://github.com/{REPO}/pull/13#issuecomment-456")
        with self.assertRaises(ValueError):
            verify_ledger([bad], lambda n: pull(), lambda *args: evidence(bad))

    def test_exact_award_fields_bound(self):
        for change in ({"points": 10}, {"category": "source"}, {"id": "another-award"},
                       {"policy": "0.2"}, {"outcome": "other"}, {"opt_in": False},
                       {"reason": "different-reason"}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                verify_evidence(event(**change), event(**change), pull(), evidence())

    def test_approved_review_and_stale_or_dismissed(self):
        a = event(review_ref=f"https://github.com/{REPO}/pull/12#pullrequestreview-456")
        good = evidence(a, pull_request_url=f"{API_ROOT}/pulls/12",
                        state="APPROVED", commit_id="a"*40)
        verify_evidence(a, a, pull(), good)
        for change in ({"state": "CHANGES_REQUESTED"}, {"state": "DISMISSED"},
                       {"state": "COMMENTED"}, {"commit_id": "b"*40},
                       {"pull_request_url": f"{API_ROOT}/pulls/13"}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                verify_evidence(a, a, pull(), dict(good, **change))

    def test_reversal_requires_own_evidence(self):
        a = event()
        reversal = {"type": "reversal", "id": "reverse-one", "target": a["id"],
                    "reviewer": "trusted-reviewer", "reason": "correction",
                    "review_ref": f"https://github.com/{REPO}/pull/12#issuecomment-457"}
        correct = evidence(reversal, a, id=457)
        verify_ledger([a, reversal], lambda n: pull(),
                      lambda n, kind, rid: evidence(a) if rid == 456 else correct)
        with self.assertRaises(ValueError):
            verify_ledger([a, reversal], lambda n: pull(), lambda *args: evidence(a))
        with self.assertRaises(ValueError):
            verify_evidence(reversal, a, pull(), dict(correct, body=approval_body(a, a)))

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
