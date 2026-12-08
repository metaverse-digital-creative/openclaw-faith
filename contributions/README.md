# Contribution points pilot / 貢獻積分實驗

See [Issue #7](https://github.com/metaverse-digital-creative/openclaw-faith/issues/7). Start at zero; learn from actual accepted contributions. This is an optional recognition experiment, not a currency or promise of rewards.

- `ledger.json`: append-only accepted awards and explicit reversals. No inferred or retroactive attribution.
- `policies/v0.1.json`: initial point ranges. Preserve old policies when rules evolve; new versions require a reviewed code change.
- `calculate.py`: deterministic offline calculator and root README generator.

From repository root:

```sh
python contributions/calculate.py
python contributions/calculate.py --write
python contributions/calculate.py --check
python -m unittest discover -s tests -v
```

## Updating the ledger

A maintainer-reviewed award records a unique event ID, original merged PR number, stable outcome slug, explicitly opted-in public GitHub username and numeric GitHub user ID, policy version, category, points, independent reviewer's public handle, public review comment URL and public-safe reason code. The review comment must substantiate the actual accepted outcome, consent, reviewer independence, and point choice. Do not include sensitive details. The same PR and outcome may not be credited twice while active. Reversals reference a prior award ID and require a reviewed reason; the original event remains in history. A corrected award may follow a reversal.

The calculator validates structure, not whether a PR actually merged, consent was genuine, or reviewer independence is real. Human review remains mandatory; an award PR must include evidence and must not credit itself before acceptance. No score for donations, religion, private data, sheer output volume or inactivity. Use no scoring or public attribution without consent; withdrawal may require additional Git history privacy remediation. No private data belongs anywhere in this public repo.

A ledger update PR must include regenerated root README stats; existing CI runs the freshness test. CI is read-only and never auto-commits or auto-awards. Only after maintainer approval and merge will the main README change. The optional public leaderboard requires separate explicit rank-display consent. Review the pilot after ten accepted opted-in outcomes.

## Community ranks (experimental)

`rank-policy.json` defines replaceable level thresholds: Seed 0, Explorer 25, Contributor 100, Builder 250, Steward 500, Pioneer 1000. Levels measure accepted points only and do not confer authority. Ties share the same ordinal rank; aliases sort alphabetically within ties. No inactivity penalty.

`rank-opt-ins.json` lists public GitHub aliases whose holders explicitly consented to individual rank display. This is separate from ledger attribution consent; maintainers must verify consent before adding an alias. No zero-point or non-opted-in rows are displayed. Removing an alias suppresses its rank in future generated output; previously public Git history may remain. Do not link identities across accounts. The initial list is empty.

Every push or PR runs the existing CI, verifies generated README freshness, and publishes a proposed ledger summary in the Actions job summary. Pushes and PRs alone do not earn points. The preview is not a canonical award; only a reviewed ledger update merged into main changes the canonical README. There is no bot that awards points or writes to main.

## GitHub identity binding

The leaderboard displays linked GitHub `@username` handles. No new account system. Each credited outcome must be backed by a merged PR authored by the credited GitHub user in this repository. Review contributions can be submitted as their own evidence PR; shared credit and username migrations require a later reviewed extension. The ledger stores the numeric account ID alongside the login; CI queries GitHub's read-only pull API to verify both, the target repository, merge status and non-bot author. API failure fails this check. This does not prove human consent or independent review, which still require the existing human gate. A renamed account requires a reviewed migration; no identity merging by guesswork.

On PR events, the Actions summary uses the GitHub-provided PR author, not the person pushing the commit or a username supplied in a PR body. It shows the proposed ledger's existing rank if the author opted in; no points are granted merely for opening or pushing a PR. On a push without a PR event the summary has aggregate stats only. The workflow has read-only permissions, no automated posting or auto-merge.

## Public GitHub activity (separate from points)

The root README shows the public PR-author activity snapshot, including merged and open PR counts, even before anyone opts into XP. It uses already-public GitHub logins and numeric account IDs from public PR metadata, excludes bots and deleted users, and does not infer identity across accounts. Closed-unmerged PRs do not count as completed contributions. It is an activity count, not an XP award, a quality score, or membership in the opt-in XP leaderboard.

Run `python contributions/github_activity.py --refresh` to retrieve the paginated GitHub API records and regenerate the snapshot and README together. Include both in a reviewed PR. CI checks that the README matches the committed snapshot and automatically publishes fresh API-based activity in the Actions summary on push/PR. The live summary is read-only; it never pushes to main. The public README is explicitly a dated snapshot until the next reviewed refresh. 

## README & Pages SVG widgets

Four self-contained SVGs (overview and opt-in ranks, light/dark) are generated deterministically from the committed GitHub activity snapshot and accepted XP ledger. No external images, JavaScript, or paid service. The overview shows up to five PR authors; ranks shows up to ten opted-in contributors. Full tables remain accessible in README. To refresh:

```sh
python contributions/github_activity.py --refresh
python contributions/calculate.py --write
python -m contributions.generate_widgets --write
python -m contributions.generate_widgets --check
```

Include generated assets with the reviewed PR. CI validates them and Pages build publishes copies; no auto-commit. Stats are snapshots, not a live README API. Do not expose private data in SVGs.
