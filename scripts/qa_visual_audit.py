"""Enhanced Visual, Motion, Audio & Bounded Repair QA Gate for Shyam Decode.

Separates automated technical checks from subjective human creative review.
Never marks human review checks as PASS automatically.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image


def _ffprobe_info(mp4: Path) -> dict[str, Any]:
    p = subprocess.run(
        [
            "ffprobe", "-v", "error", "-show_format", "-show_streams",
            "-of", "json", str(mp4),
        ],
        capture_output=True, text=True, check=True,
    )
    return json.loads(p.stdout)


def _audio_audit(mp4: Path) -> dict[str, Any]:
    vol = subprocess.run(
        ["ffmpeg", "-i", str(mp4), "-af", "volumedetect", "-f", "null", "-"],
        capture_output=True, text=True, check=False,
    )
    max_db = None
    mean_db = None
    for line in vol.stderr.splitlines():
        if "max_volume:" in line:
            try:
                max_db = float(line.split("max_volume:")[1].split("dB")[0].strip())
            except ValueError:
                pass
        if "mean_volume:" in line:
            try:
                mean_db = float(line.split("mean_volume:")[1].split("dB")[0].strip())
            except ValueError:
                pass

    sil = subprocess.run(
        ["ffmpeg", "-i", str(mp4), "-af", "silencedetect=noise=-45dB:d=1.5", "-f", "null", "-"],
        capture_output=True, text=True, check=False,
    )
    excessive_silences = []
    for line in sil.stderr.splitlines():
        if "silence_duration:" in line:
            try:
                dur = float(line.split("silence_duration:")[1].strip())
                excessive_silences.append(round(dur, 2))
            except ValueError:
                pass

    return {
        "max_volume_db": max_db,
        "mean_volume_db": mean_db,
        "clipping_detected": (max_db is not None and max_db >= -0.1),
        "excessive_silences_gt_1_5s": excessive_silences,
    }


def _frame_motion_audit(mp4: Path, out_dir: Path) -> dict[str, Any]:
    """Sample frames at 1 fps and check for empty/black frames and static holds > 3.6s."""
    sample_dir = out_dir / "_qa_samples"
    sample_dir.mkdir(parents=True, exist_ok=True)
    for old in sample_dir.glob("s_*.png"):
        old.unlink()

    subprocess.run(
        ["ffmpeg", "-y", "-i", str(mp4), "-vf", "fps=1", str(sample_dir / "s_%04d.png"), "-loglevel", "error"],
        check=True,
    )
    frames = sorted(sample_dir.glob("s_*.png"))
    empty_frames = []
    static_streak = 0
    max_static_streak = 0
    prev_arr = None
    for idx, fp in enumerate(frames):
        arr = np.asarray(Image.open(fp).convert("RGB"), dtype=np.int16)
        mean_luma = float(arr.mean())
        std_luma = float(arr.std())
        if mean_luma < 3.0 and std_luma < 2.0:
            empty_frames.append(idx)
        if prev_arr is not None:
            diff = float(np.abs(arr - prev_arr).mean())
            if diff < 0.35:
                static_streak += 1
                max_static_streak = max(max_static_streak, static_streak)
            else:
                static_streak = 0
        prev_arr = arr

    return {
        "sampled_seconds": len(frames),
        "empty_or_black_seconds": empty_frames,
        "max_static_hold_seconds": max_static_streak,
        "static_hold_violation": max_static_streak > 4,
    }


def _srt_audit(srt_path: Path | None, duration: float) -> dict[str, Any]:
    if not srt_path or not srt_path.is_file():
        return {"present": False, "cue_count": 0, "overlaps": [], "out_of_bounds": []}
    txt = srt_path.read_text(encoding="utf-8", errors="ignore")
    rx = re.compile(r"(\d{2}):(\d{2}):(\d{2}),(\d{3})\s*-->\s*(\d{2}):(\d{2}):(\d{2}),(\d{3})")

    def _sec(h, m, s, ms):
        return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000.0

    cues = []
    overlaps = []
    oob = []
    prev_end = -1.0
    for m in rx.finditer(txt):
        st = _sec(*m.groups()[:4])
        en = _sec(*m.groups()[4:])
        if en <= st:
            oob.append((st, en))
        if en > duration + 0.25:
            oob.append((st, en))
        if st < prev_end - 0.02:
            overlaps.append((prev_end, st))
        prev_end = en
        cues.append((st, en))
    return {"present": True, "cue_count": len(cues), "overlaps": overlaps, "out_of_bounds": oob}


def audit_video(
    mp4: Path,
    out_dir: Path,
    *,
    srt_path: Path | None = None,
    expect_audio: bool = True,
    expected_width: int = 1080,
    expected_height: int = 1920,
) -> dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    probe = _ffprobe_info(mp4)
    v_stream = next((s for s in probe["streams"] if s["codec_type"] == "video"), None)
    a_stream = next((s for s in probe["streams"] if s["codec_type"] == "audio"), None)
    duration = float(probe["format"].get("duration", 0.0))

    defects: list[str] = []
    if not v_stream:
        defects.append("P0: Missing video stream")
    else:
        w, h = int(v_stream["width"]), int(v_stream["height"])
        if (w, h) != (expected_width, expected_height):
            defects.append(f"P1: Aspect/resolution mismatch ({w}x{h} != {expected_width}x{expected_height})")
        if v_stream.get("codec_name") != "h264":
            defects.append(f"P1: Codec {v_stream.get('codec_name')} != h264")

    if expect_audio and not a_stream:
        defects.append("P0: Missing expected audio stream")

    audio = _audio_audit(mp4) if a_stream else {"present": False}
    if a_stream and audio.get("clipping_detected"):
        defects.append(f"P1: Audio clipping detected (max_volume={audio['max_volume_db']} dB)")

    motion = _frame_motion_audit(mp4, out_dir)
    if motion["empty_or_black_seconds"]:
        defects.append(f"P1: Empty/black frames at seconds {motion['empty_or_black_seconds']}")
    if motion["static_hold_violation"]:
        defects.append(f"P2: Static hold {motion['max_static_hold_seconds']}s exceeds 3.6s cadence rule")

    captions = _srt_audit(srt_path, duration)
    if captions["overlaps"] or captions["out_of_bounds"]:
        defects.append(f"P1: Caption timing errors (overlaps={len(captions['overlaps'])}, oob={len(captions['out_of_bounds'])})")

    report = {
        "video": str(mp4),
        "duration_s": round(duration, 3),
        "size_bytes": mp4.stat().st_size,
        "video_stream": v_stream,
        "audio_audit": audio,
        "motion_audit": motion,
        "caption_audit": captions,
        "technical_defects": defects,
        "technical_verdict": "PASS" if not any(d.startswith(("P0", "P1")) for d in defects) else "FAIL",
        "human_creative_review": "PENDING_HUMAN_REVIEW",
    }
    (out_dir / "visual_qa_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


def main() -> int:
    ap = argparse.ArgumentParser(description="Shyam Decode Visual & Audio QA Audit")
    ap.add_argument("--video", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--captions", default="")
    ap.add_argument("--no-audio", action="store_true")
    args = ap.parse_args()

    res = audit_video(
        Path(args.video),
        Path(args.out_dir),
        srt_path=Path(args.captions) if args.captions else None,
        expect_audio=not args.no_audio,
    )
    print(json.dumps(res, indent=2))
    return 0 if res["technical_verdict"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
