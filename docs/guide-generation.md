# Generated temple guides

Each temple ID has three Markdown views under `guides/<id>/`: README.md (zh-TW), README.en.md (en), README.ja.md (ja). The index links all languages. JSON remains the single source of truth. The generator reads the existing registries, validates them, and renders names, contact, coordinates and sources, halls, deities and worship flow records. No private visit notes or raw media are published by this renderer.

```sh
python3 scripts/generate_guides.py
python3 scripts/generate_guides.py --check
```

After editing JSON, run the first command and commit the resulting Markdown in the same PR. CI runs the second command, which compares expected UTF-8 bytes with checked-in files and fails on missing, modified or unexpected Markdown. Remove obsolete guides explicitly if a temple ID is retired. CI does not push commits, approve or merge. Ordering and formatting are deterministic; no network access, generated timestamps, or AI calls are required.

Proposed translations are visibly labeled, missing translations show original-language fallback, and missing data is disclosed. Rejected hall, deity, burner or flow records are not rendered. Proposed worship flows show their existence and evidence links, not actionable instructions. Verified flows may render steps, but the page still warns visitors to follow current temple notices. This is a research view, not a claim of current temple approval. Original PDF sources can be linked after they are recorded in structured data; this PR does not add the proposed source registry or historical route data.

Human review remains necessary for source accuracy, permissions, translations and ritual correctness.

Verified flow instructions use verified translations or explicitly marked original-language fallback, not proposed translations. Rejected contact objects are suppressed. Source hyperlinks with recognized credential-like query keys are withheld; this is defense in depth, not proof that a URL is public or a substitute for human privacy review. Hall floors, enshrinement roles, burner numbers and record-level provenance are displayed when present.
