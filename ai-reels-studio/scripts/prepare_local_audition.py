"""Prepare a lightly cleaned listening copy from an original human recording."""
import argparse
import json
import math
from pathlib import Path
import subprocess


def duration(path: Path) -> float:
    result = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "a:0",
        "-show_entries", "stream=index:format=duration", "-of", "json", str(path),
    ], text=True)
    data = json.loads(result)
    if not data.get("streams"):
        raise ValueError("No audio stream found.")
    return float(data["format"]["duration"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Original WAV, M4A or MP3")
    parser.add_argument("output", type=Path, help="New audition WAV")
    parser.add_argument("--start", type=float, default=0.0, help="Reviewed start in seconds")
    parser.add_argument("--end", type=float, help="Reviewed end in seconds")
    options = parser.parse_args()
    source = options.source.resolve(strict=True)
    output = options.output.resolve()
    if source.suffix.lower() not in {".wav", ".m4a", ".mp3"}:
        parser.error("Use an original WAV, M4A or MP3 recording.")
    if output.suffix.lower() != ".wav" or source == output or output.exists():
        parser.error("Choose a new WAV path separate from the source.")
    length = duration(source)
    end = options.end if options.end is not None else length
    start = options.start
    if not (math.isfinite(start) and math.isfinite(end) and 0 <= start < end <= length):
        parser.error("The reviewed bounds must fall within the recording.")
    if not 15 <= end - start <= 20:
        parser.error("Use a complete 15–20 second take. Retake at a natural pace if needed.")
    output.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-xerror", "-n",
        "-i", str(source), "-ss", str(start), "-t", str(end-start), "-map", "0:a:0",
        "-map_metadata", "-1", "-af", "highpass=f=55", "-c:a", "pcm_s24le", str(output),
    ], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-i", str(output),
                    "-map", "0:a:0", "-f", "null", "-"], check=True)
    print(f"Listening copy: {output} ({duration(output):.3f}s)")


if __name__ == "__main__":
    main()

