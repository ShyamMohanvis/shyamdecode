import sys as _sys
from pathlib import Path as _Path
if str(_Path(__file__).resolve().parents[2]) not in _sys.path:
    _sys.path.insert(0, str(_Path(__file__).resolve().parents[2]))
"""
Full Reel Production Master — Shyam.Decoded Snappy & Pronunciation-Perfect Edition
Synchronized with approved channel voice: Viraj (eleven_multilingual_v2 @ 1.15x + silence clamp)
Duration: 28.37 seconds (851 frames @ 30 FPS)
Engineered using LOCKED_ANIMATION_PIPELINE.md & shyam-reels-scripting directives

Rapid, high-retention short-form pacing with zero dead air and pristine pronunciation.
"""
import math
import subprocess as sp
from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

STUDIO = Path(__file__).resolve().parents[1]
OUT = STUDIO / "deliverables" / "full-reel-master"
AUDIO_PATH = OUT / "shyam_viraj_snappy_master.wav"

W, H = 720, 1280
FPS = 30
TOTAL_FRAMES = 851  # 28.366 seconds @ 30 FPS

# Snappy Scene Frame Boundaries
S1_START, S1_END = 0, 102       # 3.40s
S2_START, S2_END = 102, 278     # 5.87s (cum: 9.27s)
S3_START, S3_END = 278, 418     # 4.67s (cum: 13.93s)
S4_START, S4_END = 418, 555     # 4.57s (cum: 18.50s)
S5_START, S5_END = 555, 707     # 5.07s (cum: 23.57s)
S6_START, S6_END = 707, 851     # 4.80s (cum: 28.37s)

# Typography Cache
@lru_cache(maxsize=32)
def font_sans(size, bold=True):
    return __import__("shared.fonts", fromlist=["load_font"]).load_font("sans_bold" if bold else "sans", size)

@lru_cache(maxsize=32)
def font_mono(size, bold=True):
    return __import__("shared.fonts", fromlist=["load_font"]).load_font("mono_bold" if bold else "mono", size)

@lru_cache(maxsize=32)
def font_serif_italic(size):
    return __import__("shared.fonts", fromlist=["load_font"]).load_font("serif_italic", size)

# Easing Formulas
def ease_out_cubic(t):
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3

def ease_in_out_cubic(t):
    t = max(0.0, min(1.0, t))
    return 4.0 * t * t * t if t < 0.5 else 1.0 - ((-2.0 * t + 2.0) ** 3) / 2.0

def ease_out_back(t, s=1.35):
    t = max(0.0, min(1.0, t)) - 1.0
    return t * t * ((s + 1.0) * t + s) + 1.0

# Core Reusable Drawing Utilities
def draw_grid(im, col=(20, 24, 34, 180), step=48):
    d = ImageDraw.Draw(im, "RGBA")
    for x in range(0, W, step):
        d.line((x, 0, x, H), fill=col, width=1)
    for y in range(0, H, step):
        d.line((0, y, W, y), fill=col, width=1)

def draw_watermark(d, is_light=False):
    fill_col = (100, 115, 135) if is_light else (115, 130, 155)
    d.text((W / 2, H - 48), "@shyam.decode · AI Architecture Decoded",
           font=font_mono(12, True), fill=fill_col, anchor="mm")

def draw_caption(d, text_prefix, boxed_word, suffix="", box_color=(56, 189, 248), y=145, box_alpha=1.0, text_col=(240, 244, 252)):
    f_main = font_sans(34, False)
    f_box = font_sans(34, True)
    w_pref = d.textlength(text_prefix, font=f_main) if text_prefix else 0
    w_box = d.textlength(boxed_word, font=f_box) if boxed_word else 0
    w_suf = d.textlength(suffix, font=f_main) if suffix else 0
    pad_h = 14
    total_w = w_pref + w_box + pad_h * 2 + (12 if w_suf > 0 else 0) + w_suf
    sx = (W - total_w) / 2
    
    if text_prefix:
        d.text((sx, y), text_prefix, font=f_main, fill=text_col, anchor="lm")
    
    bx0 = sx + w_pref + 4
    bx1 = bx0 + w_box + pad_h * 2
    by0 = y - 26
    by1 = y + 26
    r, g, b = box_color
    alpha = int(255 * max(0.0, min(1.0, box_alpha)))
    d.rounded_rectangle((bx0, by0, bx1, by1), radius=10, fill=(r, g, b, alpha))
    text_fill = (10, 12, 16) if alpha > 120 else text_col
    d.text((bx0 + pad_h, y - 2), boxed_word, font=f_box, fill=text_fill, anchor="lm")
    
    if suffix:
        d.text((bx1 + 10, y), suffix, font=f_main, fill=text_col, anchor="lm")

# Vector Drawing Functions (No Unicode Glyphs / Zero Tofu)
def draw_crown_vector(d, cx, cy):
    pts = [
        (cx - 26, cy + 14), (cx - 24, cy - 8), (cx - 10, cy + 2),
        (cx, cy - 16), (cx + 10, cy + 2), (cx + 24, cy - 8),
        (cx + 26, cy + 14)
    ]
    d.polygon(pts, fill=(245, 190, 45))
    d.rectangle((cx - 24, cy + 15, cx + 24, cy + 19), fill=(245, 190, 45))

def draw_octocat_vector(d, cx, cy):
    d.ellipse((cx - 26, cy - 20, cx + 26, cy + 24), fill=(245, 248, 255))
    d.polygon([(cx - 24, cy - 10), (cx - 18, cy - 30), (cx - 8, cy - 16)], fill=(245, 248, 255))
    d.polygon([(cx + 8, cy - 16), (cx + 18, cy - 30), (cx + 24, cy - 10)], fill=(245, 248, 255))
    d.ellipse((cx - 16, cy - 4, cx - 8, cy + 8), fill=(16, 20, 30))
    d.ellipse((cx + 8, cy - 4, cx + 16, cy + 8), fill=(16, 20, 30))
    d.ellipse((cx - 4, cy + 10, cx + 4, cy + 16), fill=(16, 20, 30))

