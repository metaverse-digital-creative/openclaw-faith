# openclaw-faith

Open hearts. Open knowledge. Open source.

人與 AI 一起探索如何為廟宇、信仰文化、地方社區及社會做出實際貢獻。從屏東的真實走訪開始，不限制參與者的信仰、工具或 AI framework。

## Explore the cultural atlas / 探索文化足跡

**Public website (pending first verified deployment):** [openclaw-faith Cultural Atlas](https://metaverse-digital-creative.github.io/openclaw-faith/)

- [廟宇索引 · Temple directory](https://metaverse-digital-creative.github.io/openclaw-faith/temples/)
- [社群貢獻者 · Contributors](https://metaverse-digital-creative.github.io/openclaw-faith/contributors/)
- [邱昭瑋 · Personal cultural journeys](https://metaverse-digital-creative.github.io/openclaw-faith/contributors/CHAOWEICHIU/)

GitHub Pages is enabled. These are the intended public URLs; publication is not confirmed until the main-branch Pages deployment succeeds and the actual pages are accessible. In the meantime, browse [contributor notes](contributors/README.md) directly on GitHub. See [static site and deployment guide](docs/static-site.md).

## Fieldwork

The initial Pingtung fieldwork plan is proposed, not a record of completed visits. Data and tools will distinguish observed evidence from hypotheses. Only approved public material belongs in this public repository.

## Contribution

Anyone can contribute a correction, field observation, authorized photo, translation, or code through an issue or pull request. Respect temple rules, consent, privacy and source rights. AI output is a proposal until reviewed by a human. Independent community initiative; no official OpenClaw affiliation is claimed.

## Getting started

```sh
python3 -m unittest discover -s tests -v
python3 faith.py validate
python3 faith.py report
python3 faith.py inspect /path/to/photo.jpg
```

See [fieldwork workflow](docs/fieldwork.md), [data contract](docs/data-contract.md), and [contribution guidance](CONTRIBUTING.md). Python 3.11+; standard library only for validation. Optional Pillow extracts image format and dimensions; optional ffprobe extracts video duration and dimensions. No GPS, EXIF identity, private Drive URLs or raw images are exported. The media linking command does not upload a file or verify public accessibility.

The first five visits are proposed dates, not confirmed attendance; remaining temples are candidates. No images or decoded observations exist yet.

## Faith Journey

The data layer now separates deities, aliases, halls, enshrinements, incense burners and temple-specific worship flows. It supports linking future approved photo evidence and observations to these entities. See [data contract v2](docs/data-contract.md#deity-knowledge-and-worship-journeys).

The new registries are initially empty; collect official sources and field evidence before publishing a verified guide. Ci Feng Palace contact details are contributor-supplied and pending verification. Existing fieldwork and media records are preserved.

Chinese entity identifiers use Hanyu Pinyin, with temple IDs following `{location_slug}_{full-name-pinyin}`. See [ID specification](docs/id-specification.md).

## Languages / 語言 / 言語

繁體中文 (`zh-TW`, default) · English (`en`) · 日本語 (`ja`). Shared IDs and evidence; independent reviewed translations. See [language specification](docs/i18n.md). Preview draft English or Japanese names with `python3 faith.py report --lang en --include-drafts` or `--lang ja --include-drafts`.

## Geography

WGS84 temple coordinates and local Python Haversine distance/nearby search. See [geography](docs/geography.md) for examples, verification and known gaps.

## Community review

Anyone can contribute via an issue or PR. The required sequence is submission → CI → independent AI-assisted evidence review → human maintainer decision → merge. See [contribution rules](CONTRIBUTING.md) and [review protocol](docs/review-protocol.md).

## Generated temple guides

[Browse all temples in three languages](guides/README.md). Edit JSON, then run `python3 scripts/generate_guides.py`. CI rejects missing, stale or unexpected guide Markdown using `python3 scripts/generate_guides.py --check`. No CI auto-commit; submit generated files with data changes. See [guide generation](docs/guide-generation.md).

## Community contributors

[Contributor evidence and research](contributors/README.md) is separate from canonical JSON. Public media links require confirmed rights, privacy review and verified view-only access. Contributor notes are not official temple guidance.

<!-- contribution-stats:start -->
## Contribution points / 貢獻積分

**0 points** · 0 credited outcomes · 0 opted-in contributors

Experimental recognition only; no monetary or redemption value. See [contribution ledger and rules](contributions/README.md).
<!-- contribution-stats:end -->
