# Identifier specification v1

## Temple identifiers

`{location_slug}_{name_pinyin}`

- Location uses a stable lowercase country/region namespace token followed by tone-free Hanyu Pinyin for Chinese place names, joined by hyphens. Existing namespaces are `taiwan-pingdong` and `china-beijing`; country/region namespace tokens are conventional project identifiers, not necessarily Pinyin. Full temple and deity names remain Hanyu Pinyin. This clarification preserves existing IDs without a migration. Add finer confirmed geographic detail if needed to disambiguate; never silently merge same-name temples.
- Name uses the full Chinese name in the registry, including geographical prefixes such as 屏東 and suffixes 宮、廟、寺、殿. Preserve Traditional Chinese as the display name. Romanize in Hanyu Pinyin, remove tones, lowercase, use hyphens between meaningful word groups. Word grouping and underscore are project conventions, not an official romanization standard. Resolve polyphonic characters and local proper-name readings with evidence before marking verified. Preserve official alternative English spellings in separate display fields if collected.
- Store `location_slug` and `name_pinyin` separately. Python enforces the concatenation and ASCII syntax, not linguistic accuracy.
- Deity IDs use the full Chinese deity name in tone-free Hanyu Pinyin; e.g. `wenchang-dijun`, `tianshang-shengmu`, `yuhuang-dadi`. These are examples, not live deity records. Do not translate into English or include temple location for shared deity entities.
- Location-specific dependent records reference canonical temple IDs. Existing visit ID convention is `visit-{YYYY-MM-DD}-{temple_id}`. Media IDs and observation IDs are stable evidence identifiers; never regenerate them merely because a display label changes.
- Maintain referential integrity on any migration. Do not reuse a retired ID for a different entity. Existing references in external systems may need updating.

## Initial migration (2026-12-08)

The previous IDs are historical aliases for lookup by humans; they are no longer valid canonical registry keys. All five visit references were migrated. The other eight registries were empty at migration, so no approved evidence was renamed.

| Old ID | New ID |
|---|---|
| `pt-cifeng` | `taiwan-pingdong_pingdong-cifeng-gong` |
| `pt-yuhuang` | `taiwan-pingdong_pingdong-yuhuang-gong` |
| `pt-chenghuang` | `taiwan-pingdong_pingdong-duchenghuang-miao` |
| `pt-shengdi` | `taiwan-pingdong_pingdong-shengdi-miao` |
| `pt-dongshan` | `taiwan-pingdong_ziyunshan-dongshan-si` |
| `pt-confucius` | `taiwan-pingdong_pingdong-kongmiao` |
| `pt-nanhai` | `taiwan-pingdong_nanhai-si` |
| `pt-xuanji` | `taiwan-pingdong_pingyi-xuanji-gong` |
| `pt-tianchao` | `taiwan-pingdong_pingdong-tianchao-gong` |
| `pt-jiawang` | `taiwan-pingdong_pingdongshi-jiawang-gong` |
| `pt-qiaosheng` | `taiwan-pingdong_pingdong-qiaosheng-dian` |
| `visit-2026-12-08-pt-cifeng` | `visit-2026-12-08-taiwan-pingdong_pingdong-cifeng-gong` |
| `visit-2026-12-09-pt-yuhuang` | `visit-2026-12-09-taiwan-pingdong_pingdong-yuhuang-gong` |
| `visit-2026-12-10-pt-chenghuang` | `visit-2026-12-10-taiwan-pingdong_pingdong-duchenghuang-miao` |
| `visit-2026-12-11-pt-shengdi` | `visit-2026-12-11-taiwan-pingdong_pingdong-shengdi-miao` |
| `visit-2026-12-14-pt-dongshan` | `visit-2026-12-14-taiwan-pingdong_ziyunshan-dongshan-si` |