def draw_arrow_vector(d, cx, cy):
    d.rectangle((cx - 16, cy - 4, cx + 6, cy + 4), fill=(52, 211, 153))
    d.polygon([(cx + 4, cy - 12), (cx + 18, cy), (cx + 4, cy + 12)], fill=(52, 211, 153))

def draw_claude_asterisk(im, cx, cy, scale=1.0):
    scale = max(0.01, scale)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    num_arms = 8
    arm_len = 85 * scale
    arm_w = 26 * scale
    for i in range(num_arms):
        ang = math.radians(i * (360.0 / num_arms) + 22.5)
        cos_a = math.cos(ang)
        sin_a = math.sin(ang)
        px0 = cx - (arm_w / 2) * sin_a
        py0 = cy + (arm_w / 2) * cos_a
        px1 = cx + (arm_w / 2) * sin_a
        py1 = cy - (arm_w / 2) * cos_a
        px2 = px1 + arm_len * cos_a
        py2 = py1 + arm_len * sin_a
        px3 = px0 + arm_len * cos_a
        py3 = py0 + arm_len * sin_a
        d.polygon([(px0, py0), (px1, py1), (px2, py2), (px3, py3)], fill=(245, 110, 35, 255))
    d.ellipse((cx - arm_w * 1.3, cy - arm_w * 1.3, cx + arm_w * 1.3, cy + arm_w * 1.3), fill=(245, 110, 35, 255))
    im.alpha_composite(layer)


