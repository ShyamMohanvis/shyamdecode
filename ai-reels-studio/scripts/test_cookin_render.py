import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H = 720, 1280
test_path = Path(__import__("os").environ.get("SHYAM_DECODE_ROOT", Path(__file__).resolve().parents[2])) / "ai-reels-studio/deliverables/demo-5s-skills/test_frame_render.png"
test_path.parent.mkdir(parents=True, exist_ok=True)

im = Image.new("RGBA", (W, H), (8, 10, 16, 255))
d = ImageDraw.Draw(im, "RGBA")

# 1. Subtle grid lines
grid_color = (255, 255, 255, 12)
for x in range(0, W, 72):
    d.line((x, 0, x, H), fill=grid_color, width=1)
for y in range(0, H, 72):
    d.line((0, y, W, y), fill=grid_color, width=1)

# Fonts
f_sans_b = __import__("shared.fonts", fromlist=["load_font"]).load_font("sans_bold", 34)
f_sans_r = __import__("shared.fonts", fromlist=["load_font"]).load_font("sans", 34)
f_card_title = __import__("shared.fonts", fromlist=["load_font"]).load_font("sans_bold", 22)
f_badge = __import__("shared.fonts", fromlist=["load_font"]).load_font("sans_bold", 13)
f_label = __import__("shared.fonts", fromlist=["load_font"]).load_font("mono", 13)
f_stat_num = __import__("shared.fonts", fromlist=["load_font"]).load_font("sans_bold", 26)
f_stat_lbl = __import__("shared.fonts", fromlist=["load_font"]).load_font("sans", 13)

# 2. Top caption: "find out why your reel [flopped]"
cap_text_pre = "find out why your reel "
cap_text_box = "flopped"
w_pre = d.textlength(cap_text_pre, font=f_sans_r)
w_box = d.textlength(cap_text_box, font=f_sans_b)
total_w = w_pre + w_box
start_x = 360 - total_w / 2
cap_y = 145

d.text((start_x, cap_y), cap_text_pre, font=f_sans_r, fill=(235, 240, 250), anchor="lm")
box_x0 = start_x + w_pre - 6
box_x1 = box_x0 + w_box + 12
box_y0 = cap_y - 20
box_y1 = cap_y + 20

# Blue selection bounding box
d.rounded_rectangle((box_x0, box_y0, box_x1, box_y1), radius=6, fill=(56, 189, 248, 45), outline=(56, 189, 248, 220), width=1)
d.text((box_x0 + 6, cap_y), cap_text_box, font=f_sans_b, fill=(255, 255, 255), anchor="lm")
# 4 corner handles
for hx, hy in [(box_x0, box_y0), (box_x1, box_y0), (box_x0, box_y1), (box_x1, box_y1)]:
    d.rectangle((hx - 2.5, hy - 2.5, hx + 2.5, hy + 2.5), fill=(56, 189, 248), outline=(255, 255, 255), width=1)

