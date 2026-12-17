# Production & Reel Log

Tracks approved scripts, hook formulas, verified primary sources, and real
post-publish performance metrics for `/ig-plan` and `/ig-audit`.

Rules:
- Never invent engagement metrics, dates, or source citations.
- Log a Reel only after Stage 1 source verification and user approval.
- Sync completed/published `topic_id` entries with `output/weekly/published_history.json` so `/ig-plan` and `scripts/weekly/topic_planner.py` never repeat recently published topics (e.g. `myth_vs_source_gita_renounce_action` recorded from `output/gita-247-30s-final.mp4`).
- Fill `Published Metrics` strictly from real Instagram Insights.

| Date | Episode Slug | Pillar (1–5) | Hook Formula | First Line (Hindi) | Primary Source Verified | Target Dur | Status | Published Metrics (Real Insights Only) |
|---|---|---|---|---|---|---|---|---|
| 2026-11-10 | `gita30` (`myth_vs_source_gita_renounce_action`) | 1 (Bhagavad Gita) | #7 Wrong Way, Right Way / Misconception | क्या गीता केवल इतना कहती है: फल की चिंता मत करो? | `https://heritage.iitk.ac.in/SBG/2.47` | 30.0s | Rendered locally (`src/gita30/`, `output/gita-247-30s-final.mp4`); recorded in `output/weekly/published_history.json` | Not logged / user to enter real Insights if published |
