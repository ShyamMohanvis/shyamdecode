"""Editorial Motion V4 Orchestration Pipeline.

Supports:
  - Audio mix assembly (VO + local SFX + ducked royalty-free music via mix.py)
  - Full deterministic render (--format jpeg default or --format png)
  - Low-resolution draft render (--draft -> 0.5x scale)
  - Selective scene re-rendering (--scenes s02,s04) with cached segment splicing
  - Retry-safe atomic outputs + performance telemetry
"""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
import os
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


def _available_mem_gb() -> float | None:
    meminfo = Path("/proc/meminfo")
    if meminfo.is_file():
        for line in meminfo.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.startswith("MemAvailable:"):
                return int(line.split()[1]) / (1024 * 1024)
    return None


def _scene_cache_key(sc: dict[str, Any], fmt: str, draft: bool) -> str:
    payload = json.dumps({"scene": sc, "fmt": fmt, "draft": draft}, sort_keys=True)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


def render_v4_reel(
    spec: dict[str, Any],
    vo_wav: Path,
    out_dir: Path,
    out_mp4: Path,
    *,
    fmt: str = "jpeg",
    draft: bool = False,
    scenes_filter: list[str] | None = None,
    concurrency: int = 2,
    resume: bool = True,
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

    # Selective / incremental scene render & FFmpeg stitch (memory-aware concurrency <= 2)
    seg_dir = out_dir / "segments"
    seg_dir.mkdir(parents=True, exist_ok=True)
    seg_list_file = seg_dir / "concat.txt"
    seg_profiles: list[dict[str, Any]] = []
    concat_lines: list[str] = []

    eff_concurrency = max(1, min(int(concurrency), 2))
    avail_gb = _available_mem_gb()
    fallback_reason = None
    if avail_gb is not None and avail_gb < 2.5 and eff_concurrency > 1:
        eff_concurrency = 1
        fallback_reason = f"low_memory ({avail_gb:.2f} GiB available < 2.50 GiB)"

    wanted = set(scenes_filter or [])
    to_render: list[tuple[dict[str, Any], Path, Path, Path, Path, str]] = []
    for sc in spec["scenes"]:
        sid = sc["id"]
        seg_mp4 = seg_dir / f"{sid}.mp4"
        hash_file = seg_dir / f"{sid}.sha256"
        ckey = _scene_cache_key(sc, fmt, draft)
        cached_ok = resume and seg_mp4.exists() and seg_mp4.stat().st_size > 0 and hash_file.exists() and hash_file.read_text(encoding="utf-8").strip() == ckey
        must_render = (sid in wanted) or (not cached_ok)
        if must_render:
            to_render.append((sc, seg_mp4, seg_dir / f"{sid}_profile.json", seg_dir / f"{sid}_inspect.json", hash_file, ckey))
        concat_lines.append(f"file '{seg_mp4.as_posix()}'")

    def _run_scene(item: tuple[dict[str, Any], Path, Path, Path, Path, str]) -> dict[str, Any]:
        sc, seg_mp4, seg_prof, seg_insp, hash_file, ckey = item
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
        hash_file.write_text(ckey, encoding="utf-8")
        return {"scene": sc["id"], **json.loads(seg_prof.read_text(encoding="utf-8"))}

    if to_render:
        if eff_concurrency <= 1 or len(to_render) == 1:
            for item in to_render:
                seg_profiles.append(_run_scene(item))
        else:
            with ThreadPoolExecutor(max_workers=eff_concurrency) as pool:
                futs = [pool.submit(_run_scene, item) for item in to_render]
                for fut in as_completed(futs):
                    seg_profiles.append(fut.result())

    seg_list_file.write_text("\n".join(concat_lines) + "\n", encoding="utf-8")
    silent_concat = out_dir / "_silent_concat.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(seg_list_file),
        "-c", "copy", "-loglevel", "error", str(silent_concat),
    ], check=True)
    part_out = out_mp4.with_suffix(".stitch.part.mp4")
    try:
        subprocess.run([
            "ffmpeg", "-y", "-i", str(silent_concat), "-i", str(mixed_wav),
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest",
            "-movflags", "+faststart", "-loglevel", "error", str(part_out),
        ], check=True)
        part_out.replace(out_mp4)
    finally:
        silent_concat.unlink(missing_ok=True)
        part_out.unlink(missing_ok=True)
    return {
        "mode": "selective_scenes",
        "concurrency_used": eff_concurrency,
        "fallback_reason": fallback_reason,
        "re_rendered_scenes": [item[0]["id"] for item in to_render],
        "cached_scenes": [sc["id"] for sc in spec["scenes"] if sc["id"] not in {i[0]["id"] for i in to_render}],
        "mp4": str(out_mp4),
        "segment_profiles": seg_profiles,
        "artifacts": {k: str(v) for k, v in artifacts.items()},
    }
