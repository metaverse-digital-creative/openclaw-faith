# openclaw-faith

**Open hearts. Open knowledge. Open source.**

### 走進一間廟，留下一份知識，讓下一個人受益。

*Discover a place of faith. Preserve what you learn. Give something back.*

從屏東出發，讓每一個人都能與 AI 一起探索廟宇、信仰文化與地方故事，將經過驗證、獲得授權的知識留給下一個人。不需要會寫程式，也不限制你的信仰或使用的 AI 工具。

**[探索廟宇 · Explore temples](guides/README.md)**　·　**[加入貢獻 · Make a contribution](CONTRIBUTING.md)**　·　**[提出想法 · Share an idea](https://github.com/metaverse-digital-creative/openclaw-faith/issues/new)**

## Open Data. Infinite Worlds.

Bring your own AI. Bring your own prompt. Read the [machine-readable data manifest](data-manifest.json), [data consumer guide](docs/data-consumption.md), or [multilingual starter prompts](prompts/README.md). Existing apps are optional reference experiences; the shared knowledge and evidence are independent of any interface.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="contributions/widgets/overview-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="contributions/widgets/overview-light.svg">
  <img alt="Community overview: public GitHub activity and accepted XP" src="contributions/widgets/overview-light.svg" width="720">
</picture>

<!-- github-activity:start -->
### GitHub activity · 真實貢獻紀錄

**2 PR authors · 6 merged PRs · 1 open PRs**

| GitHub contributor | Merged PRs | Open PRs |
| --- | ---: | ---: |
| [@CHAOWEICHIU](https://github.com/CHAOWEICHIU) | 5 | 1 |
| [@0xfreeoffical](https://github.com/0xfreeoffical) | 1 | 0 |

Public GitHub activity snapshot: 2026-12-08 UTC. PR counts are not XP, quality scores, or opt-in rank membership. [Source: GitHub pull requests](https://github.com/metaverse-digital-creative/openclaw-faith/pulls?q=is%3Apr).

<!-- github-activity:end -->

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="contributions/widgets/rankings-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="contributions/widgets/rankings-light.svg">
  <img alt="Optional community XP rankings" src="contributions/widgets/rankings-light.svg" width="720">
</picture>

<!-- contribution-stats:start -->
## Every contribution counts · 每一份貢獻都算數

| ✨ Contribution points | 🤝 Accepted outcomes | 🌱 Opted-in contributors |
| :---: | :---: | :---: |
| **0** | **0** | **0** |

An optional recognition experiment, not a promise of rewards. [How points work](contributions/README.md) · [Help shape the experiment](https://github.com/metaverse-digital-creative/openclaw-faith/issues/7).

### Community ranks · 貢獻排行榜

Optional public recognition of accepted contributions, not a measure of personal worth.

| Rank | Contributor | Points | Level |
| :---: | --- | ---: | --- |
| — | Be among the first to contribute | — | — |

<!-- contribution-stats:end -->

## Find your own way to contribute · 用自己的方式參與

| 你的興趣 / Your interest | 可以做的事 / Your contribution |
| --- | --- |
| 📷 走訪與攝影 / Explore | 分享經授權的照片、文化觀察與地方故事 |
| 📚 知識與語言 / Learn | 補充公開來源、修正資料、翻譯與整理知識 |
| 🔍 查證與研究 / Verify | 協助獨立驗證內容、發現不確定之處 |
| 🛠️ AI 與程式 / Build | 開發工具、測試與更友善的探索體驗 |

從一次小小的貢獻開始。你可以隨時加入或暫停；不需要每天打卡，也不需要公開私人生活。 Every small, useful contribution is welcome. Your GitHub @username is your contributor identity; no additional registration is required.

## Explore the cultural atlas / 探索文化足跡

- [廟宇指南 · Temple guides](guides/README.md)
- [社群貢獻者 · Contributors](contributors/README.md)
- [文化地圖網站 · Cultural Atlas](https://metaverse-digital-creative.github.io/openclaw-faith/) (deployment verification pending)

GitHub Pages is enabled; the public site is not yet confirmed accessible. The [temple directory](https://metaverse-digital-creative.github.io/openclaw-faith/temples/), [contributors page](https://metaverse-digital-creative.github.io/openclaw-faith/contributors/) and [personal cultural journeys](https://metaverse-digital-creative.github.io/openclaw-faith/contributors/CHAOWEICHIU/) are intended URLs. See [deployment guide](docs/static-site.md).

---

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
