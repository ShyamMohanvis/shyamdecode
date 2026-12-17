"""Editorial Motion V4 Orchestration Pipeline.

Supports:
  - Audio mix assembly (VO + local SFX + ducked royalty-free music via mix.py)
  - Full deterministic render (--format jpeg default or --format png)
  - Low-resolution draft render (--draft -> 0.5x scale)
  - Selective scene re-rendering (--scenes s02,s04) with cached segment splicing
  - Retry-safe atomic outputs + performance telemetry
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

from editorial_v4.config import DEFAULT_SCORE_WAV, MM_DIR, ROOT, SFX_ROOT, require_experimental_enabled
from editorial_v4.scene_builder import build_episode_v4

RENDERER_MJS = ROOT / "editorial_v4" / "renderer.mjs"
MIX_PY = MM_DIR / "scripts" / "mix.py"


def build_audio_mix(
    vo_wav: Path,
    duration: float,
    sfx_events: list[dict[str, Any]],
    out_wav: Path,
    music_wav: Path = DEFAULT_SCORE_WAV,
) -> Path:
    """Mix existing Viraj VO + studio SFX + ducked royalty-free score using mix.py."""
    require_experimental_enabled("shyam-decode")
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    events_file = out_wav.with_suffix(".sfx_events.json")
    mapped: list[dict[str, Any]] = []
    for ev in sfx_events:
        sfx_rel = ev.get("sfx")
        if sfx_rel:
            sfx_abs = SFX_ROOT / sfx_rel
            if sfx_abs.exists():
                mapped.append({
                    "frame": int(round(float(ev["t"]) * 30)),
                    "t": float(ev["t"]),
                    "type": "sfx",
                    "sound": str(sfx_abs),
                    "gain": float(ev.get("gain", -14.0)),
                })
    new_events_json = json.dumps(mapped, indent=2)
    if out_wav.exists() and events_file.exists() and events_file.read_text(encoding="utf-8") == new_events_json:
        return out_wav
    events_file.write_text(new_events_json, encoding="utf-8")

    # Build mix.py command; mix.py accepts explicit --sfx file@time[:gain_db]
    cmd = [
        "python",
        str(MIX_PY),
        "--duration", f"{duration:.3f}",
        "--vo", f"{vo_wav}@0",
        "--lufs", "-15.0",
        "--tp", "-1.0",
        "--out", str(out_wav),
    ]
    if music_wav.exists():
        cmd.extend(["--music", f"{music_wav}@0", "--music-gain", "-19", "--duck", "--duck-db", "11"])
    for m in mapped[:16]:
        cmd.extend(["--sfx", f"{m['sound']}@{m['t']:.2f}:{m['gain']}"])

    subprocess.run(cmd, check=True)
    return out_wav


def render_v4_reel(
    spec: dict[str, Any],
    vo_wav: Path,
    out_dir: Path,
    out_mp4: Path,
    *,
    fmt: str = "jpeg",
    draft: bool = False,
    scenes_filter: list[str] | None = None,
) -> dict[str, Any]:
    """Build + render a Shyam Decode Editorial Motion V4 reel."""
    require_experimental_enabled("shyam-decode")
    out_dir.mkdir(parents=True, exist_ok=True)
    artifacts = build_episode_v4(spec, out_dir)
    duration = float(spec["duration"])

    mixed_wav = out_dir / "audio_mix.wav"
    build_audio_mix(vo_wav, duration, spec.get("sfx_events", []), mixed_wav)

    inspect_json = out_dir / ("draft_inspect.json" if draft else "render_inspect.json")
    profile_json = out_dir / ("draft_profile.json" if draft else "render_profile.json")

    if not scenes_filter:
        # Single continuous full render (fastest + zero seam cuts)
        cmd = [
            "node", str(RENDERER_MJS),
            str(artifacts["index_html"]),
            str(out_mp4),
            "--fps", "30",
            "--format", fmt,
            "--audio", str(mixed_wav),
            "--inspect-out", str(inspect_json),
            "--profile-out", str(profile_json),
        ]
        if draft:
            cmd.append("--draft")
        subprocess.run(cmd, check=True)
        return {
            "mode": "draft" if draft else "full",
            "mp4": str(out_mp4),
            "audio_mix": str(mixed_wav),
            "profile": json.loads(profile_json.read_text(encoding="utf-8")),
            "inspect": json.loads(inspect_json.read_text(encoding="utf-8")),
            "artifacts": {k: str(v) for k, v in artifacts.items()},
        }

    # Selective scene re-render & FFmpeg stitch
    seg_dir = out_dir / "segments"
    seg_dir.mkdir(parents=True, exist_ok=True)
    seg_list_file = seg_dir / "concat.txt"
    seg_profiles: list[dict[str, Any]] = []
    concat_lines: list[str] = []

    wanted = set(scenes_filter)
    for sc in spec["scenes"]:
        sid = sc["id"]
        seg_mp4 = seg_dir / f"{sid}.mp4"
        must_render = (sid in wanted) or (not seg_mp4.exists())
        if must_render:
            seg_prof = seg_dir / f"{sid}_profile.json"
            seg_insp = seg_dir / f"{sid}_inspect.json"
            cmd = [
                "node", str(RENDERER_MJS),
                str(artifacts["index_html"]),
                str(seg_mp4),
                "--fps", "30",
                "--format", fmt,
                "--from", f"{sc['start']:.3f}",
                "--to", f"{sc['end']:.3f}",
                "--inspect-out", str(seg_insp),
                "--profile-out", str(seg_prof),
            ]
            if draft:
                cmd.append("--draft")
            subprocess.run(cmd, check=True)
            seg_profiles.append({"scene": sid, **json.loads(seg_prof.read_text(encoding="utf-8"))})
        concat_lines.append(f"file '{seg_mp4.as_posix()}'")

    seg_list_file.write_text("\n".join(concat_lines) + "\n", encoding="utf-8")
    silent_concat = out_dir / "_silent_concat.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(seg_list_file),
        "-c", "copy", "-loglevel", "error", str(silent_concat),
    ], check=True)
    part_out = out_mp4.with_suffix(".stitch.part.mp4")
    subprocess.run([
        "ffmpeg", "-y", "-i", str(silent_concat), "-i", str(mixed_wav),
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest",
        "-movflags", "+faststart", "-loglevel", "error", str(part_out),
    ], check=True)
    part_out.replace(out_mp4)
    silent_concat.unlink(missing_ok=True)
    return {
        "mode": "selective_scenes",
        "re_rendered_scenes": sorted(wanted),
        "mp4": str(out_mp4),
        "segment_profiles": seg_profiles,
        "artifacts": {k: str(v) for k, v in artifacts.items()},
    }
