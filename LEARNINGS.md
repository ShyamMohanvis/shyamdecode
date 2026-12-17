# LEARNINGS.md — Consolidated Creative & Technical Intelligence

> **Evidence Policy:** Every item under **Verified Learnings** is backed by recorded rulebooks, defect registers, QA reports, or code/benchmark evidence in this repository. Speculative ideas are separated into **Proposed Improvements**.

---

## 1. Visual Identity & Aesthetic Evolution (Verified)

1. **Current Approved Standard — `SHYAM_HYBRID_NAVY_KALLAWAY`** (`.agents/rules/shyam_decode_video_style.md`, verified across EP030–EP032):
   - **Canvas:** Midnight Navy (`#080B14`) parallax dot-grid canvas (`#bgCanvas`) with mood-interpolated radial spotlights (Electric Blue `#3B82F6` / Cyan `#38BDF8` for neutral/setup, Crimson `#EF4444` for problems/traps, Emerald `#22C55E` for solutions/results).
   - **Typography:** Bold `Inter` (`800` weight, `-0.04em` tracking, `#FFFFFF`) paired with `Georgia Italic` (`#F1F5F9` / `#4ADE80` / `#FCA5A5`) for editorial contrast, plus `Consolas` / monospace for CLI/code.
   - **Cards & Connectors:** Glowing dark navy glass cards (`rgba(13, 19, 34, 0.94)`, radius `26px`, `2.5px` semantic glow borders) + `#FFFDF7` light CTA input cards + flush `#world-wires` Bezier connectors with glowing port `<circle>` nodes directly touching card borders (zero floating gaps).
2. **Legacy Alternate — `SHYAM_WARM_RED_EDITORIAL_V2`** (`brand/shyam_decode_editorial_v2/01_GLOBAL_BRAND_BIBLE.md`):
   - Warm Cream (`#ECD794`) + Editorial Red (`#AE0805`) paper plates. Do not restore cream-and-red for new Shyam Decode Reels unless explicitly requested.
3. **Zero Ghost Typography / Zero Watermarks:**
   - Giant faded background words (e.g., `"ANTIGRAVITY"`, `"ANTIGEM"`, `"COMMENT"`, `"NO PC"`) and lens-flare/laser-HUD clutter degraded readability and were banned (`01_GLOBAL_BRAND_BIBLE.md`, `shyam_decode_video_style.md`).

---

## 2. Spatial Layout & Mobile Safe-Zone Learnings (Verified)

1. **Strict Vertical Grid (1080×1920):**
   - Eyebrow Zone: `Y = 100..140`
   - Headline Zone: `Y = 160..330`
   - Hero Visual Zone: `Y = 380..1340`
   - **Mandatory Clearance Gap:** `Y = 1340..1515` (`>= 150px` empty space between card bottoms and subtitle banner — prevents badge/card collisions).
   - Subtitle Banner Zone: `Y = 1517..1643` (`cy = 1580`, max height `126px`)
   - Footer Rail Zone: `Y = 1740..1800` (Rail at `Y = 1750`, `@shyam.decode` handle)
   - Social Safe Margins: Top `100px` (`180px` in `LOCKED_ANIMATION_PIPELINE.md` for upper-third docks) and bottom `140px` (`360px` for dense docks) kept clear of Instagram/YouTube UI.
2. **3:4 Profile Grid Safe Cover Rule (Frame 0):**
   - Instagram center-crops `9:16` (`1080×1920`) covers to `3:4` (`1080×1440`, trimming `240px` top and bottom) on the main profile grid.
   - **Fix:** Center Frame-0 cover headlines strictly inside `X: 90..990, Y: 300..1580` (`editorial_v4/qa_gate.py` automatically draws this overlay in `frame0_3x4_safe.png`), and never leave `UNVERIFIED` or debug labels on Frame 0.

---

## 3. Typography, Captions & Emoji Defects (Verified)

1. **Latin Hinglish > Raw Devanagari in Automated Pipelines:**
   - Raw Devanagari in PIL/FFmpeg without HarfBuzz/Raqm produced decomposed/broken matras (`कयिा`, `लेकनि`) (`01_GLOBAL_BRAND_BIBLE.md`).
   - **Fix:** Render compact 2–4 word **Latin Hinglish** captions (`Inter` Bold / `Segoe UI` Bold, `#F8FAFC` with `#FBBF24` gold keyword highlights) inside a dark translucent pill (`rgba(11, 15, 25, 0.92)`, radius `20px`).
2. **Zero System Emoji Fallbacks (Zero Tofu):**
   - Relying on OS emoji fonts caused unrendered unicode boxes (`▯`) (`ai-reels-studio/LOCKED_ANIMATION_PIPELINE.md`).
   - **Fix:** Render icons, arrows, crowns, and checkmarks as explicit vector geometry / SVG / tested ASCII (`[+]`, `[OK]`).

---

## 4. Hook, Pacing & Retention Learnings (Verified)

