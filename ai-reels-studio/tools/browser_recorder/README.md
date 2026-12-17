# Browser Recorder — Shyam Decode Studio

> Playwright-native browser screen-recording engine for the Shyam Decode reel pipeline.
> **Zero external recorders. Zero OBS. Zero paid services.**

---

## Architecture

```
tools/browser_recorder/
├── browser_recorder.py          # Core engine (BrowserRecorder + SceneConfig)
├── cursor_overlay.js            # Animated cursor, ripples, highlights (injected per page)
├── integrate_browser_footage.py # Pipeline integration (scene_manifest → footage_map.json)
├── benchmark_recorder.py        # Automated verification benchmark
├── ep020_scene_script.py        # EP020 ElevenLabs scene definitions (template for all eps)
├── scenes_output/               # Per-episode recorded scenes
│   └── <episode_id>/
│       ├── scene_manifest.json  # Timestamps, URLs, paths, narration
│       ├── footage_map.json     # Pipeline-ready encoded clip map
│       └── <scene_id>/
│           ├── raw_video/*.webm # Playwright raw output
│           ├── <scene_id>.mp4   # FFmpeg-converted, trimmed
│           └── *.png            # Mid-scene stills
└── benchmarks/                  # Benchmark reports (JSON)
```

---

## Quick Start

### 1. Run benchmark (verify setup, no login needed)
```powershell
cd "D:\AI Reel\ai-reels-studio\tools\browser_recorder"
python benchmark_recorder.py
# Expected: ✅ ALL CHECKS PASSED
```

### 2. Record a full episode
```powershell
# Edit ep020_scene_script.py with your scene definitions first
python ep020_scene_script.py           # visible browser (default)
python ep020_scene_script.py --headless  # for CI
```

### 3. Create new episode script
```python
# Copy ep020_scene_script.py → ep021_scene_script.py
# Edit EPISODE_ID and SCENES list
# Each SceneConfig maps to one beat in the voiceover
```

### 4. Integrate into render pipeline
```powershell
python integrate_browser_footage.py --episode ep020
# Outputs: scenes_output/ep020/footage_map.json
```

---

## SceneConfig Reference

```python
SceneConfig(
    scene_id     = "s01_hook",           # unique ID for this scene
    url          = "https://...",        # real URL — never fabricated
    narration    = "Voice line here...", # exact VO line for sync
    beat_start_s = 0.0,                  # cue-in from reel start (seconds)
    beat_end_s   = 4.0,                  # cue-out
    orientation  = "vertical",           # "vertical" (1080×1920) | "horizontal" (1920×1080)
    trim_silence = True,                 # auto-trim via FFmpeg
    actions      = [
        # Navigate to a different URL mid-scene
        {"type": "navigate",   "url": "https://..."},

        # Click an element (waits, scrolls into view, hovers first)
        {"type": "click",      "selector": "button.submit"},

        # Natural-speed typing (60ms per char)
        {"type": "type",       "selector": "textarea", "text": "Your text"},

        # Smooth scroll with brand indicator
        {"type": "scroll",     "y": 400},

        # Red highlight box around element (brand colours)
        {"type": "highlight",  "selector": ".pricing-card", "duration_ms": 1800},

        # Pause (loading wait, hold frame)
        {"type": "wait",       "ms": 1500},

        # Capture a PNG still mid-recording
        {"type": "screenshot", "label": "s01_credits_visible"},

        # Hover over element
        {"type": "hover",      "selector": "nav a.pricing"},

        # Wait for element to appear
        {"type": "wait_for",   "selector": ".success-message", "timeout_ms": 15000},

        # Press a keyboard key
        {"type": "press",      "key": "Enter"},
    ],
)
```

---

## Brand Rules (Auto-Applied)

| Element | Value |
|---------|-------|
| Cursor  | Warm Red `#AE0805` dot, Cream `#ECD794` border |
| Ripple  | Red `#AE0805` ring, 80px expand, 500ms |
| Trail   | Gold `#D2B97D` dot, 180ms lag |
| Highlight box | Red border + Cream `#ECD794` tint |
| System cursor | Hidden via `cursor: none !important` |

---

## Benchmark Results (Last Run)

| Check | Result |
|-------|--------|
| WebM produced (Playwright) | ✅ 3,435 KB |
| MP4 converted (FFmpeg) | ✅ 1,555 KB |
| Stills captured | ✅ 2 stills |
| Manifest valid | ✅ |
| Resolution | ✅ 1080×1920 |
| Duration | ✅ 12.9s total |

---

## Security Rules

- ❌ **Never record real passwords or API keys** — use placeholder text
- ❌ **Never fabricate credits, results, or generated outputs** — wait for real results
- ❌ **Never hardcode promo codes** in scene scripts — deliver via DM only
- ✅ Use `{"type": "type", "text": "XXXXXXXX"}` for sensitive fields
- ✅ Use authorized browser sessions (pre-logged-in Chromium profile)

---

## Pipeline Integration Map

```
ep020_scene_script.py
        ↓  (records WebM via Playwright)
browser_recorder.py
        ↓  (converts to MP4 via FFmpeg)
integrate_browser_footage.py
        ↓  (writes footage_map.json)
render_episode.py              ← existing pipeline unchanged
        ↓
deliverables/ep020_master.mp4
        ↓
distribution workflow (Instagram + YouTube)
```

---

## For Every New Episode

1. `cp ep020_scene_script.py ep0XX_scene_script.py`
2. Update `EPISODE_ID`, `SCENES` list, beat timings
3. `python ep0XX_scene_script.py`
4. `python integrate_browser_footage.py --episode ep0XX`
5. Run `render_episode.py` as usual — browser footage auto-composited

No new installs. No new config. Playwright + FFmpeg already in the pipeline.
