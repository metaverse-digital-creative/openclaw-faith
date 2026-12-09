# VLP — Apple Health reference parser v0.2

Related to #16. Initial synthetic-tested, standard-library reference implementation; not a completed VLP protocol.

Run from this directory:
```sh
python3 -m unittest -v test_vlp_health
python3 vlp_health.py /path/to/export.zip -o /path/to/private/vlp-summary.json
```

The participant operates locally using a pinned revision, reviews results, and supplies only consented location-filtered JSON. Do not commit the original ZIP/XML, raw routes, device identifiers or unreviewed output. The parser emits monthly sample summaries of allowlisted quantities only. It does not yet deduplicate sources, verify measurement protocols, calculate interval totals, merge community cohorts, or establish real-world measurement accuracy. Do not equate sample-weighted and person-weighted statistics. Review any residual inference risk before publication.

Acceptance: independent run by justwaynebeing on actual input, record the exact parser revision, counts, output bytes and approved output JSON. Keep input hash and path private unless explicitly authorized. A run by the implementation author does not constitute independent participant verification. Synthetic and actual datasets must be labeled separately.

## Real-input feedback

The initial ElementTree implementation exceeded the execution time budget on a multi-gigabyte XML export. Version 0.2 uses the standard-library Expat event parser and validates HealthKit fraction-valued percentages before converting to canonical percent units. See https://developer.apple.com/documentation/healthkit/hkunit/percent%28%29 . The new regression test covers fraction conversion and out-of-range rejection. Requires Python 3.11+ for the ISO date parser's offset support. No deduplication, clinical validation, or community comparability claim is made. All seven local tests passed; exact-revision CI remains pending. Participant data is not included in this implementation PR.
