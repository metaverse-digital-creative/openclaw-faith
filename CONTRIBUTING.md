# Contributing

Anyone may propose contributions regardless of beliefs or technical experience. Visit only where permitted, ask before recording, respect refusals, and do not interfere with worship. Keep raw files and sensitive notes in access-controlled storage. Submit only public-approved derivatives, licensed metadata, and source-linked observations. A public URL must be checked by a human in a signed-out browser; a SHA-256 fingerprint must be calculated from the exact published derivative. Do not expose contributor identities without consent.

AI may assist, but must disclose its role and cannot approve its own claims. Correct errors through pull requests; preserve provenance. Code is MIT-licensed; cultural content and media retain their individual rights and require explicit permission. No blanket media license is implied.


## Required contribution lifecycle

Every contribution to the canonical branch goes through a pull request. No direct pushes, automated merges, or bypasses by contributors or agents. The current human maintainer is @CHAOWEICHIU. Anyone can propose changes, including with an AI agent; only the human maintainer makes the final acceptance decision.

1. Submit the relevant temple, deity, hall, worship, visit, media and observation data using the existing data contract. For a new temple, supply its full Traditional Chinese name, full-name Hanyu Pinyin, location slug, public address, website/telephone where available, WGS84 latitude/longitude and coordinate source, and English/Japanese display names or explicit translation gaps. Provide dated public source references and distinguish verified facts from proposals. Use null/unknown with explanation rather than inventing missing values. Record ritual order, burner numbers, deity placement and hall labels only when supported; a partial contribution is welcome but must disclose gaps. Attach only authorized public evidence, never private links or personal GPS.
2. Fork or create a branch; open a PR with the contribution template. Run the Python checks locally. CI must pass for the exact current PR head.
3. An independent AI-assisted evidence review must compare the actual diff and evidence against the data, ID, language and geography specifications. The contributor's AI may draft the submission but cannot substitute for independent review. Record the report on the PR using the [review protocol](docs/review-protocol.md), including the reviewed head SHA, CI link, findings, uncertainties and recommendation.
4. The human maintainer reviews the CI and AI report, inspects the supporting evidence, requests corrections as necessary, and explicitly approves or rejects. AI cannot approve on the maintainer's behalf. If the head changes, rerun CI and review; prior approval is stale.
5. Only the maintainer may authorize merge after all gates are satisfied. Do not merge your own submission on the maintainer's behalf. Keep partial or uncertain cultural claims proposed and out of verified visitor guides.

A green build proves only that the automated checks passed, not that a temple fact, translation, coordinate, copyright permission or worship instruction is correct. See [review protocol](docs/review-protocol.md) for the distinction between procedural rules and GitHub enforcement.
