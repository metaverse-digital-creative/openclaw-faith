# Verifiable Nutrition Protocol (VNP) v0.1

> Proposal / specification only. Source: [VLP Epic #16](https://github.com/metaverse-digital-creative/openclaw-faith/issues/16). Participant design proposal: @justwaynebeing. Repository submission: @0xfreeoffical. This document does not assert implementation or measured accuracy.

## VLP-06 — Verifiable Nutrition Protocol (VNP) v0.1

Status: participant-approved design direction (2026-12-09); implementation and accuracy validation pending. An optional extension of VLP-01/02/04, not a separate identity system or a clinical nutrition tool.

**Principle: zero required weighing, low-friction capture, continuously revisable estimates.** Routine weighing or measuring food is not a participant requirement. A normal meal photo plus optional corrections (servings, leftovers, drink type, refills) is enough to start a record; missing inputs remain unknown.

### Evidence and reproducible estimation
- [ ] Preserve original evidence locally and immutable observation IDs; distinguish visually inferred ingredients, participant-confirmed intake, reference dimensions, assumed values and model-derived results. Do not confuse served portions with consumed portions or count multiple views as multiple meals.
- [ ] Use optional top/oblique views, known-size objects or documented reusable tableware profiles to infer scale, perspective and geometry. Avoid requiring extra photos or reference objects. Unknown absolute scale, fill height, occlusion or mixed foods must widen uncertainty or prevent a quantitative claim.
- [ ] Use a local, deterministic Python reference implementation: image-derived dimensions → geometric volume (cm³ or mL) → density (g/mL) → edible mass (g) → nutrient values (kcal, g, mg). Record food state, cooking method, density source, nutrition reference and versions. Keep serving counts, leftovers, broth and sauces explicit; do not silently substitute missing values with zero.
- [ ] Maintain reusable, versioned tableware/food profiles with dimensional assumptions, calibration evidence and applicability limits. Public restaurant images may support hypotheses, not establish actual portion mass or prove an exact vessel capacity.
- [ ] Independent agents may propose separate ingredient and geometry estimates; Python recomputes from their declared inputs. Retain disagreements and sensitivity to assumptions. Agreement is not ground-truth validation.

### Revision and uncertainty contract
- [ ] Each result must carry observation ID, evidence references, provenance class, input units, assumptions, point estimate where defensible, lower/upper bounds, uncertainty method, calculator/schema/reference-data versions and revision linkage. Bounds are scenario ranges unless empirically calibrated; no unsupported statistical confidence labels.
- [ ] Corrections append a new revision with reason and supersedes reference; preserve original estimates and evidence, allow deterministic historical replay and avoid double-counting superseded observations.
- [ ] Prefer published package quantities, documented container capacities, manufacturer specifications or optional reference measurements for calibration; no mandatory food weighing. Assess performance against independent known-reference cases when available. Without such cases report reproducibility and uncertainty only, not measured real-world accuracy gains.
- [ ] Apply existing VLP consent and fail-closed publication rules. Keep actual meal photos, restaurant/location identifiers, private timestamps, EXIF and unauthorized third-party details out of the public repository by default. Publish only reviewed, consented derived data; synthetic fixtures for CI. No personal meal record is included in this proposal.

### Initial acceptance evidence
- [ ] Add Markdown specification, machine-readable versioned schema, standard-library Python calculator, synthetic fixtures and unit tests, integrated with the existing VLP ingestion and review workflow.
- [ ] Positive tests: known cylinder/frustum volumes, unit conversions, density and per-100-g nutrient arithmetic, fractional servings, leftover subtraction and deterministic replay.
- [ ] Negative tests: missing scale/density, impossible dimensions, negative or inconsistent bounds, duplicate photos/refills, incompatible food states, missing nutrient values and forbidden personal/location metadata. Unknown is not zero.
- [ ] Demonstrate model revision on the same synthetic meal: original result retained, revised result reproducible, reason and uncertainty visible, only active revision included in summaries. Report limitations and any numerical discrepancies.
- [ ] Independent review and CI before merge; no accuracy, implementation or test-pass claim until supported by evidence. No new paid service required.
