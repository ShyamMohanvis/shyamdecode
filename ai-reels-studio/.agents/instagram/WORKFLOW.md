# End-to-End Channel Production Workflow

Connects the adapted `instagram-agent-skill` pack (`.agents/skills/ig-*`) to the
`my-animation` Motion Canvas + Open-Source Hindi TTS + WhisperX + FFmpeg production
pipeline governed by `CHANNEL_RULEBOOK.md` and `studio/weekly.config.json`.

## Connected Pipeline

1. **Weekly Calendar & History Check — `/ig-plan`**
   - Reads `CHANNEL_RULEBOOK.md`, `.agents/instagram/voice.md`, `.agents/instagram/swipe.md`, `.agents/instagram/log.md`, and `output/weekly/published_history.json` (prevents repeating completed topics such as Bhagavad Gita 2.47 `gita30`).
   - Supports **standalone Reels** across 5 pillars (`30–45s`, `CHANNEL_RULEBOOK.md`) or the **7-pillar Weekly Indian Spiritual Storytelling Studio** (`55–80s`, `.\.venv-tts312\Scripts\python.exe -m scripts.weekly.run_weekly plan --week YYYY-Www`).
   - Writes `.agents/instagram/plan.md` (standalone) and `output/weekly/<week>/metadata/publishing_calendar.md` (weekly studio).
   - *Repurposing option — `/ig-repurpose`*: Breaks down long discourses, academic papers, or multi-scene scripts into standalone `30–45s` or `55–80s` documentary angles.

2. **Topic & Hook Research — `/ig-viral`**
   - Evaluates public Hindi/Indian spiritual & history reels/shorts using outlier multiples (`views / account median`) via `python .agents/skills/ig-viral/swipe.py`.
   - Captures structural patterns into `.agents/instagram/swipe.md`.
   - **Rulebook §9 gate:** Any historical or scriptural claim encountered in viral research MUST be independently verified against Tier 1–5 primary sources before scripting.

3. **Stage 1 Primary Source Verification — `scripts/research_fetch.py` & Weekly Research Verifier**
   - Standalone episode: `.\.venv-tts312\Scripts\python.exe scripts/research_fetch.py --episode <slug> --iitk <ch.v>` or `--url <tier1-5-url> --pillar <1-5>`.
   - Weekly 7-episode slate: `.\.venv-tts312\Scripts\python.exe -m scripts.weekly.run_weekly research --week YYYY-Www`.
   - Locks Sanskrit verses, primary passages, critical edition checks, and citations into `assets/research/<slug>/` or `output/weekly/<week>/research/<ep>/`. Rejects unverified scripts.

4. **Stage 2 & 3 Hindi Script & Beat Sheet — `/ig-reel`**
   - Selects hook angles from `.agents/skills/ig-reel/hooks.json` (adapted for Hindi spiritual documentary framing).
   - Scores Hindi hooks via `python .agents/skills/ig-reel/hookscore.py` (Devanagari-aware documentary scoring).
   - Drafts natural Devanagari scripts (`CHANNEL_RULEBOOK.md §5`: `0–2s Hook`, `2–7s Curiosity`, `7–25s Story & Evidence`, `25–35s Reveal`, `35–45s Takeaway` — scaled proportionally to 6 beats / `55–80s` in Weekly Studio while keeping explicit tradition distinctions).
   - Times speech + natural Hindi documentary pauses via `python .agents/skills/ig-reel/beats.py --target 35` (or `--target 65` for Weekly Studio 55–80s episodes).
   - Produces a Motion Canvas scene-by-scene visual beat sheet & safe-zone on-screen cards.

5. **Natural Hindi Writing Review — `/ig-human`**
   - Cleans machine artifacts safely without corrupting Devanagari ZWJ/ZWNJ or Sanskrit verses via `python .agents/skills/ig-human/humanize.py --report`.
   - Evaluates natural Hindi documentary cadence & AI-calque density via `python .agents/skills/ig-human/detect.py` (does NOT apply English contraction or TitleCase rules to Hindi).

6. **Instagram Caption & Citation Checks — `/ig-caption`**
   - Drafts the Hindi/bilingual Instagram caption with mandatory `स्रोत:` primary citation (no dead raw URLs in IG caption), single non-bait ask, `<= 5` specific hashtags, and 125-char visible feed window preview via `python .agents/skills/ig-caption/caption.py`.

7. **Stage 4–7 Production (Voice Gate + Motion Canvas + FFmpeg)**
   - **Voice Gate (`studio/weekly.config.json`):** Kokoro (`hm_omega`) is disabled as weekly default (`use_kokoro_default: false`) and preserved only for existing standalone compatibility (`src/gita30/`). Weekly Studio requires explicit user approval (`voice.approved: true`) after auditioning open-source male Hindi candidates (`IndicTiny indic_tiny_hindi`, `Piper hi_IN-rohan-medium`, or `Indic Parler-TTS Rohit`) at `~0.92` speed (`run_weekly.py audition`).
   - **Audio Mix & Ducking:** Tanpura/ambient bed + sidechain compression + EBU R128 `-16 LUFS` (`scripts/weekly/audio_master.py` / `scripts/build_gita30_audio.py`).
   - **Pronunciation QA & Alignment:** WhisperX Hindi ASR QA + forced alignment (`npm run audio:qa` / `scripts/align_and_qa_hindi.py`).
   - **Motion Canvas Animation:** `1080x1920`, `30 FPS`, permanent Chitrakatha / Rulebook palette & safe zones (`src/weekly/` + `scripts/weekly/render_episode.mjs`, or standalone `src/`).
   - **FFmpeg Render & QC:** H.264 + AAC 48 kHz composition and automated verification (`scripts/weekly/qc_weekly.py` / `scripts/qc_check.py`).

8. **Manual Publishing & Weekly Analytics — `/ig-audit`**
   - **Human publishes manually.** No automated posting, commenting, following, or mass DMing.
   - Weekly review of real Instagram Insights (`hold@3s`, `average watch time`, `completion rate`, `sends/reach`, `saves/reach`, `follows/reach`, `outlier multiple`) using `CHANNEL_RULEBOOK.md §16` single-variable testing over meaningful samples (~20 videos).

## Licensing & Safety Boundaries

- Original skill pack MIT License preserved at `.agents/instagram/LICENSE` (Copyright 2026 Jake Schincariol).
- Zero paid APIs or external SaaS dependencies introduced.
- Zero automated Instagram actions or scraping.
