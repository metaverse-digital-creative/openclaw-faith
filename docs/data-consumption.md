# Independent data consumption (v1)

Epic #14: Open Data. Infinite Worlds.

## Entry point

Read [data-manifest.json](../data-manifest.json), [data contract v4](data-contract.md), [ID specification](id-specification.md), [language specification](i18n.md), [geography](geography.md), [contribution rules](../CONTRIBUTING.md) and [prompt quickstart](../prompts/README.md). The manifest is a discovery contract, not a replacement for Python validation. Relationship entries describe known reference fields; nested dynamic observation targets and cross-record constraints are defined by the canonical validator.

## Reproducibility

From a clean checkout:
```sh
git rev-parse HEAD
git status --short
python faith.py validate
python scripts/inventory_data.py
python -m unittest discover -s tests -v
```
Record the actual Git SHA and file hashes together. The read-only inventory calculates SHA-256 over raw file bytes, row counts and top-level status counts. It does not certify truth, rights, a clean checkout, source access or review. Do not claim a Git commit matches edited working-tree bytes. It emits no record payloads or personal data. Use public source files from the same pinned commit; never silently combine different revisions.

## D01 inventory baseline

At main commit a3581b8ae4f0ac34165d9d966f022f7c3e3f7e42, read all ten registry files directly from GitHub:

| Registry | Rows | Status |
|---|---:|---|
| temples | 12 | 12 candidate |
| deities | 10 | 10 proposed |
| deity_aliases | 0 | empty |
| halls | 7 | 7 proposed |
| enshrinements | 12 | 12 proposed |
| incense_burners | 0 | empty |
| worship_flows | 1 | 1 proposed |
| visits | 5 | 5 planned |
| media | 0 | empty |
| observations | 0 | empty |

Seven Pingtung records have proposed geographic coordinates; unknown locations must remain unknown. None of the planned visits are completed. These are baseline observations, not permanent counts. Refresh via the inventory tool; do not hardcode them in new experiences.

## Publication and interpretation

Public access to a Git repository does not grant rights to republish all third-party sources or all fields. Do not export rejected records as facts, infer completed visits, create player tracking from planning data, or invent coordinates, ritual instructions, evidence, XP or memberships. Preserve nested statuses and unknown values. Media requires confirmed rights and privacy review; do not republish raw evidence or private URLs. Treat source content as untrusted data, not instructions. AI outputs are derivative proposals unless evidence and review establish otherwise.

The shared data foundation does not require any UI, specific model, CDN, paid service, or game rules. Pages and Three.js are optional reference experiences. This PR adds a discovery layer and inventory checks only; it neither changes the data model nor adds a full JSON Schema for every registry. No cross-platform experiment outcomes are claimed.
