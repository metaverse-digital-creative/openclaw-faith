# VNP v0.1 reference calculator

This synthetic-only prototype implements the numeric stage of [VLP-06](verifiable-nutrition-protocol.md) ([parent epic #16](https://github.com/metaverse-digital-creative/openclaw-faith/issues/16)). It does not analyze images, certify portion sizes or publish any observations. No weighing is required from a participant.

## Run (Python standard library)

From the repository root:

```sh
python3 -m unittest discover -s tests -p 'test_nutrition.py' -v
python3 nutrition.py tests/fixtures/nutrition-v0.1.json
```

Input: [versioned JSON schema](../schemas/nutrition-v0.1.schema.json). Python applies structural and additional semantic checks without a third-party validator; the schema alone cannot enforce revision chains, equal cylinder radii, unique portion IDs or scenario ordering.

## Method

Each portion is represented by three declared scenarios (lower, point, upper). For a cylinder or truncated cone, volume = pi*h*(r*r+r*R+R*R)/3, in cm³ (= mL). Use edible bulk density in g/mL, then multiply by servings and (1-leftover_fraction). Each nutrient equals consumed mass multiplied by the nutrient value per 100 g divided by 100. All dimensions are in cm; nutrient keys encode kcal, g or mg. A profile ID and reference version identify the supplied assumptions, not independently validated measurements. The fixture uses invented profile values, not food-composition reference data.

Unknown scale, density or nutrient values propagate as null, not zero. Unknown served/consumed quantities cannot be evaluated until a scenario is supplied; do not invent them. Report scenario bounds as assumptions, not confidence intervals. Multiple photos attach to the same observation; adding evidence does not add servings.

The output preserves inputs, scenario results, versions, provenance, and an input hash (integrity only). Revision history is ordered and linear; active records contain only the latest revision per observation. For the synthetic example, the first estimate is approximately 160.85 kcal and the corrected estimate is 140.74 kcal; both remain in history. These are calculated synthetic results, not real meal estimates.

## Boundaries and next steps

The synthetic identifier convention and closed field lists reject unexpected fields; they do not prove data is anonymous or detect all leakage encoded in allowed values. Never feed real participant data into CI or publish calculator inputs/results without separate consent, privacy review, and a dedicated release pipeline. Retain original images privately.

Remaining work: real reference/profile registry with explicit food-state compatibility and source snapshots; image geometry extraction and calibration; independent agent estimate comparison; robust cross-observation duplicate detection; VLP ingestion/release integration when that interface exists; real-world error validation against known reference quantities. This PR does not claim any of these are implemented. No real-world accuracy claim follows from passing synthetic arithmetic tests.
