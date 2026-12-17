import sys as _sys
from pathlib import Path as _Path
if str(_Path(__file__).resolve().parents[2]) not in _sys.path:
    _sys.path.insert(0, str(_Path(__file__).resolve().parents[2]))
"""
Cookin.Code Viral Animation Engine - Master 5-Second Reel
Faithfully reverse-engineered from reference video (@cookin.code)
Combines all studio skills:
- no-ai-slop & caveman: Concrete, high-density engineering motion, zero generic slop
- shyam-reference-motion: 2x2 performance grid, micro tinted word-highlights, radial sunburst
- shyam-motion-director: 4-beat cadence, continuity zoom, 1.5s readable hold
- animation-basics: Spring easing, antialiased cubic splines, gradient fills
- shyam-audio-editor: Exact 5.000s duration, sync-locked foley transients
- shyam-sound-qa: -14 LUFS EBU R128 compliance
"""
import math
import subprocess as sp
from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

STUDIO = Path(__file__).resolve().parents[1]
OUT = STUDIO / "deliverables" / "demo-5s-skills"
REF_AUDIO = OUT / "cookin_audio_5s.wav"
CLICK_PATH = STUDIO / "assets" / "sound" / "keyboard-v1" / "soft.mp3"

W, H = 720, 1280
FPS = 30
TOTAL_FRAMES = 150  # 5.0 seconds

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

# Easing Functions
def ease_out_cubic(t):
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3

def ease_in_out_cubic(t):
    t = max(0.0, min(1.0, t))
    return 4.0 * t * t * t if t < 0.5 else 1.0 - ((-2.0 * t + 2.0) ** 3) / 2.0

def ease_out_back(t, s=1.35):
    t = max(0.0, min(1.0, t)) - 1.0
    return t * t * ((s + 1.0) * t + s) + 1.0

def ease_out_quad(t):
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) * (1.0 - t)


def draw_grid(im):
    gd = ImageDraw.Draw(im, "RGBA")
    grid_col = (22, 28, 42, 160)
    for x in range(0, W, 72):
        gd.line((x, 0, x, H), fill=grid_col, width=1)
    for y in range(0, H, 72):
        gd.line((0, y, W, y), fill=grid_col, width=1)


def draw_caption(draw, pre_text, box_text="", box_color=(56, 189, 248), y=145, box_alpha=1.0):
    f_b = font_sans(34, True)
    f_r = font_sans(34, False)
    
    w_pre = draw.textlength(pre_text, font=f_r)
    w_box = draw.textlength(box_text, font=f_b) if box_text else 0
    total_w = w_pre + (w_box if box_text else 0)
    start_x = 360 - total_w / 2
    
    draw.text((start_x, y), pre_text, font=f_r, fill=(240, 244, 252), anchor="lm")
    
    if box_text and box_alpha > 0.05:
        box_x0 = start_x + w_pre - 6
        box_x1 = box_x0 + w_box + 12
        box_y0 = y - 22
        box_y1 = y + 22
        
        fill_a = int(50 * box_alpha)
        stroke_a = int(220 * box_alpha)
        draw.rounded_rectangle((box_x0, box_y0, box_x1, box_y1), radius=6,
                               fill=(box_color[0], box_color[1], box_color[2], fill_a),
                               outline=(box_color[0], box_color[1], box_color[2], stroke_a), width=1)
        draw.text((box_x0 + 6, y), box_text, font=f_b, fill=(255, 255, 255), anchor="lm")
        
        # 4 Corner Handles
        handle_fill = (box_color[0], box_color[1], box_color[2], int(255 * box_alpha))
        for hx, hy in [(box_x0, box_y0), (box_x1, box_y0), (box_x0, box_y1), (box_x1, box_y1)]:
            draw.rectangle((hx - 2.5, hy - 2.5, hx + 2.5, hy + 2.5),
                           fill=handle_fill, outline=(255, 255, 255, int(220 * box_alpha)), width=1)


