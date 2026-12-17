"""
Generate a cohesive, professional 3:4 (1080x1440) Instagram Reels Cover Pack
for @shyam.decode following:
- SHYAM_WARM_RED_EDITORIAL_V2 + Kallaway Obsidian/Alabaster/Red Grid Rhythm
- thumbnail-design CLICK framework (1 focal point, 0-4 bold words, high contrast)
"""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT_DIR = Path(r"D:\AI Reel\brand\shyam_decode_editorial_v2\ig_cover_pack")
OUT_DIR.mkdir(parents=True, exist_ok=True)
ARTIFACT_DIR = Path(r"C:\Users\SHYAM MOHAN\.gemini\antigravity\brain\6a5f7f7e-e207-4e24-97f1-c9f210429af7")

W, H = 1080, 1440  # Exact 3:4 Instagram Profile Grid ratio

# Fonts (Windows)
FONT_BLACK = r"C:\Windows\Fonts\ariblk.ttf"
FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_REG = r"C:\Windows\Fonts\segoeui.ttf"

def load_font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()

THEMES = {
    "obsidian": {
        "bg": (14, 17, 23),
        "glow": (245, 184, 46),
        "card": (22, 27, 36),
        "card_border": (55, 65, 81),
        "eyebrow_bg": (34, 28, 18),
        "eyebrow_border": (245, 184, 46),
        "eyebrow_fg": (245, 184, 46),
        "title_fg": (248, 245, 238),
        "accent_fg": (245, 184, 46),
        "sub_fg": (180, 186, 198),
        "pill_bg": (174, 8, 5),
        "pill_fg": (255, 250, 240),
    },
    "cream": {
        "bg": (236, 215, 148),
        "glow": (248, 235, 192),
        "card": (248, 238, 206),
        "card_border": (174, 8, 5),
        "eyebrow_bg": (174, 8, 5),
        "eyebrow_border": (174, 8, 5),
        "eyebrow_fg": (248, 238, 206),
        "title_fg": (36, 8, 6),
        "accent_fg": (174, 8, 5),
        "sub_fg": (78, 42, 34),
        "pill_bg": (36, 8, 6),
        "pill_fg": (245, 184, 46),
    },
    "red": {
        "bg": (162, 8, 5),
        "glow": (220, 45, 30),
        "card": (122, 6, 4),
        "card_border": (245, 184, 46),
        "eyebrow_bg": (36, 8, 6),
        "eyebrow_border": (245, 184, 46),
        "eyebrow_fg": (245, 184, 46),
        "title_fg": (255, 248, 232),
        "accent_fg": (245, 184, 46),
        "sub_fg": (240, 215, 195),
        "pill_bg": (248, 238, 206),
        "pill_fg": (36, 8, 6),
    },
}

