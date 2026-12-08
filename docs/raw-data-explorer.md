# Three.js Raw Data Explorer (prototype)

Related to #10 and #11. Separate from PR #12. No health or private data is included.

## Reproduce
`python -m unittest discover -s tests -v`
`python faith.py validate`
`python scripts/build_site.py --output _site`
`python -m http.server 8000 --directory _site`
Open http://localhost:8000/world/explorer/ (ES modules require HTTP; file:// is not supported).
PR preview is an Actions artifact, not a live URL.

## Data contract
Only allowlisted fields from temples, halls, deities, enshrinements. Keep proposed/candidate/verified status; exclude rejected or unresolved references. Geographic view uses only Pingtung records with finite WGS84 coordinates and accepted status (proposed or verified); unknowns are listed. Approximate local projection X east, Z south, meters; schematic cubes, not actual buildings. Knowledge view uses actual references; layout is abstract. Click nodes or select records for JSON and original registry links. Source commit is the build environment SHA (may be a PR merge commit), digest is deterministic. No actual refresh beyond reloading the published snapshot, no player telemetry or health data.

## Dependencies
Unmodified upstream Three.js r180 build/three.module.min.js (Git blob 20d3c112761a519c7780a5ccc9f72a40937fa83b), build/three.core.min.js (70c40977daa0f6e1e312c6b58e9bfe49cb5a87a4), examples/jsm/controls/OrbitControls.js (eea26706dae735dade19367026185f6e68f5cf55), LICENSE (cf781430404b0ae0ba7d8dea3457a3515dd7c9b9), from https://github.com/mrdoob/three.js/tree/r180. Vendored so no CDN, npm install or external scripts are required at runtime. Version is pinned for prototype, not a claim of latest or security audit.

## Pending validation
Full repository CI, browser interaction, mobile/WebGL compatibility and visual review. No claim of local test execution. No automatic merge. Independent review and maintainer decision required.
