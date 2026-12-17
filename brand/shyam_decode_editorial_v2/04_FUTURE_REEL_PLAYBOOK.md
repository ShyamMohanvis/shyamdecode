# Future Reels: Production Playbook & Viral Suspense Template (Locked)

## 1. Script-Driven Visual Direction (Replaces Fixed 7-Slot Template)

Do NOT force every reel into a single hardcoded 6- or 7-slot layout. Run `ai-reels-studio/src/director/render_director.py` (`direct_and_render`) on the approved narration to generate script-specific compositions, vary opening/middle/ending geometry naturally from semantic relationships, and retrieve only matching techniques from `brand/shyam_decode_editorial_v2/animation_techniques.json` (preserving `SHYAM_HYBRID_NAVY_KALLAWAY`, 45–55s target pacing, and zero bullet walls).

---

## 2. Nine-Stage Production Workflow

1. **Intake & Script Approval:**
   - Run `shyam-decode-viral-intelligence` (`RANKED_25.md`, `SOURCES.md`, `INTERNATIONAL_PLAYBOOK.md`, `HOOK_PLAYBOOK.md` >=18/20) + `retention_studio/pre_script_brief.py`.
   - Write hook options, beat sheet, on-screen text, and narration.
   - **Script Approval Gate:** NO audio generation without explicit user approval.
2. **Audio Synthesis & Calibration:**
   - Synthesize narration with ElevenLabs Viraj (`3AMU7jXQuQa3oRvRqUmb`) at 1.15× speed.
   - Target spoken duration: **45 to 50 seconds**.
   - Master audio mastering: Normalize to **-15.0 LUFS**, true peak **-1.0 dBTP**, duck background music by -18 dB during speech.
3. **Asset Collection & Authentic Recording:**
   - Real product photography / authentic input asset.
   - Real tool execution via browser/MCP automation. Capture genuine 9:16 vertical canvas or timeline.
   - Extract raw video frames at 30 FPS.
4. **Layout & Collision Pre-Check:**
   - Verify all on-screen elements adhere to the locked vertical safe grid.
   - Ensure minimum 150px clearance between visual cards and subtitle banner.
   - Zero overlapping badges or multi-line paragraphs.
5. **Clean Latin Hinglish Subtitles:**
   - Write concise, punchy Latin Hinglish captions for each beat.
   - Test that line lengths fit inside the 960px banner (`Segoe UI Bold` 34pt).
6. **Master Video Rendering:**
   - Render full 1080×1920 @ 30 FPS video with NVENC hardware acceleration (`render_epXXX.py`).
7. **Automated QA Extraction:**
   - Extract 9 key timestamps spanning all narrative phases.
   - Generate official 3×3 QA contact sheet (`contact_sheet.png`).
8. **Technical Quality Gate Verification:**
   - FFprobe check: exact duration (45–55s), resolution (1080×1920), codec (H.264/AAC).
   - Visual inspection: zero collisions, zero broken matras, clean 2.5D cards, clean background.
9. **Release Packaging & Distribution:**
   - Save final MP4 to `final/shyam_decode_epXXX_title.mp4`.
   - Publish complete release report with artifact links.
   - Enforce **Golden Publishing Timing (IST)**:
     - Weekend Champion Window: **01:30 PM IST** (Peak: 02:00 – 04:30 PM IST).
     - Weekday Evening Window: **06:15 PM IST** (Peak: 07:00 – 09:30 PM IST).
     - Weekday Lunch Window: **12:45 PM IST** (Peak: 01:15 – 02:30 PM IST).
     - Strictly ban uploads between **11:30 PM and 07:00 AM IST**.