# Helper for Phone thumbnail card
def draw_phone_card(x0, y0, x1, y1, border_color, glow_color, is_amber=False):
    # Outer glow
    for g in range(4, 0, -1):
        alpha = int(glow_color[3] * (1.0 - g / 5.0))
        d.rounded_rectangle((x0 - g, y0 - g, x1 + g, y1 + g), radius=22 + g, outline=(glow_color[0], glow_color[1], glow_color[2], alpha), width=1)
    d.rounded_rectangle((x0, y0, x1, y1), radius=22, fill=(12, 14, 20), outline=border_color, width=2)
    
    cx = (x0 + x1) / 2
    if not is_amber:
        # Octocat / Crown card
        d.text((cx, y0 + 40), "and", font=f_badge, fill=(140, 150, 175), anchor="mm")
        # Crown
        d.text((cx, y0 + 90), "[ ♔ ]", font=f_card_title, fill=(245, 190, 60), anchor="mm")
        # Cyan backlight circle
        d.ellipse((cx - 45, y0 + 130 - 45, cx + 45, y0 + 130 + 45), fill=(56, 189, 248, 30))
        d.ellipse((cx - 28, y0 + 130 - 28, cx + 28, y0 + 130 + 28), fill=(255, 255, 255, 240))
        # Arrow
        d.text((cx, y0 + 230), "➔  GitHub", font=f_badge, fill=(52, 211, 153), anchor="mm")
    else:
        # Claude starburst card
        d.text((cx, y0 + 35), "your entire YouTube", font=f_label, fill=(140, 150, 175), anchor="mm")
        # Radial starburst mini
        for r_ang in range(0, 360, 30):
            rad = math.radians(r_ang)
            lx0 = cx + 8 * math.cos(rad)
            ly0 = y0 + 130 + 8 * math.sin(rad)
            lx1 = cx + 32 * math.cos(rad)
            ly1 = y0 + 130 + 32 * math.sin(rad)
            d.line((lx0, ly0, lx1, ly1), fill=(245, 120, 50, 220), width=5)
        d.ellipse((cx - 10, y0 + 130 - 10, cx + 10, y0 + 130 + 10), fill=(245, 130, 60))
        # Play button below
        d.rounded_rectangle((cx - 35, y0 + 215, cx + 35, y0 + 260), radius=10, fill=(40, 44, 56), outline=(60, 66, 82), width=1)
        d.polygon([(cx - 8, y0 + 228), (cx - 8, y0 + 248), (cx + 10, y0 + 238)], fill=(220, 225, 240))

