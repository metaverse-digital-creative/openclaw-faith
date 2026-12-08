# Cultural atlas / GitHub Pages

Generate a lightweight, mobile-friendly static website from validated canonical temple JSON and the explicit public contributor summary manifest (`site/contributors.json`). No Node.js, Vercel, server, database or API keys. Build from repository root:

```sh
python -m unittest discover -s tests -v
python scripts/build_site.py --output _site
python -m http.server 8000 --directory _site
```

Open http://localhost:8000/. Output must be new or empty; remove only prior generated output yourself. All site navigation is relative, including at the GitHub project Pages subpath. The temple index and three language views update from registry JSON. The contributor summary is explicitly curated, not a scrape of private notes. Unknown dates stay unknown. When an approved visit is added, update the contributor note and public summary together. Version 1 displays material counts and canonical links, not images or Drive links; public media requires separate evidence review and a dedicated release manifest.

GitHub Actions tests and builds a downloadable preview artifact for PRs (no deployment). On push to main or a manual workflow run on main, the same validation/build precedes deployment using the official Pages actions. Only the generated HTML/CSS files are published; do not upload the repository or raw data. No deployment tokens are exposed to PR builds. Keep branch protection and human acceptance rules; independent review is required before merge.

## Owner setup (one time)

Settings → Pages → Build and deployment → Source → GitHub Actions. Configure the github-pages environment to allow main only. Verify the final deployment URL and check the actual site after the first successful main workflow. Expected project URL: https://metaverse-digital-creative.github.io/openclaw-faith/ (not verified live). No custom domain required. See https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages.

This PR is stacked on #4 to use the contributor notes; after #4 is merged, retarget to main if necessary and rerun all checks against the integrated base including #2/#3. Do not merge or publish prematurely.
