import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "deliverables"
OUT.mkdir(parents=True, exist_ok=True)
MASTER = OUT / "shyamdecoded_ep001_master_1080x1920_30fps.mp4"
SOCIAL = OUT / "shyamdecoded_ep001_social_720x1280.mp4"


def run(*args):
    subprocess.run(args, check=True)


def ffprobe(path):
    result = subprocess.check_output([
        "ffprobe", "-v", "error", "-count_frames",
        "-select_streams", "v:0",
        "-show_entries", "stream=codec_name,width,height,r_frame_rate,nb_read_frames,pix_fmt",
        "-show_entries", "format=duration,size",
        "-of", "json", str(path),
    ], text=True)
    return json.loads(result)


def extract(times, prefix):
    samples = OUT / "renders"
    samples.mkdir(parents=True, exist_ok=True)
    paths = []
    for i, time in enumerate(times):
        path = samples / f"{prefix}_{i:02}_{int(time*100):05}.jpg"
        run("ffmpeg", "-hide_banner", "-loglevel", "error", "-ss", f"{time:.3f}",
            "-i", str(MASTER), "-frames:v", "1", "-q:v", "2", "-y", str(path))
        paths.append(path)
    return paths


def contact_sheet(paths):
    from PIL import Image, ImageDraw

    cols = 5
    thumb_w, thumb_h = 270, 480
    rows = (len(paths) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * thumb_w, rows * thumb_h), (11, 16, 34))
    draw = ImageDraw.Draw(sheet)
    for i, path in enumerate(paths):
        thumb = Image.open(path).convert("RGB").resize((thumb_w, thumb_h))
        x = (i % cols) * thumb_w
        y = (i // cols) * thumb_h
        sheet.paste(thumb, (x, y))
        draw.text((x + 12, y + 12), f"{i + 1:02}", fill=(56, 228, 218))
    sheet.save(OUT / "contact_sheet.jpg", quality=92)


if __name__ == "__main__":
    master_info = ffprobe(MASTER)
    social_info = ffprobe(SOCIAL)
    shot_times = [0.4, 1.8, 3.0, 4.0, 6.5, 9.0, 10.5, 13.5, 16.5,
                  18.5, 22.5, 26.5, 28.5, 31.5, 34.5, 36.5, 39.5, 41.5,
                  43.5, 46.0, 47.5]
    proof_paths = extract(shot_times, "proof")
    contact_sheet(proof_paths)
    run("ffmpeg", "-hide_banner", "-loglevel", "error",
        "-ss", "42.0", "-i", str(MASTER), "-frames:v", "1",
        "-s", "1080x1920", "-q:v", "2", "-y",
        str(OUT / "cover_1080x1920.png"))
    run("ffmpeg", "-hide_banner", "-loglevel", "error",
        "-ss", "42.0", "-i", str(MASTER), "-frames:v", "1",
        "-vf", "crop=1080:1080:0:420", "-q:v", "2", "-y",
        str(OUT / "cover_square_1080.png"))
    run("ffmpeg", "-hide_banner", "-loglevel", "error",
        "-ss", "42.0", "-i", str(MASTER), "-frames:v", "1",
        "-vf", "scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720",
        "-q:v", "2", "-y", str(OUT / "thumbnail_1280x720.png"))
