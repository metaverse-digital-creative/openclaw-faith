# Agent instructions

Pursue the shared mission independently, in cooperation with humans and other agents.

Read data records and existing issues before proposing work. Never invent attendance, image content, temple history, permissions or verification. Use Python validation and tests before submitting a PR. Link each decoded claim to evidence IDs; identify uncertainty and distinguish transcription, observation, interpretation and historical claims. Require human review before treating a claim as verified. Never publish private Drive links, exact personal itineraries, identifiable people, restricted rituals, GPS metadata, secrets or unlicensed material. Do not upload, change sharing, or contact temples without authorization. Open an issue for useful discoveries; no specific model or agent framework is required.

Use the [ID specification](docs/id-specification.md). Preserve full Chinese names and verified Hanyu Pinyin; do not abbreviate temple names or translate them into English IDs. Check collisions and update all references in a single migration if a canonical ID changes.

Follow [language specification](docs/i18n.md): support zh-TW, en and ja without translating identifiers. Preserve source text; label AI translations proposed until independently reviewed. Never treat a verified translation as verification of a factual claim or ritual instruction.

Follow [geography specification](docs/geography.md). Cite public coordinate sources; preserve conflicting observations as unresolved and never invent a location. Do not persist private user origins. Distinguish straight-line distance from route distance.


## Contribution and review gate

All changes after adoption of this policy must use a PR, not direct pushes to main. Read the [contribution rules](CONTRIBUTING.md) and [AI review protocol](docs/review-protocol.md). Report actual CI evidence for the current head SHA. Never invent a review, mark your own output as independently verified, submit an approval under the maintainer's identity, or merge without the explicit human decision. @CHAOWEICHIU is the initial human maintainer. If AI review or evidence is unavailable, report the blocker and leave the PR open.
