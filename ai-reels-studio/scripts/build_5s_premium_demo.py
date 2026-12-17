import sys as _sys
from pathlib import Path as _Path
if str(_Path(__file__).resolve().parents[2]) not in _sys.path:
    _sys.path.insert(0, str(_Path(__file__).resolve().parents[2]))
"""
Premium Redesign of 5-Second Reel Demo.
Eliminates AI-slop tropes:
- Replaces disjointed floating boxes with a single unified, cinematic Glass Console
- Replaces clown-candy token colors with a disciplined technical palette (Obsidian, Graphite, Electric Cyan, Emerald)
- Upgrades typography: pairing refined display sans with Consolas monospace for code/token IDs
- Adds realistic volumetric lighting, subtle radial falloff, soft blurred multi-tier drop shadows
- Seamless attention flow: Input Prompt -> BPE Token Decomposition -> Softmax Probability Winner
"""
import math
import subprocess as sp
from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

STUDIO = Path(__file__).resolve().parents[1]
OUT = STUDIO / "deliverables" / "demo-5s-skills"
VOICE_PATH = STUDIO / "audio" / "voice_01_fit.wav"
CLICK_PATH = STUDIO / "assets" / "sound" / "keyboard-v1" / "soft.mp3"

W, H = 720, 1280
FPS = 30
TOTAL_FRAMES = 150  # 5.0 seconds

# Disciplined Tonal Palette (Dark Mode Obsidian & Electric Accents)
BG_OBSIDIAN = (9, 11, 17)       # Deepest studio dark #090B11
CONSOLE_BG = (15, 18, 28)       # Console chassis #0F121C
CONSOLE_BORDER = (38, 48, 70)   # Subtle 1px chassis stroke
CARD_SURFACE = (22, 27, 42)     # Sub-card surface #161B2A
WHITE = (245, 247, 252)         # Crisp primary text #F5F7FC
MUTED_TEXT = (130, 142, 165)    # Secondary label text #828EA5
CYAN = (0, 240, 255)            # Electric Cyan #00F0FF (Primary Accent)
EMERALD = (16, 185, 129)        # Success green #10B981
AMBER = (245, 158, 11)          # Accent amber #F59E0B
GLOW_CYAN = (0, 180, 220)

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

def ease_out_back(t, s=1.45):
    t = max(0.0, min(1.0, t)) - 1.0
    return t * t * ((s + 1.0) * t + s) + 1.0

def ease_out_expo(t):
    t = max(0.0, min(1.0, t))
    return 1.0 if t == 1.0 else 1.0 - (2.0 ** (-10.0 * t))

def spring(t, stiffness=210.0, damping=23.0):
    t = max(0.0, min(1.0, t))
    omega = math.sqrt(stiffness)
    zeta = damping / (2.0 * omega)
    decay = math.exp(-zeta * omega * t * 3.5)
    freq = omega * math.sqrt(1.0 - zeta * zeta) * 3.5
    return 1.0 - decay * math.cos(freq * t)

# Pre-render cinematic background with radial lighting pool
@lru_cache(maxsize=1)
def generate_cinematic_backdrop():
    im = Image.new("RGB", (W, H), BG_OBSIDIAN)
    y_coords, x_coords = np.ogrid[:H, :W]
    
    # Soft radial light pool centered in upper-middle console area (360, 520)
    dist_sq = ((x_coords - 360) / 420.0) ** 2 + ((y_coords - 520) / 580.0) ** 2
    intensity = np.clip(1.0 - dist_sq, 0.0, 1.0) ** 2.2
    
    # Blend dark blue-cyan glow into obsidian
    glow_color = np.array([16, 28, 52], dtype=np.float32)
    base_color = np.array(list(BG_OBSIDIAN), dtype=np.float32)
    
    pixels = base_color + (glow_color - base_color) * intensity[..., None]
    base_im = Image.fromarray(np.clip(pixels, 0, 255).astype(np.uint8))
    
    d = ImageDraw.Draw(base_im)
    # Elegant micro-crosshairs (+) at coordinate grid points
    for cx in range(60, W, 80):
        for cy in range(60, H, 80):
            d.line([(cx - 3, cy), (cx + 3, cy)], fill=(28, 36, 52), width=1)
            d.line([(cx, cy - 3), (cx, cy + 3)], fill=(28, 36, 52), width=1)
            
    return base_im

TOKENS = [
    ("Why", 4522),
    ("is", 318),
    ("the", 262),
    ("sky", 8933),
    ("blue", 4171),
    ("?", 30),
]

