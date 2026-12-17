"""
ep020_scene_script.py — EP020 Desktop 1920x1080 Capture for Dynamic Reframing
=============================================================================
Captures https://elevenlabsofficial.com/ at readable 1920x1080 desktop resolution
with cookie banner dismissed, smooth cursor, click ripples, highlights, and
element bounding boxes saved in scene_manifest.json for dynamic 9:16 pan/zoom.
"""

import asyncio
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from browser_recorder import BrowserRecorder, SceneConfig

EPISODE_ID = "ep020_desktop"

COOKIE_DISMISS = {"type": "click_if_exists", "selector": "button:has-text('Accept & Continue'), button:has-text('Decline')"}

SCENES = [
    # 1. Dashboard (current 8,000,000 credits + Pro plan proof)
    SceneConfig(
        scene_id     = "s01_dashboard_proof",
        url          = "https://elevenlabsofficial.com/dashboard",
        narration    = "Live dashboard pe 80 lakh credits + Pro plan.",
        beat_start_s = 0.0,
        beat_end_s   = 8.0,
        orientation  = "horizontal",
        actions      = [
            {"type": "wait", "ms": 1200},
            COOKIE_DISMISS,
            {"type": "highlight", "selector": ".stats-grid, .stat-card, main", "duration_ms": 1800},
            {"type": "screenshot", "label": "s01_dashboard_desktop"},
        ],
        trim_silence = False,
    ),

    # 2. Upgrade page -> MOAZAUTOBOTS promo code entry + Apply
    SceneConfig(
        scene_id     = "s02_upgrade_promo",
        url          = "https://elevenlabsofficial.com/upgrade",
        narration    = "Upgrade page pe MOAZAUTOBOTS promo code paste karke Apply dabao.",
        beat_start_s = 8.0,
        beat_end_s   = 20.0,
        orientation  = "horizontal",
        actions      = [
            {"type": "wait", "ms": 1200},
            COOKIE_DISMISS,
            {"type": "highlight", "selector": "#up-code", "duration_ms": 1000},
            {"type": "type", "selector": "#up-code", "text": "MOAZAUTOBOTS"},
            {"type": "highlight", "selector": "#up-promo-btn", "duration_ms": 900},
            {"type": "click", "selector": "#up-promo-btn"},
            {"type": "wait", "ms": 2200},
            {"type": "highlight", "selector": "#up-promo-msg", "duration_ms": 1500},
            {"type": "screenshot", "label": "s02_upgrade_desktop"},
        ],
        trim_silence = False,
    ),

    # 3. Voice Clone page
    SceneConfig(
        scene_id     = "s03_voice_clone",
        url          = "https://elevenlabsofficial.com/voices/clone",
        narration    = "Voice Clone section mein apni voice clone karo.",
        beat_start_s = 20.0,
        beat_end_s   = 26.0,
        orientation  = "horizontal",
        actions      = [
            {"type": "wait", "ms": 1200},
            COOKIE_DISMISS,
            {"type": "highlight", "selector": "h2", "duration_ms": 1200},
            {"type": "highlight", "selector": "#engDdBtn, .eng-opt", "duration_ms": 1200},
            {"type": "screenshot", "label": "s03_clone_desktop"},
        ],
        trim_silence = False,
    ),

    # 4. Text to Speech -> select Explore voice -> type -> Generate -> Audio ready!
    SceneConfig(
        scene_id     = "s04_tts_generate",
        url          = "https://elevenlabsofficial.com/tts",
        narration    = "Explore se voice select karo, script paste karo, Generate dabao.",
        beat_start_s = 26.0,
        beat_end_s   = 40.0,
        orientation  = "horizontal",
        actions      = [
            {"type": "wait", "ms": 1200},
            COOKIE_DISMISS,
            {"type": "click", "selector": "#vs-btn"},
            {"type": "wait", "ms": 900},
            {"type": "text_click", "text": "Explore", "exact": True},
            {"type": "wait", "ms": 1200},
            {"type": "dblclick", "selector": "#vp-list > div:first-child"},
            {"type": "wait", "ms": 700},
            {"type": "highlight", "selector": "#tts-txt", "duration_ms": 800},
            {"type": "type", "selector": "#tts-txt", "text": "Hello! Welcome to Shyam Decode AI voice studio."},
            {"type": "highlight", "selector": "#gen-btn", "duration_ms": 800},
            {"type": "click", "selector": "#gen-btn"},
            {"type": "wait_for", "selector": "#ap-dl:not([disabled])", "timeout_ms": 25000},
            {"type": "wait", "ms": 1800},
            {"type": "highlight", "selector": "#ap-dl", "duration_ms": 1400},
            {"type": "screenshot", "label": "s04_tts_desktop"},
        ],
        trim_silence = False,
    ),
]


async def main(headless: bool = False):
    print(f"\n{'='*60}")
    print(f"  Shyam Decode · 1920x1080 Desktop Recorder · {EPISODE_ID.upper()}")
    print(f"{'='*60}\n")

    async with BrowserRecorder(
        episode_id      = EPISODE_ID,
        orientation     = "horizontal",
        headless        = headless,
        auth_state_name = "elevenlabsofficial",
        extra_domains   = {"elevenlabsofficial.com"},
    ) as rec:
        for cfg in SCENES:
            await rec.record_scene(cfg)

    manifest = rec.write_manifest()
    print(f"\n✅ Recorded {len(rec.results)} desktop scenes. Manifest: {manifest}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--headless", action="store_true")
    args = parser.parse_args()
    asyncio.run(main(headless=args.headless))
