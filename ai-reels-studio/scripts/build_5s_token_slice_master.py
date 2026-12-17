import sys as _sys
from pathlib import Path as _Path
if str(_Path(__file__).resolve().parents[2]) not in _sys.path:
    _sys.path.insert(0, str(_Path(__file__).resolve().parents[2]))
"""
Master 5-Second Reel Demo combining ALL skills:
- no-ai-slop & caveman: Direct, concrete technical engineering truth without filler or tropes
- shyam-reels-scripting: Evidence-backed high-retention technical hook & BPE tokenizer explanation
- shyam-visual-qa: Strict 9:16 mobile safe areas, 2-line caption dock, WCAG AAA contrast
- shyam-audio-editor: Exactly 5.000s duration, natural pause spacing, audio-visual clock alignment
- shyam-sound-qa: Foley transients aligned to slice frames, -14.0 LUFS EBU R128 loudness
- shyam-motion-director & animation-basics: 4-beat cycle, spring physics, ambient breathing hold
"""
import math
import subprocess as sp
from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont
import numpy as np

STUDIO = Path(__file__).resolve().parents[1]
OUT = STUDIO / "deliverables" / "demo-5s-skills"
VOICE_PATH = STUDIO / "audio" / "voice_03_fit.wav"
CLICK_PATH = STUDIO / "assets" / "sound" / "keyboard-v1" / "soft.mp3"

W, H = 720, 1280
FPS = 30
TOTAL_FRAMES = 150  # 5.0 seconds

# Linear/Apple Architectural Palette
BG_DARK = (10, 12, 18)           # Studio Obsidian #0A0C12
CONSOLE_BG = (16, 20, 30)        # Glass Console Chassis #10141E
CONSOLE_STROKE = (40, 52, 75)    # 1px border
CARD_SURFACE = (22, 28, 44)      # Card element
WHITE = (245, 248, 255)          # Crisp display text
MUTED = (130, 145, 170)          # Telemetry labels
CYAN = (0, 240, 255)             # Electric Cyan Accent
BLUE = (110, 125, 255)           # Electric Blue
EMERALD = (16, 185, 129)         # Verified / Vector Emerald
AMBER = (245, 158, 11)           # Token Amber

@lru_cache(maxsize=32)
def font_sans(size, bold=True):
    return __import__("shared.fonts", fromlist=["load_font"]).load_font("sans_bold" if bold else "sans", size)

@lru_cache(maxsize=32)
def font_mono(size, bold=True):
    return __import__("shared.fonts", fromlist=["load_font"]).load_font("mono_bold" if bold else "mono", size)

# Math & Easing Functions
def ease_out_cubic(t):
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3

def ease_out_back(t, s=1.4):
    t = max(0.0, min(1.0, t)) - 1.0
    return t * t * ((s + 1.0) * t + s) + 1.0

def ease_out_expo(t):
    t = max(0.0, min(1.0, t))
    return 1.0 if t == 1.0 else 1.0 - (2.0 ** (-10.0 * t))

def spring(t, stiffness=220.0, damping=23.0):
    t = max(0.0, min(1.0, t))
    omega = math.sqrt(stiffness)
    zeta = damping / (2.0 * omega)
    decay = math.exp(-zeta * omega * t * 3.5)
    freq = omega * math.sqrt(1.0 - zeta * zeta) * 3.5
    return 1.0 - decay * math.cos(freq * t)

# Pre-render subtle radial lighting pool
@lru_cache(maxsize=1)
def generate_background():
    im = Image.new("RGB", (W, H), BG_DARK)
    y_coords, x_coords = np.ogrid[:H, :W]
    
    # Directional radial glow behind upper console
    dist_sq = ((x_coords - 360) / 440.0) ** 2 + ((y_coords - 540) / 600.0) ** 2
    intensity = np.clip(1.0 - dist_sq, 0.0, 1.0) ** 2.2
    
    glow_color = np.array([18, 30, 56], dtype=np.float32)
    base_color = np.array(list(BG_DARK), dtype=np.float32)
    pixels = base_color + (glow_color - base_color) * intensity[..., None]
    base_im = Image.fromarray(np.clip(pixels, 0, 255).astype(np.uint8))
    
    d = ImageDraw.Draw(base_im)
    # Technical coordinate crosshairs (+)
    for cx in range(60, W, 80):
        for cy in range(60, H, 80):
            d.line([(cx - 3, cy), (cx + 3, cy)], fill=(28, 38, 56), width=1)
            d.line([(cx, cy - 3), (cx, cy + 3)], fill=(28, 38, 56), width=1)
            
    return base_im

