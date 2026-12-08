"""Read-only GitHub PR attribution and Actions preview; no awards or writes to GitHub."""
import argparse
import json
import os
import re
import urllib.error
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


TRUSTED_ASSOCIATIONS = {"OWNER", "MEMBER", "COLLABORATOR"}
REFERENCE = re.compile(r"https://github\.com/" + REPO + r"/pull/([1-9][0-9]*)#(issuecomment|pullrequestreview)-([1-9][0-9]*)")
API_ROOT = f"https://api.github.com/repos/{REPO}"


def approval_body(event, original):
    """Exact explicit endorsement; review_ref is excluded because GitHub assigns it."""
    payload = {key: value for key, value in event.items() if key != "review_ref"}
    payload["source_pr"] = original["pr"]
    payload["credited_user_id"] = original["github_user_id"]
    return "openclaw-faith-ledger-approval-v1\n" + json.dumps(
        payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def review_location(event, original):
    ref = event.get("review_ref")
    match = REFERENCE.fullmatch(ref) if isinstance(ref, str) else None
    require(match is not None, "invalid review reference")
    number, kind, review_id = match.groups()
    require(int(number) == original["pr"], "review must belong to the credited PR")
    return int(number), kind, int(review_id)


def verify_evidence(event, original, pull, review):
    number, kind, review_id = review_location(event, original)
    require(isinstance(review, dict), "missing GitHub review evidence")
    require(review.get("id") == review_id and review.get("html_url") == event["review_ref"],
            "GitHub review ID or URL mismatch")
    if kind == "issuecomment":
        require(review.get("issue_url") == f"{API_ROOT}/issues/{number}",
                "comment belongs to another PR")
    else:
        require(review.get("pull_request_url") == f"{API_ROOT}/pulls/{number}",
                "review belongs to another PR")
        require(review.get("state") == "APPROVED", "GitHub review is not APPROVED")
        head = (pull.get("head") or {}).get("sha")
        require(isinstance(head, str) and re.fullmatch(r"[0-9a-f]{40}", head)
                and review.get("commit_id") == head, "review is not for the credited PR head")
    author = review.get("user") or {}
    login = author.get("login")
    uid = author.get("id")
    require(author.get("type") == "User" and type(uid) is int and uid > 0
            and identifier(login, HANDLE), "invalid reviewer identity or bot")
    require(login.casefold() == event["reviewer"].casefold(), "reviewer login mismatch")
    require(uid != original["github_user_id"] and login.casefold() != original["alias"].casefold(),
            "self-review or self-reversal")
    require(review.get("author_association") in TRUSTED_ASSOCIATIONS,
            "reviewer lacks eligible repository association")
    require(isinstance(review.get("body"), str)
            and review["body"].strip() == approval_body(event, original),
            "review does not explicitly endorse the exact ledger event")


def verify_ledger(events, fetch_pull, fetch_review):
    pulls = {}
    reviews = {}
    originals = {}
    for event in events:
        if event["type"] == "award":
            original = event
            originals[event["id"]] = event
        else:
            original = originals.get(event["target"])
            require(original is not None, "reversal must reference prior award")
        number = original["pr"]
        if number not in pulls:
            pulls[number] = fetch_pull(number)
        verify_award(original, pulls[number])
        location = review_location(event, original)
        if location not in reviews:
            reviews[location] = fetch_review(*location)
        verify_evidence(event, original, pulls[number], reviews[location])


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

    def fetch_json(path):
        headers = {"Accept": "application/vnd.github+json",
                   "X-GitHub-Api-Version": "2022-11-28"}
        token = os.getenv("GH_TOKEN")
        if token:
            headers["Authorization"] = "Bearer " + token
        req = urllib.request.Request(API_ROOT + path, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=15) as response:
                return json.load(response)
        except urllib.error.HTTPError as exc:
            raise ValueError(f"GitHub evidence unavailable ({exc.code}) at {path}; "
                             "check review existence, permissions and rate limits") from None
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError):
            raise ValueError(f"GitHub evidence unavailable at {path}; retry after checking connectivity") from None

    def fetch_pull(number):
        require(type(number) is int and number > 0, "invalid PR number")
        return fetch_json(f"/pulls/{number}")

    def fetch_review(number, kind, review_id):
        if kind == "issuecomment":
            return fetch_json(f"/issues/comments/{review_id}")
        return fetch_json(f"/pulls/{number}/reviews/{review_id}")

    verify_ledger(inputs[0], fetch_pull, fetch_review)
    event = json.loads(args.event.read_text(encoding="utf-8"))
    with args.summary.open("a", encoding="utf-8") as stream:
        stream.write("\n## GitHub contribution identity\n\n" + preview(event, stats))
    print("GitHub PR attribution and explicit ledger evidence checked; no points issued")


if __name__ == "__main__":
    main()