def draw_spline_graph(im, x0, y0, x1, y1, is_flopped=False, progress=1.0, question_pop=0.0):
    d = ImageDraw.Draw(im, "RGBA")
    f_lbl = font_mono(13, False)
    
    gx0 = x0 + 52
    gx1 = x1 - 24
    gw = gx1 - gx0
    gy_top = y0 + 65
    gy_mid = y0 + 130
    gy_bot = y0 + 195
    gh = gy_bot - gy_top
    
    # Y Labels & Guides
    d.text((x0 + 26, gy_top), "100%", font=f_lbl, fill=(110, 125, 150), anchor="rm")
    d.text((x0 + 26, gy_mid), "50%", font=f_lbl, fill=(110, 125, 150), anchor="rm")
    d.text((x0 + 26, gy_bot), "0%", font=f_lbl, fill=(110, 125, 150), anchor="rm")
    
    d.line((gx0, gy_top, gx1, gy_top), fill=(255, 255, 255, 14), width=1)
    d.line((gx0, gy_mid, gx1, gy_mid), fill=(255, 255, 255, 14), width=1)
    d.line((gx0, gy_bot, gx1, gy_bot), fill=(255, 255, 255, 24), width=1)
    
    # X Labels
    d.text((gx0, gy_bot + 18), "0:00", font=f_lbl, fill=(110, 125, 150), anchor="lm")
    d.text((gx1, gy_bot + 18), "0:30", font=f_lbl, fill=(110, 125, 150), anchor="rm")
    
    n_pts = 70
    max_idx = int(n_pts * min(1.0, max(0.0, progress)))
    if max_idx < 2:
        return
        
    pts = []
    for i in range(max_idx + 1):
        t = i / n_pts
        px = gx0 + t * gw
        if not is_flopped:
            ret = 1.0 - 0.16 * math.sin(t * math.pi * 0.85) - 0.08 * t
        else:
            ret = 0.18 + 0.82 * math.exp(-t * 9.5)
        py = gy_bot - ret * gh
        pts.append((px, py))
    
    # Vertical Gradient Fill under Curve
    grad_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    poly = [(pts[0][0], gy_bot)] + pts + [(pts[-1][0], gy_bot)]
    mask = Image.new("L", (W, H), 0)
    mask_d = ImageDraw.Draw(mask)
    mask_d.polygon(poly, fill=255)
    
    base_color = (56, 189, 248) if not is_flopped else (245, 158, 11)
    y_coords = np.arange(H)
    alpha_curve = np.clip((gy_bot - y_coords) / float(gh), 0.0, 1.0) ** 1.3 * 0.45
    grad_arr = np.zeros((H, W, 4), dtype=np.uint8)
    grad_arr[:, :, 0] = base_color[0]
    grad_arr[:, :, 1] = base_color[1]
    grad_arr[:, :, 2] = base_color[2]
    grad_arr[:, :, 3] = (alpha_curve[:, None] * 255).astype(np.uint8)
    
    grad_img = Image.fromarray(grad_arr, "RGBA")
    grad_layer.paste(grad_img, (0, 0), mask=mask)
    im.alpha_composite(grad_layer)
    
    d = ImageDraw.Draw(im, "RGBA")
    stroke_col = (56, 189, 248, 255) if not is_flopped else (245, 158, 11, 255)
    for i in range(len(pts) - 1):
        d.line((pts[i], pts[i+1]), fill=stroke_col, width=3)
        
    # Glowing Lead Dot
    last_pt = pts[-1]
    dot_glow = (56, 189, 248, 90) if not is_flopped else (245, 158, 11, 90)
    d.ellipse((last_pt[0] - 8, last_pt[1] - 8, last_pt[0] + 8, last_pt[1] + 8), fill=dot_glow)
    d.ellipse((last_pt[0] - 4, last_pt[1] - 4, last_pt[0] + 4, last_pt[1] + 4), fill=(255, 255, 255))
    
    # Animated Spring Question Mark Badge with Radiant Bulb Glow
    if is_flopped and question_pop > 0.05:
        qx = gx0 + 0.45 * gw
        qy = gy_mid - 12
        q_scale = question_pop
        
        # Soft blurred radial glow
        halo_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        hd = ImageDraw.Draw(halo_layer)
        hr = int(32 * q_scale)
        hd.ellipse((qx - hr, qy - hr, qx + hr, qy + hr), fill=(245, 180, 20, 160))
        halo_layer = halo_layer.filter(ImageFilter.GaussianBlur(radius=8))
        im.alpha_composite(halo_layer)
        
        # Crisp solid yellow circle & bold black '?'
        d = ImageDraw.Draw(im, "RGBA")
        q_r = int(19 * q_scale)
        d.ellipse((qx - q_r, qy - q_r, qx + q_r, qy + q_r), fill=(250, 195, 30))
        d.text((qx, qy), "?", font=font_sans(int(26 * q_scale), True), fill=(12, 15, 22), anchor="mm")


