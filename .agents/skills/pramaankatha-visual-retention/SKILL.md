---
name: pramaankatha-visual-retention
description: Mandatory pre-script audience learning and code-only visual edit planning for PramaanKatha. Preserve the existing animation engine and approved style, and use actual retention only where available.
---
# PramaanKatha visual retention director

Read README.md, references/EDITING_GRAMMAR.md, references/PRINCIPLES.md, references/DASHBOARD.md and references/INTEGRATION.md in the kit root. Use pk.py; do not copy its synthetic fixtures into production.

1. Before every new script, fetch authorized PramaanKatha analytics and previous scripts, encoded outputs, scene timelines and QA. Generate a timestamped brief with `pk.py brief`; inspect the corresponding footage at measured retention changes. If metrics are absent, use a provisional brief, not simulated data. Preserve brand-separated cohorts and metric definitions.
2. Check story source, narrative sequence, adaptation, natural Hindi and pronunciation. Select the KATHA structure (curiosity, character, tension, revelation, aftermath). For a new episode, compare three internal scripts with the brief. For an existing approved script/audio, DO NOT rewrite or regenerate it merely to test visual edits.
3. Freeze existing animation implementation, models, rig, materials, textures, lighting, animation curves, character bible and shot files with an independent reviewer-controlled manifest. Do not modify these or add image/video generation, a new renderer or a paid dependency. New episodes may be animated only by the existing approved code pipeline as normal, BEFORE freezing their approved shot inventory.
4. Edit only downstream shot assembly: select existing shots, cut on action, use reaction/detail inserts if already rendered, vary framing with safe crop, adjust cut placement, hold for meaningful expression, restrained transitions. No speed ramps, changed fps, new motion, visual effects, character modifications, voice or music edits in a visual-only experiment. Never reorder narrative beats against the approved voice.
5. Validate frame-accurate edit decision list with `pk.py check`; compare candidate and baseline with `pk.py compare`. A valid plan is not release approval. Render via existing code-based editor; independently inspect full encoded video, safe framing, audio sync, source accuracy, CTA and approved asset hashes. Run existing QA V2 unchanged, including fresh-file release gate. No automatic publication.
6. Log all observations and decisions, link actual reports to existing D1/Sheets sync, and learn before the next script. No retention inference from motion. Three repair attempts maximum, escalate blockers. Do not deliver intermediate versions.

V2: Follow references/V2_OPERATIONS.md. Use `workflow.py prescript` and `scripts` for actual new-script handoff; all eligible historical footage and scripts must be independently inspected, with no-curve observations labeled unavailable. Scope learning memory and require reviewed evidence before promoting rules. Use `workflow.py fresh-compare`, pinned narration beat windows, and `media_verify.py` on actual outputs rather than cached reports. Queue report IDs via local outbox, then actual authorized D1 readback. Never modify protected animation or approved audio. No candidate automatically approved by these tools.

Visual Variety & Anti-Uniformity (Additive): Never reuse the same uniform static framing across consecutive beats or episodes. Use `beat_windows` to rotate framing scales (Wide Establishing -> Medium Two-Shot -> Tight Close-Up -> Reaction Insert -> Detail Crop) via existing shot selection, bounded safe crops, and purposeful holds without modifying the Canvas 2D engine, rigs, or approved audio.

Animation Lock Gate: Before producing or rendering any upcoming PramaanKatha video, run `python -B "d:\Video maker\reel\tools\verify_animation_lock.py"` to confirm `ANIMATION_LOCK.json` (`143` files in `src/renderer` and `assets/characters`) is intact.

Katha Anante & Studio Craft Upgrades (2026-12-08):
- **Cold-Open Before Title:** Start `0–3s` on visual conflict/motion (symbolic prop, rising peak, padlock, counter) before revealing the Frame-0/marquee title banner.
- **Symbolic Props & Transitions:** Use code-drawn visual metaphors (flipping day counters, glowing gaze rays, vertical-slat curtain wipes, dark radial spotlights) and highlight 1–2 key words per subtitle cue in warm gold/cyan.
- **Audio & Color Grade:** ElevenLabs-only narration (locked, no offline fallback) over a frequency-carved (`140Hz–3200Hz`), sidechain-ducked background bed (`-15.5 LUFS`) + Rec.709 film `curves`/split-tone color grade.
