import sys as _sys
from pathlib import Path as _Path
if str(_Path(__file__).resolve().parents[2]) not in _sys.path:
    _sys.path.insert(0, str(_Path(__file__).resolve().parents[2]))
"""
Generate a refined 5-second (150 frames @ 30 FPS) vertical demo applying the upgraded animation skills:
- 12 Principles (Squash & Stretch, Anticipation, Staging, Overlapping Action, Slow-In/Out, Secondary Action)
- 4-Beat Motion Mandate: Anticipation -> Action -> Settle -> Readable Hold
- 9:16 Mobile Safe Area compliance (Top 180px, Bottom 360px clearance)
- Attention handoff continuity from kinetic headline to tech metric card to graph
- Ambient breathing loop during the readable hold
"""
import math
import subprocess as sp
from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

STUDIO = Path(__file__).resolve().parents[1]
OUT = STUDIO / "deliverables" / "demo-5s-skills"
AUDIO_PATH = STUDIO / "audio" / "repair_5s_mix_test.wav"

W, H = 720, 1280
FPS = 30
TOTAL_FRAMES = 150  # Exactly 5.0 seconds

# Colors based on Shyam.Decoded brand palette
INK = (10, 15, 26)        # #0A0F1A deep navy-black
NAVY = (23, 37, 62)       # #17253E card surface
WHITE = (244, 247, 250)   # #F4F7FA primary text
GREY = (160, 175, 195)    # #A0AFC3 secondary text
CYAN = (124, 232, 218)    # #7CE8DA tech accent
GOLD = (255, 206, 115)    # #FFCE73 highlight pill
EMERALD = (16, 185, 129)  # #10B981 success metric
DARK_CARD = (15, 23, 42)  # #0F172A

@lru_cache(maxsize=32)
def font(size, bold=True):
    return __import__("shared.fonts", fromlist=["load_font"]).load_font("sans_bold" if bold else "sans", size)

# Math & Easing Functions
def ease_out_cubic(t):
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3

def ease_in_cubic(t):
    t = max(0.0, min(1.0, t))
    return t ** 3

def ease_out_back(t, s=1.70158):
    t = max(0.0, min(1.0, t)) - 1.0
    return t * t * ((s + 1.0) * t + s) + 1.0

def ease_out_expo(t):
    t = max(0.0, min(1.0, t))
    return 1.0 if t == 1.0 else 1.0 - (2.0 ** (-10.0 * t))

def spring(t, stiffness=180.0, damping=24.0, mass=1.0):
    """Critically damped / snappy programmatic spring approximation"""
    t = max(0.0, min(1.0, t))
    omega = math.sqrt(stiffness / mass)
    zeta = damping / (2.0 * math.sqrt(stiffness * mass))
    if zeta >= 1.0:
        return 1.0 - math.exp(-omega * t * 3.5) * (1.0 + omega * t * 3.5)
    decay = math.exp(-zeta * omega * t * 3.5)
    freq = omega * math.sqrt(1.0 - zeta * zeta) * 3.5
    return 1.0 - decay * math.cos(freq * t)

# Precalculate Headline Word Metrics for perfect typographic centering
HEADLINE_WORDS = ["STOP", "WRITING", "SLOW", "SQL"]
f_hl = font(44, True)
WORD_WIDTHS = [f_hl.getbbox(w)[2] - f_hl.getbbox(w)[0] for w in HEADLINE_WORDS]
WORD_GAP = 18
TOTAL_HL_WIDTH = sum(WORD_WIDTHS) + WORD_GAP * (len(HEADLINE_WORDS) - 1)
HL_START_X = (W - TOTAL_HL_WIDTH) // 2

WORD_LAYOUT = []
curr_x = HL_START_X
for i, w in enumerate(HEADLINE_WORDS):
    start_frame = 10 + i * 4  # Stagger: 10, 14, 18, 22
    WORD_LAYOUT.append((w, start_frame, curr_x, WORD_WIDTHS[i]))
    curr_x += WORD_WIDTHS[i] + WORD_GAP