# =========================================================================
# SCENE 1: 2x2 Performance Grid & Claude Starburst (Frames 0 to 102)
# Spoken (Viraj): "आपकी लास्ट रील क्यों फ़्लॉप हुई—ये फ़्री Claude Code plugin तुरंत बताएगा।"
# =========================================================================
def render_scene1(f):
    if f < 55:
        im = Image.new("RGBA", (W, H), (10, 12, 18, 255))
        draw_grid(im)
        d = ImageDraw.Draw(im, "RGBA")
        
        box_alpha = 1.0 if f >= 18 else ease_out_cubic(f / 18.0)
        draw_caption(d, "why your last reel ", "flopped", box_color=(245, 158, 11), y=145, box_alpha=box_alpha)
        
        t_ent = min(1.0, f / 14.0)
        s_ent = ease_out_back(t_ent, s=1.1)
        
        f_title = font_sans(20, True)
        f_badge = font_sans(12, True)
        f_lbl = font_mono(12, False)
        f_stat_num = font_sans(19, True)
        f_stat_lbl = font_sans(13, False)
        
        top_y0 = int(230 + (1.0 - s_ent) * -30)
        top_y1 = top_y0 + 340
        bot_y0 = int(610 + (1.0 - s_ent) * 30)
        bot_y1 = bot_y0 + 340
        
        px0, px1 = 36, 252
        cx = (px0 + px1) / 2
        rx0, rx1 = 268, 684
        
        # Top Row (Holds)
        for g in range(6, 0, -1):
            d.rounded_rectangle((px0 - g, top_y0 - g, px1 + g, top_y1 + g), radius=22 + g,
                                outline=(56, 189, 248, int(35 * (1 - g/7))), width=1)
        d.rounded_rectangle((px0, top_y0, px1, top_y1), radius=22, fill=(12, 14, 20), outline=(56, 189, 248, 220), width=2)
        d.text((cx, top_y0 + 40), "and", font=f_badge, fill=(140, 150, 175), anchor="mm")
        draw_crown_vector(d, cx, top_y0 + 95)
        draw_octocat_vector(d, cx, top_y0 + 175)
        draw_arrow_vector(d, cx - 35, top_y0 + 265)
        d.text((cx + 15, top_y0 + 265), "GitHub", font=f_badge, fill=(52, 211, 153), anchor="lm")
        
        d.rounded_rectangle((rx0, top_y0, rx1, top_y1), radius=22, fill=(14, 16, 24), outline=(32, 38, 54), width=1)
        d.text((rx0 + 24, top_y0 + 28), "Retention", font=f_title, fill=(245, 248, 255), anchor="lm")
        d.rounded_rectangle((rx1 - 85, top_y0 + 16, rx1 - 20, top_y0 + 40), radius=6, fill=(22, 38, 64), outline=(56, 189, 248, 120), width=1)
        d.text((rx1 - 52, top_y0 + 28), "HOLDS", font=f_badge, fill=(56, 189, 248), anchor="mm")
        
        top_prog = ease_out_cubic(min(1.0, max(0.0, (f - 4) / 22.0)))
        gx0, gx1 = rx0 + 52, rx1 - 24
        gw = gx1 - gx0
        gy_top, gy_mid, gy_bot = top_y0 + 65, top_y0 + 130, top_y0 + 195
        gh = gy_bot - gy_top
        
        d.text((rx0 + 26, gy_top), "100%", font=f_lbl, fill=(110, 125, 150), anchor="rm")
        d.text((rx0 + 26, gy_mid), "50%", font=f_lbl, fill=(110, 125, 150), anchor="rm")
        d.text((rx0 + 26, gy_bot), "0%", font=f_lbl, fill=(110, 125, 150), anchor="rm")
        d.line((gx0, gy_top, gx1, gy_top), fill=(255, 255, 255, 14), width=1)
        d.line((gx0, gy_mid, gx1, gy_mid), fill=(255, 255, 255, 14), width=1)
        d.line((gx0, gy_bot, gx1, gy_bot), fill=(255, 255, 255, 24), width=1)
        d.text((gx0, gy_bot + 18), "0:00", font=f_lbl, fill=(110, 125, 150), anchor="lm")
        d.text((gx1, gy_bot + 18), "0:30", font=f_lbl, fill=(110, 125, 150), anchor="rm")
        
        max_idx = int(70 * top_prog)
        if max_idx >= 2:
            pts = [(gx0 + (i/70.0) * gw, gy_bot - (1.0 - 0.16 * math.sin((i/70.0) * math.pi * 0.85) - 0.08 * (i/70.0)) * gh) for i in range(max_idx + 1)]
            for i in range(len(pts) - 1):
                d.line((pts[i], pts[i+1]), fill=(56, 189, 248, 255), width=3)
            d.ellipse((pts[-1][0] - 4, pts[-1][1] - 4, pts[-1][0] + 4, pts[-1][1] + 4), fill=(255, 255, 255))
            
        stat_y1 = top_y0 + 285
        d.ellipse((rx0 + 26, stat_y1 - 7, rx0 + 44, stat_y1 + 7), outline=(245, 248, 255), width=2)
        d.ellipse((rx0 + 32, stat_y1 - 3, rx0 + 38, stat_y1 + 3), fill=(245, 248, 255))
        d.text((rx0 + 52, stat_y1), "45.0K", font=f_stat_num, fill=(245, 248, 255), anchor="lm")
        d.text((rx0 + 52, stat_y1 + 22), "Views", font=f_stat_lbl, fill=(120, 135, 160), anchor="lm")
        hx1 = rx0 + 195
        d.text((hx1, stat_y1), "Likes", font=font_sans(14, True), fill=(245, 248, 255), anchor="mm")
        d.text((hx1 + 28, stat_y1), "1,722", font=f_stat_num, fill=(245, 248, 255), anchor="lm")
        
        # Bottom Row (Flopped)
        pulse = 1.0 + 0.08 * math.sin(f * 0.25) if f > 18 else 1.0
        for g in range(int(8 * pulse), 0, -1):
            d.rounded_rectangle((px0 - g, bot_y0 - g, px1 + g, bot_y1 + g), radius=22 + g,
                                outline=(245, 158, 11, int(45 * (1 - g/(9 * pulse)))), width=1)
        d.rounded_rectangle((px0, bot_y0, px1, bot_y1), radius=22, fill=(12, 14, 20), outline=(245, 158, 11, 240), width=2)
        
        d.text((cx - 30, bot_y0 + 35), "your entire ", font=f_lbl, fill=(140, 150, 175), anchor="lm")
        d.rounded_rectangle((cx + 18, bot_y0 + 24, cx + 72, bot_y0 + 46), radius=4, fill=(56, 189, 248, 40), outline=(56, 189, 248, 200), width=1)
        d.text((cx + 22, bot_y0 + 35), "YouTube", font=font_mono(13, True), fill=(255, 255, 255), anchor="lm")
        
        for r_ang in range(0, 360, 30):
            rad = math.radians(r_ang)
            lx0 = cx + 8 * math.cos(rad)
            ly0 = bot_y0 + 140 + 8 * math.sin(rad)
            lx1 = cx + 34 * math.cos(rad)
            ly1 = bot_y0 + 140 + 34 * math.sin(rad)
            d.line((lx0, ly0, lx1, ly1), fill=(245, 120, 50, 220), width=6)
        d.ellipse((cx - 10, bot_y0 + 140 - 10, cx + 10, bot_y0 + 140 + 10), fill=(245, 130, 60))
        d.rounded_rectangle((cx - 35, bot_y0 + 230, cx + 35, bot_y0 + 275), radius=10, fill=(40, 44, 56), outline=(60, 66, 82), width=1)
        d.polygon([(cx - 8, bot_y0 + 243), (cx - 8, bot_y0 + 263), (cx + 10, bot_y0 + 253)], fill=(220, 225, 240))
        
        d.rounded_rectangle((rx0, bot_y0, rx1, bot_y1), radius=22, fill=(14, 16, 24), outline=(32, 38, 54), width=1)
        d.text((rx0 + 24, bot_y0 + 28), "Retention", font=f_title, fill=(245, 248, 255), anchor="lm")
        d.rounded_rectangle((rx1 - 95, bot_y0 + 16, rx1 - 20, bot_y0 + 40), radius=6, fill=(54, 34, 16), outline=(245, 158, 11, 140), width=1)
        d.text((rx1 - 57, bot_y0 + 28), "FLOPPED", font=f_badge, fill=(245, 158, 11), anchor="mm")
        
        bot_prog = ease_out_cubic(min(1.0, max(0.0, (f - 6) / 22.0)))
        b_gy_top, b_gy_mid, b_gy_bot = bot_y0 + 65, bot_y0 + 130, bot_y0 + 195
        b_gh = b_gy_bot - b_gy_top
        
        d.text((rx0 + 26, b_gy_top), "100%", font=f_lbl, fill=(110, 125, 150), anchor="rm")
        d.text((rx0 + 26, b_gy_mid), "50%", font=f_lbl, fill=(110, 125, 150), anchor="rm")
        d.text((rx0 + 26, b_gy_bot), "0%", font=f_lbl, fill=(110, 125, 150), anchor="rm")
        d.line((gx0, b_gy_top, gx1, b_gy_top), fill=(255, 255, 255, 14), width=1)
        d.line((gx0, b_gy_mid, gx1, b_gy_mid), fill=(255, 255, 255, 14), width=1)
        d.line((gx0, b_gy_bot, gx1, b_gy_bot), fill=(255, 255, 255, 24), width=1)
        d.text((gx0, b_gy_bot + 18), "0:00", font=f_lbl, fill=(110, 125, 150), anchor="lm")
        d.text((gx1, b_gy_bot + 18), "0:30", font=f_lbl, fill=(110, 125, 150), anchor="rm")
        
        b_max_idx = int(70 * bot_prog)
        if b_max_idx >= 2:
            b_pts = [(gx0 + (i/70.0) * gw, b_gy_bot - (0.18 + 0.82 * math.exp(-(i/70.0) * 9.5)) * b_gh) for i in range(b_max_idx + 1)]
            for i in range(len(b_pts) - 1):
                d.line((b_pts[i], b_pts[i+1]), fill=(245, 158, 11, 255), width=3)
            d.ellipse((b_pts[-1][0] - 4, b_pts[-1][1] - 4, b_pts[-1][0] + 4, b_pts[-1][1] + 4), fill=(255, 255, 255))
            
        if f >= 22:
            qx = gx0 + 0.45 * gw
            qy = b_gy_mid - 12
            q_scale = ease_out_back(min(1.0, (f - 22) / 8.0), s=1.8)
            if q_scale > 0.05:
                halo_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                hd = ImageDraw.Draw(halo_layer)
                hr = max(1, int(32 * q_scale))
                hd.ellipse((qx - hr, qy - hr, qx + hr, qy + hr), fill=(245, 180, 20, 160))
                halo_layer = halo_layer.filter(ImageFilter.GaussianBlur(radius=8))
                im.alpha_composite(halo_layer)
                d = ImageDraw.Draw(im, "RGBA")
                q_r = max(1, int(19 * q_scale))
                d.ellipse((qx - q_r, qy - q_r, qx + q_r, qy + q_r), fill=(250, 195, 30))
                d.text((qx, qy), "?", font=font_sans(max(10, int(26 * q_scale)), True), fill=(12, 15, 22), anchor="mm")
            
        stat_y2 = bot_y0 + 285
        d.ellipse((rx0 + 26, stat_y2 - 7, rx0 + 44, stat_y2 + 7), outline=(245, 248, 255), width=2)
        d.ellipse((rx0 + 32, stat_y2 - 3, rx0 + 38, stat_y2 + 3), fill=(245, 248, 255))
        d.text((rx0 + 52, stat_y2), "2,697", font=f_stat_num, fill=(245, 248, 255), anchor="lm")
        d.text((rx0 + 52, stat_y2 + 22), "Views", font=f_stat_lbl, fill=(120, 135, 160), anchor="lm")
        hx2 = rx0 + 195
        d.text((hx2, stat_y2), "Likes", font=font_sans(14, True), fill=(245, 248, 255), anchor="mm")
        d.text((hx2 + 28, stat_y2), "61", font=f_stat_num, fill=(245, 248, 255), anchor="lm")
        draw_watermark(d)
        return im
    else:
        # Sunburst Reveal (Frames 55 to 102) — Viraj: "ये फ़्री Claude Code plugin तुरंत बताएगा।"
        im = Image.new("RGBA", (W, H), (8, 10, 15, 255))
        draw_grid(im, col=(22, 28, 42, 140))
        rel_f = f - 55
        cx, cy = 360, 560
        angle_deg = rel_f * 0.65
        
        ray_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        rd = ImageDraw.Draw(ray_layer)
        for i in range(16):
            base_a = math.radians(i * (360.0 / 16) + angle_deg)
            half_w = math.radians(5.5)
            p0 = (cx, cy)
            p1 = (cx + 900 * math.cos(base_a - half_w), cy + 900 * math.sin(base_a - half_w))
            p2 = (cx + 900 * math.cos(base_a + half_w), cy + 900 * math.sin(base_a + half_w))
            rd.polygon([p0, p1, p2], fill=(160, 65, 20, 55))
        ray_layer = ray_layer.filter(ImageFilter.GaussianBlur(radius=6))
        im.alpha_composite(ray_layer)
        
        glow_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gld = ImageDraw.Draw(glow_layer)
        for r in range(220, 40, -12):
            alpha = int(45 * (1.0 - r / 240.0) ** 1.4)
            gld.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(245, 110, 35, alpha))
        glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(radius=18))
        im.alpha_composite(glow_layer)
        
        scale_ast = ease_out_back(min(1.0, rel_f / 14.0), s=1.3)
        draw_claude_asterisk(im, cx, cy, scale=scale_ast)
        
        d = ImageDraw.Draw(im, "RGBA")
        draw_caption(d, "and it's ", "free", box_color=(56, 189, 248), y=145, box_alpha=1.0)
        d.text((cx, cy - 240), "Claude Code", font=font_sans(44, True), fill=(245, 248, 255), anchor="mm")
        
        sub1 = "Claude Code "
        sub2 = "plugin"
        w1 = d.textlength(sub1, font=font_sans(32, True))
        w2 = d.textlength(sub2, font=font_serif_italic(34))
        sx = cx - (w1 + w2) / 2
        d.text((sx, cy + 240), sub1, font=font_sans(32, True), fill=(245, 248, 255), anchor="lm")
        d.text((sx + w1, cy + 238), sub2, font=font_serif_italic(34), fill=(255, 180, 140), anchor="lm")
        draw_watermark(d)
        return im


