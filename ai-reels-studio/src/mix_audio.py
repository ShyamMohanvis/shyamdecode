import argparse
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
VOICE = ROOT / "audio" / "voice_master.wav"
SFX = ROOT / "audio" / "sfx_mix.wav"
OUTPUT = ROOT / "audio" / "final_mix.wav"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--voice", type=Path, default=VOICE)
    parser.add_argument("--sfx", type=Path, default=SFX)
    args = parser.parse_args()
    if not args.voice.exists() or not args.sfx.exists():
        raise FileNotFoundError("Generate voice and SFX WAV files before mixing.")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    filter_graph = (
        "[0:a]volume=1.33[voice];"
        "[1:a]volume=0.43[sfx];"
        "[voice][sfx]amix=inputs=2:duration=first:normalize=0,"
        "alimiter=limit=0.724:level=disabled[mix]"
    )
    subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
            "-i", str(args.voice), "-i", str(args.sfx),
            "-filter_complex", filter_graph, "-map", "[mix]",
            "-c:a", "pcm_s24le", "-ar", "48000", "-ac", "2",
            str(args.output),
        ],
        check=True,
    )
    print(f"Mixed voice and original SFX: {args.output}")


if __name__ == "__main__":
    main()
