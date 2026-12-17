# COMPATIBILITY_MATRIX.md

| Component | Windows 11 | Linux x86_64 (Muse / Ubuntu) | Notes |
| :--- | :--- | :--- | :--- |
| **Unified CLI (`scripts/sd_cli.py`)** | Verified | Verified via CI (`ubuntu-latest`) | Zero-dependency stdlib + `shared/fonts.py` |
| **Engine A (`viral_motion_engine.py`)** | Verified (`4.97s` for 5s @ 1080×1920) | Verified via CI | 100% CPU Pillow + FFmpeg; no browser needed |
| **Engine B (`editorial_v4` + Chromium CDP)** | Verified (`90.63s` for 48s @ 1080×1920) | Verified via CI | Auto-discovers `CHROME_PATH`, `/usr/bin/chromium`, Playwright, `chrome-headless-shell` |
| **QA & Release Gate (`qa/reel-quality`)** | `43 passed, 1 skipped` | Verified via CI | 1 skipped test is optional live-API check |
| **Retention Studio (`retention_studio`)** | `6 passed` | Verified via CI | Uses temp SQLite in tests |
| **AI Reels Studio (`tests/`)** | `69 ran, OK (skipped=1)` | Verified via CI | `test_audio_partition_at_dock` skips when 13.18 MB WAV master is excluded |
| **TypeScript (`npm run check`)** | Verified | Verified via CI | `tsc --noEmit` |
| **Motion Canvas Interactive UI** | Local Vite only | Requires headless harness | Use `editorial_v4` or `viral_motion_engine.py` on cloud |
| **ElevenLabs Live TTS** | Requires `ELEVENLABS_API_KEY` | Requires `ELEVENLABS_API_KEY` | Offline fallback: `edge-tts` or pre-recorded WAV |
