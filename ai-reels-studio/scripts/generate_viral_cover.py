from PIL import Image, ImageDraw, ImageFont, ImageFilter
from pathlib import Path

STUDIO = Path(__file__).resolve().parents[1]
out_path = STUDIO / "deliverables" / "full-reel-master" / "Full_Reel_Viral_Cover.png"
w, h = 1080, 1920
im = Image.new("RGBA", (w, h), (10, 15, 29, 255))
d = ImageDraw.Draw(im)

def f_sans(sz, bold=True):
    p = "C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf"
    return ImageFont.truetype(p, sz)

def f_mono(sz, bold=True):
    p = "C:/Windows/Fonts/consolab.ttf" if bold else "C:/Windows/Fonts/consola.ttf"
    return ImageFont.truetype(p, sz)

# Subtle background grid
for y in range(0, h, 60):
    d.line([(0, y), (w, y)], fill=(18, 26, 48, 60), width=1)
for x in range(0, w, 60):
    d.line([(x, 0), (x, h)], fill=(18, 26, 48, 60), width=1)

# Central glow around 1:1 area (y=750)
glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
gd = ImageDraw.Draw(glow)
gd.ellipse([w // 2 - 350, 600, w // 2 + 350, 1100], fill=(217, 119, 87, 45))
glow = glow.filter(ImageFilter.GaussianBlur(80))
im = Image.alpha_composite(im, glow)
d = ImageDraw.Draw(im)

# 1:1 Safe area indicators (Y=420 to Y=1500)
pill_y = 580
d.rounded_rectangle([w // 2 - 180, pill_y, w // 2 + 180, pill_y + 46], radius=23, fill=(30, 41, 65, 230), outline=(217, 119, 87, 200), width=2)
d.text((w // 2, pill_y + 23), "CLAUDE CODE TOOLKIT", font=f_mono(18, True), fill=(255, 140, 105), anchor="mm")

# Big 4-Word Title
t1 = "WHY YOUR"
t2 = "REEL FLOPPED"
d.text((w // 2, 700), t1, font=f_sans(86, True), fill=(255, 255, 255), anchor="mm")
d.text((w // 2, 804), t2, font=f_sans(96, True), fill=(255, 71, 87, 80), anchor="mm")
d.text((w // 2, 800), t2, font=f_sans(96, True), fill=(255, 75, 75), anchor="mm")

# Telemetry Comparison Card
card_y0 = 930
card_h = 240
d.rounded_rectangle([120, card_y0, w - 120, card_y0 + card_h], radius=24, fill=(18, 24, 42, 240), outline=(42, 56, 88, 255), width=2)

d.text((160, card_y0 + 50), "Drop-Off Forensics", font=f_sans(30, True), fill=(240, 243, 246), anchor="lm")
d.text((w - 160, card_y0 + 50), "1.3M VIEWS", font=f_mono(26, True), fill=(52, 211, 153), anchor="rm")

d.line([(160, card_y0 + 95), (w - 160, card_y0 + 95)], fill=(32, 44, 70), width=2)

d.text((160, card_y0 + 150), "Weak Hook Drop: -81%", font=f_mono(22, False), fill=(255, 107, 107), anchor="lm")
d.text((160, card_y0 + 195), "Tested Fix: +84% Retention", font=f_mono(22, True), fill=(52, 211, 153), anchor="lm")

# CTA pill in 1:1 zone
d.rounded_rectangle([w // 2 - 270, 1280, w // 2 + 270, 1360], radius=40, fill=(217, 119, 87, 255))
d.text((w // 2, 1320), 'COMMENT "GROW" FOR FREE SCRIPT', font=f_sans(24, True), fill=(255, 255, 255), anchor="mm")

# Brand watermark at bottom
d.text((w // 2, 1720), "@shyam.decode", font=f_mono(26, True), fill=(120, 140, 170), anchor="mm")

im.convert("RGB").save(out_path, quality=95)
print(f"Cover generated at: {out_path}")
