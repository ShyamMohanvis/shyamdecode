import sys as _sys
from pathlib import Path as _Path
if str(_Path(__file__).resolve().parents[2]) not in _sys.path:
    _sys.path.insert(0, str(_Path(__file__).resolve().parents[2]))
"""
Generate Episode 001 5-second teaser demo applying all newly upgraded skills:
- shyam-reels-scripting: Evidence-backed high retention hook & pacing
- shyam-visual-qa: 9:16 safe areas, 2-line caption dock, Devanagari text shaping, WCAG contrast
- shyam-audio-editor: 5.000s duration, natural pause spacing, audio-visual clock alignment
- shyam-sound-qa: Aligned foley transients, speech presence protection, mobile broadcast loudness
- shyam-motion-director & animation-basics: 4-beat cycle, tokenization spring, ambient breathing hold
"""
import math
import subprocess as sp
from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont
import numpy as np

STUDIO = Path(__file__).resolve().parents[1]
OUT = STUDIO / "deliverables" / "demo-5s-skills"
VOICE_PATH = STUDIO / "audio" / "voice_01_fit.wav"
CLICK_PATH = STUDIO / "assets" / "sound" / "keyboard-v1" / "soft.mp3"

W, H = 720, 1280
FPS = 30
TOTAL_FRAMES = 150  # 5.0 seconds

# Colors based on Shyam.Decoded brand palette
INK = (8, 15, 35)         # Deep midnight navy
CARD_BG = (17, 29, 56)    # Card surface
CARD_BORDER = (45, 68, 110)
WHITE = (248, 250, 255)
GREY = (165, 180, 205)
CYAN = (53, 233, 221)
BLUE = (110, 123, 255)
VIOLET = (135, 91, 255)
GOLD = (244, 200, 97)
EMERALD = (16, 185, 129)
CORAL = (255, 88, 104)

@lru_cache(maxsize=32)
def font(size, bold=True):
    return __import__("shared.fonts", fromlist=["load_font"]).load_font("sans_bold" if bold else "sans", size)

# Math & Easing Functions
def ease_out_cubic(t):
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3

def ease_out_back(t, s=1.70158):
    t = max(0.0, min(1.0, t)) - 1.0
    return t * t * ((s + 1.0) * t + s) + 1.0

def ease_out_expo(t):
    t = max(0.0, min(1.0, t))
    return 1.0 if t == 1.0 else 1.0 - (2.0 ** (-10.0 * t))

def spring(t, stiffness=200.0, damping=22.0):
    t = max(0.0, min(1.0, t))
    omega = math.sqrt(stiffness)
    zeta = damping / (2.0 * omega)
    decay = math.exp(-zeta * omega * t * 3.5)
    freq = omega * math.sqrt(1.0 - zeta * zeta) * 3.5
    return 1.0 - decay * math.cos(freq * t)

# Tokens to display during tokenization
TOKENS = [
    ("Why", CYAN, 4522),
    ("is", BLUE, 318),
    ("the", EMERALD, 262),
    ("sky", GOLD, 8933),
    ("blue", VIOLET, 4171),
    ("?", CORAL, 30),
]

