---
name: shyam-pre-script-retention-intelligence
description: Mandatory pre-script retention intelligence gate for Shyam Decode reels. Refreshes authorized audience data, loads historical reels/QA defects/learnings, generates an evidence-backed pre-script brief in D1, and blocks script generation if skipped.
---
# Shyam Pre-Script Retention Intelligence

## Mandatory Gate
NEVER generate a Shyam Decode script directly from a topic prompt. You MUST first:
1. Run `shyam-decode-viral-intelligence` (check P1/P2 watchlist in `RANKED_25.md`, `SOURCES.md`, `INTERNATIONAL_PLAYBOOK.md`, and `HOOK_PLAYBOOK.md` >=18/20 critique).
2. Run:
```powershell
python retention_studio/pre_script_brief.py --episode EPXXX --topic "..." --format showcase
```
and pass the resulting `brief_id` into `retention_studio/script_engine.py`.

## 12-Step Pre-Script Protocol
1. Refresh/probe authorized audience data (`analytics_collector.probe_api_capabilities`).
2. Load comparable historical reels from `reel_registry`.
3. Retrieve original scripts, `attention_plan.json`, and `qa.py` reports.
4. Analyze `hook_intelligence` (strong vs weak hooks).
5. Analyze real `retention_curves` where available (never invent missing curves).
6. Identify open/historical `defect_tracker` items.
7. Retrieve applicable `attention_principles` (26 CoComelon-adapted rules).
8. Retrieve validated `learning_memory` items (`L0`–`L4`).
9. Define what to repeat, avoid, and test in this episode.
10. Collect genuine evidence paths & SHA-256s for the new topic.
11. Generate `pre_script_brief.json` labeled `AUDIENCE_BACKED` or `PROVISIONAL_NO_AUDIENCE_DATA`.
12. Save brief to D1/SQLite (`pre_script_briefs`) for Google Sheets sync.
