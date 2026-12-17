# AGENTS.md — Shyam Decode Animation Engine (Cloud & Local Agent Operating Guide)

> **Primary Directive:** You are operating inside the **Shyam Decode Animation Engine** (`shyamdecode`). Before writing any new animation, scripting, audio, QA, or distribution code, **discover and reuse** the existing skills, motion primitives, brand tokens, and QA gates documented here.

---

## 1. Mandatory Pre-Flight: Discover Before Building

1. **Read `SKILL_INDEX.md`** first to locate the exact skill (`SKILL.md`) for your task (103 indexed skills across `.agents/skills/` and `ai-reels-studio/.agents/skills/`).
2. **Read `LEARNINGS.md`** to avoid repeating documented creative, layout, audio, and rendering defects.
3. **Read `QUALITY_STANDARDS.md`** and `brand/shyam_decode_editorial_v2/01_GLOBAL_BRAND_BIBLE.md` before designing any scene.
4. **Query the Motion Intelligence DB** (`editorial_v4/intelligence/motion_intel.sqlite` via `python editorial_v4/intelligence/query_intel.py "<query>"`) — 1,470 canonical motion techniques are already indexed with recipes and attribution.
5. **Never bypass existing QA gates:** Run `qa/reel-quality/qa.py` and `ai-reels-studio/tools/lint-motion.mjs` before declaring any render ready.

---

## 2. Which Engine Should You Use?

| Use Case | Engine / Module | Entry Point |
| :--- | :--- | :--- |
| **Hybrid Navy Kallaway / GSAP + Chromium CDP Reels (Latest Standard)** | `editorial_v4` + `motionmaxxing` | `editorial_v4/pipeline.py`, `editorial_v4/renderer.mjs` |
| **Pure Python Pillow Procedural Reels (Zero Browser / CPU-only)** | `viral_motion_engine.py` / `shyam_decode_v2_core.py` | `ai-reels-studio/src/rendering/viral_motion_engine.py`, `brand/shyam_decode_editorial_v2/templates/shyam_decode_v2_core.py` |
| **TypeScript / Motion Canvas / Remotion Scenes** | `ai-reels-studio` | `ai-reels-studio/src/scenes/`, `ai-reels-studio/scripts/render.js` |
| **Pre-Script Retention & Learning Gate** | `retention_studio` | `retention_studio/pre_script_brief.py`, `retention_studio/script_engine.py` |
| **Automated Technical & Motion QA** | `qa/reel-quality` + `editorial_v4/qa_gate.py` | `qa/reel-quality/qa.py`, `ai-reels-studio/tools/lint-motion.mjs` |

---

## 3. Non-Negotiable Production Rules

1. **Code-Only Deterministic Rendering:**
   - All primary motion must be driven by deterministic code (fixed frame timestamps, cubic Bezier / GSAP timelines, seeded RNG).
   - Zero AI video diffusion slop, zero unseeded randomness, zero system-emoji tofu (`▯` — use vector shapes or tested ASCII/fonts).
2. **Visual Identity & Spatial Separation (1080×1920 Vertical):**
   - **Current Approved Aesthetic:** `SHYAM_HYBRID_NAVY_KALLAWAY` (`.agents/rules/shyam_decode_video_style.md`) — Midnight Navy `#080B14` dot-grid canvas, radial semantic spotlights (Electric Blue `#3B82F6`, Crimson `#EF4444`, Emerald `#22C55E`), Bold Inter + Georgia Italic + Consolas, flush `#world-wires` Bezier connectors.
   - **Warm Red Editorial V2 (Legacy/Alternate):** `SHYAM_WARM_RED_EDITORIAL_V2` (`brand/shyam_decode_editorial_v2/`) — Warm Cream `#ECD794` + Editorial Red `#AE0805`. Never mix palettes in the same episode.
   - **Strict Vertical Zones:** Eyebrow `Y=100..140`, Headline `Y=160..330`, Hero Visual `Y=380..1340`, **Mandatory Clearance Gap `Y=1340..1515` (>=150px empty)**, Subtitle Banner `Y=1517..1643` (`cy=1580`), Footer Rail `Y=1740..1800`.
   - **3:4 Profile Grid Cover Safe Box (Frame 0):** Center Frame-0 headlines inside `X: 90..990, Y: 300..1580` with ZERO `UNVERIFIED` or debug labels.
3. **Captions & Language:**
   - Latin Hinglish spoken narration / compact 2–4 word Latin Hinglish subtitles (`Inter` Bold / `Segoe UI` Bold, `#F8FAFC` + `#FBBF24` gold highlights). Avoid raw Devanagari in automated PIL/FFmpeg pipelines without HarfBuzz/Raqm.
4. **Audio & Sync:**
   - Broadcast normalization: `-14.0` to `-15.0 LUFS`, Max True Peak `-1.0` to `-1.5 dBTP`.
   - Foley/SFX transients locked within `±1 frame` (`<33ms`) of visual lock.
   - Never fabricate or alter locked Viraj voiceovers without explicit owner approval.
5. **Handle & Brand Isolation:**
   - Unified handle everywhere: **`@shyam.decode`** (never `@shyamdecoded`).
   - This repository strictly serves Shyam Decode; do not mix unrelated brands.
6. **Human Approval Gates:**
   - Automated QA passing (`PASS`) NEVER equals creative or publish approval. Leave `review_checks` as `UNKNOWN` (`PENDING_HUMAN_REVIEW`) until the owner explicitly approves.

---

## 4. Environment & Portability

- Set `SHYAM_DECODE_ROOT` to the cloned repository path (defaults automatically to the repo root).
- Set `SHYAM_FONT_DIR` if using custom fonts; otherwise `shared/fonts.py` resolves `assets/fonts/`, Linux (`DejaVu` / `Liberation` / `Inter`), Windows (`C:/Windows/Fonts`), and macOS fonts automatically.
- For `editorial_v4` headless Chromium rendering on Linux, set `CHROME_PATH` or run `npx playwright install chromium` (auto-discovered by `.agents/skills/motionmaxxing/scripts/_cdp.mjs`).
- Never commit `.env`, API keys, session cookies, or large `.mp4`/`.wav` build artifacts.