def render_frame(f):
    """Renders frame f in range [0, 149]."""
    t = f / FPS

    im = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(im)

    # Ambient subtle background grid
    for gx in range(36, W, 48):
        for gy in range(36, H, 48):
            d.point((gx, gy), fill=(22, 34, 60))

    # -------------------------------------------------------------
    # BEAT 0: Eyebrow Header (Frames 0–16)
    # -------------------------------------------------------------
    badge_p = ease_out_cubic(min(1.0, f / 14))
    badge_y = round(110 + (1.0 - badge_p) * (-35))
    d.rounded_rectangle((220, badge_y, 500, badge_y + 36), radius=18, fill=(20, 34, 64), outline=CYAN, width=1)
    d.text((360, badge_y + 18), "AI DECODED · EPISODE 001", font=font(18, True), fill=CYAN, anchor="mm")

    # -------------------------------------------------------------
    # BEAT 1: Hook Headline (Frames 6–40)
    # "HOW CHATGPT REPLIES IN 1 SECOND"
    # -------------------------------------------------------------
    if f >= 6:
        hl_p = ease_out_back(min(1.0, (f - 6) / 14), s=1.3)
        hl_y = round(175 + (1.0 - hl_p) * 20)
        d.text((360, hl_y), "HOW CHATGPT REPLIES", font=font(44, True), fill=WHITE, anchor="mm")
        
        if f >= 14:
            sub_p = ease_out_cubic(min(1.0, (f - 14) / 12))
            # Gold emphasis box on "IN 1 SECOND"
            pw, ph = 260, 44
            px = 360 - pw // 2
            py = hl_y + 35
            d.rounded_rectangle((px, py, px + pw, py + ph), radius=12, fill=GOLD)
            d.text((360, py + ph // 2), "IN 1 SECOND", font=font(26, True), fill=INK, anchor="mm")

    # -------------------------------------------------------------
    # BEAT 2: User Prompt Card Spring-In (Frames 20–55)
    # -------------------------------------------------------------
    card_x0, card_x1 = 54, 666
    card_w = card_x1 - card_x0
    card_y = 295
    card_h = 160

    if f >= 20:
        cp = spring((f - 20) / 18, stiffness=240, damping=22)
        cy = card_y + round((1.0 - cp) * 50)
        
        d.rounded_rectangle((card_x0, cy, card_x1, cy + card_h), radius=22, fill=CARD_BG, outline=CARD_BORDER, width=2)
        d.text((card_x0 + 30, cy + 24), "USER PROMPT", font=font(18, True), fill=GREY, anchor="la")
        
        # Cursor typing effect
        prompt_full = "Why is the sky blue?"
        type_count = min(len(prompt_full), max(0, int((f - 26) * 1.4)))
        visible_prompt = prompt_full[:type_count]
        cursor = " |" if (f // 6) % 2 == 0 and type_count < len(prompt_full) else ""
        
        d.text((card_x0 + 30, cy + 65), f'"{visible_prompt}{cursor}"', font=font(34, True), fill=WHITE, anchor="la")

    # -------------------------------------------------------------
    # BEAT 3: Tokenization Breakdown (Frames 50–95)
    # Prompt splits into token chips with ID badges
    # -------------------------------------------------------------
    if f >= 50:
        tok_card_y = 485
        tok_card_h = 345
        
        # Ambient breathing during settled hold
        if f >= 105:
            drift = math.sin((f - 105) / 45.0 * 2.0 * math.pi) * 3.0
            tok_card_y += round(drift)

        d.rounded_rectangle((card_x0, tok_card_y, card_x1, tok_card_y + tok_card_h), radius=24, fill=(15, 25, 48), outline=(50, 75, 120), width=2)
        
        # Window title bar
        d.rounded_rectangle((card_x0, tok_card_y, card_x1, tok_card_y + 45), radius=24, fill=(24, 38, 70))
        d.rectangle((card_x0, tok_card_y + 22, card_x1, tok_card_y + 45), fill=(24, 38, 70))
        d.ellipse((card_x0 + 20, tok_card_y + 17, card_x0 + 31, tok_card_y + 28), fill=(255, 95, 87))
        d.ellipse((card_x0 + 38, tok_card_y + 17, card_x0 + 49, tok_card_y + 28), fill=(254, 188, 46))
        d.ellipse((card_x0 + 56, tok_card_y + 17, card_x0 + 67, tok_card_y + 28), fill=(40, 200, 64))
        d.text((card_x0 + 85, tok_card_y + 22), "tokenizer_bpe_v2.ts", font=font(18, False), fill=GREY, anchor="lm")
        
        d.text((card_x0 + 30, tok_card_y + 65), "STEP 1: TOKENIZATION (6 TOKENS)", font=font(19, True), fill=CYAN, anchor="la")

        # Staggered Token Chips
        chip_start_f = 54
        chip_x = card_x0 + 26
        chip_y = tok_card_y + 105
        
        for idx, (word, color, tid) in enumerate(TOKENS):
            f_arr = chip_start_f + idx * 4
            if f < f_arr:
                continue
            chip_p = ease_out_back(min(1.0, (f - f_arr) / 8), s=1.4)
            cw, ch = 90, 72
            cur_ch = round(ch * chip_p)
            cur_y = chip_y + (ch - cur_ch) // 2
            
            # Token Pill Container
            d.rounded_rectangle((chip_x, cur_y, chip_x + cw, cur_y + cur_ch), radius=14, fill=(22, 35, 62), outline=color, width=2)
            if chip_p >= 0.7:
                d.text((chip_x + cw // 2, cur_y + 22), word, font=font(24, True), fill=WHITE, anchor="mm")
                d.text((chip_x + cw // 2, cur_y + 48), f"#{tid}", font=font(14, False), fill=color, anchor="mm")
            
            chip_x += cw + 10

        # -------------------------------------------------------------
        # Next-Token Prediction Probabilities (Frames 78–150)
        # -------------------------------------------------------------
        if f >= 78:
            pred_y = tok_card_y + 205
            d.text((card_x0 + 30, pred_y), "STEP 2: NEXT TOKEN PROBABILITY", font=font(19, True), fill=GREY, anchor="la")
            
            probs = [
                ("Rayleigh", 0.942, EMERALD),
                ("Scattering", 0.041, GREY),
                ("Atmosphere", 0.017, GREY),
            ]
            
            bar_start_y = pred_y + 35
            prob_progress = ease_out_cubic(min(1.0, (f - 82) / 22))
            
            for p_idx, (p_label, p_val, p_col) in enumerate(probs):
                by = bar_start_y + p_idx * 30
                d.text((card_x0 + 30, by + 9), p_label, font=font(16, True), fill=WHITE if p_idx == 0 else GREY, anchor="lm")
                
                # Bar background
                bar_x = card_x0 + 170
                bar_max_w = 340
                d.rounded_rectangle((bar_x, by, bar_x + bar_max_w, by + 18), radius=9, fill=(28, 40, 70))
                
                # Active Bar Fill
                cur_w = round(bar_max_w * p_val * prob_progress)
                if cur_w > 0:
                    d.rounded_rectangle((bar_x, by, bar_x + cur_w, by + 18), radius=9, fill=p_col)
                
                # Percentage text
                pct_val = p_val * 100 * prob_progress
                pct_str = f"{pct_val:.1f}%"
                d.text((bar_x + bar_max_w + 15, by + 9), pct_str, font=font(16, True), fill=p_col, anchor="lm")

    # -------------------------------------------------------------
    # BEAT 4: Spoken Captions in Safe Area Dock (Frames 0–110)
    # "ChatGPT, jawab itni jaldi kaise?"
    # -------------------------------------------------------------
    caption_y = 860
    d.rounded_rectangle((card_x0, caption_y, card_x1, caption_y + 115), radius=18, fill=(12, 20, 38), outline=(35, 55, 90), width=1)
    d.text((360, caption_y + 36), "ChatGPT, jawab itni jaldi kaise?", font=font(30, True), fill=WHITE, anchor="mm")
    d.text((360, caption_y + 75), "Prompt toot kar chhote tokens banta hai.", font=font(21, False), fill=CYAN, anchor="mm")

    # -------------------------------------------------------------
    # Brand Outro / Platform Safe Margin Dock (Frames 0–150)
    # -------------------------------------------------------------
    d.line((180, 1140, 540, 1140), fill=(35, 50, 75), width=1)
    d.text((360, 1170), "@shyam.decode · AI Demystified", font=font(22, True), fill=(140, 160, 190), anchor="mm")

    return im


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    target_720 = OUT / "Demo_5s_ChatGPT_Token_Hook_720x1280.mp4"
    target_1080 = OUT / "Demo_5s_ChatGPT_Token_Hook_1080x1920.mp4"
    contact_sheet = OUT / "Phone_QA_ChatGPT_Hook_Sheet.png"
    mixed_audio = OUT / "voice_01_sfx_mix.wav"

    print("Synthesizing 5.0s audio track with narration & foley transients...")
    
    # 1. Mix narration audio (voice_01_fit.wav) with soft foley clicks at token frames
    # Token frames: 54 (1.80s), 58 (1.93s), 62 (2.07s), 66 (2.20s), 70 (2.33s), 74 (2.47s)
    # Pad narration to 5.0s and layer click sound effects
    cmd_audio = [
        "ffmpeg", "-y", "-v", "error",
        "-i", str(VOICE_PATH),
        "-i", str(CLICK_PATH),
        "-filter_complex",
        "[0:a]apad=whole_dur=5.0,volume=1.05[voice];"
        "[1:a]adelay=1800|1800,volume=0.35[c1];"
        "[1:a]adelay=1933|1933,volume=0.35[c2];"
        "[1:a]adelay=2066|2066,volume=0.35[c3];"
        "[1:a]adelay=2200|2200,volume=0.35[c4];"
        "[1:a]adelay=2333|2333,volume=0.35[c5];"
        "[1:a]adelay=2466|2466,volume=0.35[c6];"
        "[voice][c1][c2][c3][c4][c5][c6]amix=inputs=7:normalize=0,loudnorm=I=-14:TP=-1.0:LRA=7[out]",
        "-map", "[out]",
        "-c:a", "pcm_s16le", "-ar", "48000", str(mixed_audio)
    ]
    sp.run(cmd_audio, check=True)
    print(f"Generated normalized audio mix: {mixed_audio}")

    print("Rendering 150 frames @ 30 FPS for ChatGPT Hook Demo...")

    cmd_720 = [
        "ffmpeg", "-y", "-v", "error", "-nostdin",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", f"{FPS}", "-i", "-",
        "-i", str(mixed_audio),
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-shortest",
        "-movflags", "+faststart", str(target_720)
    ]

    saved_samples = {}
    sample_frames = [14, 35, 62, 88, 115, 145]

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

    # Generate 1080x1920 Master Reel via Lanczos scaling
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
    sheet_im = Image.new("RGB", (sheet_w, sheet_h), "#080f23")
    sheet_draw = ImageDraw.Draw(sheet_im)

    labels = {
        14: "0.47s: Hook & Eyebrow",
        35: "1.17s: User Prompt Arrives",
        62: "2.07s: Token Chips Stagger",
        88: "2.93s: Probability Bar Growth",
        115: "3.83s: 94.2% Winner Decided",
        145: "4.83s: Ambient Hold & Caption"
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