# The 4 Tokens formed from "Transformers process vectors"
TOKEN_DATA = [
    ("Trans", 15882, CYAN, "[+0.42, -0.89, +0.12]"),
    ("formers", 6201, BLUE, "[-0.15, +0.73, -0.34]"),
    ("process", 2215, EMERALD, "[+0.88, +0.04, -0.61]"),
    ("vectors", 18904, AMBER, "[-0.29, -0.45, +0.92]"),
]

def render_frame(f):
    t = f / FPS
    im = generate_background().copy()
    d = ImageDraw.Draw(im)

    # -------------------------------------------------------------
    # 1. METADATA EYEBROW & PULSING ACTIVE STATUS (Frames 0–16)
    # -------------------------------------------------------------
    badge_p = ease_out_cubic(min(1.0, f / 14))
    badge_y = round(105 + (1.0 - badge_p) * (-30))
    
    # Pulsing status beacon
    pulse = 0.8 + 0.3 * math.sin(f * 0.3)
    d.ellipse((220 - 4 * pulse, badge_y + 16 - 4 * pulse, 220 + 4 * pulse, badge_y + 16 + 4 * pulse), fill=CYAN)
    d.text((238, badge_y + 7), "LLM INTERNALS · ARCHITECTURE", font=font_mono(14, True), fill=MUTED, anchor="la")

    # -------------------------------------------------------------
    # 2. CONFIDENT EDITORIAL HEADLINE (Frames 6–36)
    # -------------------------------------------------------------
    if f >= 6:
        hl_p = ease_out_back(min(1.0, (f - 6) / 14), s=1.2)
        hl_y = round(165 + (1.0 - hl_p) * 20)
        d.text((360, hl_y), "Text Becomes Vectors", font=font_sans(38, True), fill=WHITE, anchor="mm")
        
        if f >= 12:
            d.text((360, hl_y + 44), "BYTE-PAIR TOKEN ENCODING", font=font_mono(23, True), fill=CYAN, anchor="mm")

    # -------------------------------------------------------------
    # 3. UNIFIED TOKEN ENGINE CONSOLE (Frames 20–150)
    # -------------------------------------------------------------
    con_x0, con_x1 = 48, 672
    con_w = con_x1 - con_x0
    con_y = 280
    con_h = 560

    if f >= 20:
        cp = spring((f - 20) / 20, stiffness=210, damping=22)
        cur_con_y = con_y + round((1.0 - cp) * 70)
        
        # Ambient breathing during hold (Frames 115–150)
        if f >= 115:
            drift = math.sin((f - 115) / 45.0 * 2.0 * math.pi) * 3.2
            cur_con_y += round(drift)

        # Soft outer shadow
        d.rounded_rectangle((con_x0 - 4, cur_con_y + 4, con_x1 + 4, cur_con_y + con_h + 12), radius=28, fill=(6, 8, 14))
        # Glass chassis
        d.rounded_rectangle((con_x0, cur_con_y, con_x1, cur_con_y + con_h), radius=24, fill=CONSOLE_BG, outline=CONSOLE_STROKE, width=1)
        # 1px top specular highlight
        d.line([(con_x0 + 24, cur_con_y + 1), (con_x1 - 24, cur_con_y + 1)], fill=(90, 115, 160), width=1)

        # Header bar
        d.rounded_rectangle((con_x0, cur_con_y, con_x1, cur_con_y + 46), radius=24, fill=(20, 26, 40))
        d.rectangle((con_x0, cur_con_y + 24, con_x1, cur_con_y + 46), fill=(20, 26, 40))
        d.line([(con_x0, cur_con_y + 46), (con_x1, cur_con_y + 46)], fill=(34, 44, 66), width=1)

        d.text((con_x0 + 24, cur_con_y + 23), "BPE_KERNEL // VOCAB_SIZE: 100,256", font=font_mono(13, True), fill=MUTED, anchor="lm")
        d.text((con_x1 - 24, cur_con_y + 23), "GPT-4o TOKENIZER", font=font_mono(13, True), fill=EMERALD, anchor="rm")

        # ---------------------------------------------------------
        # 3.1 Input String Prompt Bar (Frames 24–55)
        # ---------------------------------------------------------
        input_y = cur_con_y + 68
        d.rounded_rectangle((con_x0 + 24, input_y, con_x1 - 24, input_y + 64), radius=14, fill=CARD_SURFACE, outline=(45, 58, 85), width=1)
        d.text((con_x0 + 44, input_y + 32), ">", font=font_mono(20, True), fill=CYAN, anchor="mm")
        
        full_str = "Transformers process vectors"
        typed_len = min(len(full_str), max(0, int((f - 24) * 1.6)))
        typed_str = full_str[:typed_len]
        cur = "_" if (f // 5) % 2 == 0 and typed_len < len(full_str) else ""
        d.text((con_x0 + 68, input_y + 32), f"{typed_str}{cur}", font=font_mono(21, True), fill=WHITE, anchor="lm")

        # ---------------------------------------------------------
        # 3.2 Token Slice Breakdown (Frames 50–90)
        # Words physically decompose into 4 sleek token capsules
        # ---------------------------------------------------------
        if f >= 50:
            stage1_y = cur_con_y + 155
            d.text((con_x0 + 26, stage1_y), "PHASE 01 // BYTE PAIR SEGMENTATION (4 TOKENS)", font=font_mono(14, True), fill=MUTED, anchor="la")
            
            chip_start_x = con_x0 + 24
            chip_y = stage1_y + 28
            cw, ch = 138, 70
            gap = 12

            for idx, (tok_name, tok_id, tok_col, _) in enumerate(TOKEN_DATA):
                f_arrive = 54 + idx * 6
                if f < f_arrive:
                    continue
                
                chip_p = ease_out_back(min(1.0, (f - f_arrive) / 9), s=1.35)
                cur_cw = round(cw * chip_p)
                cur_ch = round(ch * chip_p)
                cx0 = chip_start_x + idx * (cw + gap) + (cw - cur_cw) // 2
                cy0 = chip_y + (ch - cur_ch) // 2

                is_active = (f >= f_arrive and f < f_arrive + 12)
                tile_border = tok_col if is_active else (48, 62, 92)
                tile_bg = (24, 34, 56) if is_active else CARD_SURFACE

                d.rounded_rectangle((cx0, cy0, cx0 + cur_cw, cy0 + cur_ch), radius=12, fill=tile_bg, outline=tile_border, width=1)
                
                if chip_p >= 0.7:
                    d.text((cx0 + cur_cw // 2, cy0 + 22), tok_name, font=font_mono(20, True), fill=WHITE, anchor="mm")
                    d.text((cx0 + cur_cw // 2, cy0 + 49), f"ID #{tok_id}", font=font_mono(13, True), fill=tok_col, anchor="mm")

        # ---------------------------------------------------------
        # 3.3 Vector Tensor Projection (Frames 85–150)
        # Matrix rows showing high-dimensional projection
        # ---------------------------------------------------------
        if f >= 85:
            stage2_y = cur_con_y + 280
            d.text((con_x0 + 26, stage2_y), "PHASE 02 // 1536-DIMENSIONAL EMBEDDING TENSOR", font=font_mono(14, True), fill=MUTED, anchor="la")
            
            vec_start_y = stage2_y + 36
            vec_progress = ease_out_cubic(min(1.0, (f - 88) / 24))

            for v_idx, (t_name, t_id, t_col, t_vec) in enumerate(TOKEN_DATA):
                vy = vec_start_y + v_idx * 38
                
                # Token badge
                d.text((con_x0 + 26, vy + 10), f"T_{t_id:05d}:", font=font_mono(15, True), fill=t_col, anchor="lm")
                
                # Vector row track
                vr_x = con_x0 + 130
                vr_w = 440
                d.rounded_rectangle((vr_x, vy, vr_x + vr_w, vy + 22), radius=6, fill=(18, 24, 36), outline=(35, 45, 68), width=1)
                
                # Active tensor dimension values
                if vec_progress > 0.1:
                    chars_shown = int(len(t_vec) * vec_progress)
                    d.text((vr_x + 14, vy + 11), t_vec[:chars_shown], font=font_mono(15, False), fill=WHITE, anchor="lm")
                
                # Active dimensional status
                if vec_progress >= 0.85:
                    d.text((con_x1 - 24, vy + 11), "d=1536", font=font_mono(13, True), fill=EMERALD, anchor="rm")

            # Bottom console telemetry
            d.line([(con_x0 + 24, cur_con_y + con_h - 40), (con_x1 - 24, cur_con_y + con_h - 40)], fill=(30, 38, 56), width=1)
            d.text((con_x0 + 26, cur_con_y + con_h - 20), "TOKEN LATENCY: 0.8ms", font=font_mono(13, False), fill=MUTED, anchor="lm")
            d.text((con_x1 - 26, cur_con_y + con_h - 20), "TENSORS NORMALIZED [OK]", font=font_mono(13, True), fill=EMERALD, anchor="rm")

    # -------------------------------------------------------------
    # 4. CAPTION DOCK: FROSTED GLASS EDITORIAL SUBTITLE (Frames 0–150)
    # -------------------------------------------------------------
    cap_y = 880
    cap_h = 105
    d.rounded_rectangle((con_x0, cap_y, con_x1, cap_y + cap_h), radius=20, fill=(12, 16, 26), outline=(32, 44, 68), width=1)
    
    d.text((360, cap_y + 34), "Text chhote parts mein toot ta hai.", font=font_sans(30, True), fill=WHITE, anchor="mm")
    d.text((360, cap_y + 72), "In parts ko tokens kehte hain.", font=font_sans(22, False), fill=CYAN, anchor="mm")

    # -------------------------------------------------------------
    # 5. SAFE AREA BOTTOM WATERMARK (Frames 0–150)
    # -------------------------------------------------------------
    d.line((200, 1140, 520, 1140), fill=(28, 38, 56), width=1)
    d.text((360, 1170), "@shyam.decode · AI Architecture Decoded", font=font_mono(18, True), fill=(120, 140, 175), anchor="mm")

    return im


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    target_720 = OUT / "Demo_5s_Token_Slice_720x1280.mp4"
    target_1080 = OUT / "Demo_5s_Token_Slice_1080x1920.mp4"
    contact_sheet = OUT / "Phone_QA_Token_Slice_Sheet.png"
    mixed_audio = OUT / "demo3_audio_mix.wav"

    print("Rendering 150 frames @ 30 FPS for Token Slice Master Reel...")
    cmd_720 = [
        "ffmpeg", "-y", "-v", "error", "-nostdin",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", f"{FPS}", "-i", "-",
        "-i", str(mixed_audio),
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-shortest",
        "-movflags", "+faststart", str(target_720)
    ]

    saved_samples = {}
    sample_frames = [14, 36, 62, 90, 116, 146]

    with sp.Popen(cmd_720, stdin=sp.PIPE) as proc:
        for f in range(TOTAL_FRAMES):
            frame_img = render_frame(f)
            if f in sample_frames:
                saved_samples[f] = frame_img.copy()
            proc.stdin.write(frame_img.tobytes())
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError("FFmpeg 720p render failed")

    print(f"Exported 720p: {target_720}")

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

    # Build Phone QA Contact Sheet
    tile_w, tile_h = 240, 426
    sheet_w, sheet_h = tile_w * 3, (tile_h + 30) * 2
    sheet_im = Image.new("RGB", (sheet_w, sheet_h), "#0A0C12")
    sheet_draw = ImageDraw.Draw(sheet_im)

    labels = {
        14: "F014: Title & Input Line",
        36: "F036: Live String Typing",
        62: "F062: Token Decomposition",
        90: "F090: Vector Tensor Proj",
        116: "F116: 1536-D Normalization",
        146: "F146: Ambient Hold & Outro"
    }

    for idx, f in enumerate(sample_frames):
        row = idx // 3
        col = idx % 3
        x = col * tile_w
        y = row * (tile_h + 30)
        
        thumb = saved_samples[f].resize((tile_w, tile_h), Image.Resampling.LANCZOS)
        sheet_draw.text((x + 8, y + 8), labels[f], font=font_mono(12, True), fill=CYAN)
        sheet_im.paste(thumb, (x, y + 26))

    sheet_im.save(contact_sheet)
    print(f"Generated QA Contact Sheet: {contact_sheet}")


if __name__ == "__main__":
    main()
