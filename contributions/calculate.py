"""Deterministic, offline contribution points pilot. Standard library only."""
import argparse
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
START = "<!-- contribution-stats:start -->"
END = "<!-- contribution-stats:end -->"
HANDLE = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?")
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
REVIEW = re.compile(r"https://github\.com/metaverse-digital-creative/openclaw-faith/pull/[1-9][0-9]*#(?:issuecomment-|pullrequestreview-)[1-9][0-9]*")
AWARD = {"id", "type", "pr", "outcome", "alias", "opt_in", "policy",
         "category", "points", "reviewer", "review_ref", "reason"}
REVERSAL = {"id", "type", "target", "reviewer", "review_ref", "reason"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def identifier(value, pattern):
    return isinstance(value, str) and pattern.fullmatch(value) is not None


def calculate(events, policies):
    require(isinstance(events, list), "ledger must be a list")
    active = {}
    seen = set()
    reversed_ids = set()
    outcomes = set()
    for event in events:
        require(isinstance(event, dict), "invalid event")
        kind = event.get("type")
        require(kind in ("award", "reversal"), "invalid event type")
        require(set(event) == (AWARD if kind == "award" else REVERSAL),
                "unexpected or missing fields")
        eid = event["id"]
        require(identifier(eid, SLUG) and eid not in seen, "invalid or duplicate id")
        seen.add(eid)
        require(identifier(event["reviewer"], HANDLE), "invalid reviewer")
        require(identifier(event["review_ref"], REVIEW), "invalid public review reference")
        require(identifier(event["reason"], SLUG), "reason must be a public-safe code")
        if kind == "reversal":
            target = event["target"]
            require(isinstance(target, str) and target in active and target not in reversed_ids,
                    "reversal must target an active prior award")
            prior = active.pop(target)
            require(event["reviewer"].casefold() != prior["alias"].casefold(),
                    "self reversal not permitted")
            reversed_ids.add(target)
            outcomes.remove((prior["pr"], prior["outcome"]))
            continue
        require(identifier(event["alias"], HANDLE) and event["opt_in"] is True,
                "public attribution requires explicit opt-in")
        require(event["reviewer"].casefold() != event["alias"].casefold(), "self-review")
        require(type(event["pr"]) is int and event["pr"] > 0, "invalid PR")
        require(identifier(event["outcome"], SLUG), "invalid outcome")
        key = (event["pr"], event["outcome"])
        require(key not in outcomes, "duplicate active outcome")
        policy = policies.get(event["policy"]) if isinstance(event["policy"], str) else None
        require(policy is not None, "unknown policy")
        category = event["category"]
        require(isinstance(category, str) and category in policy["categories"], "unknown category")
        low, high = policy["categories"][category]
        points = event["points"]
        require(type(points) is int and low <= points <= high, "points outside policy")
        outcomes.add(key)
        active[eid] = event
    aliases = Counter()
    categories = Counter()
    for event in active.values():
        aliases[event["alias"].casefold()] += event["points"]
        categories[event["category"]] += event["points"]
    return {"points": sum(aliases.values()), "outcomes": len(active),
            "contributors": len(aliases), "categories": dict(sorted(categories.items()))}


def render(stats):
    return (
        f"{START}\n## Every contribution counts · 每一份貢獻都算數\n\n"
        "| ✨ Contribution points | 🤝 Accepted outcomes | 🌱 Opted-in contributors |\n"
        "| :---: | :---: | :---: |\n"
        f"| **{stats['points']}** | **{stats['outcomes']}** | **{stats['contributors']}** |\n\n"
        "An optional recognition experiment, not a ranking or a promise of rewards. "
        "[How points work](contributions/README.md) · "
        "[Help shape the experiment](https://github.com/metaverse-digital-creative/openclaw-faith/issues/7).\n"
        f"{END}"
    )


def load(root):
    policy = json.loads((root / "contributions/policies/v0.1.json").read_text(encoding="utf-8"))
    return json.loads((root / "contributions/ledger.json").read_text(encoding="utf-8")), {
        policy["version"]: policy
    }


def updated_readme(original, block):
    require(original.count(START) == 1 and original.count(END) == 1, "invalid README markers")
    left, sep, tail = original.partition(START)
    require(sep and END in tail, "invalid marker order")
    return left + block + tail.partition(END)[2]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail if generated README is stale")
    parser.add_argument("--write", action="store_true", help="regenerate README stats")
    args = parser.parse_args()
    if args.check and args.write:
        parser.error("choose --check or --write")
    stats = calculate(*load(ROOT))
    path = ROOT / "README.md"
    original = path.read_text(encoding="utf-8")
    updated = updated_readme(original, render(stats))
    if args.check and updated != original:
        parser.exit(1, "Contribution stats stale; run python contributions/calculate.py --write\n")
    if args.write:
        path.write_text(updated, encoding="utf-8")
    print(json.dumps(stats, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