# =========================================================================
# SCENE 2: 10-Reel Creator Matrix & 1.3M Total Views (Frames 102 to 278)
# Spoken (Viraj): "लास्ट 10 posts पर यही use करके 1.3 million views मिले—सिर्फ़ 9,000 followers पर।"
# =========================================================================
def render_scene2(f):
    im = Image.new("RGBA", (W, H), (10, 12, 18, 255))
    draw_grid(im)
    d = ImageDraw.Draw(im, "RGBA")
    rel_f = f - S2_START
    
    if rel_f < 85:
        draw_caption(d, "used on last ", "10 posts", box_color=(56, 189, 248), y=145)
        
        # Profile header pill
        d.rounded_rectangle((120, 210, 600, 290), radius=40, fill=(18, 22, 34), outline=(36, 44, 68), width=1)
        d.ellipse((135, 220, 195, 280), fill=(245, 110, 35))
        d.text((165, 250), ">_", font=font_mono(18, True), fill=(255, 255, 255), anchor="mm")
        d.text((215, 238), "@shyam.decode", font=font_sans(20, True), fill=(245, 248, 255), anchor="lm")
        d.text((215, 264), "1.3 million views in 10 posts · AI Reel", font=font_sans(14, False), fill=(130, 145, 175), anchor="lm")
        
        card_w, card_h = 120, 190
        start_gx = 36
        row1_y = 330
        row2_y = 550
        
        for c in range(5):
            t_drop = min(1.0, max(0.0, (rel_f - c * 2.5) / 10.0))
            s_drop = ease_out_back(t_drop, s=1.2)
            cur_y1 = int(row1_y + (1.0 - s_drop) * -20)
            cx = start_gx + c * 130
            d.rounded_rectangle((cx, cur_y1, cx + card_w, cur_y1 + card_h), radius=12, fill=(14, 18, 28), outline=(36, 48, 72), width=1)
            d.ellipse((cx + 60 - 18, cur_y1 + 70 - 18, cx + 60 + 18, cur_y1 + 70 + 18), fill=(56, 189, 248, 30))
            d.polygon([(cx + 55, cur_y1 + 62), (cx + 55, cur_y1 + 78), (cx + 68, cur_y1 + 70)], fill=(245, 248, 255))
            d.text((cx + 60, cur_y1 + 140), f"Reel {c+1}", font=font_mono(11, True), fill=(130, 145, 175), anchor="mm")
            
        for c in range(5):
            t_drop = min(1.0, max(0.0, (rel_f - 12 - c * 2.5) / 10.0))
            s_drop = ease_out_back(t_drop, s=1.2)
            cur_y2 = int(row2_y + (1.0 - s_drop) * 20)
            cx = start_gx + c * 130
            d.rounded_rectangle((cx, cur_y2, cx + card_w, cur_y2 + card_h), radius=12, fill=(14, 18, 28), outline=(36, 48, 72), width=1)
            d.ellipse((cx + 60 - 18, cur_y2 + 70 - 18, cx + 60 + 18, cur_y2 + 70 + 18), fill=(245, 158, 11, 30))
            draw_crown_vector(d, cx + 60, cur_y2 + 70)
            d.text((cx + 60, cur_y2 + 140), f"Reel {c+6}", font=font_mono(11, True), fill=(130, 145, 175), anchor="mm")
            
    else:
        draw_caption(d, "only around ", "9,000", suffix="followers", box_color=(56, 189, 248), y=145)
        
        card_x0, card_y0 = 36, 230
        card_x1, card_y1 = W - 36, 750
        d.rounded_rectangle((card_x0, card_y0, card_x1, card_y1), radius=24, fill=(14, 17, 26), outline=(32, 40, 60), width=1)
        
        d.text((card_x0 + 36, card_y0 + 36), "TOTAL VIEWS", font=font_mono(16, True), fill=(120, 140, 170), anchor="lm")
        d.text((card_x0 + 36, card_y0 + 90), "1,300,000+", font=font_sans(48, True), fill=(255, 255, 255), anchor="lm")
        
        c_prog = ease_out_cubic(min(1.0, (rel_f - 85) / 28.0))
        gw = (card_x1 - card_x0 - 72)
        gh = 280
        gy_bot = card_y1 - 60
        max_i = int(60 * c_prog)
        if max_i >= 2:
            pts = [(card_x0 + 36 + (i/60.0) * gw, gy_bot - ((i/60.0) ** 2.2) * gh) for i in range(max_i + 1)]
            for i in range(len(pts) - 1):
                d.line((pts[i], pts[i+1]), fill=(56, 189, 248, 255), width=4)
            d.ellipse((pts[-1][0] - 6, pts[-1][1] - 6, pts[-1][0] + 6, pts[-1][1] + 6), fill=(255, 255, 255))
            
        chip_y0 = card_y1 + 40
        d.rounded_rectangle((120, chip_y0, 600, chip_y0 + 90), radius=20, fill=(16, 20, 30), outline=(32, 42, 64), width=1)
        d.text((150, chip_y0 + 45), "@shyam.decode · only", font=font_sans(18, True), fill=(180, 195, 220), anchor="lm")
        
        ox0, oy0 = 430, chip_y0 + 15
        ox1, oy1 = 570, chip_y0 + 75
        d.ellipse((ox0, oy0, ox1, oy1), outline=(245, 190, 45), width=3)
        d.text((500, chip_y0 + 38), "9,064", font=font_sans(24, True), fill=(255, 255, 255), anchor="mm")
        d.text((500, chip_y0 + 58), "followers", font=font_sans(12, False), fill=(140, 155, 180), anchor="mm")
        
    draw_watermark(d)
    return im


