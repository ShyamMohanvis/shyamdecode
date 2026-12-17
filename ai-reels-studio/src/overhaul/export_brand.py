import json
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .brand import LogoReveal, MIDNIGHT
from .brand_audio import RATE
from .engine import FONT_BOLD, rgb


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "deliverables" / "episode_001_redesign" / "brand_animation"
FPS = 30
DURATION = LogoReveal.DURATION
FRAMES = round(FPS * DURATION)
AUDIO = OUT / "shyam_decoded_signature_48k.wav"


def _raw_frames(width, height, transparent=False):
    reveal = LogoReveal(width, height)
    for frame_index in range(FRAMES):
        time = frame_index / FPS
        layer = reveal.render(time)
        if transparent:
            yield layer.tobytes()
        else:
            background = Image.new("RGBA", (width, height), (*rgb(MIDNIGHT), 255))
            background.alpha_composite(layer)
            yield background.convert("RGB").tobytes()


def _encode(output, width, height, audio=None, alpha=False, preview_times=None):
    temp = output.with_name(f"{output.stem}.tmp{output.suffix}")
    if alpha:
        command = [
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
            "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgba",
            "-s", f"{width}x{height}", "-r", str(FPS), "-i", "-",
            "-frames:v", str(FRAMES), "-c:v", "prores_ks",
            "-profile:v", "4", "-pix_fmt", "yuva444p10le",
            "-an", "-t", f"{DURATION:.3f}", str(temp),
        ]
    else:
        command = [
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
            "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgb24",
            "-s", f"{width}x{height}", "-r", str(FPS), "-i", "-",
            "-i", str(audio),
            "-frames:v", str(FRAMES), "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "libx264", "-preset", "medium", "-crf", "18",
            "-pix_fmt", "yuv420p", "-r", str(FPS),
            "-c:a", "aac", "-b:a", "160k", "-ar", str(RATE), "-ac", "2",
            "-t", f"{DURATION:.3f}", "-movflags", "+faststart", str(temp),
        ]

    process = subprocess.Popen(command, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        for frame in _raw_frames(width, height, alpha):
            process.stdin.write(frame)
        process.stdin.close()
        stderr = process.stderr.read().decode("utf-8", errors="replace")
        status = process.wait()
        if status:
            raise RuntimeError(f"FFmpeg failed for {output} ({status}): {stderr[-3000:]}")
        temp.replace(output)
    except BrokenPipeError as error:
        stderr = process.stderr.read().decode("utf-8", errors="replace")
        status = process.wait()
        temp.unlink(missing_ok=True)
        raise RuntimeError(
            f"FFmpeg stopped accepting {output} frames ({status}): {stderr[-3000:]}"
        ) from error
    except Exception:
        if process.poll() is None:
            process.kill()
            process.wait()
        temp.unlink(missing_ok=True)
        raise
    if preview_times is None:
        return {}
    reveal = LogoReveal(width, height)
    samples = {}
    for time in preview_times:
        layer = reveal.render(time)
        background = Image.new("RGBA", (width, height), (*rgb(MIDNIGHT), 255))
        background.alpha_composite(layer)
        samples[time] = background.convert("RGB").resize(
            (360, 640), Image.Resampling.LANCZOS)
    return samples


def _static_logo(width, height, target, transparent):
    reveal = LogoReveal(width, height)
    image = reveal.render(2.35)
    if not transparent:
        background = Image.new("RGBA", (width, height), (*rgb(MIDNIGHT), 255))
        background.alpha_composite(image)
        image = background
    image.save(target)


def _write_audit(samples, target):
    times = sorted(samples)
    if len(times) != 9:
        raise RuntimeError(f"Expected 9 audit frames, found {len(times)}.")
    panel_w, panel_h, label_h, gap = 360, 640, 30, 8
    sheet = Image.new("RGB", (panel_w * 3 + gap * 4,
                              (panel_h + label_h) * 3 + gap * 4),
                      (8, 15, 35))
    draw = ImageDraw.Draw(sheet)
    label_font = ImageFont.truetype(FONT_BOLD, 18)
    for index, time in enumerate(times):
        column, row = index % 3, index // 3
        x = gap + column * (panel_w + gap)
        y = gap + row * (panel_h + label_h + gap)
        draw.text((x + 4, y + 3), f"{time:.2f}s", font=label_font,
                  fill=rgb("#38E4DA"))
        sheet.paste(samples[time], (x, y + label_h))
    sheet.save(target, quality=94, optimize=True)


def _probe(path):
    output = subprocess.run(
        ["ffprobe", "-v", "error", "-count_frames", "-show_streams", "-show_format",
         "-of", "json", str(path)],
        check=True, capture_output=True, text=True,
    )
    return json.loads(output.stdout)


def _decode(path):
    result = subprocess.run(
        ["ffmpeg", "-hide_banner", "-v", "error", "-i", str(path),
         "-f", "null", "-"],
        capture_output=True, text=True,
    )
    if result.returncode:
        raise RuntimeError(f"Decode failed for {path}: {result.stderr[-3000:]}")


def _validate_mp4(path, width, height):
    metadata = _probe(path)
    video = next(stream for stream in metadata["streams"]
                 if stream["codec_type"] == "video")
    audio = next(stream for stream in metadata["streams"]
                 if stream["codec_type"] == "audio")
    expected = {
        "width": int(video["width"]) == width,
        "height": int(video["height"]) == height,
        "fps": video["r_frame_rate"] == f"{FPS}/1",
        "frames": int(video.get("nb_frames", -1)) == FRAMES,
        "duration": abs(float(metadata["format"]["duration"]) - DURATION) < 0.02,
        "h264": video["codec_name"] == "h264",
        "aac": audio["codec_name"] == "aac",
        "audio_rate": audio["sample_rate"] == str(RATE),
        "audio_channels": int(audio["channels"]) == 2,
    }
    if not all(expected.values()):
        raise RuntimeError(f"Metadata check failed for {path}: {expected}")
    _decode(path)
    return {
        "file": path.name,
        "width": width,
        "height": height,
        "fps": FPS,
        "frames": FRAMES,
        "duration_seconds": DURATION,
        "video_codec": "H.264/yuv420p",
        "audio_codec": "AAC stereo 48 kHz",
        "full_decode": "PASS",
    }


def _validate_alpha(path):
    metadata = _probe(path)
    video = next(stream for stream in metadata["streams"]
                 if stream["codec_type"] == "video")
    if (video["codec_name"] != "prores"
            or "yuva" not in video.get("pix_fmt", "")
            or int(video.get("nb_read_frames", -1)) != FRAMES):
        raise RuntimeError(f"Transparent stream metadata is invalid: {video}")
    _decode(path)
    from io import BytesIO
    alpha_ranges = {}
    for frame_index in (0, 30, 72):
        result = subprocess.run(
            ["ffmpeg", "-hide_banner", "-v", "error", "-i", str(path),
             "-vf", f"select=eq(n\\,{frame_index})",
             "-frames:v", "1", "-pix_fmt", "rgba", "-f", "image2pipe",
             "-vcodec", "png", "-"],
            check=True, capture_output=True,
        )
        image = Image.open(BytesIO(result.stdout)).convert("RGBA")
        alpha_min, alpha_max = image.getchannel("A").getextrema()
        if alpha_min >= 255 or alpha_max <= 0:
            raise RuntimeError(
                f"Alpha missing at frame {frame_index}: {alpha_min}..{alpha_max}"
            )
        if frame_index == 72 and alpha_max < 250:
            raise RuntimeError(f"Final logo alpha is too low: {alpha_max}")
        alpha_ranges[str(frame_index)] = [alpha_min, alpha_max]
    return {
        "file": path.name,
        "codec": "ProRes 4444",
        "pixel_format": video.get("pix_fmt"),
        "frames": FRAMES,
        "duration_seconds": DURATION,
        "decoded_alpha_ranges_by_frame": alpha_ranges,
        "full_decode": "PASS",
    }


def main():
    if not AUDIO.is_file():
        raise FileNotFoundError(
            f"Create the synchronized signature first with "
            f"`py -m src.overhaul.brand_audio`: {AUDIO}"
        )
    OUT.mkdir(parents=True, exist_ok=True)
    preview_times = [index / FPS for index in (0, 7, 15, 22, 30, 37, 52, 63, 72)]
    vertical = OUT / "shyam_decoded_logo_vertical_1080x1920_30fps.mp4"
    square = OUT / "shyam_decoded_logo_square_1080x1080_30fps.mp4"
    alpha = OUT / "shyam_decoded_logo_vertical_alpha_1080x1920_30fps.mov"
    samples = _encode(vertical, 1080, 1920, AUDIO, preview_times=preview_times)
    _encode(square, 1080, 1080, AUDIO)
    _encode(alpha, 1080, 1920, alpha=True)
    _write_audit(samples, OUT / "brand_animation_audit_360x640.jpg")

    _static_logo(1080, 1920,
                 OUT / "shyam_decoded_logo_static_vertical_1080x1920.png", False)
    _static_logo(1080, 1080,
                 OUT / "shyam_decoded_logo_static_square_1080x1080.png", False)
    _static_logo(1080, 1080,
                 OUT / "shyam_decoded_logo_static_transparent_1080x1080.png", True)

    report = {
        "duration_seconds": DURATION,
        "fps": FPS,
        "frames": FRAMES,
        "rendering": "Python/Pillow procedural glyph animation; FFmpeg CPU encode",
        "mp4_exports": [
            _validate_mp4(vertical, 1080, 1920),
            _validate_mp4(square, 1080, 1080),
        ],
        "transparent_export": _validate_alpha(alpha),
        "phone_width_audit": {
            "sheet": "brand_animation_audit_360x640.jpg",
            "sample_times_seconds": preview_times,
            "internal_visual_review": "completed; human creative approval pending",
        },
        "human_visual_approval": "pending",
        "human_audio_audition": "pending",
    }
    report_path = OUT / "brand_animation_validation.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Rendered and validated 3 animated logo variants under {OUT}")
    print(f"Validation report: {report_path}")


if __name__ == "__main__":
    main()
