import copy
import unittest
from contributions.calculate import ROOT, calculate, load, render, updated_readme

POLICY = {"0.1": {"categories": {"correction": [5, 5], "tooling": [30, 50]}}}


def award(**overrides):
    event = {"id": "award-one", "type": "award", "pr": 123, "outcome": "test-fixture",
             "alias": "example-user", "github_user_id": 101, "opt_in": True, "policy": "0.1",
             "category": "correction", "points": 5, "reviewer": "example-reviewer",
             "review_ref": "https://github.com/metaverse-digital-creative/openclaw-faith/pull/123#issuecomment-123",
             "reason": "verified-correction"}
    event.update(overrides)
    return event


class ContributionTests(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(calculate([], POLICY), {"points": 0, "outcomes": 0,
                                                "contributors": 0, "categories": {}})

    def test_award(self):
        self.assertEqual(calculate([award()], POLICY)["points"], 5)

    def test_casefold_contributors(self):
        self.assertEqual(calculate([award(), award(id="award-two", outcome="other",
                                                   alias="EXAMPLE-USER")], POLICY)["contributors"], 1)

    def test_duplicate_outcome(self):
        with self.assertRaises(ValueError):
            calculate([award(), award(id="award-two")], POLICY)

    def test_duplicate_id(self):
        with self.assertRaises(ValueError):
            calculate([award(), award(outcome="different")], POLICY)

    def test_opt_in(self):
        with self.assertRaises(ValueError):
            calculate([award(opt_in=False)], POLICY)

    def test_self_review(self):
        with self.assertRaises(ValueError):
            calculate([award(reviewer="EXAMPLE-USER")], POLICY)

    def test_invalid_points(self):
        for value in (-1, 6, True, 5.0):
            with self.subTest(value=value), self.assertRaises(ValueError):
                calculate([award(points=value)], POLICY)

    def test_range(self):
        self.assertEqual(calculate([award(category="tooling", points=40)], POLICY)["points"], 40)

    def test_unknown_policy(self):
        with self.assertRaises(ValueError):
            calculate([award(policy="0.2")], POLICY)

    def test_private_fields_and_links_rejected(self):
        for event in (award(private_url="https://drive.google.com/example"),
                      award(review_ref="https://drive.google.com/example"),
                      award(alias="name@example.com")):
            with self.assertRaises(ValueError):
                calculate([event], POLICY)

    def test_reversal_and_reaward(self):
        undo = {"id": "reverse-one", "type": "reversal", "target": "award-one",
                "reviewer": "example-reviewer", "review_ref": award()["review_ref"],
                "reason": "correction"}
        self.assertEqual(calculate([award(), undo], POLICY)["points"], 0)
        self.assertEqual(calculate([award(), undo, award(id="award-two")], POLICY)["points"], 5)
        with self.assertRaises(ValueError):
            calculate([award(), undo, dict(undo, id="reverse-two")], POLICY)

    def test_deterministic(self):
        events = [award(), award(id="award-two", outcome="other")]
        self.assertEqual(calculate(events, POLICY), calculate(list(reversed(events)), POLICY))

    def test_rank_opt_in_and_ties(self):
        policy = {"tiers": [{"minimum": 0, "label": "Seed"},
                            {"minimum": 10, "label": "Explorer"}]}
        events = [award(), award(id="two", outcome="two", alias="other-user", github_user_id=102),
                  award(id="three", outcome="three", alias="hidden-user", github_user_id=103)]
        rows = calculate(events, POLICY, ["other-user", "example-user"], policy)["ranks"]
        self.assertEqual([(r["rank"], r["alias"], r["level"]) for r in rows],
                         [(1, "example-user", "Seed"), (1, "other-user", "Seed")])

    def test_rank_threshold_and_zero(self):
        policy = {"tiers": [{"minimum": 0, "label": "Seed"},
                            {"minimum": 30, "label": "Explorer"}]}
        rows = calculate([award(category="tooling", points=30)], POLICY,
                         ["example-user", "zero-user"], policy)["ranks"]
        self.assertEqual(rows, [{"rank": 1, "alias": "example-user",
                                 "points": 30, "level": "Explorer"}])

    def test_rank_duplicate_opt_in(self):
        policy = {"tiers": [{"minimum": 0, "label": "Seed"}]}
        with self.assertRaises(ValueError):
            calculate([award()], POLICY, ["example-user", "EXAMPLE-USER"], policy)

    def test_rank_removal(self):
        policy = {"tiers": [{"minimum": 0, "label": "Seed"}]}
        self.assertEqual(calculate([award()], POLICY, [], policy)["ranks"], [])

    def test_generated_readme_is_current(self):
        original = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertEqual(original, updated_readme(original, render(calculate(*load(ROOT)))))


if __name__ == "__main__":
    unittest.main()
