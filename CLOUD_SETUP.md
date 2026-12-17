# CLOUD_SETUP.md — Linux Cloud & Muse AI Environment Guide

This guide enables **Muse AI** and other Linux cloud agents (Ubuntu/Debian/Docker) to run the Shyam Decode Animation Engine cleanly on CPU without Windows dependencies.

---

## 1. System Dependencies (Ubuntu / Debian)

```bash
sudo apt-get update && sudo apt-get install -y \
  python3 python3-venv python3-pip \
  nodejs npm \
  ffmpeg \
  fonts-dejavu-core fonts-liberation \
  libnss3 libatk1.0-0 libatk-bridge2.0-0 libcups2 libdrm2 libxkbcommon0 \
  libxcomposite1 libxdamage1 libxfixes3 libxrandr2 libgbm1 libasound2t64
```

*(Note: On older Ubuntu <24.04, use `libasound2` instead of `libasound2t64`.)*

Or simply run:
```bash
chmod +x setup.sh && ./setup.sh
```

---

## 2. Environment Variables

| Variable | Purpose | Default |
| :--- | :--- | :--- |
| `SHYAM_DECODE_ROOT` | Override repository root path | Auto-detected from file location |
| `SHYAM_FONT_DIR` | Custom directory containing `.ttf` fonts | `assets/fonts/` + OS system font dirs |
| `CHROME_PATH` | Path to Chromium/Chrome binary for `editorial_v4` | Auto-discovered (`/usr/bin/chromium`, `~/.cache/ms-playwright/...`) |
| `SHYAM_EDITORIAL_V4_EXPERIMENTAL` | Enable/disable `editorial_v4` pipeline (`true`/`false`) | `true` (via `config/editorial_v4.json`) |
| `ELEVENLABS_API_KEY` | Optional TTS synthesis (never commit to git) | Unset (use pre-recorded VO or `edge-tts` fallback) |

---

## 3. CPU Rendering & Lightweight Fallbacks

- **Pure Python Pillow Renderer (`viral_motion_engine.py`, `shyam_decode_v2_core.py`):**
  - 100% CPU-based (`Pillow` + `numpy` + `opencv-python-headless` / `ffmpeg`). No GPU or browser required.
- **Headless Chromium CDP Renderer (`editorial_v4/renderer.mjs`):**
  - Uses `--draft` (`--scale 0.5`) and `--format jpeg` for fast CPU rendering, or `--format png` for lossless masters.
  - Runs headless via Playwright's bundled Chromium (`npx playwright install chromium`) or system Chromium (`/usr/bin/chromium`).
- **Fonts:**
  - `shared/fonts.py` automatically maps Windows font names (`ariblk.ttf`, `segoeuib.ttf`, `consolab.ttf`, `georgiai.ttf`) to Linux equivalents (`DejaVuSans-Bold.ttf`, `LiberationSans-Bold.ttf`, `DejaVuSansMono-Bold.ttf`, `DejaVuSerif-Italic.ttf`) when running on Linux.
- **TTS Fallback:**
  - Production uses pre-approved Viraj WAV masters (`ELEVENLABS_API_KEY` required only for new ElevenLabs synthesis). For local/cloud prototyping without API keys, `edge-tts` or silent timing manifests work offline.

---

## 4. Troubleshooting

- **`Google Chrome not found (set CHROME_PATH)`**: Run `npx playwright install chromium` or `sudo apt-get install -y chromium-browser` and export `CHROME_PATH`.
- **`ffmpeg` missing `libx264`**: Install full `ffmpeg` package (`apt-get install -y ffmpeg`).
- **Test Failures**: Ensure `PYTHONPATH=.` when running `retention_studio` or `editorial_v4` scripts from repo root.
