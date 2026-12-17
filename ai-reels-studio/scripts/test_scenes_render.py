import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

W, H = 720, 1280
OUT_DIR = Path(__import__("os").environ.get("SHYAM_DECODE_ROOT", Path(__file__).resolve().parents[2])) / "ai-reels-studio/deliverables/demo-5s-skills"

f_sans_b = __import__("shared.fonts", fromlist=["load_font"]).load_font("sans_bold", 34)
f_sans_r = __import__("shared.fonts", fromlist=["load_font"]).load_font("sans", 34)
f_card_title = __import__("shared.fonts", fromlist=["load_font"]).load_font("sans_bold", 22)
f_badge = __import__("shared.fonts", fromlist=["load_font"]).load_font("sans_bold", 13)
f_label = __import__("shared.fonts", fromlist=["load_font"]).load_font("mono", 13)
f_stat_num = __import__("shared.fonts", fromlist=["load_font"]).load_font("sans_bold", 26)
f_stat_lbl = __import__("shared.fonts", fromlist=["load_font"]).load_font("sans", 13)
f_hero_title = __import__("shared.fonts", fromlist=["load_font"]).load_font("sans_bold", 44)
f_hero_sub = __import__("shared.fonts", fromlist=["load_font"]).load_font("sans_bold", 32)
f_hero_italic = __import__("shared.fonts", fromlist=["load_font"]).load_font("serif_italic", 34)

def create_background():
    im = Image.new("RGBA", (W, H), (10, 12, 18, 255))
    d = ImageDraw.Draw(im, "RGBA")
    # Very subtle dark grid lines (barely visible, matching reference)
    grid_col = (22, 28, 42, 180)
    for x in range(0, W, 72):
        d.line((x, 0, x, H), fill=grid_col, width=1)
    for y in range(0, H, 72):
        d.line((0, y, W, y), fill=grid_col, width=1)
    return im

def draw_caption(draw, pre_text, box_text, box_color=(56, 189, 248), y=145):
    w_pre = draw.textlength(pre_text, font=f_sans_r)
    w_box = draw.textlength(box_text, font=f_sans_b)
    total_w = w_pre + w_box
    start_x = 360 - total_w / 2
    
    draw.text((start_x, y), pre_text, font=f_sans_r, fill=(240, 244, 252), anchor="lm")
    
    box_x0 = start_x + w_pre - 6
    box_x1 = box_x0 + w_box + 12
    box_y0 = y - 22
    box_y1 = y + 22
    
    # Pill box
    fill_rgba = (box_color[0], box_color[1], box_color[2], 50)
    stroke_rgba = (box_color[0], box_color[1], box_color[2], 220)
    draw.rounded_rectangle((box_x0, box_y0, box_x1, box_y1), radius=6, fill=fill_rgba, outline=stroke_rgba, width=1)
    draw.text((box_x0 + 6, y), box_text, font=f_sans_b, fill=(255, 255, 255), anchor="lm")
    
    # 4 corner selection handles
    handle_fill = (box_color[0], box_color[1], box_color[2], 255)
    for hx, hy in [(box_x0, box_y0), (box_x1, box_y0), (box_x0, box_y1), (box_x1, box_y1)]:
        draw.rectangle((hx - 2.5, hy - 2.5, hx + 2.5, hy + 2.5), fill=handle_fill, outline=(255, 255, 255, 220), width=1)