def render_frame(f):
    t = f / FPS
    im = generate_cinematic_backdrop().copy()
    d = ImageDraw.Draw(im)

    # -------------------------------------------------------------
    # 1. TOP METADATA & EYEBROW (Frames 0–16)
    # -------------------------------------------------------------
    badge_p = ease_out_cubic(min(1.0, f / 14))
    badge_y = round(105 + (1.0 - badge_p) * (-30))
    
    # Status indicator: pulsing glowing emerald dot
    pulse_dot = 0.8 + 0.3 * math.sin(f * 0.3)
    d.ellipse((236 - 4 * pulse_dot, badge_y + 16 - 4 * pulse_dot, 236 + 4 * pulse_dot, badge_y + 16 + 4 * pulse_dot), fill=EMERALD)
    d.text((252, badge_y + 7), "ARCHITECTURE LAB · EPISODE 001", font=font_mono(14, True), fill=MUTED_TEXT, anchor="la")

    # -------------------------------------------------------------
    # 2. CONFIDENT EDITORIAL HEADLINE (Frames 6–36)
    # -------------------------------------------------------------
    if f >= 6:
        hl_p = ease_out_back(min(1.0, (f - 6) / 14), s=1.2)
        hl_y = round(165 + (1.0 - hl_p) * 22)
        
        # Dual-tone typography: Crisp white + electric cyan punch
        d.text((360, hl_y), "How ChatGPT Generates", font=font_sans(38, True), fill=WHITE, anchor="mm")
        
        # Secondary line with high tracking / letter-spacing feel
        if f >= 12:
            sub_p = ease_out_cubic(min(1.0, (f - 12) / 12))
            d.text((360, hl_y + 44), "ANSWERS IN 1 SECOND", font=font_mono(26, True), fill=CYAN, anchor="mm")

    # -------------------------------------------------------------
    # 3. THE HERO ELEMENT: UNIFIED TRANSFORMER CONSOLE (Frames 20–150)
    # A single, beautifully crafted glassmorphic console that morphs
    # -------------------------------------------------------------
    con_x0, con_x1 = 48, 672
    con_w = con_x1 - con_x0
    con_y = 280
    con_h = 560

    if f >= 20:
        cp = spring((f - 20) / 20, stiffness=210, damping=22)
        cur_con_y = con_y + round((1.0 - cp) * 70)
        
        # Ambient breathing during hold (Frames 105–150)
        if f >= 105:
            drift = math.sin((f - 105) / 45.0 * 2.0 * math.pi) * 3.2
            cur_con_y += round(drift)

        # 3.1 Console Chassis (Glass body with deep shadow & top specular highlight)
        # Soft outer shadow
        d.rounded_rectangle((con_x0 - 4, cur_con_y + 4, con_x1 + 4, cur_con_y + con_h + 12), radius=28, fill=(6, 8, 14))
        # Main body
        d.rounded_rectangle((con_x0, cur_con_y, con_x1, cur_con_y + con_h), radius=24, fill=CONSOLE_BG, outline=CONSOLE_BORDER, width=1)
        # Top specular rim line (1px highlight representing glass surface)
        d.line([(con_x0 + 24, cur_con_y + 1), (con_x1 - 24, cur_con_y + 1)], fill=(90, 115, 160), width=1)

        # 3.2 Console Header Bar
        d.rounded_rectangle((con_x0, cur_con_y, con_x1, cur_con_y + 46), radius=24, fill=(20, 25, 38))
        d.rectangle((con_x0, cur_con_y + 24, con_x1, cur_con_y + 46), fill=(20, 25, 38))
        d.line([(con_x0, cur_con_y + 46), (con_x1, cur_con_y + 46)], fill=(32, 40, 60), width=1)

        # Minimalist status glyphs
        d.ellipse((con_x0 + 22, cur_con_y + 18, con_x0 + 32, cur_con_y + 28), fill=(50, 62, 85))
        d.ellipse((con_x0 + 38, cur_con_y + 18, con_x0 + 48, cur_con_y + 28), fill=(50, 62, 85))
        d.text((con_x0 + 64, cur_con_y + 23), "BPE_INSPECTOR_V2 // LIVE_STREAM", font=font_mono(13, True), fill=MUTED_TEXT, anchor="lm")
        d.text((con_x1 - 24, cur_con_y + 23), "GPT-4o", font=font_mono(13, True), fill=CYAN, anchor="rm")

        # ---------------------------------------------------------
        # 3.3 PHASE 1: Sleek Input Prompt Bar (Frames 24–50)
        # ---------------------------------------------------------
        input_y = cur_con_y + 68
        d.rounded_rectangle((con_x0 + 24, input_y, con_x1 - 24, input_y + 64), radius=14, fill=CARD_SURFACE, outline=(42, 54, 80), width=1)
        
        # Command prompt indicator
        d.text((con_x0 + 44, input_y + 32), ">", font=font_mono(20, True), fill=CYAN, anchor="mm")
        
        prompt_full = "Why is the sky blue?"
        type_count = min(len(prompt_full), max(0, int((f - 24) * 1.5)))
        visible_prompt = prompt_full[:type_count]
        cursor = "_" if (f // 5) % 2 == 0 and type_count < len(prompt_full) else ""
        d.text((con_x0 + 68, input_y + 32), f"{visible_prompt}{cursor}", font=font_mono(21, True), fill=WHITE, anchor="lm")

        # ---------------------------------------------------------
        # 3.4 PHASE 2: Token Decomposition (Frames 48–90)
        # Elegant dark graphite capsule chips with subtle monospace IDs
        # ---------------------------------------------------------
        if f >= 48:
            tok_section_y = cur_con_y + 155
            d.text((con_x0 + 26, tok_section_y), "STAGE 01 // BYTE-PAIR ENCODING (6 TOKENS)", font=font_mono(14, True), fill=MUTED_TEXT, anchor="la")
            
            chip_start_x = con_x0 + 24
            chip_y = tok_section_y + 28
            cw, ch = 92, 68
            gap = 10

            for idx, (tok_str, tok_id) in enumerate(TOKENS):
                f_arr = 52 + idx * 4  # Staggered entry
                if f < f_arr:
                    continue
                
                chip_p = ease_out_back(min(1.0, (f - f_arr) / 9), s=1.3)
                cur_cw = round(cw * chip_p)
                cur_ch = round(ch * chip_p)
                cx0 = chip_start_x + idx * (cw + gap) + (cw - cur_cw) // 2
                cy0 = chip_y + (ch - cur_ch) // 2

                # Token Chip: Dark obsidian tile with refined cyan/blue border
                is_active = (f >= f_arr and f < f_arr + 12)
                tile_border = CYAN if is_active else (48, 62, 92)
                tile_bg = (24, 34, 56) if is_active else CARD_SURFACE

                d.rounded_rectangle((cx0, cy0, cx0 + cur_cw, cy0 + cur_ch), radius=12, fill=tile_bg, outline=tile_border, width=1)
                
                if chip_p >= 0.7:
                    # Token string
                    d.text((cx0 + cur_cw // 2, cy0 + 22), tok_str, font=font_mono(21, True), fill=WHITE, anchor="mm")
                    # Monospace Token ID
                    d.text((cx0 + cur_cw // 2, cy0 + 48), f"#{tok_id}", font=font_mono(12, False), fill=CYAN if is_active else MUTED_TEXT, anchor="mm")

        # ---------------------------------------------------------
        # 3.5 PHASE 3: Next-Token Softmax Probability Gauge (Frames 78–150)
        # Crisp technical distribution telemetry
        # ---------------------------------------------------------
        if f >= 78:
            prob_section_y = cur_con_y + 280
            d.text((con_x0 + 26, prob_section_y), "STAGE 02 // NEXT-TOKEN SOFTMAX PROBABILITY", font=font_mono(14, True), fill=MUTED_TEXT, anchor="la")
            
            candidates = [
                ("Rayleigh", 0.942, EMERALD, True),
                ("Scattering", 0.041, MUTED_TEXT, False),
                ("Atmosphere", 0.017, MUTED_TEXT, False),
            ]

            prob_p = ease_out_cubic(min(1.0, (f - 82) / 24))
            bar_start_y = prob_section_y + 36
            bar_x = con_x0 + 175
            bar_max_w = 330

            for c_idx, (c_label, c_val, c_col, is_winner) in enumerate(candidates):
                by = bar_start_y + c_idx * 40
                
                # Candidate Label
                d.text((con_x0 + 26, by + 10), c_label, font=font_mono(17, True), fill=WHITE if is_winner else MUTED_TEXT, anchor="lm")
                
                # Subtle dark track
                d.rounded_rectangle((bar_x, by, bar_x + bar_max_w, by + 20), radius=10, fill=(20, 26, 40))
                
                # Active progress fill
                fill_w = round(bar_max_w * c_val * prob_p)
                if fill_w > 0:
                    d.rounded_rectangle((bar_x, by, bar_x + fill_w, by + 20), radius=10, fill=c_col)
                
                # Dynamic percentage telemetry
                pct_str = f"{(c_val * 100 * prob_p):.1f}%"
                d.text((bar_x + bar_max_w + 18, by + 10), pct_str, font=font_mono(16, True), fill=c_col, anchor="lm")

                # Winner verification tick
                if is_winner and prob_p >= 0.85:
                    d.text((con_x1 - 24, by + 10), "MATCH [OK]", font=font_mono(12, True), fill=EMERALD, anchor="rm")

            # Bottom console status telemetry
            d.line([(con_x0 + 24, cur_con_y + con_h - 40), (con_x1 - 24, cur_con_y + con_h - 40)], fill=(30, 38, 56), width=1)
            d.text((con_x0 + 26, cur_con_y + con_h - 20), "COMPUTE: 18ms", font=font_mono(13, False), fill=MUTED_TEXT, anchor="lm")
            d.text((con_x1 - 26, cur_con_y + con_h - 20), "STATUS: INFERENCE_COMPLETE", font=font_mono(13, True), fill=EMERALD, anchor="rm")

    # -------------------------------------------------------------
    # 4. CAPTION DOCK: FROSTED GLASS EDITORIAL SUBTITLE (Frames 0–150)
    # -------------------------------------------------------------
    cap_y = 880
    cap_h = 105
    d.rounded_rectangle((con_x0, cap_y, con_x1, cap_y + cap_h), radius=20, fill=(12, 16, 26), outline=(32, 44, 68), width=1)
    
    # Dual-tone subtitles: Highlighting key concepts
    d.text((360, cap_y + 34), "ChatGPT, jawab itni jaldi kaise?", font=font_sans(30, True), fill=WHITE, anchor="mm")
    d.text((360, cap_y + 72), "Text chhote tokens mein toot ta hai.", font=font_sans(21, False), fill=CYAN, anchor="mm")

    # -------------------------------------------------------------
    # 5. SAFE AREA BOTTOM WATERMARK (Frames 0–150)
    # -------------------------------------------------------------
    d.line((200, 1140, 520, 1140), fill=(28, 38, 56), width=1)
    d.text((360, 1170), "@shyam.decode · Technology Explained", font=font_mono(18, True), fill=(120, 140, 175), anchor="mm")

    return im


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    target_720 = OUT / "Demo_5s_Premium_ChatGPT_720x1280.mp4"
    target_1080 = OUT / "Demo_5s_Premium_ChatGPT_1080x1920.mp4"
    contact_sheet = OUT / "Phone_QA_Premium_ChatGPT_Sheet.png"
    mixed_audio = OUT / "premium_voice_sfx_mix.wav"

    print("1. Synthesizing audio with precise foley timing...")
    # Token arrivals at frames: 52 (1.73s), 56 (1.87s), 60 (2.00s), 64 (2.13s), 68 (2.27s), 72 (2.40s)
    cmd_audio = [
        "ffmpeg", "-y", "-v", "error",
        "-i", str(VOICE_PATH),
        "-i", str(CLICK_PATH),
        "-filter_complex",
        "[0:a]apad=whole_dur=5.0,volume=1.0[voice];"
        "[1:a]adelay=1733|1733,volume=0.3[c1];"
        "[1:a]adelay=1866|1866,volume=0.3[c2];"
        "[1:a]adelay=2000|2000,volume=0.3[c3];"
        "[1:a]adelay=2133|2133,volume=0.3[c4];"
        "[1:a]adelay=2266|2266,volume=0.3[c5];"
        "[1:a]adelay=2400|2400,volume=0.3[c6];"
        "[voice][c1][c2][c3][c4][c5][c6]amix=inputs=7:normalize=0,loudnorm=I=-14:TP=-1.0:LRA=7[out]",
        "-map", "[out]",
        "-c:a", "pcm_s16le", "-ar", "48000", str(mixed_audio)
    ]
    sp.run(cmd_audio, check=True)
    print(f"Audio ready: {mixed_audio}")

    print("2. Rendering 150 frames @ 30 FPS for Premium ChatGPT Reel...")
    cmd_720 = [
        "ffmpeg", "-y", "-v", "error", "-nostdin",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", f"{FPS}", "-i", "-",
        "-i", str(mixed_audio),
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-shortest",
        "-movflags", "+faststart", str(target_720)
    ]

    saved_samples = {}
    sample_frames = [14, 36, 64, 90, 116, 146]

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

    # 3. Build Phone QA Contact Sheet
    tile_w, tile_h = 240, 426
    sheet_w, sheet_h = tile_w * 3, (tile_h + 30) * 2
    sheet_im = Image.new("RGB", (sheet_w, sheet_h), "#090B11")
    sheet_draw = ImageDraw.Draw(sheet_im)

    labels = {
        14: "F014: Title & Prompt",
        36: "F036: Live Typing",
        64: "F064: Token Chips",
        90: "F090: Softmax Growth",
        116: "F116: Winner Selected",
        146: "F146: Ambient Hold"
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