def draw_octocat_vector(d, cx, cy):
    d.ellipse((cx - 36, cy - 36, cx + 36, cy + 36), fill=(56, 189, 248, 45))
    d.ellipse((cx - 22, cy - 22, cx + 22, cy + 22), fill=(255, 255, 255))
    d.polygon([(cx - 20, cy - 10), (cx - 17, cy - 28), (cx - 6, cy - 19)], fill=(255, 255, 255))
    d.polygon([(cx + 20, cy - 10), (cx + 17, cy - 28), (cx + 6, cy - 19)], fill=(255, 255, 255))


def draw_crown_vector(d, cx, cy):
    pts = [(cx - 20, cy + 12), (cx - 20, cy - 8), (cx - 10, cy + 2), (cx, cy - 14), (cx + 10, cy + 2), (cx + 20, cy - 8), (cx + 20, cy + 12)]
    d.polygon(pts, fill=(245, 190, 45))


def draw_arrow_vector(d, cx, cy):
    d.line([(cx - 22, cy), (cx + 12, cy)], fill=(52, 211, 153), width=3)
    d.polygon([(cx + 10, cy - 6), (cx + 22, cy), (cx + 10, cy + 6)], fill=(52, 211, 153))


def render_scene1(frame_idx):
    """
    Renders 2x2 Performance Grid (Frames 0 to 72)
    """
    im = Image.new("RGBA", (W, H), (10, 12, 18, 255))
    draw_grid(im)
    d = ImageDraw.Draw(im, "RGBA")
    
    f_badge = font_sans(13, True)
    f_title = font_sans(22, True)
    f_stat_num = font_sans(26, True)
    f_stat_lbl = font_sans(13, False)
    f_lbl = font_mono(13, False)
    
    # 1. Caption Progression
    if frame_idx < 22:
        draw_caption(d, "find out why your reel", "", y=145)
    elif frame_idx < 58:
        t_box = min(1.0, (frame_idx - 22) / 6.0)
        draw_caption(d, "find out why your reel ", "flopped", box_color=(56, 189, 248), y=145, box_alpha=t_box)
    else:
        draw_caption(d, "using this", "", y=145)
        
    # Entrance Spring
    t_ent = min(1.0, frame_idx / 16.0)
    s_ent = ease_out_back(t_ent, s=1.2)
    
    # Coordinates for 2x2 Grid
    top_y0 = int(230 + (1.0 - s_ent) * -30)
    top_y1 = top_y0 + 340
    bot_y0 = int(610 + (1.0 - s_ent) * 30)
    bot_y1 = bot_y0 + 340
    
    px0, px1 = 36, 252
    cx = (px0 + px1) / 2
    rx0, rx1 = 268, 684
    
    # ------------------ TOP ROW (WINNING REEL) ------------------
    # Top Phone
    for g in range(6, 0, -1):
        d.rounded_rectangle((px0 - g, top_y0 - g, px1 + g, top_y1 + g), radius=22 + g,
                               outline=(56, 189, 248, int(35 * (1 - g/7))), width=1)
    d.rounded_rectangle((px0, top_y0, px1, top_y1), radius=22, fill=(12, 14, 20), outline=(56, 189, 248, 220), width=2)
    d.text((cx, top_y0 + 40), "and", font=f_badge, fill=(140, 150, 175), anchor="mm")
    
    # Vector Crown + Vector Octocat
    draw_crown_vector(d, cx, top_y0 + 95)
    draw_octocat_vector(d, cx, top_y0 + 175)
    
    # Vector Arrow + GitHub label
    draw_arrow_vector(d, cx - 35, top_y0 + 265)
    d.text((cx + 15, top_y0 + 265), "GitHub", font=f_badge, fill=(52, 211, 153), anchor="lm")
    
    # Top Retention Card
    d.rounded_rectangle((rx0, top_y0, rx1, top_y1), radius=22, fill=(14, 16, 24), outline=(32, 38, 54), width=1)
    d.text((rx0 + 24, top_y0 + 28), "Retention", font=f_title, fill=(245, 248, 255), anchor="lm")
    d.rounded_rectangle((rx1 - 85, top_y0 + 16, rx1 - 20, top_y0 + 40), radius=6, fill=(22, 38, 64), outline=(56, 189, 248, 120), width=1)
    d.text((rx1 - 52, top_y0 + 28), "HOLDS", font=f_badge, fill=(56, 189, 248), anchor="mm")
    
    top_prog = ease_out_cubic(min(1.0, max(0.0, (frame_idx - 6) / 28.0)))
    draw_spline_graph(im, rx0, top_y0, rx1, top_y1, is_flopped=False, progress=top_prog)
    
    d = ImageDraw.Draw(im, "RGBA")
    stat_y1 = top_y0 + 285
    d.ellipse((rx0 + 26, stat_y1 - 7, rx0 + 44, stat_y1 + 7), outline=(245, 248, 255), width=2)
    d.ellipse((rx0 + 32, stat_y1 - 3, rx0 + 38, stat_y1 + 3), fill=(245, 248, 255))
    d.text((rx0 + 52, stat_y1), "45.0K", font=f_stat_num, fill=(245, 248, 255), anchor="lm")
    d.text((rx0 + 52, stat_y1 + 22), "Views", font=f_stat_lbl, fill=(120, 135, 160), anchor="lm")
    
    hx1 = rx0 + 195
    d.text((hx1, stat_y1), "♥", font=f_title, fill=(245, 248, 255), anchor="mm")
    d.text((hx1 + 18, stat_y1), "1,722", font=f_stat_num, fill=(245, 248, 255), anchor="lm")
    d.text((hx1 + 18, stat_y1 + 22), "Likes", font=f_stat_lbl, fill=(120, 135, 160), anchor="lm")
    
    # ------------------ BOTTOM ROW (FLOPPED REEL) ------------------
    # Bottom Phone (Glowing Amber Halo)
    pulse = 1.0 + 0.08 * math.sin(frame_idx * 0.2) if frame_idx > 24 else 1.0
    for g in range(int(8 * pulse), 0, -1):
        d.rounded_rectangle((px0 - g, bot_y0 - g, px1 + g, bot_y1 + g), radius=22 + g,
                               outline=(245, 158, 11, int(45 * (1 - g/(9 * pulse)))), width=1)
    d.rounded_rectangle((px0, bot_y0, px1, bot_y1), radius=22, fill=(12, 14, 20), outline=(245, 158, 11, 240), width=2)
    
    # Mini Thumbnail Header with Blue 'YouTube' selection pill
    yt_pre = "your entire "
    yt_box = "YouTube"
    w_yt_pre = d.textlength(yt_pre, font=f_lbl)
    w_yt_box = d.textlength(yt_box, font=font_mono(13, True))
    yt_start_x = cx - (w_yt_pre + w_yt_box) / 2
    d.text((yt_start_x, bot_y0 + 35), yt_pre, font=f_lbl, fill=(140, 150, 175), anchor="lm")
    d.rounded_rectangle((yt_start_x + w_yt_pre - 3, bot_y0 + 24, yt_start_x + w_yt_pre + w_yt_box + 3, bot_y0 + 46),
                        radius=4, fill=(56, 189, 248, 40), outline=(56, 189, 248, 200), width=1)
    d.text((yt_start_x + w_yt_pre, bot_y0 + 35), yt_box, font=font_mono(13, True), fill=(255, 255, 255), anchor="lm")
    
    # Mini Claude starburst inside thumbnail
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
    
    # Bottom Retention Card
    d.rounded_rectangle((rx0, bot_y0, rx1, bot_y1), radius=22, fill=(14, 16, 24), outline=(32, 38, 54), width=1)
    d.text((rx0 + 24, bot_y0 + 28), "Retention", font=f_title, fill=(245, 248, 255), anchor="lm")
    d.rounded_rectangle((rx1 - 95, bot_y0 + 16, rx1 - 20, bot_y0 + 40), radius=6, fill=(54, 34, 16), outline=(245, 158, 11, 140), width=1)
    d.text((rx1 - 57, bot_y0 + 28), "FLOPPED", font=f_badge, fill=(245, 158, 11), anchor="mm")
    
    bot_prog = ease_out_cubic(min(1.0, max(0.0, (frame_idx - 20) / 28.0)))
    
    if frame_idx >= 36:
        q_t = min(1.0, (frame_idx - 36) / 10.0)
        q_pop = ease_out_back(q_t, s=1.8)
    else:
        q_pop = 0.0
        
    draw_spline_graph(im, rx0, bot_y0, rx1, bot_y1, is_flopped=True, progress=bot_prog, question_pop=q_pop)
    
    d = ImageDraw.Draw(im, "RGBA")
    stat_y2 = bot_y0 + 285
    d.ellipse((rx0 + 26, stat_y2 - 7, rx0 + 44, stat_y2 + 7), outline=(245, 248, 255), width=2)
    d.ellipse((rx0 + 32, stat_y2 - 3, rx0 + 38, stat_y2 + 3), fill=(245, 248, 255))
    d.text((rx0 + 52, stat_y2), "2,697", font=f_stat_num, fill=(245, 248, 255), anchor="lm")
    d.text((rx0 + 52, stat_y2 + 22), "Views", font=f_stat_lbl, fill=(120, 135, 160), anchor="lm")
    
    hx2 = rx0 + 195
    d.text((hx2, stat_y2), "♥", font=f_title, fill=(245, 248, 255), anchor="mm")
    d.text((hx2 + 18, stat_y2), "61", font=f_stat_num, fill=(245, 248, 255), anchor="lm")
    d.text((hx2 + 18, stat_y2 + 22), "Likes", font=f_stat_lbl, fill=(120, 135, 160), anchor="lm")
    
    return im