def draw_spline_graph(im, x0, y0, x1, y1, is_flopped=False, progress=1.0):
    d = ImageDraw.Draw(im, "RGBA")
    
    # Dimensions
    gx0 = x0 + 52
    gx1 = x1 - 24
    gw = gx1 - gx0
    gy_top = y0 + 65
    gy_mid = y0 + 130
    gy_bot = y0 + 195
    gh = gy_bot - gy_top
    
    # Y Labels & dashed grid lines
    d.text((x0 + 26, gy_top), "100%", font=f_label, fill=(110, 125, 150), anchor="rm")
    d.text((x0 + 26, gy_mid), "50%", font=f_label, fill=(110, 125, 150), anchor="rm")
    d.text((x0 + 26, gy_bot), "0%", font=f_label, fill=(110, 125, 150), anchor="rm")
    
    d.line((gx0, gy_top, gx1, gy_top), fill=(255, 255, 255, 14), width=1)
    d.line((gx0, gy_mid, gx1, gy_mid), fill=(255, 255, 255, 14), width=1)
    d.line((gx0, gy_bot, gx1, gy_bot), fill=(255, 255, 255, 24), width=1)
    
    # X Labels
    d.text((gx0, gy_bot + 18), "0:00", font=f_label, fill=(110, 125, 150), anchor="lm")
    d.text((gx1, gy_bot + 18), "0:30", font=f_label, fill=(110, 125, 150), anchor="rm")
    
    # Calculate points up to progress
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
    
    # Create smooth vertical gradient fill under the curve
    # We do this by creating a gradient polygon on a layer
    grad_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    grad_d = ImageDraw.Draw(grad_layer, "RGBA")
    
    poly = [(pts[0][0], gy_bot)] + pts + [(pts[-1][0], gy_bot)]
    # Draw horizontal gradient bands for smooth vertical fade
    mask = Image.new("L", (W, H), 0)
    mask_d = ImageDraw.Draw(mask)
    mask_d.polygon(poly, fill=255)
    
    # Gradient texture
    base_color = (56, 189, 248) if not is_flopped else (245, 158, 11)
    y_coords = np.arange(H)
    # Alpha ranges from 0.40 at gy_top to 0.02 at gy_bot
    alpha_curve = np.clip((gy_bot - y_coords) / float(gh), 0.0, 1.0) ** 1.3 * 0.45
    grad_arr = np.zeros((H, W, 4), dtype=np.uint8)
    grad_arr[:, :, 0] = base_color[0]
    grad_arr[:, :, 1] = base_color[1]
    grad_arr[:, :, 2] = base_color[2]
    grad_arr[:, :, 3] = (alpha_curve[:, None] * 255).astype(np.uint8)
    
    grad_img = Image.fromarray(grad_arr, "RGBA")
    # Composite through mask
    grad_layer.paste(grad_img, (0, 0), mask=mask)
    im.alpha_composite(grad_layer)
    
    # Redraw draw context on im
    d = ImageDraw.Draw(im, "RGBA")
    
    # Stroke curve with antialiasing
    stroke_col = (56, 189, 248, 255) if not is_flopped else (245, 158, 11, 255)
    for i in range(len(pts) - 1):
        d.line((pts[i], pts[i+1]), fill=stroke_col, width=3)
        
    # Glowing tracer dot at curve head
    last_pt = pts[-1]
    dot_glow = (56, 189, 248, 90) if not is_flopped else (245, 158, 11, 90)
    d.ellipse((last_pt[0] - 8, last_pt[1] - 8, last_pt[0] + 8, last_pt[1] + 8), fill=dot_glow)
    d.ellipse((last_pt[0] - 4, last_pt[1] - 4, last_pt[0] + 4, last_pt[1] + 4), fill=(255, 255, 255))
    
    # If flopped and progress > 0.6, show ? badge
    if is_flopped and progress > 0.5:
        qx = gx0 + 0.45 * gw
        qy = gy_mid - 12
        # Ambient radial glow
        for r in range(32, 18, -3):
            d.ellipse((qx - r, qy - r, qx + r, qy + r), fill=(245, 158, 11, 22))
        d.ellipse((qx - 19, qy - 19, qx + 19, qy + 19), fill=(245, 190, 35))
        d.text((qx, qy), "?", font=f_stat_num, fill=(12, 15, 22), anchor="mm")