# =========================================================================
# SCENE 3: Macro Contrast Switch (Stark White) (Frames 278 to 418)
# Spoken (Viraj): "Plugin है Content Skills, Insights के numbers paste करो और ये real issues पकड़ लेगा।"
# =========================================================================
def render_scene3(f):
    im = Image.new("RGBA", (W, H), (248, 249, 252, 255))
    d = ImageDraw.Draw(im, "RGBA")
    rel_f = f - S3_START
    
    draw_caption(d, "It's called ", "Content Skills", box_color=(56, 189, 248), y=145, text_col=(20, 25, 35))
    
    dev_x0, dev_y0 = 60, 240
    dev_x1, dev_y1 = 660, 520
    d.rounded_rectangle((dev_x0, dev_y0, dev_x1, dev_y1), radius=22, fill=(12, 15, 24), outline=(40, 52, 75), width=1)
    
    d.rounded_rectangle((dev_x0 + 36, dev_y0 + 26, dev_x0 + 60, dev_y0 + 50), radius=5, fill=(56, 189, 248))
    d.text((dev_x0 + 72, dev_y0 + 38), "anthropics / content-skills", font=font_sans(22, True), fill=(245, 248, 255), anchor="lm")
    d.text((dev_x0 + 36, dev_y0 + 80), "Claude Code plugin for short-form retention forensics", font=font_sans(15, False), fill=(140, 155, 180), anchor="lm")
    
    d.rounded_rectangle((dev_x0 + 36, dev_y0 + 130, dev_x0 + 150, dev_y0 + 170), radius=8, fill=(24, 30, 48), outline=(48, 62, 90), width=1)
    d.text((dev_x0 + 93, dev_y0 + 150), "* 4.8k stars", font=font_mono(13, True), fill=(245, 190, 45), anchor="mm")
    
    d.rounded_rectangle((dev_x0 + 165, dev_y0 + 130, dev_x0 + 265, dev_y0 + 170), radius=8, fill=(24, 30, 48), outline=(48, 62, 90), width=1)
    d.text((dev_x0 + 215, dev_y0 + 150), "MIT License", font=font_mono(13, False), fill=(52, 211, 153), anchor="mm")
    
    d.rounded_rectangle((dev_x0 + 280, dev_y0 + 130, dev_x0 + 380, dev_y0 + 170), radius=8, fill=(24, 30, 48), outline=(48, 62, 90), width=1)
    d.text((dev_x0 + 330, dev_y0 + 150), "TypeScript", font=font_mono(13, False), fill=(56, 189, 248), anchor="mm")
    
    d.line((dev_x0 + 36, dev_y0 + 200, dev_x1 - 36, dev_y0 + 200), fill=(30, 40, 60), width=1)
    d.text((dev_x0 + 36, dev_y0 + 235), "$ claude plugin install content-skills", font=font_mono(15, True), fill=(52, 211, 153), anchor="lm")
    
    # Phone Mockup
    phone_x0, phone_y0 = 180, 560
    phone_x1, phone_y1 = 540, 1060
    for s in range(12, 0, -2):
        d.rounded_rectangle((phone_x0 - s, phone_y0 - s, phone_x1 + s, phone_y1 + s), radius=36 + s, outline=(0, 0, 0, int(15 * (1 - s/14))), width=1)
    d.rounded_rectangle((phone_x0, phone_y0, phone_x1, phone_y1), radius=36, fill=(10, 12, 18), outline=(200, 205, 215), width=3)
    d.rounded_rectangle((300, phone_y0 + 14, 420, phone_y0 + 32), radius=10, fill=(30, 35, 45))
    d.text((360, phone_y0 + 80), "Insights Telemetry", font=font_sans(18, True), fill=(245, 248, 255), anchor="mm")
    d.rounded_rectangle((phone_x0 + 30, phone_y0 + 120, phone_x1 - 30, phone_y0 + 220), radius=14, fill=(18, 24, 38), outline=(36, 48, 72), width=1)
    d.text((phone_x0 + 45, phone_y0 + 150), "Avg. Watch Time: 84%", font=font_mono(13, True), fill=(56, 189, 248), anchor="lm")
    d.text((phone_x0 + 45, phone_y0 + 185), "Hook Retention: 79%", font=font_mono(13, True), fill=(52, 211, 153), anchor="lm")
    
    draw_watermark(d, is_light=True)
    return im


