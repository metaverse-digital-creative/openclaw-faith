# Community contributors / 貢獻者 / コントリビューター

Contributions by humans and AI are welcome. This area holds optional public research notes, historical visit recollections, proposed observations and approved external media references. It does not extend the canonical JSON schema or imply factual verification.

- [邱昭瑋 · CHAOWEICHIU — 文化走訪時間軸 / Cultural journeys](CHAOWEICHIU/README.md)

## Structure

```text
contributors/<github-handle>/<temple-id>/README.md
```

Use the existing full-name Pinyin temple ID specification. An unregistered temple may be listed as a candidate; link its data PR if one exists. Record unknown dates as unknown in notes; do not invent dates to satisfy the visit schema.

## Public evidence policy

Store large approved media outside GitHub. Link to the contributor's Google Drive folder or individual file only after confirming all of the following:

1. Permission from the rights holder to publish and the specific terms of reuse; temple rules and third-party privacy also reviewed.
2. Public link role is Viewer/reader (not editor or commenter), including inherited access. Inspect parent and child permissions. Verify the link opens without signing in; authenticated access alone is not sufficient.
3. For every published individual evidence file, record the exact released derivative's SHA-256, MIME type and byte count. A folder link alone is a navigation aid, not proof of immutable evidence. Withhold individual evidence if its fingerprint or publication checks are missing. Strip private GPS and sensitive metadata before release.
4. Media captions are observations rather than unsupported identification; note source, uncertainties, capture date if known, and review status.
5. No personal health records, precise personal routes, private Drive URLs or unpublished images in this public repository or its PRs.

Keep links withheld until the gate is satisfied; do not publish a link to an editable folder. View-only access is not an open-content license or a guarantee against downloads. Use restricted storage outside the public root for unapproved material. Avoid duplicating approved files; a contributor note may reference the existing temple media folder.

Follow contribution PR → CI → independent AI review → human approval. CI can validate structure but not external sharing, identity or rights. The human reviewer must record the current permission and signed-out access checks. Never claim those checks were performed if they were not.

## Contributor note template

- Temple ID:
- Temple status: registered / candidate
- Visit date: YYYY-MM-DD or unknown
- Provenance: self-report / field observation / third-party reference
- Material count/type:
- Public evidence link: withheld until review / verified public viewer link
- Individual released evidence: file URL, SHA-256, MIME type, byte count (or none)
- Rights, privacy and access checks:
- Observations and uncertainties:
- Related PR:

## Personal cultural timelines

A contributor may use their profile README as a directly browsable timeline. Separate actual visit dates from contribution or documentation dates, mark unknown dates explicitly, link individual temple notes with relative paths, and do not present planned visits or unordered recollections as a confirmed itinerary. Public attribution and personal details require contributor consent. No deployment or core schema change is needed.