# Helper for Analytics retention card
def draw_retention_card(x0, y0, x1, y1, is_flopped=False):
    d.rounded_rectangle((x0, y0, x1, y1), radius=22, fill=(14, 16, 24), outline=(32, 38, 54), width=1)
    
    # Title & Badge
    d.text((x0 + 24, y0 + 28), "Retention", font=f_card_title, fill=(245, 248, 255), anchor="lm")
    if not is_flopped:
        d.rounded_rectangle((x1 - 85, y0 + 16, x1 - 20, y0 + 40), radius=6, fill=(22, 38, 64), outline=(56, 189, 248, 120), width=1)
        d.text((x1 - 52, y0 + 28), "HOLDS", font=f_badge, fill=(56, 189, 248), anchor="mm")
    else:
        d.rounded_rectangle((x1 - 95, y0 + 16, x1 - 20, y0 + 40), radius=6, fill=(54, 34, 16), outline=(245, 158, 11, 140), width=1)
        d.text((x1 - 57, y0 + 28), "FLOPPED", font=f_badge, fill=(245, 158, 11), anchor="mm")
    
    # Graph Area
    gx0 = x0 + 48
    gx1 = x1 - 24
    gw = gx1 - gx0
    gy_top = y0 + 65
    gy_mid = y0 + 130
    gy_bot = y0 + 195
    gh = gy_bot - gy_top
    
    # Y Labels & Dashed lines
    d.text((x0 + 22, gy_top), "100%", font=f_label, fill=(100, 115, 140), anchor="rm")
    d.text((x0 + 22, gy_mid), "50%", font=f_label, fill=(100, 115, 140), anchor="rm")
    d.text((x0 + 22, gy_bot), "0%", font=f_label, fill=(100, 115, 140), anchor="rm")
    
    d.line((gx0, gy_top, gx1, gy_top), fill=(255, 255, 255, 15), width=1)
    d.line((gx0, gy_mid, gx1, gy_mid), fill=(255, 255, 255, 15), width=1)
    d.line((gx0, gy_bot, gx1, gy_bot), fill=(255, 255, 255, 25), width=1)
    
    # X Labels
    d.text((gx0, gy_bot + 18), "0:00", font=f_label, fill=(100, 115, 140), anchor="lm")
    d.text((gx1, gy_bot + 18), "0:30", font=f_label, fill=(100, 115, 140), anchor="rm")
    
    # Calculate Spline Curve Points
    curve_pts = []
    fill_poly = [(gx0, gy_bot)]
    
    n_pts = 60
    for i in range(n_pts + 1):
        t = i / n_pts
        px = gx0 + t * gw
        if not is_flopped:
            # Holds curve: 100% -> 85% -> 80% -> 78%
            ret = 1.0 - 0.15 * math.sin(t * math.pi * 0.8) - 0.08 * t
        else:
            # Flopped cliff: 100% -> steep plunge to 22% by t=0.25 -> 18%
            ret = 0.18 + 0.82 * math.exp(-t * 9.0)
        py = gy_bot - ret * gh
        curve_pts.append((px, py))
        fill_poly.append((px, py))
        
    fill_poly.append((gx1, gy_bot))
    
    # Fill under curve
    fill_col = (56, 189, 248, 45) if not is_flopped else (245, 158, 11, 45)
    d.polygon(fill_poly, fill=fill_col)
    
    # Stroke curve
    stroke_col = (56, 189, 248, 255) if not is_flopped else (245, 158, 11, 255)
    for i in range(len(curve_pts) - 1):
        d.line((curve_pts[i], curve_pts[i+1]), fill=stroke_col, width=3)
    
    # Terminal point dot
    last_pt = curve_pts[-1]
    dot_glow = (56, 189, 248, 80) if not is_flopped else (245, 158, 11, 80)
    d.ellipse((last_pt[0] - 6, last_pt[1] - 6, last_pt[0] + 6, last_pt[1] + 6), fill=dot_glow)
    d.ellipse((last_pt[0] - 3.5, last_pt[1] - 3.5, last_pt[0] + 3.5, last_pt[1] + 3.5), fill=(255, 255, 255))
    
    # If flopped, add Question Mark badge
    if is_flopped:
        qx = gx0 + 0.45 * gw
        qy = gy_mid - 15
        # Soft yellow glow
        for r in range(26, 16, -2):
            d.ellipse((qx - r, qy - r, qx + r, qy + r), fill=(245, 158, 11, 25))
        d.ellipse((qx - 18, qy - 18, qx + 18, qy + 18), fill=(245, 190, 40))
        d.text((qx, qy), "?", font=f_stat_num, fill=(15, 18, 25), anchor="mm")
    
    # Bottom stats: Eye views & Heart likes
    stat_y = y0 + 265
    # Eye icon
    d.ellipse((x0 + 26, stat_y - 7, x0 + 44, stat_y + 7), outline=(245, 248, 255), width=2)
    d.ellipse((x0 + 32, stat_y - 3, x0 + 38, stat_y + 3), fill=(245, 248, 255))
    
    views_txt = "45.0K" if not is_flopped else "2,697"
    likes_txt = "1,722" if not is_flopped else "61"
    
    d.text((x0 + 52, stat_y), views_txt, font=f_stat_num, fill=(245, 248, 255), anchor="lm")
    d.text((x0 + 52, stat_y + 22), "Views", font=f_stat_lbl, fill=(120, 135, 160), anchor="lm")
    
    # Heart icon
    hx = x0 + 195
    d.text((hx, stat_y), "♥", font=f_card_title, fill=(245, 248, 255), anchor="mm")
    d.text((hx + 18, stat_y), likes_txt, font=f_stat_num, fill=(245, 248, 255), anchor="lm")
    d.text((hx + 18, stat_y + 22), "Likes", font=f_stat_lbl, fill=(120, 135, 160), anchor="lm")

# Draw Top Row (Success Pair)
draw_phone_card(36, 230, 252, 550, (56, 189, 248, 220), (56, 189, 248, 45), is_amber=False)
draw_retention_card(268, 230, 684, 550, is_flopped=False)

# Draw Bottom Row (Flopped Pair)
draw_phone_card(36, 580, 252, 900, (245, 158, 11, 240), (245, 158, 11, 60), is_amber=True)
draw_retention_card(268, 580, 684, 900, is_flopped=True)

# Save
im_rgb = im.convert("RGB")
im_rgb.save(test_path)
print(f"Generated test image: {test_path}")