# =========================================================================
# SCENE 4: 3-Tier Telemetry Diagnostic Stack (Frames 418 to 555)
# Spoken (Viraj): "First 3 seconds में drop क्यों, बीच में drop off क्यों, क्या unoriginal content की penalty लगी?"
# =========================================================================
def render_scene4(f):
    im = Image.new("RGBA", (W, H), (10, 12, 18, 255))
    draw_grid(im)
    d = ImageDraw.Draw(im, "RGBA")
    rel_f = f - S4_START
    
    draw_caption(d, "questions that ", "matter", box_color=(56, 189, 248), y=145)
    
    row_h = 240
    r1_y0 = 220
    r2_y0 = 490
    r3_y0 = 760
    rx0, rx1 = 36, W - 36
    
    f_title = font_sans(20, True)
    f_badge = font_sans(12, True)
    
    # --- ROW 1: Reel A (Bad Hook) ---
    d.rounded_rectangle((rx0, r1_y0, rx1, r1_y0 + row_h), radius=20, fill=(14, 16, 24), outline=(32, 38, 54), width=1)
    d.text((rx0 + 24, r1_y0 + 26), "Reel A · Retention", font=f_title, fill=(245, 248, 255), anchor="lm")
    d.rounded_rectangle((rx1 - 105, r1_y0 + 14, rx1 - 20, r1_y0 + 38), radius=6, fill=(54, 34, 16), outline=(245, 158, 11, 140), width=1)
    d.text((rx1 - 62, r1_y0 + 26), "BAD HOOK", font=f_badge, fill=(245, 158, 11), anchor="mm")
    
    gx0, gx1 = rx0 + 48, rx1 - 24
    gw = gx1 - gx0
    gy_top, gy_bot = r1_y0 + 60, r1_y0 + 160
    gh = gy_bot - gy_top
    pts1 = [(gx0 + (i/60.0) * gw, gy_bot - (0.15 + 0.85 * math.exp(-(i/60.0) * 11.0)) * gh) for i in range(61)]
    for i in range(len(pts1) - 1):
        d.line((pts1[i], pts1[i+1]), fill=(245, 158, 11), width=3)
        
    d.rectangle((gx0 + 10, gy_top - 5, gx0 + 75, gy_bot + 5), fill=(245, 158, 11, 35), outline=(245, 158, 11, 180), width=1)
    d.text((rx0 + 24, r1_y0 + row_h - 25), "!  -81% in the first 3 seconds · detected", font=font_sans(14, True), fill=(255, 120, 60), anchor="lm")
    
    # --- ROW 2: Reel B (Mid Drop-off) ---
    d.rounded_rectangle((rx0, r2_y0, rx1, r2_y0 + row_h), radius=20, fill=(14, 16, 24), outline=(32, 38, 54), width=1)
    d.text((rx0 + 24, r2_y0 + 26), "Reel B · Retention", font=f_title, fill=(245, 248, 255), anchor="lm")
    d.rounded_rectangle((rx1 - 125, r2_y0 + 14, rx1 - 20, r2_y0 + 38), radius=6, fill=(54, 34, 16), outline=(245, 158, 11, 140), width=1)
    d.text((rx1 - 72, r2_y0 + 26), "MID DROP-OFF", font=f_badge, fill=(245, 158, 11), anchor="mm")
    
    pts2 = []
    for i in range(61):
        t = i / 60.0
        ret = 0.82 if t < 0.25 else (0.82 - (t - 0.25) * 1.6 if t < 0.55 else 0.34)
        pts2.append((gx0 + t * gw, gy_bot + (r2_y0 - r1_y0) - ret * gh))
    for i in range(len(pts2) - 1):
        d.line((pts2[i], pts2[i+1]), fill=(245, 190, 45), width=3)
        
    d.rectangle((gx0 + int(gw * 0.25), r2_y0 + 55, gx0 + int(gw * 0.55), r2_y0 + 165), fill=(245, 190, 45, 35), outline=(245, 190, 45, 180), width=1)
    d.text((rx0 + 24, r2_y0 + row_h - 25), "!  Holds the hook, then falls to 30% · detected", font=font_sans(14, True), fill=(245, 190, 45), anchor="lm")
    
    # --- ROW 3: Account Reach (Held Back) ---
    d.rounded_rectangle((rx0, r3_y0, rx1, r3_y0 + 220), radius=20, fill=(14, 16, 24), outline=(239, 68, 68, 220), width=2)
    d.text((rx0 + 24, r3_y0 + 26), "Account · Non-follower reach", font=f_title, fill=(245, 248, 255), anchor="lm")
    d.rounded_rectangle((rx1 - 105, r3_y0 + 14, rx1 - 20, r3_y0 + 38), radius=6, fill=(58, 20, 20), outline=(239, 68, 68, 140), width=1)
    d.text((rx1 - 62, r3_y0 + 26), "HELD BACK", font=f_badge, fill=(239, 68, 68), anchor="mm")
    
    d.line((gx0, r3_y0 + 120, gx1, r3_y0 + 120), fill=(140, 150, 165), width=2)
    d.ellipse((gx1 - 5, r3_y0 + 120 - 5, gx1 + 5, r3_y0 + 120 + 5), fill=(255, 255, 255))
    d.text((rx0 + 24, r3_y0 + 180), "[X] Reach capped for unoriginal edits", font=font_sans(14, True), fill=(239, 68, 68), anchor="lm")
    
    draw_watermark(d)
    return im


