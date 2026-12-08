"""Read-only GitHub PR attribution and Actions preview; no awards or writes to GitHub."""
import argparse
import json
import os
import urllib.request
from pathlib import Path

from calculate import ROOT, calculate, load, require, identifier, HANDLE

REPO = "metaverse-digital-creative/openclaw-faith"


def verify_award(event, pull):
    user = pull.get("user") or {}
    require(pull.get("merged") is True, "credited PR must be merged")
    require(pull.get("number") == event["pr"], "PR number mismatch")
    require((pull.get("base") or {}).get("repo", {}).get("full_name", "").casefold()
            == REPO.casefold(), "PR targets another repository")
    require(user.get("type") == "User" and user.get("id") == event["github_user_id"],
            "GitHub PR author ID mismatch or bot")
    login = user.get("login")
    require(identifier(login, HANDLE) and login.casefold() == event["alias"].casefold(),
            "GitHub PR author login mismatch; review a username migration")


def verify_ledger(events, fetch_pull):
    cache = {}
    for event in events:
        if event["type"] != "award":
            continue
        number = event["pr"]
        if number not in cache:
            cache[number] = fetch_pull(number)
        verify_award(event, cache[number])


def preview(event, stats):
    pull = event.get("pull_request")
    if not pull:
        return "No pull request in this event; no new points awarded.\n"
    author = pull.get("user") or {}
    login = author.get("login")
    if author.get("type") != "User" or not identifier(login, HANDLE):
        return "No eligible human GitHub PR author; no new points awarded.\n"
    row = next((r for r in stats.get("ranks", [])
                if r["alias"] == login.casefold()), None)
    result = f"PR author: [@{login}](https://github.com/{login})\n\n"
    result += (f"Proposed ledger rank: **#{row['rank']} · {row['points']} XP · {row['level']}**\n"
               if row else "No public rank in the proposed ledger (opt-in and accepted points required).\n")
    return result + "\nOpening or pushing a PR does not award points.\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--event", type=Path, required=True)
    parser.add_argument("--summary", type=Path, required=True)
    args = parser.parse_args()
    inputs = load(ROOT)
    stats = calculate(*inputs)

    def fetch_pull(number):
        require(type(number) is int and number > 0, "invalid PR number")
        headers = {"Accept": "application/vnd.github+json",
                   "X-GitHub-Api-Version": "2022-11-28"}
        token = os.getenv("GH_TOKEN")
        if token:
            headers["Authorization"] = "Bearer " + token
        req = urllib.request.Request(f"https://api.github.com/repos/{REPO}/pulls/{number}",
                                     headers=headers)
        with urllib.request.urlopen(req, timeout=15) as response:
            return json.load(response)

    verify_ledger(inputs[0], fetch_pull)
    event = json.loads(args.event.read_text(encoding="utf-8"))
    with args.summary.open("a", encoding="utf-8") as stream:
        stream.write("\n## GitHub contribution identity\n\n" + preview(event, stats))
    print("GitHub PR attribution checked; no points issued")


if __name__ == "__main__":
    main()