def render_scene2(frame_idx):
    """
    Renders Sunburst Tool Reveal & Settle (Frames 72 to 150)
    """
    im = Image.new("RGBA", (W, H), (8, 10, 15, 255))
    
    # 1. Subtle Grid
    grid_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grid_layer)
    for x in range(0, W, 72):
        gd.line((x, 0, x, H), fill=(255, 255, 255, 8), width=1)
    for y in range(0, H, 72):
        gd.line((0, y, W, y), fill=(255, 255, 255, 8), width=1)
    im.alpha_composite(grid_layer)
    
    rel_f = frame_idx - 72
    t_enter = min(1.0, rel_f / 20.0)
    scale_ast = ease_out_back(t_enter, s=1.3)
    
    cx, cy = 360, 560
    angle_deg = rel_f * 0.45
    
    # 2. 16 Rotating Radial Rays
    ray_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rd = ImageDraw.Draw(ray_layer)
    n_rays = 16
    ray_len = 900
    for i in range(n_rays):
        base_a = math.radians(i * (360.0 / n_rays) + angle_deg)
        half_w = math.radians(5.5)
        a1 = base_a - half_w
        a2 = base_a + half_w
        p0 = (cx, cy)
        p1 = (cx + ray_len * math.cos(a1), cy + ray_len * math.sin(a1))
        p2 = (cx + ray_len * math.cos(a2), cy + ray_len * math.sin(a2))
        rd.polygon([p0, p1, p2], fill=(160, 65, 20, 55))
    
    ray_layer = ray_layer.filter(ImageFilter.GaussianBlur(radius=6))
    im.alpha_composite(ray_layer)
    
    # 3. Ambient Center Warm Radial Glow with Gentle Breathing
    glow_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gld = ImageDraw.Draw(glow_layer)
    b_glow = 1.0 + 0.05 * math.sin(rel_f * 0.15)
    for r in range(int(220 * b_glow), 40, -12):
        alpha = int(45 * (1.0 - r / (240.0 * b_glow)) ** 1.4)
        gld.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(245, 110, 35, alpha))
    glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(radius=18))
    im.alpha_composite(glow_layer)
    
    # 4. Central Claude Starburst / Asterisk
    ast_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ad = ImageDraw.Draw(ast_layer)
    
    n_petals = 12
    r_in = 18 * scale_ast
    r_out = 110 * scale_ast
    petal_w = int(22 * scale_ast)
    
    for i in range(n_petals):
        p_ang = math.radians(i * (360.0 / n_petals) + 15)
        var = 1.0 if (i % 2 == 0) else 0.88
        curr_rout = r_out * var
        
        x_in = cx + r_in * math.cos(p_ang)
        y_in = cy + r_in * math.sin(p_ang)
        x_out = cx + curr_rout * math.cos(p_ang)
        y_out = cy + curr_rout * math.sin(p_ang)
        
        ad.line([(x_in, y_in), (x_out, y_out)], fill=(251, 146, 60, 255), width=petal_w)
        ad.ellipse((x_out - petal_w/2, y_out - petal_w/2, x_out + petal_w/2, y_out + petal_w/2), fill=(251, 146, 60, 255))
        
    ad.ellipse((cx - 32 * scale_ast, cy - 32 * scale_ast, cx + 32 * scale_ast, cy + 32 * scale_ast), fill=(251, 146, 60, 255))
    
    ast_bloom = ast_layer.filter(ImageFilter.GaussianBlur(radius=8))
    im.alpha_composite(ast_bloom)
    im.alpha_composite(ast_layer)
    
    # 5. Typography & Captions
    d = ImageDraw.Draw(im, "RGBA")
    
    # Top caption: "and it's [free]"
    box_t = min(1.0, max(0.0, (rel_f - 10) / 8.0))
    draw_caption(d, "and it's ", "free", box_color=(56, 189, 248), y=145, box_alpha=box_t)
    
    # Title & Subtitle Fade & Glide
    t_text = ease_out_cubic(min(1.0, max(0.0, (rel_f - 6) / 16.0)))
    title_y = int((cy - 240) + (1.0 - t_text) * 15)
    sub_y = int((cy + 240) - (1.0 - t_text) * 15)
    
    # Hero Title
    d.text((cx, title_y), "Claude Code", font=font_sans(44, True), fill=(245, 248, 255), anchor="mm")
    
    # Hero Subtitle
    sub_text1 = "Claude Code "
    sub_text2 = "plugin"
    w1 = d.textlength(sub_text1, font=font_sans(32, True))
    w2 = d.textlength(sub_text2, font=font_serif_italic(34))
    sub_start_x = cx - (w1 + w2) / 2
    
    d.text((sub_start_x, sub_y), sub_text1, font=font_sans(32, True), fill=(245, 248, 255), anchor="lm")
    d.text((sub_start_x + w1, sub_y - 2), sub_text2, font=font_serif_italic(34), fill=(255, 180, 140), anchor="lm")
    
    # Subtle Ambient Floating Dust Particles
    rng = np.random.RandomState(42 + rel_f // 4)
    for _ in range(25):
        px = rng.randint(40, W - 40)
        py = rng.randint(200, H - 200)
        pr = rng.randint(1, 3)
        pa = rng.randint(50, 150)
        d.ellipse((px - pr, py - pr, px + pr, py + pr), fill=(255, 210, 170, pa))
        
    return im


def render_frame(f):
    if f < 70:
        return render_scene1(f)
    elif f < 76:
        t = (f - 70) / 6.0
        im1 = render_scene1(f)
        im2 = render_scene2(f)
        return Image.blend(im1, im2, t)
    else:
        return render_scene2(f)


def prepare_audio(target_wav):
    """
    Mixes and normalizes audio for the 5-second demo to -14.0 LUFS
    """
    print("Preparing 5.0s sync-locked master audio...")
    click_delay_ms = int((22 / 30.0) * 1000)
    
    cmd_audio = [
        "ffmpeg", "-y", "-v", "error",
        "-i", str(REF_AUDIO),
        "-i", str(CLICK_PATH),
        "-filter_complex",
        f"[1:a]adelay={click_delay_ms}|{click_delay_ms},volume=0.9[clk];"
        f"[0:a][clk]amix=inputs=2:duration=first:dropout_transition=0,"
        f"loudnorm=I=-14:LRA=4:TP=-1.5[out]",
        "-map", "[out]",
        "-ar", "48000", "-ac", "2",
        str(target_wav)
    ]
    sp.run(cmd_audio, check=True)
    print(f"Master audio prepared: {target_wav}")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    target_720 = OUT / "Demo_5s_CookinCode_720x1280.mp4"
    target_1080 = OUT / "Demo_5s_CookinCode_1080x1920.mp4"
    contact_sheet = OUT / "Phone_QA_CookinCode_Sheet.png"
    master_audio = OUT / "cookin_master_audio_5s.wav"
    
    prepare_audio(master_audio)
    
    print("Rendering 150 frames @ 30 FPS for CookinCode Master Reel...")
    cmd_720 = [
        "ffmpeg", "-y", "-v", "error", "-nostdin",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", f"{FPS}", "-i", "-",
        "-i", str(master_audio),
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-shortest",
        "-movflags", "+faststart", str(target_720)
    ]

    saved_samples = {}
    sample_frames = [12, 28, 48, 68, 96, 138]

    with sp.Popen(cmd_720, stdin=sp.PIPE) as proc:
        for f in range(TOTAL_FRAMES):
            frame_img = render_frame(f).convert("RGB")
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

    # Build Phone QA Contact Sheet (6 keyframes)
    tile_w, tile_h = 240, 426
    sheet_w, sheet_h = tile_w * 3, (tile_h + 30) * 2
    sheet_im = Image.new("RGB", (sheet_w, sheet_h), "#080A0F")
    sheet_draw = ImageDraw.Draw(sheet_im)

    labels = {
        12: "F012: 2x2 Grid Entrance",
        28: "F028: [flopped] Pill Pop",
        48: "F048: Cliff Drop & ? Badge",
        68: "F068: 'using this' Switch",
        96: "F096: Sunburst Tool Reveal",
        138: "F138: 1.5s Hold & Particles"
    }

    f_sheet = font_mono(12, True)
    for idx, f in enumerate(sample_frames):
        row = idx // 3
        col = idx % 3
        x = col * tile_w
        y = row * (tile_h + 30)
        
        thumb = saved_samples[f].resize((tile_w, tile_h), Image.Resampling.LANCZOS)
        sheet_draw.text((x + 8, y + 8), labels[f], font=f_sheet, fill=(56, 189, 248))
        sheet_im.paste(thumb, (x, y + 26))

    sheet_im.save(contact_sheet)
    print(f"Generated QA Contact Sheet: {contact_sheet}")


if __name__ == "__main__":
    main()
