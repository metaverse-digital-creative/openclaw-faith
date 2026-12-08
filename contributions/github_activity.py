"""Public GitHub PR activity, separate from consent-based contribution XP."""
import argparse
import json
import os
import re
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = "metaverse-digital-creative/openclaw-faith"
START = "<!-- github-activity:start -->"
END = "<!-- github-activity:end -->"
SNAPSHOT = ROOT / "contributions/github-activity.json"
HANDLE = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def normalize(pulls, as_of):
    rows = []
    for pull in pulls:
        user = pull.get("user") or {}
        if user.get("type") != "User":
            continue
        rows.append({"number": pull["number"], "login": user["login"], "id": user["id"],
                     "status": "merged" if pull.get("merged_at") else
                     "open" if pull["state"] == "open" else "closed"})
    return {"as_of": as_of, "pulls": sorted(rows, key=lambda row: row["number"])}


def summarize(snapshot):
    require(set(snapshot) == {"as_of", "pulls"}, "unexpected snapshot fields")
    require(re.fullmatch(r"\d{4}-\d{2}-\d{2}", snapshot["as_of"]), "invalid snapshot date")
    users = {}
    numbers = set()
    for row in snapshot["pulls"]:
        require(set(row) == {"number", "login", "id", "status"}, "unexpected PR fields")
        number, login, uid, status = (row[k] for k in ("number", "login", "id", "status"))
        require(type(number) is int and number > 0 and number not in numbers, "invalid or duplicate PR")
        require(type(uid) is int and uid > 0 and isinstance(login, str)
                and HANDLE.fullmatch(login), "invalid GitHub identity")
        require(status in ("merged", "open", "closed"), "invalid PR status")
        numbers.add(number)
        user = users.setdefault(uid, {"login": login, "merged": [], "open": []})
        require(user["login"].casefold() == login.casefold(), "inconsistent GitHub login")
        if status in ("merged", "open"):
            user[status].append(number)
    return sorted((u for u in users.values() if u["merged"] or u["open"]),
                  key=lambda u: (-len(u["merged"]), -len(u["open"]), u["login"].casefold()))


def render(snapshot):
    rows = summarize(snapshot)
    merged = sum(len(row["merged"]) for row in rows)
    opened = sum(len(row["open"]) for row in rows)
    lines = [START, "### GitHub activity · 真實貢獻紀錄", "",
             f"**{len(rows)} PR authors · {merged} merged PRs · {opened} open PRs**",
             "", "| GitHub contributor | Merged PRs | Open PRs |", "| --- | ---: | ---: |"]
    for row in rows:
        login = row["login"]
        lines.append(f"| [@{login}](https://github.com/{login}) | {len(row['merged'])} | {len(row['open'])} |")
    if not rows:
        lines.append("| No public human-authored PRs yet | 0 | 0 |")
    lines.extend(["", f"Public GitHub activity snapshot: {snapshot['as_of']} UTC. "
                  "PR counts are not XP, quality scores, or opt-in rank membership. "
                  "[Source: GitHub pull requests](https://github.com/" + REPO + "/pulls?q=is%3Apr).",
                  "", END])
    return "\n".join(lines)


def replace_block(text, block):
    require(text.count(START) == 1 and text.count(END) == 1, "invalid activity markers")
    before, _, rest = text.partition(START)
    require(END in rest, "invalid activity marker order")
    return before + block + rest.partition(END)[2]


def fetch_snapshot():
    headers = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}
    token = os.getenv("GH_TOKEN")
    if token:
        headers["Authorization"] = "Bearer " + token
    pulls = []
    for page in range(1, 1001):
        url = f"https://api.github.com/repos/{REPO}/pulls?state=all&per_page=100&page={page}"
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=20) as response:
            batch = json.load(response)
        require(isinstance(batch, list), "invalid GitHub response")
        pulls.extend(batch)
        if len(batch) < 100:
            return normalize(pulls, datetime.now(timezone.utc).date().isoformat())
    raise ValueError("pagination limit reached; no partial snapshot published")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--refresh", action="store_true")
    mode.add_argument("--summary", type=Path)
    args = parser.parse_args()
    readme = ROOT / "README.md"
    if args.summary:
        snapshot = fetch_snapshot()
        with args.summary.open("a", encoding="utf-8") as stream:
            stream.write("\n## Live public GitHub activity (not XP)\n\n" + render(snapshot) + "\n")
        return
    snapshot = fetch_snapshot() if args.refresh else json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    old = readme.read_text(encoding="utf-8")
    updated = replace_block(old, render(snapshot))
    if args.check:
        require(updated == old, "activity README stale; regenerate snapshot")
    else:
        SNAPSHOT.write_text(json.dumps(snapshot, indent=2) + "\n", encoding="utf-8")
        readme.write_text(updated, encoding="utf-8")


if __name__ == "__main__":
    main()