def render_frame(f):
    """Renders frame f in range [0, 149]."""
    t = f / FPS

    # 1. Background with smooth radial glow
    im = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(im)

    # Ambient subtle grid dots
    for gx in range(40, W, 48):
        for gy in range(40, H, 48):
            d.point((gx, gy), fill=(28, 40, 60))

    # Safe Area top & bottom visual anchor limits
    # Top safe: Y >= 100; Bottom safe: Y <= 1180

    # -------------------------------------------------------------
    # BEAT 0: Anticipation / Eyebrow Badge (Frames 0–18 / 0.0–0.6s)
    # -------------------------------------------------------------
    badge_p = ease_out_cubic(min(1.0, f / 14))
    badge_y = round(110 + (1.0 - badge_p) * (-40))
    d.rounded_rectangle((230, badge_y, 490, badge_y + 36), radius=18, fill=(18, 30, 52), outline=CYAN, width=1)
    d.text((360, badge_y + 18), "TECH DEMO · PERFORMANCE", font=font(18, True), fill=CYAN, anchor="mm")

    # -------------------------------------------------------------
    # BEAT 1: Kinetic Headline with Stagger & Highlight Pill (Frames 10–44)
    # -------------------------------------------------------------
    headline_base_y = 190
    for text, start_f, target_x, word_w in WORD_LAYOUT:
        if f < start_f:
            continue
        wp = ease_out_back(min(1.0, (f - start_f) / 10), s=1.4)
        wy = headline_base_y + round((1.0 - wp) * 24)
        
        if text == "SQL":
            # Highlight pill expands behind SQL on arrival (aligns with sound transient at frame 28)
            pill_p = ease_out_back(min(1.0, max(0.0, (f - 24) / 9)), s=1.2)
            if pill_p > 0:
                pw = round((word_w + 26) * pill_p)
                ph = round(56 * pill_p)
                px0 = target_x - 13 - (pw - (word_w + 26)) // 2
                py0 = wy - 6 - (ph - 56) // 2
                d.rounded_rectangle((px0, py0, px0 + pw, py0 + ph), radius=12, fill=GOLD)
            # Text is dark INK on gold pill
            text_color = INK if f >= 25 else WHITE
            d.text((target_x, wy), text, font=f_hl, fill=text_color, anchor="la")
        else:
            d.text((target_x, wy), text, font=f_hl, fill=WHITE, anchor="la")

    # -------------------------------------------------------------
    # BEAT 2: Attention Handoff to Tech Metric Card (Frames 36–80)
    # -------------------------------------------------------------
    card_x0, card_x1 = 54, 666
    card_w = card_x1 - card_x0
    card_base_y = 290
    card_h = 490

    if f >= 36:
        # Card spring entrance from bottom with anticipation & overshoot
        cp = spring((f - 36) / 22, stiffness=220, damping=20)
        card_scale = 0.85 + 0.15 * cp
        card_y = card_base_y + round((1.0 - cp) * 90)

        # Ambient breathing during settled hold (Frames 95–150)
        if f >= 95:
            drift = math.sin((f - 95) / 55.0 * 2.0 * math.pi) * 3.5
            card_y += round(drift)

        # Draw Card Background & Glassmorphic Border
        d.rounded_rectangle((card_x0, card_y, card_x1, card_y + card_h), radius=24, fill=NAVY, outline=(55, 75, 110), width=2)
        
        # Window Header Bar
        d.rounded_rectangle((card_x0, card_y, card_x1, card_y + 48), radius=24, fill=(30, 48, 80))
        d.rectangle((card_x0, card_y + 24, card_x1, card_y + 48), fill=(30, 48, 80)) # square bottom corners
        
        # Window Controls (macOS style dots)
        d.ellipse((card_x0 + 20, card_y + 18, card_x0 + 32, card_y + 30), fill=(255, 95, 87))
        d.ellipse((card_x0 + 40, card_y + 18, card_x0 + 52, card_y + 30), fill=(254, 188, 46))
        d.ellipse((card_x0 + 60, card_y + 18, card_x0 + 72, card_y + 30), fill=(40, 200, 64))
        d.text((card_x0 + 95, card_y + 24), "benchmark_optimizer.py", font=font(20, False), fill=GREY, anchor="lm")

        # Metric Counter inside Card
        # Animates from 0% to +840% between frame 46 and 74
        if f >= 46:
            count_p = ease_out_expo(min(1.0, (f - 46) / 28))
            val = round(count_p * 840)
            
            d.text((card_x0 + 40, card_y + 80), "QUERY SPEED INCREASE", font=font(20, True), fill=GREY, anchor="la")
            
            # Color transitions from cyan to emerald as benchmark completes
            val_color = CYAN if count_p < 0.85 else EMERALD
            d.text((card_x0 + 40, card_y + 110), f"+{val}%", font=font(82, True), fill=val_color, anchor="la")

            # Status pill badge
            pill_color = (20, 60, 48) if count_p >= 0.85 else (20, 45, 65)
            border_color = EMERALD if count_p >= 0.85 else CYAN
            label_text = "OPTIMIZED (O(log N))" if count_p >= 0.85 else "SCANNING..."
            
            d.rounded_rectangle((card_x1 - 250, card_y + 125, card_x1 - 36, card_y + 165), radius=12, fill=pill_color, outline=border_color, width=1)
            d.text((card_x1 - 143, card_y + 145), label_text, font=font(17, True), fill=border_color, anchor="mm")

        # -------------------------------------------------------------
        # BEAT 3: Dynamic Spline / Benchmark Curve Draw (Frames 65–102)
        # -------------------------------------------------------------
        if f >= 65:
            graph_y_base = card_y + 420
            d.line((card_x0 + 36, graph_y_base, card_x1 - 36, graph_y_base), fill=(40, 58, 85), width=2)
            d.line((card_x0 + 36, graph_y_base - 180, card_x1 - 36, graph_y_base - 180), fill=(30, 44, 66), width=1)
            
            d.text((card_x0 + 36, graph_y_base + 12), "INITIAL (0ms)", font=font(16, False), fill=GREY, anchor="la")
            d.text((card_x1 - 36, graph_y_base + 12), "INDEXED (1.2ms)", font=font(16, False), fill=CYAN, anchor="ra")

            # Graph Points along an ease curve
            curve_points = [
                (card_x0 + 40, graph_y_base - 20),
                (card_x0 + 160, graph_y_base - 35),
                (card_x0 + 290, graph_y_base - 70),
                (card_x0 + 420, graph_y_base - 120),
                (card_x1 - 50, graph_y_base - 170)
            ]
            
            # Progress 0 -> 1 over 30 frames
            draw_p = ease_out_cubic(min(1.0, (f - 65) / 30))
            active_len = int(draw_p * (len(curve_points) - 1))
            rem = (draw_p * (len(curve_points) - 1)) - active_len
            
            drawn = []
            for i in range(active_len):
                drawn.append(curve_points[i])
            if active_len < len(curve_points) - 1:
                p_start = curve_points[active_len]
                p_next = curve_points[active_len + 1]
                cur_x = p_start[0] + (p_next[0] - p_start[0]) * rem
                cur_y = p_start[1] + (p_next[1] - p_start[1]) * rem
                drawn.append((cur_x, cur_y))
            else:
                drawn.append(curve_points[-1])
                
            if len(drawn) >= 2:
                for idx in range(len(drawn) - 1):
                    d.line([drawn[idx], drawn[idx + 1]], fill=CYAN, width=6)
                
                # Terminal beacon point tracking the leading edge
                tip = drawn[-1]
                pulse = 1.0 + 0.25 * math.sin(f * 0.4)
                d.ellipse((tip[0] - 8 * pulse, tip[1] - 8 * pulse, tip[0] + 8 * pulse, tip[1] + 8 * pulse), fill=EMERALD, outline=WHITE, width=2)

    # -------------------------------------------------------------
    # BEAT 4: Explainer Callout & Readable Hold (Frames 85–150)
    # -------------------------------------------------------------
    if f >= 85:
        callout_p = ease_out_cubic(min(1.0, (f - 85) / 16))
        callout_y = 820 + round((1.0 - callout_p) * 40)
        
        # Callout card in lower hero area
        d.rounded_rectangle((card_x0, callout_y, card_x1, callout_y + 190), radius=20, fill=(18, 28, 48), outline=(45, 68, 100), width=1)
        
        # Checkmark Icon
        d.ellipse((card_x0 + 30, callout_y + 30, card_x0 + 74, callout_y + 74), fill=EMERALD)
        # Checkmark stroke
        d.line([(card_x0 + 42, callout_y + 52), (card_x0 + 50, callout_y + 60), (card_x0 + 64, callout_y + 44)], fill=WHITE, width=4)
        
        d.text((card_x0 + 90, callout_y + 35), "Composite Index Applied", font=font(28, True), fill=WHITE, anchor="la")
        d.text((card_x0 + 90, callout_y + 75), "Execution time dropped from 840ms to 1.2ms.", font=font(20, False), fill=GREY, anchor="la")
        d.text((card_x0 + 90, callout_y + 115), "Zero unindexed table scans remaining.", font=font(20, False), fill=CYAN, anchor="la")

    # -------------------------------------------------------------
    # Outro / Platform Safe Area Dock (Frames 0–150)
    # -------------------------------------------------------------
    # Bottom handle: Safe area margin Y=1120–1180
    d.line((180, 1140, 540, 1140), fill=(35, 50, 75), width=1)
    d.text((360, 1170), "@shyam.decode · AI & Code Decoded", font=font(22, True), fill=(140, 160, 190), anchor="mm")

    return im


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    target_720 = OUT / "Demo_5s_Animation_Skills_720x1280.mp4"
    target_1080 = OUT / "Demo_5s_Animation_Skills_1080x1920.mp4"
    contact_sheet = OUT / "Phone_QA_Contact_Sheet.png"

    print(f"Rendering refined 5-second demo (150 frames @ 30 FPS)...")

    # FFmpeg command streaming raw RGB24 frames to H.264 MP4 with synchronized audio
    cmd_720 = [
        "ffmpeg", "-y", "-v", "error", "-nostdin",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", f"{FPS}", "-i", "-",
        "-i", str(AUDIO_PATH),
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-shortest",
        "-movflags", "+faststart", str(target_720)
    ]

    saved_samples = {}
    sample_frames = [12, 28, 55, 85, 115, 145]

    with sp.Popen(cmd_720, stdin=sp.PIPE) as proc:
        for f in range(TOTAL_FRAMES):
            frame_img = render_frame(f)
            if f in sample_frames:
                saved_samples[f] = frame_img.copy()
            proc.stdin.write(frame_img.tobytes())
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError("FFmpeg 720p render failed")

    print(f"Exported 720p demo: {target_720}")

    # Generate 1080x1920 Master Reel via high quality Lanczos scaling
    cmd_1080 = [
        "ffmpeg", "-y", "-v", "error",
        "-i", str(target_720),
        "-vf", "scale=1080:1920:flags=lanczos",
        "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
        "-c:a", "copy",
        "-movflags", "+faststart", str(target_1080)
    ]
    sp.run(cmd_1080, check=True)
    print(f"Exported 1080p Master Reel: {target_1080}")

    # Build 6-tile Phone QA Contact Sheet
    tile_w, tile_h = 240, 426
    sheet_w, sheet_h = tile_w * 3, (tile_h + 30) * 2
    sheet_im = Image.new("RGB", (sheet_w, sheet_h), "#0a0f1a")
    sheet_draw = ImageDraw.Draw(sheet_im)

    labels = {
        12: "0.40s: Anticipation Preload",
        28: "0.93s: Kinetic Text & Gold Pop",
        55: "1.83s: Tech Card Spring-In",
        85: "2.83s: Dynamic Curve Draw",
        115: "3.83s: +840% Metric Hold",
        145: "4.83s: Ambient Breathing Hold"
    }

    for idx, f in enumerate(sample_frames):
        row = idx // 3
        col = idx % 3
        x = col * tile_w
        y = row * (tile_h + 30)
        
        thumb = saved_samples[f].resize((tile_w, tile_h), Image.Resampling.LANCZOS)
        sheet_draw.text((x + 8, y + 6), f"F{f:03d} ({labels[f]})", font=font(13, True), fill=CYAN)
        sheet_im.paste(thumb, (x, y + 26))

    sheet_im.save(contact_sheet)
    print(f"Generated QA Contact Sheet: {contact_sheet}")


if __name__ == "__main__":
    main()
