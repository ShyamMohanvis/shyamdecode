import json
import math
import subprocess
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
BRAND = json.loads((ROOT / "config" / "brand.json").read_text(encoding="utf-8"))
EP = json.loads((ROOT / "config" / "episode.json").read_text(encoding="utf-8"))
W, H, FPS = EP["width"], EP["height"], EP["fps"]
TOTAL_FRAMES = EP["frames"]
OUT = ROOT / "deliverables"
OUT.mkdir(parents=True, exist_ok=True)
RENDERS = ROOT / "renders"
RENDERS.mkdir(parents=True, exist_ok=True)

import sys
_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))
from shared.fonts import resolve_font_path

FONT = resolve_font_path("sans") or "DejaVuSans.ttf"
FONT_BOLD = resolve_font_path("sans_bold") or "DejaVuSans-Bold.ttf"
font_cache = {}


def hexrgb(value):
    value = value.lstrip("#")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))


def font(size, bold=True):
    key = (size, bold)
    if key not in font_cache:
        font_cache[key] = ImageFont.truetype(FONT_BOLD if bold else FONT, size)
    return font_cache[key]


def ease_out_cubic(x):
    x = min(1.0, max(0.0, x))
    return 1 - (1 - x) ** 3


def ease_in_out(x):
    x = min(1.0, max(0.0, x))
    return 0.5 - 0.5 * math.cos(math.pi * x)


def lerp(a, b, x):
    return a + (b - a) * x