# =========================================================================
# SCENE 5: Side-by-Side Solution & Toggle Switch (Frames 555 to 707)
# Spoken (Viraj): "ये exact fixes देगा, और repost से पहले trial reel run करके नया version test कराएगा।"
# =========================================================================
def render_scene5(f):
    im = Image.new("RGBA", (W, H), (10, 12, 18, 255))
    draw_grid(im)
    d = ImageDraw.Draw(im, "RGBA")
    rel_f = f - S5_START
    
    draw_caption(d, "the ", "new version", box_color=(56, 189, 248), y=145)
    
    # Top Claude Action Checklist Card
    d.rounded_rectangle((60, 210, 660, 360), radius=18, fill=(16, 20, 32), outline=(36, 46, 70), width=1)
    d.text((85, 235), "Claude Audit Recommendations:", font=font_sans(16, True), fill=(251, 146, 60), anchor="lm")
    d.text((85, 268), "• Hook: cut the intro, open on the payoff.", font=font_sans(15, False), fill=(240, 244, 252), anchor="lm")
    d.text((85, 298), "• Middle: inject visual re-hook at 0:07.", font=font_sans(15, False), fill=(240, 244, 252), anchor="lm")
    d.text((85, 328), "• Account: test clean edits with trial reels.", font=font_sans(15, False), fill=(240, 244, 252), anchor="lm")
    
    # Side-by-side columns
    col_w = 295
    col_h = 420
    c1_x0 = 45
    c2_x0 = 380
    col_y0 = 390
    
    # Left: Old Version (Flop)
    d.rounded_rectangle((c1_x0, col_y0, c1_x0 + col_w, col_y0 + col_h), radius=20, fill=(14, 16, 24), outline=(245, 158, 11, 200), width=2)
    d.text((c1_x0 + 20, col_y0 + 30), "Old version", font=font_sans(20, True), fill=(245, 248, 255), anchor="lm")
    d.ellipse((c1_x0 + col_w - 30, col_y0 + 30 - 5, c1_x0 + col_w - 20, col_y0 + 30 + 5), fill=(245, 158, 11))
    
    pts_old = [(c1_x0 + 25 + (i/40.0) * 240, col_y0 + 220 - (0.15 + 0.85 * math.exp(-(i/40.0) * 8.0)) * 120) for i in range(41)]
    for i in range(len(pts_old) - 1):
        d.line((pts_old[i], pts_old[i+1]), fill=(245, 158, 11), width=3)
    d.ellipse((pts_old[-1][0] - 4, pts_old[-1][1] - 4, pts_old[-1][0] + 4, pts_old[-1][1] + 4), fill=(255, 255, 255))
    d.text((c1_x0 + 20, col_y0 + col_h - 40), "Skip rate 71% · 2,334 views", font=font_sans(14, False), fill=(140, 155, 180), anchor="lm")
    
    # Right: New Version (High Hold)
    d.rounded_rectangle((c2_x0, col_y0, c2_x0 + col_w, col_y0 + col_h), radius=20, fill=(14, 16, 24), outline=(56, 189, 248, 220), width=2)
    d.text((c2_x0 + 20, col_y0 + 30), "New version", font=font_sans(20, True), fill=(245, 248, 255), anchor="lm")
    d.ellipse((c2_x0 + col_w - 30, col_y0 + 30 - 5, c2_x0 + col_w - 20, col_y0 + 30 + 5), fill=(56, 189, 248))
    
    pts_new = [(c2_x0 + 25 + (i/40.0) * 240, col_y0 + 220 - (0.80 - 0.12 * math.sin((i/40.0) * math.pi)) * 120) for i in range(41)]
    for i in range(len(pts_new) - 1):
        d.line((pts_new[i], pts_new[i+1]), fill=(56, 189, 248), width=3)
    d.ellipse((pts_new[-1][0] - 4, pts_new[-1][1] - 4, pts_new[-1][0] + 4, pts_new[-1][1] + 4), fill=(255, 255, 255))
    
    # Interactive Toggle Switch Card
    d.rounded_rectangle((c2_x0 + 15, col_y0 + col_h - 90, c2_x0 + col_w - 15, col_y0 + col_h - 20), radius=14, fill=(24, 30, 44), outline=(42, 54, 80), width=1)
    d.text((c2_x0 + 28, col_y0 + col_h - 66), "Trial reel", font=font_sans(16, True), fill=(245, 248, 255), anchor="lm")
    d.text((c2_x0 + 28, col_y0 + col_h - 44), "Shown to non-followers first", font=font_sans(11, False), fill=(120, 135, 160), anchor="lm")
    
    t_toggle = min(1.0, max(0.0, (rel_f - 40) / 12.0))
    switch_w, switch_h = 44, 24
    sw_x0 = c2_x0 + col_w - 70
    sw_y0 = col_y0 + col_h - 67
    sw_bg = (56, 189, 248) if t_toggle > 0.5 else (60, 70, 90)
    d.rounded_rectangle((sw_x0, sw_y0, sw_x0 + switch_w, sw_y0 + switch_h), radius=12, fill=sw_bg)
    knob_x = sw_x0 + 12 + t_toggle * 20
    d.ellipse((knob_x - 9, sw_y0 + 3, knob_x + 9, sw_y0 + switch_h - 3), fill=(255, 255, 255))
    
    draw_watermark(d)
    return im