10. **Live Comment-to-DM & Profile Conversion Hookup (Mandatory Same-Session Step):**
   - Immediately after publishing on `@shyam.decode`, open `https://ig-comment-dm.limitedmasterpiece.workers.dev/a/37381d68ca2a0869957289f9f787cfa4/app/automations/new`, select **`@shyam.decode`**, click `Refresh posts`, and bind the published post/reel.
   - Configure trigger keywords (all **`>= 3` characters**; include `GUIDE`, `LINK`, `PROMPT`, `SETUP`), toggle **Follow Gate ON** (`Require verified Instagram follow`), set `Resource URL` + verified Final DM kit, enable **`Active Status` (`Live`)**, and mirror in `automations/resources.py`.
   - Ensure Frame-0 cover fits Instagram's **`3:4` grid crop (`X: 90..990, Y: 300..1580`)** with zero `UNVERIFIED` badges and use compressed 3-line captions (`Follow karke comment karo "<KEYWORD>"`).


---

## 6. V2.1 Kallaway + Obsidian-Alabaster Production Preset (Locked from EP018)

For upcoming Shyam Decode Reels, reuse the verified templates in `brand/shyam_decode_editorial_v2/templates/`:
- **Voiceover & Zero-Silence Pipeline:** [`viraj_zero_silence_tts_template.py`](templates/viraj_zero_silence_tts_template.py)
  - Always run `silenceremove=start_periods=1:start_threshold=-38dB:start_silence=0.03:stop_periods=-1:stop_duration=0.06:stop_threshold=-38dB` on every synthesized ElevenLabs chunk (plus `0.05–0.08s` micro-gaps) before `loudnorm=I=-16.0:TP=-1.0:LRA=7.0` and export `voice_timestamps.json` for 1:1 phrase-synced animation.
- **Kallaway Open-Canvas & Color-Graded Renderer:** [`kallaway_obsidian_master_template.py`](templates/kallaway_obsidian_master_template.py)
  - **Alternating Geometry:** Never repeat bordered boxes across consecutive beats (`Full-Width Split-Screen` → `Borderless Curved Bezier DivergingPaths` → `Open-Canvas Command Hub + Vector-Icon Pillars` → `Tight-Fitted Dark Browser Mockup` → `Unified Single CTA Spotlight Card`).
  - **Color & Grading:** Apply the 5-step S-curve + warm split-tone LUT across embedded clips/screenshots, Obsidian (`#0E1016`) multi-radial Amber/Indigo mesh + Alabaster (`#F4EFE6`) plates, and explicit Rec.709 (`-colorspace bt709 -color_primaries bt709 -color_trc bt709`) export tags.
  - **Minimalist & Privacy Rules:** Keep subtitles to 3–6 words with inline `#F5B82E` gold highlights, strip redundant helper text inside cards, and NEVER expose live Cloudflare Worker or internal URLs in browser chrome headers (use clean labels like `COMMENT-TO-DM AUTOMATION · LIVE`).

---

## 7. V2.2 Hybrid `C → A → B` Chromium Motion Engine (Locked from EP019)

Replace static Pillow box-drawing with deterministic **HTML5 + CSS3 3D + SVG + Playwright Chromium → FFmpeg (`bt709`)** rendering ([`hybrid_chromium_master_template.py`](templates/hybrid_chromium_master_template.py)):
- **Zero Template Recycling Rule (MANDATORY):** NEVER reuse the same 6-scene layout skeleton across consecutive episodes. Every episode must use a **topic-native visual metaphor** (e.g., *GitHub PR Diff + Parallel Cloud VMs + RAM Gauge* for Jules; *Live Audio Waveform + PDF Stack* for NotebookLM; *Speedometer + Router UI* for WiFi stunts).
- **Beat 0 (`0–4s`, Style C Kinetic Hook):** Deep Red radial mesh + spring-overshoot kinetic typography + `3:4` grid-safe price/result shock card.
- **Beats 1 & 3 (Style A SaaS 3D UI Motion):** `perspective(1400px) rotateX/Y` glass UI windows, animated SVG data packets, and staggered spring row reveals.
- **Beats 2 & 3 (Style B Infinite 2D Mind-Map):** Dot-grid 2D world where the camera physically pans & zooms (`translate/scale`) across nodes as SVG bezier wires draw themselves (`stroke-dashoffset`).
- **Beat 4–5 (Style C+A Contrast & CTA):** Glassmorphic honest-rule cards + animated typing CTA simulator (`Follow Gate Active`).
