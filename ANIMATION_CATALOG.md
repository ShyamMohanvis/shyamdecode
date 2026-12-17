# ANIMATION_CATALOG.md — Engines, Components & Usage Examples

This catalog documents the available animation engines, reusable visual components, motion curves, and runnable examples in `shyamdecode`.

---

## 1. Core Animation Engines

### A. Editorial Motion V4 (`editorial_v4/`) — HTML/CSS/GSAP + Chromium CDP
Best for **Hybrid Navy Kallaway** reels (`#080B14` dot-grid, glass cards, Bezier `#world-wires`, GSAP timelines, deterministic frame capture).
- **Key Files:**
  - `editorial_v4/pipeline.py` — `render_v4_reel(spec, vo_wav, out_dir, out_mp4, fmt="jpeg", draft=False, scenes_filter=None)`
  - `editorial_v4/renderer.mjs` — Deterministic CDP capture + FFmpeg H.264/bt709 encode + `--draft` (`0.5x`) + `--from/--to` slicing
  - `editorial_v4/scene_builder.py` & `editorial_v4/components.js` & `editorial_v4/v4.css` — Scene & component builders
  - `editorial_v4/qa_gate.py` — `run_v4_qa(...)` (runs `look.py`, `lint.mjs`, `qa/reel-quality/qa.py`, and Frame-0 `3:4` crop overlay)
  - `editorial_v4/intelligence/query_intel.py` — FTS5 search across 1,470 motion techniques:
    ```bash
    python editorial_v4/intelligence/query_intel.py "kinetic typography"
    ```

### B. Locked Viral Motion Engine (`ai-reels-studio/src/rendering/viral_motion_engine.py`) — Pure Python Pillow + NumPy + FFmpeg
Best for **100% CPU-only procedural rendering** without a browser (0-to-1080×1920 @ 30fps).
- **Included Components:**
  - `make_cubic_bezier(x1, y1, x2, y2)` — Exact CSS/Remotion cubic Bezier evaluator (Newton-Raphson + bisection)
  - `2×2 Performance Grid` — Top-row Cyan (`#38BDF8`) high-retention spline (`>= 78%`) vs Bottom-row Amber (`#F59E0B`) cliff-drop (`<= 20%`)
  - `Micro Tinted Word-Highlight Caption Engine` — Upper-third dock (`Y ≈ 145`) with `6px` radius translucent pill + `2.5px` corner selection handles
  - `Dynamic Continuity Zoom & Radial Sunburst / Focus Vignette`
- **Example Script:**
  ```bash
  cd ai-reels-studio
  python scripts/build_5s_cookin_code_demo.py
  ```

### C. Editorial Motion V2 & Warm Red Templates (`brand/shyam_decode_editorial_v2/templates/`)
- `shyam_decode_v2_core.py` — Locked `SHYAM_WARM_RED_EDITORIAL_V2` primitives, `PaperPlate`, `SubtitleBanner`, `ProgressRail`, `validate_attention_plan`, `reconcile_attention_plan`, SRT/narration validators
- `kallaway_diagrams.py` — Reusable Kallaway-style diagrams (Hero Visual Zone `X=60..1020, Y=380..1340`)
- `kallaway_obsidian_master_template.py` — Voice-synced Obsidian/Alabaster master template
- `hybrid_chromium_master_template.py` — Hybrid Chromium master template
- `viraj_zero_silence_tts_template.py` — ElevenLabs Viraj TTS + `loudnorm` template

### D. TypeScript / Motion Canvas / Remotion (`ai-reels-studio/src/`)
- `src/components/KineticText.ts` — Kinetic typography primitives
- `src/components/UIComponents.ts` — Reusable UI cards & badges
- `src/components/canvasTypography.ts` — Canvas2D typography helpers
- `src/motion/editorial.ts`, `src/motion/editorial_scenes.ts` — Editorial motion choreography
- `src/rendering/VideoRenderer.ts`, `src/rendering/QualityControl.ts` — TypeScript render & QC

---

## 2. Motion Tokens & Easing Curves (`brand/shyam_decode_editorial_v2/motion_tokens.json`)

| Element | Duration (30 FPS) | Easing | Behavior |
| :--- | :--- | :--- | :--- |
| Eyebrow / Top Label | `4–6 frames` (`133–200ms`) | `cubic-bezier(.22,1,.36,1)` | Rise `12–20px`, alpha `0 -> 1` |
| Main Headline Phrase | `5–8 frames` (`167–267ms`) | `cubic-bezier(.22,1,.36,1)` | Vertical mask from `y+28`, quick decel |
| UI Tile / Card In | `7–11 frames` (`233–367ms`) | `cubic-bezier(.16,1,.3,1)` | Scale `0.94 -> 1.0`, `y+28 -> 0` |
| Progress Rail Stage | `10–21 frames` (`333–700ms`) | `cubic-bezier(.4,0,.2,1)` | Width animation |
| Tap / Checkbox | `3–5 frames` (`100–167ms`) | Soft single undershoot | Settle once on stress word |
| Readable Hold | `36–45 frames` (`1.2–1.5s`) | Stationary | Zero restless motion |

---

## 3. Audio & SFX Library (`assets/sfx/shyam_decode_complete/`)

- Cataloged in `SFX_CATALOG.json` and `SFX_CATALOG.csv` with provenance in `USAGE_AND_PROVENANCE.txt`.
- Categories include UI clicks, whooshes, risers, impacts, and AI token streams (`MP3/17_AI_Generation_and_Robotics/`).
- Audio mixing via `ai-reels-studio/src/audio/sound_mix.py` or `.agents/skills/motionmaxxing/scripts/mix.py`.
