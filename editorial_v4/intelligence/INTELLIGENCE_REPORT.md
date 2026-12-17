# Editorial Motion V4 — Motion Intelligence Library Audit

## Ingest & Deduplication Counts
- `awesome-opus5-5-videos` raw rows: **703** (MIT License)
- `opus-video-prompts/cases.json` raw cases: **54** (Author attribution retained)
- `opus-video-prompts/prompts/*.md` curated files: **18** (Author attribution retained)
- `motionmaxxing/library/moments.jsonl` rows: **716** (Apache-2.0 License)
- Overlapping URL/source merges deduplicated: **21**
- Canonical entries indexed in SQLite FTS5 (`motion_intel.sqlite`): **1470**
- Chinese/CJK entries translated offline via motion glossary: **166**
- Code-only compatible techniques (`code_only_compatible = 1`): **1378**
- Flagged as requiring external assets/tools (`requires_external_assets = 1`): **92**
- Flagged as incomplete/minimal stubs (`is_incomplete = 1`): **234**

## Domain Classification Breakdown
- `product_demos`: **339**
- `animated_typography`: **280**
- `coding_tutorials`: **241**
- `procedural_3d`: **233**
- `ai_workflows`: **101**
- `transitions`: **100**
- `hooks`: **75**
- `sound_sync`: **65**
- `camera_choreography`: **36**

## Attribution & Licensing Compliance
- `yihui-dev/awesome-opus5-5-videos`: MIT License.
- `joeseesun/opus-video-prompts`: Original prompt copyrights remain with cited authors; source author + URL preserved in SQLite `attribution_author` & `source_url`.
- `Tejashmakwana/motionmaxxing`: Apache-2.0 (`LICENSE` & `NOTICE` preserved under `.agents/skills/motionmaxxing/`).
- Original reusable principles (`principles` & `implementation_recipe`) are synthesized from these references without verbatim copying or external paid APIs.
