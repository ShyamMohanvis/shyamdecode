import argparse
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "deliverables"
MASTER = ROOT / "ShyamDecoded_Episode001_FINAL.mp4"
QA = ROOT / "qa"


def probe(path: Path):
    raw = subprocess.check_output([
        "ffprobe", "-v", "error", "-count_frames",
        "-show_entries",
        "stream=codec_name,codec_type,width,height,avg_frame_rate,pix_fmt,nb_read_frames,sample_rate,channels,duration",
        "-show_entries", "format=duration,size",
        "-of", "json", str(path),
    ], text=True)
    return json.loads(raw)


def decode(path: Path):
    return subprocess.run(
        ["ffmpeg", "-v", "error", "-xerror", "-i", str(path),
         "-map", "0:v:0", "-map", "0:a:0", "-f", "null", "-"],
        check=False,
    ).returncode == 0


def main():
    parser = argparse.ArgumentParser(description="Validate the Episode 001 publication master.")
    parser.add_argument("master", type=Path, nargs="?", default=MASTER)
    parser.add_argument("--report", type=Path, default=QA / "validation.json")
    args = parser.parse_args()
    info = probe(args.master)
    video = next((s for s in info["streams"] if s["codec_type"] == "video"), {})
    audio = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    duration = float(info["format"]["duration"])
    gates = {
        "dimensions": (video.get("width"), video.get("height")) == (1080, 1920),
        "fps": video.get("avg_frame_rate") == "30/1",
        "frame_count": video.get("nb_read_frames") == "1440",
        "duration": abs(duration - 48.0) <= 1 / 30,
        "video_codec": video.get("codec_name") == "h264",
        "pixel_format": video.get("pix_fmt") == "yuv420p",
        "audio_stream": bool(audio and audio.get("codec_name") == "aac"
                             and audio.get("sample_rate") == "48000"
                             and audio.get("channels") == 2
                             and abs(float(audio.get("duration", 0)) - 48) <= 1 / 30),
        "full_decode": decode(args.master),
    }
    report = {
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "master": str(args.master.resolve()),
        "gates": gates,
        "technical_pass": all(gates.values()),
        "human_visual_approval": "unreviewed",
        "master_probe": info,
    }
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    if not report["technical_pass"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
