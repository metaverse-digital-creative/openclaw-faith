# Data contract v4

All JSON registries are arrays with unique IDs. Dates use YYYY-MM-DD. IDs consist of lowercase ASCII letters, numbers, hyphens and at most one underscore. Temple IDs must equal `location_slug` + `_` + `name_pinyin`. See [ID specification](id-specification.md).

| Registry | Required fields |
|---|---|
| temples | id, name, location_slug, name_pinyin, region, research_topic (nullable), status (candidate/verified), source |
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

## Deity knowledge and worship journeys

All six registries are independent of a particular visit. Records use `status` (proposed / verified / rejected), `sources` (public source URLs, including official pages with query parameters), `evidence_ids` (IDs of approved media, may be empty), and `reviewer` (null until reviewed). Verified records require a consenting reviewer plus a source or media. A source link alone does not prove a claim. No private or authenticated links, token-bearing URLs or identifiable private information may be included.

| Registry | Additional fields (besides id and provenance) |
|---|---|
| deities | name, intro (nullable), tradition (nullable) |
| deity_aliases | deity_id, name, locale (nullable) |
| halls | temple_id, name, floor (nullable, exact local label) |
| enshrinements | temple_id, hall_id, deity_id, role (nullable) |
| incense_burners | temple_id, hall_id (nullable), name, number (nullable string) |
| worship_flows | temple_id, name, steps (ordered array) |

Each step has `order` (integer starting from 1), `hall_id` (nullable), `enshrinement_ids` (array), `incense_burner_ids` (array), `instruction` (plain-language text). A verified flow must contain at least one step and reference only verified halls/enshrinements/burners; all location-specific references must belong to the same temple, and must not conflict with the specified hall. Temple-specific evidence must originate from that temple. A proposed flow can be empty: never infer a ritual order or burner number from a general description.

Existing observations may optionally include `targets`: array of objects with `registry` (temples, deities, halls, enshrinements, incense_burners, worship_flows) and `id`. Local targets must match the temple of the referenced visit evidence.

Temple contact information may contain a `contact` object with address, website, phone, status, source; the initial Ci Feng contact was supplied by a contributor and is explicitly proposed, not independently verified. Preserve the original contact text.

The six new registries start empty. This migration deliberately does not assert the temple's worship route, floors or altar positions from conflicting prior descriptions. A temple-specific flow is distinct from a general deity introduction. Use fieldwork and the temple's official instructions to fill it, allowing different customs at different temples. Do not treat proposed records as visitor instructions.

## Localization

All human-readable fields can carry reviewed translations according to [language specification](i18n.md). IDs, references, original transcriptions, source URLs and evidence are unchanged. Missing translations do not block contributions.

## Geography

Temple records may contain `geo` (null if unknown) with latitude, longitude, crs, status, sources, reviewer, accessed_date, point_type and accuracy_m. See [geographic specification](geography.md). Coordinates are public temple locations only; user origins are local inputs, never stored in this registry.