COVERS = [
    {
        "slug": "01_ep018_workflow",
        "reel_id": "EP018 (Scheduled 12:45 PM)",
        "theme": "obsidian",
        "eyebrow": "1 AI WORKFLOW",
        "line1": "2 PAGES.",
        "line2": "0 MANUAL UPLOADS.",
        "hero_big": "1 SYSTEM",
        "hero_sub": "Script • Voice • 9:16 • Auto-Post",
        "keyword": "WORKFLOW",
    },
    {
        "slug": "02_ep017_claude_free",
        "reel_id": "DgLfXvUAX6T",
        "theme": "red",
        "eyebrow": "60 SEC TRICK",
        "line1": "ALL CLAUDE",
        "line2": "MODELS FREE.",
        "hero_big": "Rs 0",
        "hero_sub": "Opus • Sonnet • Haiku • Fable",
        "keyword": "CLAUDE",
    },
    {
        "slug": "03_ep016_youtube_team",
        "reel_id": "DgH9NCogNuH",
        "theme": "cream",
        "eyebrow": "OPEN SOURCE",
        "line1": "11 SKILLS.",
        "line2": "1 AI TEAM.",
        "hero_big": "11x",
        "hero_sub": "Hooks • Titles • Shorts • Planner",
        "keyword": "YOUTUBE",
    },
    {
        "slug": "04_ep013_photo_to_ad",
        "reel_id": "DgHjfyQg-5k",
        "theme": "cream",
        "eyebrow": "ZERO SHOOT",
        "line1": "1 PHOTO TO",
        "line2": "STUDIO AD.",
        "hero_big": "Rs 0",
        "hero_sub": "Instead of Rs 50,000 Studio Shoot",
        "keyword": "VIDEO",
    },
    {
        "slug": "05_ep011_gemini_task",
        "reel_id": "DgE347iAY2v",
        "theme": "obsidian",
        "eyebrow": "ZERO CODE AI",
        "line1": "EMAIL TO",
        "line2": "CALENDAR.",
        "hero_big": "AUTO",
        "hero_sub": "Gmail + Gemini Workspace Sync",
        "keyword": "TASK",
    },
    {
        "slug": "06_ep010_genie4_3d",
        "reel_id": "DgDmWW1gb3v",
        "theme": "red",
        "eyebrow": "GOOGLE DEEPMIND",
        "line1": "1 PHOTO TO",
        "line2": "3D WORLD.",
        "hero_big": "GENIE 4",
        "hero_sub": "Playable 3D Inside Your Browser",
        "keyword": "APP",
    },
    {
        "slug": "07_ep009_antigravity_phone",
        "reel_id": "DgDM9yLCeQs",
        "theme": "obsidian",
        "eyebrow": "ZERO PC NEEDED",
        "line1": "AI AGENT",
        "line2": "ON PHONE.",
        "hero_big": "350 MB",
        "hero_sub": "Claude Code + Gemini CLI Mobile",
        "keyword": "PHONE",
    },
    {
        "slug": "08_ep007_viral_docs",
        "reel_id": "Df_aYi3AB7X",
        "theme": "cream",
        "eyebrow": "AI DOCUMENTARY",
        "line1": "CINEMATIC",
        "line2": "HISTORY AI.",
        "hero_big": "100%",
        "hero_sub": "Local Voice + Consistent Frames",
        "keyword": "HISTORY",
    },
    {
        "slug": "09_ep005_stream_32_clips",
        "reel_id": "Df-p6dOgp2K",
        "theme": "red",
        "eyebrow": "PINNED PIPELINE",
        "line1": "2HR STREAM",
        "line2": "TO 32 CLIPS.",
        "hero_big": "32 CLIPS",
        "hero_sub": "WhisperX + Video-Use + Claude",
        "keyword": "EDIT",
    },
]


