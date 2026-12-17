"""
integrate_browser_footage.py — Pipeline Integration
====================================================
Reads a browser_recorder scene_manifest.json and integrates
the recorded MP4 clips into the existing render_episode.py
animation pipeline.

How it works:
1. Reads scene_manifest.json from the episode's scenes_output folder
2. For each scene, trims and re-encodes to match episode FPS/resolution
3. Writes an `browser_footage_map.json` that render_episode.py reads
   to composite browser clips as background plates

Usage (called automatically by build_full_reel_master.py):
    python integrate_browser_footage.py --episode ep020

Or import:
    from integrate_browser_footage import integrate_footage
    integrate_footage("ep020")
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT        = Path(__file__).resolve().parents[2]        # ai-reels-studio/
SCENES_OUT  = Path(__file__).parent / "scenes_output"
EP_CFG      = ROOT / "config" / "episode.json"
DELIVERABLE = ROOT / "deliverables"

DELIVERABLE.mkdir(parents=True, exist_ok=True)


def ffprobe_duration(path: Path) -> float:
    """Return video duration in seconds via ffprobe."""
    result = subprocess.run(
        ["ffprobe", "-v", "quiet", "-print_format", "json",
         "-show_format", str(path)],
        capture_output=True, text=True, timeout=15
    )
    info = json.loads(result.stdout)
    return float(info.get("format", {}).get("duration", 0.0))


def reencode_clip(
    src: Path,
    dst: Path,
    width: int,
    height: int,
    fps: int,
    duration: float,
) -> Path:
    """Re-encode clip to match episode spec."""
    cmd = [
        "ffmpeg", "-y",
        "-i", str(src),
        "-t", str(duration),
        "-vf", f"scale={width}:{height}:force_original_aspect_ratio=decrease,"
               f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2,setsar=1,"
               f"fps={fps}",
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "17",
        "-pix_fmt", "yuv420p",
        "-an",
        str(dst),
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    return dst


def integrate_footage(episode_id: str) -> Path:
    """
    Read scene manifest, re-encode clips to episode spec,
    write footage_map.json for render pipeline.
    Returns path to footage_map.json.
    """
    ep_cfg  = json.loads(EP_CFG.read_text(encoding="utf-8"))
    W       = ep_cfg.get("width",  1080)
    H       = ep_cfg.get("height", 1920)
    FPS     = ep_cfg.get("fps",    30)

    manifest_path = SCENES_OUT / episode_id / "scene_manifest.json"
    if not manifest_path.exists():
        raise FileNotFoundError(f"No manifest for {episode_id}: {manifest_path}")

    manifest   = json.loads(manifest_path.read_text(encoding="utf-8"))
    out_dir    = SCENES_OUT / episode_id / "encoded"
    out_dir.mkdir(parents=True, exist_ok=True)

    footage_map = {
        "episode_id": episode_id,
        "width":      W,
        "height":     H,
        "fps":        FPS,
        "clips":      [],
    }

    for scene in manifest["scenes"]:
        src = Path(scene["final_mp4"])
        if not src.exists():
            print(f"[Integrate] ⚠ Missing clip: {src} — skipping")
            continue

        beat_dur = scene["beat_end_s"] - scene["beat_start_s"]
        actual   = ffprobe_duration(src)
        use_dur  = min(beat_dur, actual) if actual > 0 else beat_dur

        dst = out_dir / f"{scene['scene_id']}_encoded.mp4"
        print(f"[Integrate] ⟳  {scene['scene_id']}  ({use_dur:.1f}s)  → {dst.name}")

        reencode_clip(src, dst, W, H, FPS, use_dur)

        footage_map["clips"].append({
            "scene_id":     scene["scene_id"],
            "encoded_path": str(dst),
            "beat_start_s": scene["beat_start_s"],
            "beat_end_s":   scene["beat_end_s"],
            "duration_s":   use_dur,
            "narration":    scene["narration"],
            "url":          scene["url"],
        })

    map_path = SCENES_OUT / episode_id / "footage_map.json"
    map_path.write_text(json.dumps(footage_map, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n[Integrate] ✅ footage_map.json → {map_path}")
    return map_path


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--episode", required=True, help="Episode ID, e.g. ep020")
    args = parser.parse_args()
    integrate_footage(args.episode)
