from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

STUDIO = Path(__file__).resolve().parents[1]
out_dir = STUDIO / "deliverables" / "full-reel-master" / "highlights"
out_dir.mkdir(parents=True, exist_ok=True)

def f_sans(sz, bold=True):
    p = "C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf"
    return ImageFont.truetype(p, sz)

def f_mono(sz, bold=True):
    p = "C:/Windows/Fonts/consolab.ttf" if bold else "C:/Windows/Fonts/consola.ttf"
    return ImageFont.truetype(p, sz)

items = [
    ("SETUP", ">_ CLI", (52, 211, 153)),
    ("AUDITS", "-81% FIX", (255, 107, 107)),
    ("MODELS", "744B MoE", (56, 189, 248)),
    ("FREE CODE", "{ } REPO", (251, 191, 36))
]

for label, sub, color in items:
    im = Image.new("RGB", (1080, 1080), (10, 15, 29))
    d = ImageDraw.Draw(im)
    
    # Outer ambient rings
    d.ellipse([140, 140, 940, 940], outline=(30, 41, 65), width=8)
    d.ellipse([160, 160, 920, 920], outline=color, width=6)
    
    # Central code icon marker
    d.text((540, 480), sub, font=f_mono(54, True), fill=color, anchor="mm")
    
    # Category label
    d.text((540, 600), label, font=f_sans(64, True), fill=(255, 255, 255), anchor="mm")
    
    slug = label.lower().replace(" ", "_")
    fpath = out_dir / f"highlight_{slug}.png"
    im.save(fpath, quality=95)
    print(f"Generated: {fpath.name}")
