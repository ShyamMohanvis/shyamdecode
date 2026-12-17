"""Update all three Shyam.Decoded launch videos with the official handle @shyam.decode."""
import json
import math
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from PIL import Image

# Ensure project root is in sys.path
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.overhaul.editorial.theme import outro, BRAND, PALETTE

VIDEOS = [
    {
        "id": "ep001",
        "title": "ChatGPT Jawab Kaise Banata Hai?",
        "source": ROOT / "ShyamDecoded_Episode001_FINAL.mp4",
        "target": ROOT / "ShyamDecoded_Episode001_FINAL_v2.mp4",
        "width": 1080,
        "height": 1920,
        "fps": 30,
        "total_frames": 1440,
        "outro_start_frame": 1365,  # 45.5s
        "outro_duration_frames": 75,  # 2.5s
        "crf": 17,
        "preset": "slow",
    },
    {
        "id": "ep003",
        "title": "GTA 6 Clipper Explainer",
        "source": ROOT / "episodes/ep003-gta-clipper/final-v3/EP003_GTA_Clipper_Final_1080x1920.mp4",
        "target": ROOT / "episodes/ep003-gta-clipper/final-v3/EP003_GTA_Clipper_Final_v4_1080x1920.mp4",
        "width": 1080,
        "height": 1920,
        "fps": 30,
        "total_frames": 1055,
        "outro_start_frame": 983,  # 32.767s
        "outro_duration_frames": 72,  # 2.4s
        "crf": 17,
        "preset": "slow",
    },
    {
        "id": "ep004",
        "title": "Three AI Tools for Developers",
        "source": ROOT / "episodes/ep004-open-ai-tools/visual-review-v5/EP002_AI_Tools_Editorial_Review.mp4",
        "target": ROOT / "episodes/ep004-open-ai-tools/visual-review-v5/EP002_AI_Tools_Editorial_Review_v6.mp4",
        "width": 540,
        "height": 960,
        "fps": 30,
        "total_frames": 1379,
        "outro_start_frame": 1307,  # 43.567s
        "outro_duration_frames": 72,  # 2.4s
        "crf": 20,
        "preset": "medium",
    },
]


def render_outro_video(video_cfg, temp_dir):
    """Render the outro frames into a raw video segment using the reusable outro() component."""
    outro_mp4 = temp_dir / f"{video_cfg['id']}_outro.mp4"
    width, height = video_cfg["width"], video_cfg["height"]
    fps = video_cfg["fps"]
    outro_frames = video_cfg["outro_duration_frames"]

    cmd = [
        "ffmpeg", "-v", "error", "-y",
        "-f", "rawvideo", "-pixel_format", "rgb24",
        "-video_size", f"{width}x{height}",
        "-framerate", str(fps),
        "-i", "-",
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-crf", str(video_cfg["crf"]),
        "-preset", video_cfg["preset"],
        str(outro_mp4),
    ]

    print(f"[{video_cfg['id']}] Rendering {outro_frames} outro frames @ {width}x{height} with @shyam.decode...")
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        try:
            for f in range(outro_frames):
                img = outro(f, size=(width, height))
                proc.stdin.write(img.tobytes())
        finally:
            proc.stdin.close()
        ret = proc.wait()
        if ret != 0:
            raise RuntimeError(f"FFmpeg failed rendering outro for {video_cfg['id']}")

    return outro_mp4


def splice_video_with_audio(video_cfg, outro_mp4):
    """
    Splice the educational video head (frames 0 to outro_start_frame) with the new outro,
    copying the original audio stream bit-for-bit without modification.
    """
    source = video_cfg["source"]
    target = video_cfg["target"]
    width = video_cfg["width"]
    height = video_cfg["height"]
    fps = video_cfg["fps"]
    edu_frames = video_cfg["outro_start_frame"]
    outro_frames = video_cfg["outro_duration_frames"]

    print(f"[{video_cfg['id']}] Splicing {edu_frames} educational frames + {outro_frames} outro frames...")

    filter_complex = (
        f"[0:v]trim=start_frame=0:end_frame={edu_frames},setpts=PTS-STARTPTS[v_edu]; "
        f"[1:v]trim=start_frame=0:end_frame={outro_frames},setpts=PTS-STARTPTS[v_out]; "
        f"[v_edu][v_out]concat=n=2:v=1:a=0[v]"
    )

    cmd = [
        "ffmpeg", "-v", "error", "-y",
        "-i", str(source),
        "-i", str(outro_mp4),
        "-filter_complex", filter_complex,
        "-map", "[v]",
        "-map", "0:a?",
        "-c:a", "copy",
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-crf", str(video_cfg["crf"]),
        "-preset", video_cfg["preset"],
        "-movflags", "+faststart",
        str(target),
    ]

    subprocess.run(cmd, check=True)
    print(f"[{video_cfg['id']}] Exported: {target}")


def verify_video(video_cfg):
    """Perform full media decode and stream regression check."""
    target = video_cfg["target"]
    source = video_cfg["source"]

    # Decode test
    cmd_decode = ["ffmpeg", "-v", "error", "-i", str(target), "-f", "null", "-"]
    subprocess.run(cmd_decode, check=True)

    # Stream probe
    cmd_probe = ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(target)]
    meta = json.loads(subprocess.check_output(cmd_probe))

    v_stream = next(s for s in meta["streams"] if s["codec_type"] == "video")
    a_stream = next((s for s in meta["streams"] if s["codec_type"] == "audio"), None)

    width = v_stream["width"]
    height = v_stream["height"]
    nb_frames = int(v_stream.get("nb_frames") or round(float(v_stream["duration"]) * 30))
    duration = float(meta["format"]["duration"])

    assert width == video_cfg["width"], f"Width mismatch: {width} vs {video_cfg['width']}"
    assert height == video_cfg["height"], f"Height mismatch: {height} vs {video_cfg['height']}"
    assert nb_frames == video_cfg["total_frames"], f"Frames mismatch: {nb_frames} vs {video_cfg['total_frames']}"

    print(f"[{video_cfg['id']}] VERIFIED: {width}x{height}, {nb_frames} frames, {duration:.3f}s, decode: PASS")
    return {
        "id": video_cfg["id"],
        "target": str(target),
        "width": width,
        "height": height,
        "nb_frames": nb_frames,
        "duration": duration,
        "audio_codec": a_stream["codec_name"] if a_stream else "none",
        "audio_sample_rate": a_stream.get("sample_rate") if a_stream else None,
        "audio_channels": a_stream.get("channels") if a_stream else None,
    }


def main():
    print("=" * 60)
    print("SHYAM.DECODED — OUTRO UPDATE TO @shyam.decode")
    print("=" * 60)

    results = []
    with tempfile.TemporaryDirectory() as tmp_dir:
        temp_dir = Path(tmp_dir)
        for cfg in VIDEOS:
            outro_mp4 = render_outro_video(cfg, temp_dir)
            splice_video_with_audio(cfg, outro_mp4)
            res = verify_video(cfg)
            results.append(res)

    print("\nAll 3 videos updated and verified successfully!")
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
