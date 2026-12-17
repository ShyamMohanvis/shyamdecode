from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "ShyamDecoded_Episode001_Cover.png"


def font(size, bold=True):
    from PIL import ImageFont
    candidates = [
        r"C:\Windows\Fonts\arialbd.ttf",
        r"C:\Windows\Fonts\segoeui.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


image = Image.new("RGBA", (1080, 1920), (8, 16, 36, 255))
draw = ImageDraw.Draw(image)

cyan = (56, 228, 218, 255)
violet = (129, 92, 255, 255)
white = (238, 247, 255, 255)
blue = (74, 144, 226, 255)

# Depth grid and a directional question trail.
for i in range(18):
    y = 270 + i * i * 4
    alpha = 22 + i * 3
    draw.line((150, y, 930, y), fill=(74, 144, 226, alpha), width=2)
for x in range(120, 961, 120):
    draw.line((540, 1030, x, 1760), fill=(74, 144, 226, 25), width=2)

headline = "CHATGPT ANSWER"
subheadline = "KAISE BANATA HAI?"
draw.text((540, 410), headline, font=font(82), fill=white, anchor="ma")
draw.text((540, 520), subheadline, font=font(62), fill=cyan, anchor="ma")

# Giant question mark, reframed as the center of the token journey.
question = font(300)
draw.text((540, 730), "?", font=question, fill=cyan, anchor="mm")

# Enormous input block.
draw.rounded_rectangle((110, 870, 970, 1090), radius=42,
                       fill=(17, 35, 72, 255),
                       outline=cyan, width=8)
draw.text((540, 930), "INPUT", font=font(36), fill=(117, 238, 234, 255), anchor="mm")
draw.text((540, 1015), "CHATGPT?", font=font(72), fill=white, anchor="mm")

# Dominant token transformation and partially assembled response.
labels = ["AI", "JAWAB", "TOKENS"]
xs = [205, 540, 875]
colors = [cyan, violet, blue]
for i, (label, x) in enumerate(zip(labels, xs)):
    w = 300 if i == 1 else 250
    draw.rounded_rectangle((x-w//2, 1190, x+w//2, 1350),
                           radius=28, fill=(18, 45, 78, 255),
                           outline=colors[i], width=7)
    draw.text((x, 1270), label, font=font(54), fill=white, anchor="mm")
    if i < 2:
        draw.line((x+120, 1270, xs[i+1]-120, 1270),
                  fill=cyan, width=7)

# Partial response assembly, not an explanatory paragraph.
draw.rounded_rectangle((180, 1450, 900, 1690), radius=36,
                       fill=(244, 248, 255, 255),
                       outline=cyan, width=7)
draw.text((540, 1515), "AI", font=font(58), fill=(31, 61, 98, 255), anchor="mm")
draw.line((260, 1600, 820, 1600), fill=(110, 157, 194, 255), width=18)
draw.rounded_rectangle((540, 1600, 820, 1640), radius=8,
                       fill=cyan, outline=cyan)

draw.rounded_rectangle((360, 1370, 720, 1434), radius=28,
                       fill=(8, 16, 36, 230), outline=cyan, width=3)
draw.text((540, 1402), "@shyam.decode", font=font(34),
          fill=white, anchor="mm")

image.convert("RGB").save(OUT, quality=94)


def main():
    print(OUT)


if __name__ == "__main__":
    main()