def draw_scene1_frame(progress=1.0):
    im = create_background()
    d = ImageDraw.Draw(im, "RGBA")
    
    draw_caption(d, "find out why your reel ", "flopped", box_color=(56, 189, 248), y=145)
    
    # Phone card 1 (Top Blue)
    x0, y0, x1, y1 = 36, 230, 252, 570
    # Glow border
    for g in range(6, 0, -1):
        d.rounded_rectangle((x0 - g, y0 - g, x1 + g, y1 + g), radius=22 + g, outline=(56, 189, 248, int(35 * (1 - g/7))), width=1)
    d.rounded_rectangle((x0, y0, x1, y1), radius=22, fill=(12, 14, 20), outline=(56, 189, 248, 220), width=2)
    cx = (x0 + x1) / 2
    d.text((cx, y0 + 40), "and", font=f_badge, fill=(140, 150, 175), anchor="mm")
    d.text((cx, y0 + 95), "♔", font=f_hero_title, fill=(245, 190, 60), anchor="mm")
    # GitHub circle
    d.ellipse((cx - 40, y0 + 175 - 40, cx + 40, y0 + 175 + 40), fill=(56, 189, 248, 30))
    d.ellipse((cx - 26, y0 + 175 - 26, cx + 26, y0 + 175 + 26), fill=(255, 255, 255, 240))
    d.text((cx, y0 + 265), "➔  GitHub", font=f_badge, fill=(52, 211, 153), anchor="mm")
    
    # Retention card 1 (Top Blue)
    rx0, ry0, rx1, ry1 = 268, 230, 684, 570
    d.rounded_rectangle((rx0, ry0, rx1, ry1), radius=22, fill=(14, 16, 24), outline=(32, 38, 54), width=1)
    d.text((rx0 + 24, ry0 + 28), "Retention", font=f_card_title, fill=(245, 248, 255), anchor="lm")
    d.rounded_rectangle((rx1 - 85, ry0 + 16, rx1 - 20, ry0 + 40), radius=6, fill=(22, 38, 64), outline=(56, 189, 248, 120), width=1)
    d.text((rx1 - 52, ry0 + 28), "HOLDS", font=f_badge, fill=(56, 189, 248), anchor="mm")
    draw_spline_graph(im, rx0, ry0, rx1, ry1, is_flopped=False, progress=progress)
    
    # Stats 1
    d = ImageDraw.Draw(im, "RGBA")
    stat_y1 = ry0 + 285
    d.ellipse((rx0 + 26, stat_y1 - 7, rx0 + 44, stat_y1 + 7), outline=(245, 248, 255), width=2)
    d.ellipse((rx0 + 32, stat_y1 - 3, rx0 + 38, stat_y1 + 3), fill=(245, 248, 255))
    d.text((rx0 + 52, stat_y1), "45.0K", font=f_stat_num, fill=(245, 248, 255), anchor="lm")
    d.text((rx0 + 52, stat_y1 + 22), "Views", font=f_stat_lbl, fill=(120, 135, 160), anchor="lm")
    hx1 = rx0 + 195
    d.text((hx1, stat_y1), "♥", font=f_card_title, fill=(245, 248, 255), anchor="mm")
    d.text((hx1 + 18, stat_y1), "1,722", font=f_stat_num, fill=(245, 248, 255), anchor="lm")
    d.text((hx1 + 18, stat_y1 + 22), "Likes", font=f_stat_lbl, fill=(120, 135, 160), anchor="lm")
    
    # Phone card 2 (Bottom Amber)
    by0, by1 = 610, 950
    # Rich glowing amber border
    for g in range(8, 0, -1):
        d.rounded_rectangle((x0 - g, by0 - g, x1 + g, by1 + g), radius=22 + g, outline=(245, 158, 11, int(45 * (1 - g/9))), width=1)
    d.rounded_rectangle((x0, by0, x1, by1), radius=22, fill=(12, 14, 20), outline=(245, 158, 11, 240), width=2)
    
    # Mini Claude starburst inside thumbnail
    d.text((cx, by0 + 35), "your entire YouTube", font=f_label, fill=(140, 150, 175), anchor="mm")
    for r_ang in range(0, 360, 30):
        rad = math.radians(r_ang)
        lx0 = cx + 8 * math.cos(rad)
        ly0 = by0 + 140 + 8 * math.sin(rad)
        lx1 = cx + 34 * math.cos(rad)
        ly1 = by0 + 140 + 34 * math.sin(rad)
        d.line((lx0, ly0, lx1, ly1), fill=(245, 120, 50, 220), width=6)
    d.ellipse((cx - 10, by0 + 140 - 10, cx + 10, by0 + 140 + 10), fill=(245, 130, 60))
    d.rounded_rectangle((cx - 35, by0 + 230, cx + 35, by0 + 275), radius=10, fill=(40, 44, 56), outline=(60, 66, 82), width=1)
    d.polygon([(cx - 8, by0 + 243), (cx - 8, by0 + 263), (cx + 10, by0 + 253)], fill=(220, 225, 240))
    
    # Retention card 2 (Bottom Amber)
    d.rounded_rectangle((rx0, by0, rx1, by1), radius=22, fill=(14, 16, 24), outline=(32, 38, 54), width=1)
    d.text((rx0 + 24, by0 + 28), "Retention", font=f_card_title, fill=(245, 248, 255), anchor="lm")
    d.rounded_rectangle((rx1 - 95, by0 + 16, rx1 - 20, by0 + 40), radius=6, fill=(54, 34, 16), outline=(245, 158, 11, 140), width=1)
    d.text((rx1 - 57, by0 + 28), "FLOPPED", font=f_badge, fill=(245, 158, 11), anchor="mm")
    draw_spline_graph(im, rx0, by0, rx1, by1, is_flopped=True, progress=progress)
    
    # Stats 2
    d = ImageDraw.Draw(im, "RGBA")
    stat_y2 = by0 + 285
    d.ellipse((rx0 + 26, stat_y2 - 7, rx0 + 44, stat_y2 + 7), outline=(245, 248, 255), width=2)
    d.ellipse((rx0 + 32, stat_y2 - 3, rx0 + 38, stat_y2 + 3), fill=(245, 248, 255))
    d.text((rx0 + 52, stat_y2), "2,697", font=f_stat_num, fill=(245, 248, 255), anchor="lm")
    d.text((rx0 + 52, stat_y2 + 22), "Views", font=f_stat_lbl, fill=(120, 135, 160), anchor="lm")
    hx2 = rx0 + 195
    d.text((hx2, stat_y2), "♥", font=f_card_title, fill=(245, 248, 255), anchor="mm")
    d.text((hx2 + 18, stat_y2), "61", font=f_stat_num, fill=(245, 248, 255), anchor="lm")
    d.text((hx2 + 18, stat_y2 + 22), "Likes", font=f_stat_lbl, fill=(120, 135, 160), anchor="lm")
    
    return im