def draw_centered_text(draw, text, y, font, fill):
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    draw.text(((W - tw) // 2, y), text, font=font, fill=fill)
    return bbox[3] - bbox[1]


def render_cover(cfg):
    t = THEMES[cfg["theme"]]
    img = Image.new("RGB", (W, H), t["bg"])

    # Subtle radial glow behind hero card
    glow_layer = Image.new("RGB", (W, H), t["bg"])
    gd = ImageDraw.Draw(glow_layer)
    gd.ellipse((140, 340, 940, 1140), fill=t["glow"])
    glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(140))
    img = Image.blend(img, glow_layer, 0.22)

    draw = ImageDraw.Draw(img)

    f_eye = load_font(FONT_BOLD, 34)
    f_h1 = load_font(FONT_BLACK, 88)
    f_big = load_font(FONT_BLACK, 164)
    f_sub = load_font(FONT_BOLD, 36)
    f_pill = load_font(FONT_BLACK, 38)
    f_foot = load_font(FONT_BOLD, 28)

    # 1. Eyebrow pill (safe Y=130)
    eye_txt = cfg["eyebrow"]
    eb = draw.textbbox((0, 0), eye_txt, font=f_eye)
    ew, eh = eb[2] - eb[0], eb[3] - eb[1]
    px, py = 36, 16
    ex0 = (W - (ew + px * 2)) // 2
    ey0 = 130
    draw.rounded_rectangle(
        (ex0, ey0, ex0 + ew + px * 2, ey0 + eh + py * 2),
        radius=36,
        fill=t["eyebrow_bg"],
        outline=t["eyebrow_border"],
        width=3,
    )
    draw.text((ex0 + px, ey0 + py - 4), eye_txt, font=f_eye, fill=t["eyebrow_fg"])

    # 2. Bold 2-line Headline (safe Y=245..470, auto-fit within 940px)
    def draw_fitted_line(text, y, fill):
        sz = 88
        f = load_font(FONT_BLACK, sz)
        while draw.textbbox((0, 0), text, font=f)[2] > (W - 140) and sz > 56:
            sz -= 4
            f = load_font(FONT_BLACK, sz)
        draw_centered_text(draw, text, y, f, fill)

    draw_fitted_line(cfg["line1"], 245, t["title_fg"])
    draw_fitted_line(cfg["line2"], 350, t["accent_fg"])

    # 3. Single Focal Hero Card (Y=520..1080)
    cx0, cy0, cx1, cy1 = 96, 520, W - 96, 1080
    draw.rounded_rectangle(
        (cx0, cy0, cx1, cy1),
        radius=36,
        fill=t["card"],
        outline=t["card_border"],
        width=4,
    )

    # Big hero metric / focal text
    big_txt = cfg["hero_big"]
    # Auto-scale down if very wide
    big_size = 164
    f_big_cur = load_font(FONT_BLACK, big_size)
    while draw.textbbox((0, 0), big_txt, font=f_big_cur)[2] > (cx1 - cx0 - 80) and big_size > 84:
        big_size -= 10
        f_big_cur = load_font(FONT_BLACK, big_size)
    bb = draw.textbbox((0, 0), big_txt, font=f_big_cur)
    bw, bh = bb[2] - bb[0], bb[3] - bb[1]
    draw.text(((W - bw) // 2, cy0 + 135), big_txt, font=f_big_cur, fill=t["accent_fg"])

    # Divider line inside card
    draw.line((cx0 + 110, cy0 + 365, cx1 - 110, cy0 + 365), fill=t["card_border"], width=3)

    # Sub-caption inside card
    draw_centered_text(draw, cfg["hero_sub"], cy0 + 410, f_sub, t["sub_fg"])

    # 4. Comment Keyword CTA Pill (Y=1150..1250)
    cta_txt = f'COMMENT "{cfg["keyword"]}"'
    cb = draw.textbbox((0, 0), cta_txt, font=f_pill)
    cw, ch = cb[2] - cb[0], cb[3] - cb[1]
    cpx, cpy = 52, 22
    rx0 = (W - (cw + cpx * 2)) // 2
    ry0 = 1148
    draw.rounded_rectangle(
        (rx0, ry0, rx0 + cw + cpx * 2, ry0 + ch + cpy * 2),
        radius=44,
        fill=t["pill_bg"],
        outline=t["card_border"],
        width=3,
    )
    draw.text((rx0 + cpx, ry0 + cpy - 4), cta_txt, font=f_pill, fill=t["pill_fg"])

    # 5. Subtle Footer (@shyam.decode) inside safe zone (Y=1315)
    draw_centered_text(draw, "@shyam.decode", 1315, f_foot, t["sub_fg"])

    out_path = OUT_DIR / f"{cfg['slug']}.png"
    img.save(out_path, "PNG")
    return out_path, img


def main():
    rendered = []
    for cfg in COVERS:
        p, im = render_cover(cfg)
        rendered.append((p, im))
        print(f"Generated {p.name}")

    # Build 3x3 Instagram Profile Grid Preview (showing 3:4 tiles cleanly spaced)
    tw, th = 360, 480
    gap = 12
    grid_w = tw * 3 + gap * 4
    grid_h = th * 3 + gap * 4 + 90
    grid = Image.new("RGB", (grid_w, grid_h), (255, 255, 255))
    gd = ImageDraw.Draw(grid)
    f_hdr = load_font(FONT_BOLD, 28)
    gd.text((gap + 8, 28), "@shyam.decode — Cohesive 3:4 Grid Preview (After Cover Update)", font=f_hdr, fill=(20, 20, 20))

    for idx, (_, im) in enumerate(rendered[:9]):
        r, c = divmod(idx, 3)
        tile = im.resize((tw, th), Image.Resampling.LANCZOS)
        grid.paste(tile, (gap + c * (tw + gap), 90 + gap + r * (th + gap)))

    grid_out = OUT_DIR / "ig_grid_preview_professional.png"
    art_out = ARTIFACT_DIR / "ig_grid_preview_professional.png"
    grid.save(grid_out, "PNG")
    grid.save(art_out, "PNG")
    print(f"Saved Grid Preview: {grid_out}")


if __name__ == "__main__":
    main()