1. **45–55s Viral Suspense Arc (6 Phases)** (`.agents/rules/shyam_decode_video_style.md`):
   - **0–5s Shock Hook:** Show final cinematic result immediately; spoken hook within first `1.8s`, on-screen text at Frame 1. Start at `70/100` tension on Frame 0 (zero intro greetings).
   - **5–12s Before/After Disbelief:** Split-screen raw input vs final output (`ZERO VIDEO SHOOT`).
   - **12–16s Cost Shock Agitation:** Giant instant-reading numbers (`Rs 30k - 50k` vs `Rs 0 FREE`) instead of 10-line breakdown lists.
   - **16–28s Secret Tool Reveal:** Clean `9:16` crop of authentic tool UI/canvas.
   - **28–38s Free Quota & Warning Trap:** Practical limits + what 90% do wrong.
   - **38–48s Interactive CTA Simulator:** Animated typing comment box (`KEYWORD|` + `POST`) + infinite loop closure back to Beat 1.
2. **Pattern Interrupts & Geometry Alternation:**
   - Never hold a single static frame > `3.6s` (`STUDIO_VIRAL_OS.md`) — EP002 Defect `01 P1` showed holding static numerals for `11.6s` kills muted-viewer comprehension (`EP002_CREATIVE_DEFECT_REGISTER.md`).
   - Alternate between **Hero Proof/Video**, **Data Diagram**, **Contrast Plate**, and **UI Mockup** so consecutive beats never repeat identical card geometry (`02_MOTION_RULEBOOK.md`).
   - Place a **Headfake Contrast / Proof Rehook** every `8–12s` (`Peak -> Release -> Peak -> Release`).
   - Minimum readable hold: `1.2s – 1.5s` (`36–45 frames` @ 30fps) on settled hero results (`SHYAM_CODE_ONLY_MOTION_RULEBOOK.md`).

---

## 5. Motion Engineering & Audio Synchronization (Verified)

1. **Deterministic Seek-Safe Rendering (`editorial_v4` + `motionmaxxing`):**
   - `editorial_v4/renderer.mjs` runs `Motion.selfTest()` + DOM layout inspection before capture, uses JPEG transport (`--format jpeg --quality 92`) by default (PNG optional for lossless), supports `--draft` (`0.5x` scale), `--from/--to` scene slicing, and atomic `.part.mp4` writes.
   - `editorial_v4/intelligence/motion_intel.sqlite` indexes **1,470 canonical techniques** across 9 domains (`product_demos`: 339, `animated_typography`: 280, `coding_tutorials`: 241, `procedural_3d`: 233, `ai_workflows`: 101, `transitions`: 100, `hooks`: 75, `sound_sync`: 65, `camera_choreography`: 36), with `1,378` code-only compatible (`INTELLIGENCE_REPORT.md`).
2. **Audio & Voiceover Integrity:**
   - Target loudness: `-14.0` to `-15.0 LUFS`, Max True Peak `-1.0` to `-1.5 dBTP`, music ducked `-18` to `-19 dB` (`duck_db = 11.0`) under VO (`config/editorial_v4.json`, `LOCKED_ANIMATION_PIPELINE.md`).
   - Foley click/thud transients must align within `±1 frame` (`< 33ms`) of the visual lock frame.
   - Never fabricate or alter locked Viraj voiceovers, and never claim cost-free access or DM delivery without verifying the live endpoint (`EP002_CREATIVE_DEFECT_REGISTER.md` Defect `06 P0`).

---

## 6. Distribution & Conversion Learnings (Verified)

1. **IST Publishing Windows** (`.agents/rules/shyam_decode_video_style.md`):
   - **Weekend Champion (Sat/Sun):** `01:30 PM IST` (empirical channel proof: Sat `02:20 PM IST` generated `3,754` views, `25×` baseline).
   - **Weekday Evening (Tue/Wed/Thu):** `06:15 PM IST`.
   - **Weekday Lunch (Mon–Fri):** `12:45 PM IST`.
   - **Banned:** `11:30 PM – 07:00 AM IST` (chokes initial 60-min seed test).
2. **Follow-Gated Comment-to-DM Rules:**
   - Every trigger keyword must be `>= 3` characters (2-char keywords like `YT`/`AD`/`AI` are rejected with HTTP `400`).
   - Keep IG captions to **3–4 lines** above `... more`, zero competing `"Link in bio"` asks, `<= 5` hashtags, unified handle `@shyam.decode`.

---

## 7. Proposed Improvements (Not Yet End-to-End Verified in Production)

- **Linux Cloud Font Parity Pack:** Bundling open-source `Inter` + `JetBrains Mono` `.ttf` files in `assets/fonts/` (currently `shared/fonts.py` falls back cleanly to `DejaVu` / `Liberation` on Linux when `Inter` is not pre-installed).
- **Automated `editorial_v4` Unit Test Coverage:** Adding headless Chromium smoke tests in CI alongside the 119 existing Python tests (`ai-reels-studio`, `qa/reel-quality`, `retention_studio`).