def draw_scene2_frame(angle_deg=0.0):
    im = Image.new("RGBA", (W, H), (8, 10, 15, 255))
    
    # 1. Very subtle grid
    grid_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grid_layer)
    for x in range(0, W, 72):
        gd.line((x, 0, x, H), fill=(255, 255, 255, 8), width=1)
    for y in range(0, H, 72):
        gd.line((0, y, W, y), fill=(255, 255, 255, 8), width=1)
    im.alpha_composite(grid_layer)
    
    cx, cy = 360, 560
    
    # 2. 16 Rotating Radial Rays (dark warm amber on black)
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
    
    # Soften rays slightly with box blur
    ray_layer = ray_layer.filter(ImageFilter.GaussianBlur(radius=6))
    im.alpha_composite(ray_layer)
    
    # 3. Ambient Center Warm Radial Glow
    glow_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gld = ImageDraw.Draw(glow_layer)
    for r in range(220, 40, -12):
        alpha = int(45 * (1.0 - r / 240.0) ** 1.4)
        gld.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(245, 110, 35, alpha))
    glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(radius=18))
    im.alpha_composite(glow_layer)
    
    # 4. Central Claude Starburst / Asterisk
    ast_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ad = ImageDraw.Draw(ast_layer)
    
    # 12 rounded petals radiating outwards
    n_petals = 12
    r_in = 18
    r_out = 110
    petal_w = 22
    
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
        
    ad.ellipse((cx - 32, cy - 32, cx + 32, cy + 32), fill=(251, 146, 60, 255))
    
    # Soft core bloom for the asterisk
    ast_bloom = ast_layer.filter(ImageFilter.GaussianBlur(radius=8))
    im.alpha_composite(ast_bloom)
    im.alpha_composite(ast_layer)
    
    # 5. Typography
    d = ImageDraw.Draw(im, "RGBA")
    
    # Top caption at y=145
    draw_caption(d, "and it's ", "free", box_color=(56, 189, 248), y=145)
    
    # Hero Title above logo
    d.text((cx, cy - 240), "Claude Code", font=f_hero_title, fill=(245, 248, 255), anchor="mm")
    
    # Hero Subtitle below logo: "Claude Code plugin" with "plugin" in coral italic serif
    sub_text1 = "Claude Code "
    sub_text2 = "plugin"
    w1 = d.textlength(sub_text1, font=f_hero_sub)
    w2 = d.textlength(sub_text2, font=f_hero_italic)
    sub_start_x = cx - (w1 + w2) / 2
    sub_y = cy + 240
    
    d.text((sub_start_x, sub_y), sub_text1, font=f_hero_sub, fill=(245, 248, 255), anchor="lm")
    d.text((sub_start_x + w1, sub_y - 2), sub_text2, font=f_hero_italic, fill=(255, 180, 140), anchor="lm")
    
    # Subtle floating particles
    rng = np.random.RandomState(42)
    for _ in range(25):
        px = rng.randint(40, W - 40)
        py = rng.randint(200, H - 200)
        pr = rng.randint(1, 3)
        pa = rng.randint(50, 150)
        d.ellipse((px - pr, py - pr, px + pr, py + pr), fill=(255, 210, 170, pa))
        
    return im

im1 = draw_scene1_frame(progress=1.0)
im1.convert("RGB").save(OUT_DIR / "test_scene1.png")

im2 = draw_scene2_frame(angle_deg=10.0)
im2.convert("RGB").save(OUT_DIR / "test_scene2.png")

print("Generated test_scene1.png and test_scene2.png")
