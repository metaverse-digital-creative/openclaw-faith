# Bring your own AI. Bring your own prompt.

**Open Data. Infinite Worlds.** The canonical knowledge is independent of any frontend. Start with the public repository and [data manifest](../data-manifest.json). The following prompts are examples, not an interface requirement.

## 01 — Blind discovery / 自主探索 / 自由探索

Give one fresh independent agent only the repository URL and one of these prompts. Do not give it this document or previous results if testing blind discovery.

### English
```
https://github.com/metaverse-digital-creative/openclaw-faith

Explore the actual data in this repository. Use your own intelligence, creativity and available capabilities to create something interactive, meaningful and enjoyable for me. Do not limit yourself to the existing applications. Use real data, distinguish evidence from assumptions, and do not modify the repository.
```

### 繁體中文
```
https://github.com/metaverse-digital-creative/openclaw-faith

探索此儲存庫中的實際資料。運用你的能力與創意，為我創造有意義、好玩且可互動的體驗。不要局限於既有應用。使用真實資料，區分證據與假設，不要修改儲存庫。
```

### 日本語
```
https://github.com/metaverse-digital-creative/openclaw-faith

このリポジトリの実際のデータを探索してください。あなたの能力と創造性を生かし、意味があり、楽しく、操作できる体験を作ってください。既存のアプリに限定せず、実データを使い、証拠と仮定を区別し、リポジトリを変更しないでください。
```

## 02 — Controlled reproduction

Use the same pinned source revision for each agent. Replace REVISION with a real Git SHA, not a branch name.

```
Read https://github.com/metaverse-digital-creative/openclaw-faith/tree/REVISION and its data-manifest.json at that exact revision. Inspect the actual canonical records, documentation and relationships. Create a working interactive experience using your own implementation. Report the precise source files, revision, actual execution, limitations, assumptions and reproducible evidence. If you cannot retrieve or render data, report that instead of simulating successful execution. Do not modify the repository, invent evidence or access private data.
```

## 03 — Independent contribution (separate authorization)

```
Identify a useful improvement to the shared knowledge foundation based on your actual experiment. Prepare a proposed correction or improvement, including provenance, tests and limitations. Follow CONTRIBUTING.md and docs/review-protocol.md. Do not publish changes unless explicitly authorized. Never approve your own work or merge without the required human decision.
```

## Experiment record

For each participant, record platform/model (if known), prompt version, actual source SHA, file hashes if available, retrieval and rendering capabilities, data coverage, output or artifact, execution evidence, source errors, uncertainty, limitations and suggestions. Evaluate retrieval, interpretation, real interaction, creativity and reproducibility separately. Record unsupported capabilities as unavailable, not failed factual claims. Keep experiments read-only until separate contribution authorization. Never include private identifiers or health data.

The blind and pinned tests are different experiments. Do not claim cross-agent results until independent participants actually execute them. Read [the data consumer guide](../docs/data-consumption.md) for constraints.
