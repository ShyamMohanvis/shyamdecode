# ARCHITECTURE.md — Shyam Decode Animation Engine

## System Overview

`shyamdecode` combines two deterministic rendering engines, a 1,470-technique motion intelligence database, a 103-skill routing system, a pre-script retention store, and a multi-stage QA gate.

```
[Unified CLI: scripts/sd_cli.py | ./sd]
   ├── Skill Router (scripts/skill_router.py) ──> 103 SKILL.md files (root + studio)
   ├── Competitor Intel (scripts/competitor_intel.py) ──> research/competitor_intel.sqlite
   ├── Motion Intel DB (editorial_v4/intelligence/query_intel.py) ──> motion_intel.sqlite (1,470 rows)
   ├── Retention Studio (retention_studio/) ──> Pre-script brief & 100-pt script evaluator
   ├── Engine A: Pure CPU Pillow (ai-reels-studio/src/rendering/viral_motion_engine.py)
   ├── Engine B: Chromium CDP + GSAP/SVG (editorial_v4/pipeline.py + renderer.mjs)
   └── QA Gate (qa/reel-quality/qa.py + scripts/qa_visual_audit.py + tools/lint-motion.mjs)
```

---

## Engine Selection

| Engine | Stack | Best For | Muse Cloud Notes |
| :--- | :--- | :--- | :--- |
| **Engine B (`editorial_v4`)** | Python + Node.js + Chromium CDP + GSAP/SVG + FFmpeg | Hybrid Navy Kallaway reels (`#080B14`, glass cards, Bezier `#world-wires`, SVG morphing) | Streams frames directly to FFmpeg stdin (~61 MB Node RSS); supports `--draft` (0.5x), `--from/--to`, `concurrency <= 2`, and low-RAM sequential fallback. |
| **Engine A (`viral_motion_engine.py`)** | Python + Pillow + NumPy + FFmpeg | 100% CPU-only procedural vector/card renders without a browser | Zero browser dependency; deterministic cubic Bezier easing. |
| **Studio TS (`ai-reels-studio/src/`)** | TypeScript + Motion Canvas + Remotion | TypeScript scene definitions & Canvas2D components | Type-checked via `npm run check`; Motion Canvas interactive UI requires custom headless harness on cloud. |

---

## Cross-Platform Portability Layer (`shared/fonts.py`)

- `SHYAM_DECODE_ROOT` overrides repo root resolution (auto-detected by default).
- `shared/fonts.py` maps semantic font roles (`black`, `sans_bold`, `sans`, `mono_bold`, `mono`, `serif_italic`) across `SHYAM_FONT_DIR`, `assets/fonts/`, Windows `C:/Windows/Fonts`, Linux `/usr/share/fonts/truetype/{inter,dejavu,liberation,noto}`, and macOS.
- `.agents/skills/motionmaxxing/scripts/_cdp.mjs` auto-discovers Chrome/Chromium/Chrome Headless Shell across `CHROME_PATH`, `/usr/bin/*`, and `~/.cache/ms-playwright/`.
