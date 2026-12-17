import argparse
import bisect
import json
import math
import subprocess
import sys
from tempfile import NamedTemporaryFile
from pathlib import Path

from PIL import Image

from .engine import W, H
from .scenes import SCENES
from .brand import BrandBug
from .captions import load_cues
from .timeline import EPISODE as EP, EVENTS, FPS, compile_frame
from .token_scene import draw_frame
from .episode_audio import write_slice

ROOT = Path(__file__).resolve().parents[2]
REVIEW = ROOT / "review"
AUDIO = ROOT / "audio" / "final_mix.wav"
CAPTION_PATH = REVIEW / "captions_final.json"
SHOTS = EP["shots"]
STARTS = [shot["start"] for shot in SHOTS]


def captions_at(time, cues):
    starts = [cue["start"] for cue in cues]
    index = bisect.bisect_right(starts, time) - 1
    if index < 0:
        return None
    cue = cues[index]
    return cue["text"] if cue["start"] <= time < cue["end"] else None


def frame_at(time, cues, burn_captions, *, blue_editorial=False):
    state = compile_frame(math.floor(time * FPS + 1e-8))
    if blue_editorial:
        from .blue_editorial import draw_frame as draw_blue
        return draw_blue(state, captions_at(state.time, cues) if burn_captions else None)
    if EVENTS["start"] <= state.frame < EVENTS["end"]:
        return draw_frame(state, captions_at(state.time, cues) if burn_captions else None, cues)
    index = max(0, bisect.bisect_right(STARTS, time) - 1)
    shot = SHOTS[index]
    local = max(0.0, time - shot["start"])
    image = SCENES[index](local, captions_at(time, cues) if burn_captions else None)
    if 0.9 <= time < 45.5:
        overlay = Image.new("RGBA", image.size, (0, 0, 0, 0))
        BrandBug().draw(overlay, 0.50, persistent=True)
        image = Image.alpha_composite(image.convert("RGBA"), overlay).convert("RGB")
    return image


def main():
    if sys.argv[1:2] == ["editorial"]:
        from .editorial.production import main as editorial_main
        return editorial_main(sys.argv[2:])
    parser = argparse.ArgumentParser()
    parser.add_argument("--start", type=float, default=0.0)
    parser.add_argument("--duration", type=float, default=48.0)
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--width", type=int, default=1080)
    parser.add_argument("--height", type=int, default=1920)
    parser.add_argument("--captions", action="store_true")
    parser.add_argument("--caption-file", type=Path, default=CAPTION_PATH)
    parser.add_argument("--audio-offset", type=float, default=None)
    parser.add_argument("--audio-file", type=Path, default=AUDIO)
    parser.add_argument("--episode-audio", action="store_true")
    parser.add_argument("--blue-editorial", action="store_true")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--crf", type=int, default=20)
    parser.add_argument("--preset", default="medium")
    args = parser.parse_args()
    if (args.width <= 0 or args.height <= 0 or args.width % 2 or args.height % 2
            or args.width * H != args.height * W):
        parser.error("Output dimensions must be positive, even, and 9:16.")
    if (not math.isfinite(args.start) or not math.isfinite(args.duration)
            or args.start < 0 or args.duration <= 0 or args.fps <= 0):
        parser.error("Use a finite nonnegative start and positive duration and FPS.")
    if args.output.suffix.lower() != ".mp4":
        parser.error("Output must use the .mp4 extension.")
    if args.audio_offset is not None:
        if not math.isfinite(args.audio_offset) or args.audio_offset < 0:
            parser.error("Audio offset must be finite and nonnegative.")
        if not args.audio_file.is_file():
            parser.error(f"Audio mix not found: {args.audio_file}")
    cues = load_cues(args.caption_file) if args.captions else []
    frames = round(args.duration * args.fps)
    if frames <= 0 or args.start + (frames - 1) / args.fps >= EP["duration"]:
        parser.error("The frame range must contain at least one frame and stay inside the episode.")
    scheduled_audio = None
    if args.episode_audio:
        if args.audio_offset is not None or args.fps != FPS or not math.isclose(args.start * FPS, round(args.start * FPS)):
            parser.error("--episode-audio requires an episode-aligned frame range and no explicit audio offset.")
        scheduled_audio = write_slice(round(args.start * FPS), frames)
        args.audio_file, args.audio_offset = scheduled_audio, 0
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=args.output.parent, suffix=".tmp.mp4", delete=False) as file:
        temp = Path(file.name)
    command = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", str(args.fps), "-i", "-",
    ]
    if args.audio_offset is not None:
        command += ["-ss", f"{args.audio_offset:.3f}", "-i", str(args.audio_file)]
    if args.width != W or args.height != H:
        command += ["-vf", f"scale={args.width}:{args.height}:flags=lanczos"]
    command += ["-frames:v", str(frames), "-c:v", "libx264",
                "-preset", args.preset, "-crf", str(args.crf),
                "-pix_fmt", "yuv420p", "-r", str(args.fps)]
    if args.audio_offset is not None:
        command += ["-map", "0:v:0", "-map", "1:a:0", "-c:a", "aac",
                    "-b:a", "192k", "-ar", "48000", "-ac", "2",
                    "-af", f"atrim=duration={args.duration:.3f},asetpts=PTS-STARTPTS"]
    command += ["-t", f"{args.duration:.3f}", "-movflags", "+faststart", str(temp)]
    try:
        process = subprocess.Popen(command, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    except OSError:
        temp.unlink(missing_ok=True)
        if scheduled_audio:
            scheduled_audio.unlink()
        raise
    try:
        for frame in range(frames):
            time = args.start + frame / args.fps
            image = frame_at(time, cues, args.captions, blue_editorial=args.blue_editorial)
            process.stdin.write(image.tobytes())
        process.stdin.close()
        stderr = process.stderr.read().decode("utf-8", errors="replace")
        status = process.wait()
        if status:
            raise RuntimeError(f"FFmpeg render failed ({status}): {stderr[-3000:]}")
        probe = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries",
             "stream=codec_type,nb_frames,duration,sample_rate,channels",
             "-of", "json", str(temp)],
            check=True, capture_output=True, text=True,
        )
        streams = json.loads(probe.stdout)["streams"]
        video = next((stream for stream in streams
                      if stream["codec_type"] == "video"), None)
        if video is None or int(video.get("nb_frames", -1)) != frames:
            raise RuntimeError("Encoded video frame count does not match the requested render.")
        if abs(float(video["duration"]) - args.duration) > 1 / args.fps:
            raise RuntimeError("Encoded video duration does not match the requested render.")
        if args.audio_offset is not None:
            audio = next((stream for stream in streams
                          if stream["codec_type"] == "audio"), None)
            if (audio is None or audio.get("sample_rate") != "48000"
                    or audio.get("channels") != 2
                    or abs(float(audio["duration"]) - args.duration) > 0.1):
                raise RuntimeError("Encoded audio stream does not match the requested render.")
        temp.replace(args.output)
    except BrokenPipeError as error:
        stderr = process.stderr.read().decode("utf-8", errors="replace")
        status = process.wait()
        temp.unlink(missing_ok=True)
        raise RuntimeError(
            f"FFmpeg stopped accepting frames ({status}): {stderr[-3000:]}"
        ) from error
    finally:
        if process.poll() is None:
            process.kill()
            process.wait()
        process.stdin.close()
        process.stderr.close()
        temp.unlink(missing_ok=True)
        if scheduled_audio:
            scheduled_audio.unlink(missing_ok=True)
    print(f"Rendered {frames} frames: {args.output}")


if __name__ == "__main__":
    main()