# =========================================================================
# SCENE 6: Comment-to-DM Simulation & Outro Hold (Frames 707 to 851)
# Spoken (Viraj): "Comment करो Grow, setup link direct DM में। Shyam Decoded."
# Followed by 2.0s clean brand outro lockup hold
# =========================================================================
def render_scene6(f):
    im = Image.new("RGBA", (W, H), (10, 12, 18, 255))
    draw_grid(im)
    d = ImageDraw.Draw(im, "RGBA")
    rel_f = f - S6_START
    
    draw_caption(d, "comment ", "GROW", box_color=(56, 189, 248), y=145)
    
    # Center CTA Console
    con_x0, con_y0 = 60, 320
    con_x1, con_y1 = W - 60, 840
    d.rounded_rectangle((con_x0, con_y0, con_x1, con_y1), radius=28, fill=(14, 18, 28), outline=(38, 50, 76), width=1)
    
    draw_claude_asterisk(im, 360, con_y0 + 100, scale=0.6)
    d = ImageDraw.Draw(im, "RGBA")
    d.text((360, con_y0 + 180), "Want the Content Skills CLI?", font=font_sans(26, True), fill=(245, 248, 255), anchor="mm")
    d.text((360, con_y0 + 220), "Comment GROW to receive repo setup in DMs", font=font_sans(16, False), fill=(140, 155, 180), anchor="mm")
    
    box_y0 = con_y0 + 280
    box_y1 = box_y0 + 70
    d.rounded_rectangle((con_x0 + 40, box_y0, con_x1 - 40, box_y1), radius=16, fill=(22, 28, 44), outline=(56, 189, 248, 180), width=2)
    
    full_str = "GROW"
    chars_to_show = int(min(4, max(0, (rel_f - 8) / 5.0)))
    typed_str = full_str[:chars_to_show]
    cursor = " |" if (rel_f // 6) % 2 == 0 else ""
    d.text((con_x0 + 65, (box_y0 + box_y1)/2), typed_str + cursor, font=font_mono(26, True), fill=(56, 189, 248), anchor="lm")
    
    # Send button
    d.rounded_rectangle((con_x1 - 140, box_y0 + 10, con_x1 - 55, box_y1 - 10), radius=12, fill=(56, 189, 248))
    d.text((con_x1 - 97, (box_y0 + box_y1)/2), "Send", font=font_sans(16, True), fill=(10, 12, 18), anchor="mm")
    
    # Automated Bot Reply Chip (Pops at rel_f >= 35)
    if rel_f >= 35:
        ch_y0 = box_y1 + 40
        d.rounded_rectangle((con_x0 + 50, ch_y0, con_x1 - 50, ch_y0 + 75), radius=16, fill=(16, 40, 30), outline=(52, 211, 153, 200), width=2)
        d.text((con_x0 + 75, ch_y0 + 37), "Bot Reply:", font=font_sans(15, True), fill=(52, 211, 153), anchor="lm")
        d.text((con_x0 + 165, ch_y0 + 37), "Sent! Check your DMs.", font=font_sans(16, True), fill=(245, 248, 255), anchor="lm")
        
    draw_watermark(d)
    return im


def render_full_frame(f):
    if f < S1_END:
        return render_scene1(f)
    elif f < S2_END:
        return render_scene2(f)
    elif f < S3_END:
        return render_scene3(f)
    elif f < S4_END:
        return render_scene4(f)
    elif f < S5_END:
        return render_scene5(f)
    else:
        return render_scene6(f)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    target_720 = OUT / "Full_Reel_Master_720x1280.mp4"
    target_1080 = OUT / "Full_Reel_Master_1080x1920.mp4"
    contact_sheet = OUT / "Full_Reel_QA_Contact_Sheet.png"
    
    if not AUDIO_PATH.exists():
        raise FileNotFoundError(f"Master snappy audio not found at {AUDIO_PATH}")
    
    print(f"Rendering {TOTAL_FRAMES} frames @ 30 FPS for Full Reel Master ({TOTAL_FRAMES/FPS:.2f}s)...")
    print(f"Master Audio Track: {AUDIO_PATH.name}")
    
    cmd_720 = [
        "ffmpeg", "-y", "-v", "error", "-nostdin",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", f"{FPS}", "-i", "-",
        "-i", str(AUDIO_PATH),
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-shortest",
        "-movflags", "+faststart", str(target_720)
    ]

    saved_samples = {}
    sample_frames = [20, 75, 140, 220, 320, 390, 460, 520, 600, 680, 740, 820]

    with sp.Popen(cmd_720, stdin=sp.PIPE) as proc:
        for f in range(TOTAL_FRAMES):
            frame_img = render_full_frame(f).convert("RGB")
            if f in sample_frames:
                saved_samples[f] = frame_img.copy()
            proc.stdin.write(frame_img.tobytes())
            if f % 150 == 0:
                print(f"Rendered frame {f}/{TOTAL_FRAMES} ({(f/TOTAL_FRAMES)*100:.1f}%)")
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError("FFmpeg 720p render failed")

    print(f"Exported 720p: {target_720}")

    cmd_1080 = [
        "ffmpeg", "-y", "-v", "error",
        "-i", str(target_720),
        "-vf", "scale=1080:1920:flags=lanczos",
        "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
        "-c:a", "copy",
        "-movflags", "+faststart", str(target_1080)
    ]
    sp.run(cmd_1080, check=True)
    print(f"Exported 1080p Master: {target_1080}")

    # Generate 12-tile QA Contact Sheet
    print("Generating 12-tile QA proof contact sheet...")
    cols, rows = 4, 3
    thumb_w, thumb_h = 270, 480
    sheet = Image.new("RGB", (cols * thumb_w, rows * thumb_h), (8, 10, 15))
    sd = ImageDraw.Draw(sheet)

    for idx, f in enumerate(sample_frames):
        if f in saved_samples:
            thumb = saved_samples[f].resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
            c = idx % cols
            r = idx // cols
            sheet.paste(thumb, (c * thumb_w, r * thumb_h))
            sd.text((c * thumb_w + 12, r * thumb_h + 12), f"Frame {f} ({f/30.0:.2f}s)",
                    font=font_mono(14, True), fill=(255, 255, 255))
            sd.rectangle((c * thumb_w, r * thumb_h, (c + 1) * thumb_w, (r + 1) * thumb_h),
                         outline=(36, 44, 60), width=1)

    sheet.save(contact_sheet)
    print(f"Exported QA Contact Sheet: {contact_sheet}")


if __name__ == "__main__":
    main()