def draw_round_rect(draw, box, radius, fill, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def text(draw, xy, value, size=48, bold=True, fill=None, anchor="la", spacing=8):
    fill = fill or hexrgb(BRAND["colors"]["offwhite"])
    draw.text(xy, value, font=font(size, bold), fill=fill, anchor=anchor, spacing=spacing)


def wrapped(draw, xy, value, width, size, fill, bold=True, line_spacing=10):
    f = font(size, bold)
    words = value.split()
    lines, line = [], ""
    for word in words:
        trial = word if not line else line + " " + word
        if draw.textbbox((0, 0), trial, font=f)[2] > width and line:
            lines.append(line)
            line = word
        else:
            line = trial
    if line:
        lines.append(line)
    x, y = xy
    for i, line in enumerate(lines):
        text(draw, (x, y + i * (size + line_spacing)), line, size, bold, fill, "ma")
    return len(lines) * (size + line_spacing)


def caption_box(draw, value):
    plate = (70, 1540, 1010, 1748)
    draw_round_rect(draw, plate, 34, (11, 16, 34, 235), hexrgb(BRAND["colors"]["cyan"]), 3)
    wrapped(draw, (540, 1588), value, 860, 46, hexrgb(BRAND["colors"]["offwhite"]), True, 6)


def brand_header(draw):
    text(draw, (540, 82), "SHYAM.DECODED", 34, True, hexrgb(BRAND["colors"]["cyan"]), "ma")
    draw.line((170, 130, 910, 130), fill=hexrgb(BRAND["colors"]["ink"]), width=3)


def backdrop(draw):
    draw.rectangle((0, 0, W, H), fill=hexrgb(BRAND["colors"]["midnight"]))
    for y in range(0, H, 96):
        draw.line((0, y, W, y), fill=(21, 29, 53), width=1)
    for x in range(0, W, 96):
        draw.line((x, 0, x, H), fill=(21, 29, 53), width=1)


def chip(draw, cx, cy, value, selected=False, width=None):
    f = font(38, True)
    bbox = draw.textbbox((0, 0), value, font=f)
    w = width or (bbox[2] - bbox[0] + 48)
    h = 82
    fill = hexrgb(BRAND["colors"]["cyan"]) if selected else hexrgb(BRAND["colors"]["ink"])
    fg = hexrgb(BRAND["colors"]["midnight"]) if selected else hexrgb(BRAND["colors"]["offwhite"])
    draw_round_rect(draw, (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), 22, fill,
                    hexrgb(BRAND["colors"]["cyan"]) if selected else hexrgb(BRAND["colors"]["blue"]), 3)
    text(draw, (cx, cy), value, 38, True, fg, "mm")
    return w


def shot1(draw, local):
    brand_header(draw)
    reveal = ease_out_cubic(local / 1.0)
    y = lerp(760, 610, reveal)
    text(draw, (540, y - 120), "AI JAWAB", 104, True, hexrgb(BRAND["colors"]["offwhite"]), "ma")
    text(draw, (540, y), "KAISE BANATA HAI?", 74, True, hexrgb(BRAND["colors"]["cyan"]), "ma")
    draw_round_rect(draw, (170, 890, 910, 1250), 38, hexrgb(BRAND["colors"]["ink"]),
                    hexrgb(BRAND["colors"]["blue"]), 4)
    text(draw, (235, 960), "ChatGPT?", 52, True, hexrgb(BRAND["colors"]["muted"]), "la")
    cursor = "|" if int(local * 2) % 2 == 0 else ""
    text(draw, (235, 1080), "Reply " + cursor, 46, True, hexrgb(BRAND["colors"]["offwhite"]), "la")
    caption_box(draw, "ChatGPT itni fast reply kaise deta hai?")


def shot2(draw, local):
    brand_header(draw)
    text(draw, (540, 240), "STEP 1: INPUT", 44, True, hexrgb(BRAND["colors"]["cyan"]), "ma")
    p = ease_out_cubic(local / 0.8)
    cardx = lerp(-420, 540, p)
    draw_round_rect(draw, (cardx - 390, 430, cardx + 390, 690), 32,
                    hexrgb(BRAND["colors"]["offwhite"]), hexrgb(BRAND["colors"]["blue"]), 4)
    text(draw, (cardx, 510), "Explain AI", 54, True, hexrgb(BRAND["colors"]["midnight"]), "ma")
    text(draw, (cardx, 610), "in simple words", 46, True, hexrgb(BRAND["colors"]["ink"]), "ma")
    if local > 1.4:
        p2 = ease_out_cubic((local - 1.4) / 0.8)
        pane = (150, 800, 930, 1270)
        draw_round_rect(draw, pane, 36, hexrgb(BRAND["colors"]["ink"]),
                        hexrgb(BRAND["colors"]["violet"]), 4)
        text(draw, (540, 890), "AI MODEL", 54, True, hexrgb(BRAND["colors"]["cyan"]), "ma")
        for i in range(5):
            y = 1010 + i * 42
            w = 520 - i * 36
            draw.rounded_rectangle((540-w/2, y, 540+w/2, y+24), 12, fill=(32,43,76))
        text(draw, (540, 1240), "prompt received", 34, True, hexrgb(BRAND["colors"]["muted"]), "ma")
    caption_box(draw, "Tum question likhte ho. AI model ko tumhara prompt milta hai.")


def shot3(draw, local):
    brand_header(draw)
    text(draw, (540, 240), "TEXT → TOKENS", 52, True, hexrgb(BRAND["colors"]["cyan"]), "ma")
    text(draw, (540, 320), "Simplified illustration", 30, False, hexrgb(BRAND["colors"]["muted"]), "ma")
    draw_round_rect(draw, (150, 430, 930, 610), 28, hexrgb(BRAND["colors"]["offwhite"]), None)
    text(draw, (540, 520), "Explain AI in simple words", 42, True, hexrgb(BRAND["colors"]["midnight"]), "ma")
    values = ["Explain", "AI", "in", "simple", "words"]
    xs = [260, 390, 520, 670, 825]
    for i, (cx, value) in enumerate(zip(xs, values)):
        p = ease_out_cubic((local - i * 0.12) / 0.55)
        y = lerp(860, 760, p)
        opacity = int(255 * p)
        chip(draw, cx, y, value, False)
    text(draw, (540, 980), "word / part of word", 34, True, hexrgb(BRAND["colors"]["violet"]), "ma")
    text(draw, (540, 1060), "TOKENS = TEXT PIECES", 46, True, hexrgb(BRAND["colors"]["cyan"]), "ma")
    if local > 2.4:
        text(draw, (540, 1160), "1,440", 48, True, hexrgb(BRAND["colors"]["offwhite"]), "ma")
    caption_box(draw, "Text chhote parts mein toot ta hai. In parts ko tokens kehte hain.")


def shot4(draw, local):
    brand_header(draw)
    text(draw, (540, 220), "CONTEXT → NEXT TOKEN", 50, True, hexrgb(BRAND["colors"]["cyan"]), "ma")
    text(draw, (540, 300), "EXAMPLE ONLY — NOT MODEL OUTPUT", 30, True, hexrgb(BRAND["colors"]["warning"]), "ma")
    draw_round_rect(draw, (120, 390, 960, 1160), 34, hexrgb(BRAND["colors"]["ink"]),
                    hexrgb(BRAND["colors"]["blue"]), 4)
    text(draw, (540, 450), "PROMPT + CONTEXT", 38, True, hexrgb(BRAND["colors"]["muted"]), "ma")
    candidates = [("helpful", 58), ("clear", 27), ("simple", 15)]
    for i, (label, pct) in enumerate(candidates):
        y = 620 + i * 150
        text(draw, (200, y), label, 38, True, hexrgb(BRAND["colors"]["offwhite"]), "la")
        p = ease_out_cubic((local - i * 0.16) / 1.1)
        bw = 520 * pct / 100 * p
        draw.rounded_rectangle((210, y+45, 730, y+82), 18, fill=(32,43,76))
        draw.rounded_rectangle((210, y+45, 210+bw, y+82), 18,
                                fill=hexrgb(BRAND["colors"]["cyan"] if i == 0 else "9F70FF"))
        text(draw, (770, y+64), f"{pct}%", 38, True, hexrgb(BRAND["colors"]["offwhite"]), "lm")
    chip(draw, 540, 1110, "possible next tokens", True)
    caption_box(draw, "Model prompt aur context se agle token ki possibility estimate karta hai. Phir ek token choose hota hai.")


def shot5(draw, local):
    brand_header(draw)
    text(draw, (540, 220), "REPEAT → REPLY", 52, True, hexrgb(BRAND["colors"]["cyan"]), "ma")
    draw_round_rect(draw, (100, 420, 980, 1180), 38, hexrgb(BRAND["colors"]["ink"]),
                    hexrgb(BRAND["colors"]["violet"]), 4)
    text(draw, (540, 500), "AI learns", 42, True, hexrgb(BRAND["colors"]["muted"]), "ma")
    tokens = ["AI", "learns", "patterns", "and", "generates", "text."]
    start = 560
    y = 760
    x = 170
    for i, value in enumerate(tokens):
        p = ease_out_cubic((local - i * 0.32) / 0.45)
        if p <= 0:
            continue
        cx = lerp(540, x, p)
        w = chip(draw, cx, y, value, i == 0, 140)
        x += w + 18
    text(draw, (540, 1030), "REPEAT", 46, True, hexrgb(BRAND["colors"]["cyan"]), "ma")
    draw.arc((350, 1080, 730, 1260), 10, 170, fill=hexrgb(BRAND["colors"]["blue"]), width=5)
    cursor = "|" if int(local * 3) % 2 == 0 else ""
    text(draw, (540, 1160), cursor, 54, True, hexrgb(BRAND["colors"]["cyan"]), "ma")
    caption_box(draw, "Ek token ke baad doosra. Isi tarah dheere dheere poora jawab generate hota hai.")


def shot6(draw, local):
    brand_header(draw)
    text(draw, (540, 220), "VERIFY IMPORTANT FACTS", 46, True, hexrgb(BRAND["colors"]["cyan"]), "ma")
    draw_round_rect(draw, (120, 390, 960, 1120), 38, hexrgb(BRAND["colors"]["offwhite"]),
                    hexrgb(BRAND["colors"]["warning"]), 5)
    text(draw, (540, 500), "AI ANSWER", 42, True, hexrgb(BRAND["colors"]["ink"]), "ma")
    text(draw, (540, 650), "SOUNDS CONFIDENT", 54, True, hexrgb(BRAND["colors"]["midnight"]), "ma")
    text(draw, (540, 760), "≠ ALWAYS CORRECT", 54, True, hexrgb(BRAND["colors"]["warning"]), "ma")
    if local > 2.0:
        p = ease_in_out((local - 2.0) / 0.8)
        x = lerp(220, 540, p)
        draw.polygon([(540, 900), (430, 1050), (650, 1050)], outline=hexrgb(BRAND["colors"]["warning"]),
                     fill=None)
        text(draw, (540, 1080), "VERIFY", 44, True, hexrgb(BRAND["colors"]["warning"]), "ma")
    text(draw, (540, 1240), "Source / check important facts", 34, True, hexrgb(BRAND["colors"]["ink"]), "ma")
    caption_box(draw, "Lekin confident jawab bhi galat ho sakta hai. Important facts verify karna zaroori hai.")


def shot7(draw, local):
    brand_header(draw)
    text(draw, (540, 220), "THINK. CHECK. DECODE.", 52, True, hexrgb(BRAND["colors"]["cyan"]), "ma")
    labels = ["PROMPT", "TOKENS", "NEXT TOKEN", "REPLY"]
    xs = [180, 410, 670, 910]
    for i, (x, label) in enumerate(zip(xs, labels)):
        active = i == min(3, int(local / 0.55))
        chip(draw, x, 520, label, active, 150)
        if i < 3:
            text(draw, ((x + xs[i+1]) / 2, 520), "→", 52, True,
                 hexrgb(BRAND["colors"]["muted"]), "ma")
    draw_round_rect(draw, (170, 760, 910, 1180), 42, hexrgb(BRAND["colors"]["ink"]),
                    hexrgb(BRAND["colors"]["cyan"]), 5)
    text(draw, (540, 880), "SHYAM.DECODED", 62, True, hexrgb(BRAND["colors"]["offwhite"]), "ma")
    text(draw, (540, 1000), "AI & Tech, Decoded.", 44, True, hexrgb(BRAND["colors"]["cyan"]), "ma")
    text(draw, (540, 1110), "FOLLOW FOR MORE", 34, True, hexrgb(BRAND["colors"]["muted"]), "ma")
    caption_box(draw, "Bas: prompt, tokens, next token, reply. AI samjho. Follow Shyam.Decoded.")


SCENES = [shot1, shot2, shot3, shot4, shot5, shot6, shot7]


def draw_frame(frame):
    t = frame / FPS
    if t < 3.5:
        i, scene = 0, shot1
    elif t < 9.5:
        i, scene = 1, shot2
    elif t < 17.0:
        i, scene = 2, shot3
    elif t < 27.0:
        i, scene = 3, shot4
    elif t < 35.0:
        i, scene = 4, shot5
    elif t < 42.0:
        i, scene = 5, shot6
    else:
        i, scene = 6, shot7
    start = EP["shots"][i]["start"]
    local = t - start
    image = Image.new("RGB", (W, H), hexrgb(BRAND["colors"]["midnight"]))
    draw = ImageDraw.Draw(image)
    backdrop(draw)
    scene(draw, local)
    return image


def mix_audio() -> Path:
    voice = RENDERS / "narration.wav"
    sfx = RENDERS / "sfx.wav"
    mixed = RENDERS / "mix.wav"
    if not voice.exists():
        raise FileNotFoundError("Run src/generate_voice.py first")
    if not sfx.exists():
        raise FileNotFoundError("Run src/generate_sfx.py first")
    subprocess.run([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(voice),
        "-i", str(sfx), "-filter_complex",
        "[0:a]volume=1.0[a0];[1:a]volume=0.22[a1];[a0][a1]amix=inputs=2:duration=first:normalize=0,"
        "loudnorm=I=-16:LRA=7:TP=-1.5,afade=t=in:d=0.20,afade=t=out:st=47.50:d=0.50",
        "-ac", "2", "-ar", "48000", "-t", "48.0", "-y", str(mixed)
    ], check=True)
    return mixed


def render_master() -> Path:
    final_mp4 = OUT / "shyamdecoded_ep001_master_1080x1920_30fps.mp4"
    social_mp4 = OUT / "shyamdecoded_ep001_social_720x1280.mp4"
    tmp_mp4 = OUT / ".shyamdecoded_ep001_master.tmp.mp4"
    mixed = mix_audio()
    command = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", str(mixed), "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
        "-ar", "48000", "-ac", "2", "-t", "48.0",
        "-movflags", "+faststart", str(tmp_mp4),
    ]
    process = subprocess.Popen(command, stdin=subprocess.PIPE)
    try:
        for frame in range(TOTAL_FRAMES):
            process.stdin.write(draw_frame(frame).tobytes())
        process.stdin.close()
        process.wait()
    except Exception:
        process.kill()
        raise
    if process.returncode != 0:
        raise RuntimeError(f"FFmpeg failed with code {process.returncode}")
    tmp_mp4.replace(final_mp4)
    subprocess.run([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(final_mp4),
        "-vf", "scale=720:1280:flags=lanczos", "-c:v", "libx264", "-crf", "19",
        "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "copy",
        "-movflags", "+faststart", "-y", str(social_mp4),
    ], check=True)
    return final_mp4


if __name__ == "__main__":
    print(render_master())
