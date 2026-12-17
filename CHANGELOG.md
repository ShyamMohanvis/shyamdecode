# CHANGELOG.md

## [1.1.0] - 2026-12-17 — Muse AI Production Readiness
### Added
- Unified Agent CLI (`scripts/sd_cli.py`, `./sd`) with `preflight`, `route`, `intel`, `research`, `trends`, `script`, `storyboard`, `render`, `qa`, and `learn`.
- Task-based Skill Router (`scripts/skill_router.py`) across 103 skills and 11 workflows with explicit priority rules.
- Consolidated Competitor Intelligence workflow (`scripts/competitor_intel.py`) with deduplicated SQLite store and sanitized export.
- Enhanced Visual & Audio QA Gate (`scripts/qa_visual_audit.py`) checking clipping, static holds, empty frames, aspect ratio, and SRT bounds.
- Production benchmark suite (`scripts/run_production_benchmark.py`) and GitHub Actions Linux CI (`.github/workflows/linux-ci.yml`).
- Documentation: `MUSE_QUICKSTART.md`, `ARCHITECTURE.md`, `SKILL_ROUTING.md`, `COMPATIBILITY_MATRIX.md`, `BENCHMARK_REPORT.md`, `KNOWN_LIMITATIONS.md`, `SECURITY_REPORT.md`.

### Changed
- Classified all 1,470 techniques in `editorial_v4/intelligence/motion_intel.sqlite` (`verified`, `implemented`, `experimental`, `reference-only`) and added `--status` filtering to `query_intel.py`.
- Optimized `editorial_v4/pipeline.py` with `concurrency <= 2`, memory-aware sequential fallback (`< 2.5 GiB`), SHA-256 scene caching, and `.part.mp4` cleanup.
- Added `chrome-headless-shell` discovery in `.agents/skills/motionmaxxing/scripts/_cdp.mjs`.
- Hardened `setup.sh` (no mandatory sudo, pinned `requirements.txt`, workspace-local caches, preflight check).
- Removed local Windows `.agents/mcp_config.json` files and replaced remaining hardcoded `C:/Windows/Fonts` / `D:/AI Reel` paths in `ai-reels-studio/scripts/`.

## [1.0.0] - 2026-12-17 — Initial Private Repository Package
- Packaged core engines (`editorial_v4`, `ai-reels-studio`, `retention_studio`, `qa/reel-quality`), 103 skills, brand bibles, and SFX library into `https://github.com/ShyamMohanvis/shyamdecode`.
