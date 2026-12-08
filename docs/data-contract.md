# Data contract v1

All JSON registries are arrays with unique IDs. Dates use YYYY-MM-DD. IDs consist of lowercase ASCII letters, numbers and hyphens.

| Registry | Required fields |
|---|---|
| temples | id, name, region, research_topic (nullable), status (candidate/verified), source |
| visits | id, temple_id, planned_date, status (planned/completed/cancelled), actual_date (null until completed), notes (nullable) |
| media | id, visit_id, captured_date, public_url (HTTPS without userinfo, query or fragment), sha256 (of released derivative), bytes, mime_hint, license, rights_confirmed, privacy_reviewed |
| observations | id, evidence_ids (nonempty media IDs), kind, text, method, status, reviewer (nullable), sources (list of public URLs), uncertainty (nullable) |

Observation kinds: visual_observation, transcription, interpretation, historical_claim. Method describes a human or AI process, including model/version when known. Status: proposed, verified, rejected. Verified records require a human reviewer identifier used with consent. Verified historical claims and interpretations require independent sources. Human review confirms accuracy and context, not merely that an AI returned an answer. Validation checks consistency, not truth, permission authenticity or public URL availability.

Illustrative observation (not evidence; do not commit to live registry):

```json
{
  "id": "obs-example-001",
  "evidence_ids": ["media-example-001"],
  "kind": "transcription",
  "text": "Example inscription; replace with actual text",
  "method": "AI draft, model/version recorded",
  "status": "proposed",
  "reviewer": null,
  "sources": [],
  "uncertainty": "Partially occluded; needs human verification"
}
```

A future extension may add bounding boxes, transcript timestamps, multilingual content and public derivatives. Use additive schema changes with tests and document migration.
