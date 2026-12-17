# Shyam Decode Animation Engine (`shyamdecode`)

Portable, agent-ready short-form video animation engine, creative intelligence base, and quality-assurance suite for **@shyam.decode** (1080×1920 vertical Reels & Shorts).

---

## Architecture Overview

```
shyamdecode/
├── AGENTS.md                  # Mandatory operating instructions for AI agents
├── SKILL_INDEX.md             # Searchable index of all 103 skills
├── LEARNINGS.md               # Consolidated verified learnings & defect fixes
├── ANIMATION_CATALOG.md       # Engines, components, motion tokens & examples
├── QUALITY_STANDARDS.md       # Visual, motion, audio & release gate criteria
├── CLOUD_SETUP.md             # Linux / Muse AI cloud setup guide
├── setup.sh                   # Reproducible Linux environment installer
│
├── editorial_v4/              # Engine B: HTML/CSS/GSAP + Headless Chromium CDP renderer
│   ├── pipeline.py            # Audio mix, draft/full/scene-slice render orchestrator
│   ├── renderer.mjs           # Deterministic CDP frame-by-frame capture + FFmpeg pipe
│   ├── qa_gate.py             # look.py + lint.mjs + studio qa.py + 3:4 cover check
│   ├── intelligence/          # SQLite FTS5 DB of 1,470 motion techniques
│   └── benchmarks/            # Reference A/B benchmark specs & runner
│
├── ai-reels-studio/           # Engine A: Python Pillow + TypeScript Motion Canvas / Remotion
│   ├── src/rendering/         # viral_motion_engine.py, editorial_motion_v2.py, VideoRenderer.ts
│   ├── src/overhaul/          # Modular scene, caption, grading & audio pipelines
│   ├── src/director/          # script_director.py, render_director.py, technique_library.py
│   ├── src/distribution/      # Hook optimizer, SEO, covers, diagnostics, analytics
│   ├── tools/                 # lint-motion.mjs, skill_learning.py, browser_recorder
│   ├── tests/                 # 69 passing unit tests (including 8 skill-integrity checks)
│   └── .agents/skills/        # 88 cataloged production, growth & motion skills
│
├── retention_studio/          # Pre-script retention intelligence & learning memory (6 tests)
├── qa/reel-quality/           # Automated FFprobe/FFmpeg/SRT/safe-zone QA gate (44 tests)
├── brand/shyam_decode_editorial_v2/  # Brand bible, motion rulebook, tokens & Python templates
├── assets/sfx/shyam_decode_complete/ # Provenance-tracked MP3 SFX library + catalog
├── shared/                    # Cross-platform font & path resolver (Windows/Linux/macOS)
└── .agents/                   # 15 custom workflow/retention/QA skills + 3 rulebooks
```

---

## Quick Start (Linux / Cloud Agents)

```bash
chmod +x setup.sh
./setup.sh
source .venv/bin/activate
```

### Verify All Tests

```bash
# 1. QA & Release Gate suite (44 tests)
python -m pytest qa/reel-quality/tests -q

# 2. Retention Studio suite (6 tests)
python -m unittest discover -s retention_studio/tests -p "test_*.py"

# 3. AI Reels Studio suite (69 tests)
(cd ai-reels-studio && python -m unittest discover -s tests -p "test_*.py")

# 4. Motion Linter & TypeScript check
(cd ai-reels-studio && node tools/lint-motion.mjs production/scene-manifest.json src && npm run check)
```

---

## Key Entry Points for Agents

- **Operating Rules:** [AGENTS.md](AGENTS.md)
- **Skill Discovery:** [SKILL_INDEX.md](SKILL_INDEX.md)
- **Creative & Technical Learnings:** [LEARNINGS.md](LEARNINGS.md)
- **Animation Components & Examples:** [ANIMATION_CATALOG.md](ANIMATION_CATALOG.md)
- **QA & Release Standards:** [QUALITY_STANDARDS.md](QUALITY_STANDARDS.md)
- **Cloud Setup (Muse AI / Docker / Ubuntu):** [CLOUD_SETUP.md](CLOUD_SETUP.md)
