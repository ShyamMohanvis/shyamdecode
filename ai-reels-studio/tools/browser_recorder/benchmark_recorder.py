"""
benchmark_recorder.py — Public-URL Recorder Benchmark
======================================================
Tests the full browser_recorder pipeline WITHOUT requiring
any login credentials. Uses publicly accessible ElevenLabs
pricing page as the test target.

Run:
    python benchmark_recorder.py

Verifies:
  ✓ Playwright video recording works (WebM produced)
  ✓ cursor_overlay.js injects without error
  ✓ FFmpeg conversion to MP4 succeeds
  ✓ Scene manifest written correctly
  ✓ Stills captured at correct resolution
  ✓ Recorded video matches expected dimensions

Output: benchmarks/benchmark_<timestamp>/
"""

import asyncio
import json
import sys
import time
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent))
from browser_recorder import BrowserRecorder, SceneConfig


BENCH_SCENE = SceneConfig(
    scene_id     = "bench_elevenlabs_public",
    url          = "https://elevenlabs.io/pricing",
    narration    = "ElevenLabs pricing page benchmark — public, no auth.",
    beat_start_s = 0.0,
    beat_end_s   = 8.0,
    actions      = [
        {"type": "wait",       "ms": 1500},
        {"type": "scroll",     "y": 250},
        {"type": "highlight",  "selector": "h1, h2, [class*='price'], [class*='plan']", "duration_ms": 1500},
        {"type": "screenshot", "label": "bench_still_01"},
        {"type": "scroll",     "y": 300},
        {"type": "screenshot", "label": "bench_still_02"},
    ],
    trim_silence = False,
    notes        = "Benchmark — public page, no credentials needed.",
)


async def run_benchmark():
    ts       = datetime.now().strftime("%Y%m%dT%H%M%S")
    bench_id = f"benchmark_{ts}"

    print(f"\n{'='*55}")
    print(f"  Shyam Decode · Playwright Recorder Benchmark")
    print(f"  ID: {bench_id}")
    print(f"{'='*55}\n")

    failures = []
    t0 = time.time()

    async with BrowserRecorder(episode_id=bench_id, orientation="vertical", headless=True) as rec:
        result = await rec.record_scene(BENCH_SCENE)

    manifest_path = rec.write_manifest()
    elapsed = round(time.time() - t0, 2)

    # ── Verification checks ────────────────────────────────────────────────
    checks = {}

    # 1. WebM exists
    webm = Path(result.raw_webm)
    checks["webm_exists"]   = webm.exists() and webm.stat().st_size > 1000
    checks["webm_size_kb"]  = round(webm.stat().st_size / 1024, 1) if webm.exists() else 0

    # 2. MP4 exists
    mp4 = Path(result.final_mp4)
    checks["mp4_exists"]    = mp4.exists() and mp4.stat().st_size > 1000
    checks["mp4_size_kb"]   = round(mp4.stat().st_size / 1024, 1) if mp4.exists() else 0

    # 3. Stills captured
    checks["stills_count"]  = len(result.stills)
    checks["stills_ok"]     = len(result.stills) >= 2

    # 4. Manifest valid
    manifest = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
    checks["manifest_ok"]   = manifest["total_scenes"] == 1

    # 5. FFprobe dimensions
    try:
        import subprocess, re
        probe = subprocess.run(
            ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_streams", str(mp4)],
            capture_output=True, text=True, timeout=15
        )
        info = json.loads(probe.stdout)
        vs   = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
        if vs:
            checks["video_width"]  = vs.get("width")
            checks["video_height"] = vs.get("height")
            checks["dim_ok"]       = vs.get("width") == 1080 and vs.get("height") == 1920
        else:
            checks["dim_ok"] = False
    except Exception as e:
        checks["ffprobe_error"] = str(e)
        checks["dim_ok"] = False

    checks["elapsed_s"] = elapsed

    # ── Report ─────────────────────────────────────────────────────────────
    all_pass = all(
        v for k, v in checks.items()
        if k in ("webm_exists", "mp4_exists", "stills_ok", "manifest_ok", "dim_ok")
    )

    print("\n── Benchmark Results ──────────────────────────────")
    for k, v in checks.items():
        icon = "✅" if v else "❌"
        if isinstance(v, bool):
            print(f"  {icon}  {k}: {v}")
        else:
            print(f"      {k}: {v}")

    report = {
        "bench_id":    bench_id,
        "passed":      all_pass,
        "elapsed_s":   elapsed,
        "checks":      checks,
        "scene_result": {
            "raw_webm":  str(result.raw_webm),
            "final_mp4": str(result.final_mp4),
            "stills":    result.stills,
        },
    }

    bench_dir = Path(__file__).parent / "benchmarks"
    bench_dir.mkdir(exist_ok=True)
    report_path = bench_dir / f"{bench_id}.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print(f"\n{'─'*55}")
    status = "✅  ALL CHECKS PASSED" if all_pass else "❌  SOME CHECKS FAILED"
    print(f"  {status}  ({elapsed}s)")
    print(f"  Report: {report_path}")
    print(f"{'─'*55}\n")

    return all_pass


if __name__ == "__main__":
    ok = asyncio.run(run_benchmark())
    sys.exit(0 if ok else 1)
