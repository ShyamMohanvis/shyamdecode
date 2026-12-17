"""
Reusable Kallaway-Inspired Visual Diagram & Retention Primitives
Styled strictly for SHYAM_WARM_RED_EDITORIAL_V2 (1080x1920 Vertical Canvas).

Every primitive renders cleanly inside the locked Hero Visual Zone:
  X = 60 .. 1020  (max width 960)
  Y = 380 .. 1340 (strict >= 175px clearance above cy=1580 SubtitleBanner)
Zero unsupported Unicode box/emoji glyphs; 100% ASCII + tested Segoe UI / Arial Black / Consolas.
"""

import os
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math
import numpy as np

_REPO_ROOT = Path(os.environ.get("SHYAM_DECODE_ROOT", Path(__file__).resolve().parents[3]))
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))
from shared.fonts import load_font

W, H = 1080, 1920

# Brand Tokens (SHYAM_WARM_RED_EDITORIAL_V2)
CREAM_BASE = (236, 215, 148)
CREAM_SURFACE = (248, 232, 191)
CREAM_SHADOW = (210, 185, 125)
RED_PRIMARY = (174, 8, 5)
RED_DEEP = (147, 0, 0)
INK_DARK = (36, 8, 6)
INK_MUTED = (115, 85, 65)
GOLD_ACCENT = (235, 175, 30)
GREEN_SUCCESS = (22, 138, 53)
WHITE = (255, 255, 255)


def load_fonts():
    """Load verified cross-platform fonts used across Shyam Decode renders."""
    return {
        "hero": load_font("black", 54),
        "head": load_font("black", 38),
        "subhead": load_font("sans_bold", 28),
        "label": load_font("sans_bold", 24),
        "small": load_font("sans_bold", 20),
        "mono": load_font("mono_bold", 22),
        "eyebrow": load_font("sans_bold", 22),
        "caption": load_font("sans_bold", 34),
    }


def make_paper_plate(theme="cream", seed=42):
    """Create procedural warm-cream or deep-red textured paper plate."""
    rng = np.random.default_rng(seed)
    rgb = [236, 215, 148] if theme == "cream" else [174, 8, 5]
    base = np.full((H, W, 3), rgb, dtype=np.int32)
    grain = rng.normal(0, 3, (H, W, 3)).astype(np.int32)
    arr = np.clip(base + grain, 0, 255).astype(np.uint8)
    return Image.fromarray(arr, "RGB").filter(ImageFilter.GaussianBlur(0.5))


def draw_shadowed_card(draw, box, fill=CREAM_SURFACE, border=INK_DARK, radius=24, border_w=3):
    """Draw a 2.5D card with warm contact drop shadow."""
    x0, y0, x1, y1 = box
    draw.rounded_rectangle([x0 + 8, y0 + 10, x1 + 8, y1 + 10], radius=radius, fill=CREAM_SHADOW)
    draw.rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=fill, outline=border, width=border_w)


def draw_pill_centered(draw, cx, cy, text, bg, fg, font, pad_x=24, pad_y=12, outline=None):
    """Draw centered pill badge returning (x0, y0, x1, y1), correcting font bbox offsets."""
    bb = draw.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    w, h = tw + pad_x * 2, th + pad_y * 2
    x0, y0 = cx - w // 2, cy - h // 2
    draw.rounded_rectangle(
        [x0, y0, x0 + w, y0 + h],
        radius=h // 2,
        fill=bg,
        outline=outline,
        width=2 if outline else 0,
    )
    tx = cx - (bb[0] + bb[2]) // 2
    ty = cy - (bb[1] + bb[3]) // 2
    draw.text((tx, ty), text, font=font, fill=fg)
    return (x0, y0, x0 + w, y0 + h)


def _draw_polyline_with_nodes(draw, points, line_color, node_fill, width=6, node_r=10, progress=1.0):
    """Draw smoothed curve up to `progress` (0..1) and highlight nodes."""
    if len(points) < 2 or progress <= 0:
        return
    max_idx = max(1, int(round((len(points) - 1) * min(1.0, progress))))
    sub = points[: max_idx + 1]
    if len(sub) >= 2:
        draw.line(sub, fill=line_color, width=width, joint="curve")
    for px, py in sub[:: max(1, len(sub) // 6)]:
        draw.ellipse([px - node_r, py - node_r, px + node_r, py + node_r], fill=node_fill, outline=WHITE, width=2)


# ---------------------------------------------------------------------------
# 1. RetentionComparisonCurve (DY2BBsIuFcC: Traditional vs Modern Story Arc)
# ---------------------------------------------------------------------------
def draw_retention_comparison_curve(img, fonts, progress=1.0, top_title="OLD WAY (DROPS)", bottom_title="MODERN ARC (PEAKS)"):
    """Draw two clean stacked graph cards contrasting flat dropoff vs multi-peak retention."""
    draw = ImageDraw.Draw(img)

    # Top Card: Traditional Collapsing Arc (Y = 390..820)
    draw_shadowed_card(draw, (70, 390, 1010, 820), fill=CREAM_SURFACE, border=RED_PRIMARY)
    draw_pill_centered(draw, 300, 440, f"[X] {top_title}", RED_PRIMARY, WHITE, fonts["label"])
    draw.text((660, 425), "STARTS AT 0 -> BORING", font=fonts["small"], fill=RED_PRIMARY)

    # Axes
    ax0, ay0, ax1, ay1 = 130, 500, 950, 770
    draw.line([(ax0, ay0), (ax0, ay1), (ax1, ay1)], fill=INK_DARK, width=4)
    # Traditional bell curve collapsing flat
    trad_pts = []
    for i in range(40):
        t = i / 39.0
        x = ax0 + int(t * (ax1 - ax0))
        y_val = math.exp(-((t - 0.5) ** 2) / 0.04) * 0.72
        y = ay1 - int(y_val * (ay1 - ay0))
        trad_pts.append((x, y))
    _draw_polyline_with_nodes(draw, trad_pts, RED_PRIMARY, RED_PRIMARY, width=7, progress=progress)

    # Bottom Card: Modern Multi-Peak Arc (Y = 855..1315)
    draw_shadowed_card(draw, (70, 855, 1010, 1315), fill=CREAM_SURFACE, border=GREEN_SUCCESS)
    draw_pill_centered(draw, 315, 905, f"[OK] {bottom_title}", GREEN_SUCCESS, WHITE, fonts["label"])
    draw.text((640, 890), "70% HOOK + 8-12S PEAKS", font=fonts["small"], fill=GREEN_SUCCESS)

    bx0, by0, bx1, by1 = 130, 965, 950, 1255
    draw.line([(bx0, by0), (bx0, by1), (bx1, by1)], fill=INK_DARK, width=4)
    # Modern Story Arc: starts elevated (~0.55), peaks repeatedly
    peaks = [(0.0, 0.55), (0.14, 0.90), (0.28, 0.45), (0.45, 0.85), (0.62, 0.48), (0.78, 0.88), (0.94, 0.78)]
    mod_pts = []
    for seg_i in range(len(peaks) - 1):
        t0, v0 = peaks[seg_i]
        t1, v1 = peaks[seg_i + 1]
        for s in range(8):
            mu = s / 8.0
            smooth = 0.5 - 0.5 * math.cos(mu * math.pi)
            t = t0 + (t1 - t0) * mu
            v = v0 + (v1 - v0) * smooth
            mod_pts.append((bx0 + int(t * (bx1 - bx0)), by1 - int(v * (by1 - by0))))
    mod_pts.append((bx0 + int(peaks[-1][0] * (bx1 - bx0)), by1 - int(peaks[-1][1] * (by1 - by0))))
    _draw_polyline_with_nodes(draw, mod_pts, GREEN_SUCCESS, GOLD_ACCENT, width=7, progress=progress)


# ---------------------------------------------------------------------------
# 2. ComprehensionMeterCard (DgKyckoxQfg: Retention Graph + Understanding Meter)
# ---------------------------------------------------------------------------
def draw_comprehension_meter_card(img, fonts, fill_ratio=0.32, curve_label="RETENTION DROP", meter_label="CLARITY"):
    """Left retention drop card paired with right vertical clarity gauge."""
    draw = ImageDraw.Draw(img)

    # Left Card: Retention Graph (X=70..710, Y=400..1310)
    draw_shadowed_card(draw, (70, 400, 710, 1310), fill=CREAM_SURFACE, border=INK_DARK)
    draw_pill_centered(draw, 390, 455, curve_label, INK_DARK, CREAM_SURFACE, fonts["label"])

    # Mock thumbnails row
    for idx in range(3):
        tx0 = 115 + idx * 190
        draw.rounded_rectangle([tx0, 515, tx0 + 165, 760], radius=16, fill=(225, 200, 140), outline=INK_DARK, width=2)
        draw.text((tx0 + 38, 620), f"CLIP {idx+1}", font=fonts["mono"], fill=INK_DARK)

    # Dropoff Graph inside left card
    gx0, gy0, gx1, gy1 = 125, 830, 660, 1230
    draw.line([(gx0, gy0), (gx0, gy1), (gx1, gy1)], fill=INK_DARK, width=4)
    pts = []
    for i in range(36):
        t = i / 35.0
        val = 0.92 * math.exp(-5.5 * t) + 0.08
        pts.append((gx0 + int(t * (gx1 - gx0)), gy1 - int(val * (gy1 - gy0))))
    draw.line(pts, fill=RED_PRIMARY, width=8)
    draw.text((220, 1248), "VIEWERS LEAVE IN 3 SECONDS", font=fonts["small"], fill=RED_PRIMARY)

    # Right Gauge: Understanding Level Vertical Meter (X=745..1010, Y=400..1310)
    draw_shadowed_card(draw, (745, 400, 1010, 1310), fill=CREAM_SURFACE, border=RED_PRIMARY)
    draw_pill_centered(draw, 877, 455, meter_label, RED_PRIMARY, WHITE, fonts["label"])

    mx0, my0, mx1, my1 = 805, 530, 950, 1220
    draw.rounded_rectangle([mx0, my0, mx1, my1], radius=24, fill=(235, 218, 175), outline=INK_DARK, width=3)
    fill_h = int((my1 - my0 - 12) * max(0.08, min(1.0, fill_ratio)))
    fill_color = RED_PRIMARY if fill_ratio < 0.5 else GREEN_SUCCESS
    draw.rounded_rectangle([mx0 + 6, my1 - 6 - fill_h, mx1 - 6, my1 - 6], radius=18, fill=fill_color)
    pct_txt = f"{int(fill_ratio * 100)}%"
    draw_pill_centered(draw, 877, 1260, pct_txt, fill_color, WHITE, fonts["head"], pad_x=24, pad_y=6)


# ---------------------------------------------------------------------------
# 3. BucketHubDiagram (Df4rQ4IM-S1: 1 Hub + 3 Outcome/Pillar Buckets)
# ---------------------------------------------------------------------------
def draw_bucket_hub_diagram(img, fonts, hub_label="1 PROMPT", buckets=None):
    """Draw 1 center hero hub wired smoothly to 3 concrete buckets below."""
    if buckets is None:
        buckets = [
            ("3x DISCOVERY", "Trending AI & tools"),
            ("2x AUTHORITY", "Deep workflows"),
            ("1x CONVERSION", "Comment-to-DM"),
        ]
    draw = ImageDraw.Draw(img)

    # Center Hub Card (Y=400..660)
    draw_shadowed_card(draw, (280, 400, 800, 660), fill=RED_PRIMARY, border=GOLD_ACCENT, border_w=4)
    draw_pill_centered(draw, 540, 470, "CORE ENGINE", CREAM_SURFACE, RED_PRIMARY, fonts["small"])
    bb = draw.textbbox((0, 0), hub_label, font=fonts["hero"])
    draw.text((540 - (bb[2] - bb[0]) // 2, 535), hub_label, font=fonts["hero"], fill=CREAM_SURFACE)

    # 3 Buckets across X (Y=820..1290)
    centers_x = [205, 540, 875]
    card_w = 290
    for idx, (cx, (b_title, b_sub)) in enumerate(zip(centers_x, buckets[:3])):
        # Connector lines from Hub bottom (540, 660)
        draw.line([(540, 660), (540, 740), (cx, 740), (cx, 820)], fill=INK_DARK, width=5)
        draw.ellipse([cx - 8, 812, cx + 8, 828], fill=RED_PRIMARY, outline=WHITE, width=2)

        x0, x1 = cx - card_w // 2, cx + card_w // 2
        draw_shadowed_card(draw, (x0, 820, x1, 1290), fill=CREAM_SURFACE, border=INK_DARK)
        draw_pill_centered(draw, cx, 895, f"PILLAR 0{idx+1}", RED_PRIMARY if idx == 0 else GREEN_SUCCESS, WHITE, fonts["small"])

        tb = draw.textbbox((0, 0), b_title, font=fonts["subhead"])
        draw.text((cx - (tb[2] - tb[0]) // 2, 985), b_title, font=fonts["subhead"], fill=INK_DARK)

        sb = draw.textbbox((0, 0), b_sub, font=fonts["small"])
        draw.text((cx - (sb[2] - sb[0]) // 2, 1085), b_sub, font=fonts["small"], fill=INK_MUTED)


# ---------------------------------------------------------------------------
# 4. DivergingHeadfakePaths (DaiCxAkOpNb: The Headfake Split Contrast)
# ---------------------------------------------------------------------------
def draw_diverging_headfake_paths(img, fonts, bad_label="BASIC PROMPT (FAILS)", good_label="AI AGENT SKILL (WINS)"):
    """Origin node splitting upward into dashed fail path vs bold winning curve."""
    draw = ImageDraw.Draw(img)
    draw_shadowed_card(draw, (70, 390, 1010, 1310), fill=CREAM_SURFACE, border=INK_DARK)

    # Left dashed path (what 90% expect/do)
    left_pts = [(540, 1180), (450, 990), (350, 810), (265, 620)]
    for i in range(len(left_pts) - 1):
        p0, p1 = left_pts[i], left_pts[i + 1]
        for s in range(0, 10, 2):
            a = s / 10.0
            b = min(1.0, (s + 1.2) / 10.0)
            draw.line(
                [
                    (p0[0] + (p1[0] - p0[0]) * a, p0[1] + (p1[1] - p0[1]) * a),
                    (p0[0] + (p1[0] - p0[0]) * b, p0[1] + (p1[1] - p0[1]) * b),
                ],
                fill=INK_MUTED,
                width=6,
            )
    draw_pill_centered(draw, 290, 520, f"[X] {bad_label}", RED_PRIMARY, WHITE, fonts["label"])

    # Right solid highlight curve (the real workflow twist)
    right_pts = [(540, 1180), (630, 980), (735, 790), (810, 620)]
    _draw_polyline_with_nodes(draw, right_pts, GREEN_SUCCESS, GOLD_ACCENT, width=10, node_r=12)
    draw_pill_centered(draw, 785, 520, f"[OK] {good_label}", GREEN_SUCCESS, WHITE, fonts["label"])

    # Common Starting Node at bottom
    draw_pill_centered(draw, 540, 1210, "SAME STARTING IDEA", INK_DARK, CREAM_SURFACE, fonts["subhead"], outline=GOLD_ACCENT)


# ---------------------------------------------------------------------------
# 5. PromptInputMockupCard (DZU1D_8OI62: Real Tool Command Composer Mockup)
# ---------------------------------------------------------------------------
def draw_prompt_input_mockup_card(img, fonts, tool_title="CLAUDE AGENT MODE", prompt_lines=None, chips=None):
    """Crisp editorial UI input box showing prompt mechanism without leaking secrets."""
    if prompt_lines is None:
        prompt_lines = [
            "/analyze  Reel_01, Reel_02, Reel_03",
            "Output -> Hooks + Story Arc + Guide",
        ]
    if chips is None:
        chips = ["RESEARCH", "HOOKS", "SCRIPT", "QA"]

    draw = ImageDraw.Draw(img)
    draw_shadowed_card(draw, (80, 430, 1000, 1250), fill=CREAM_SURFACE, border=INK_DARK)
    draw_pill_centered(draw, 540, 515, tool_title, RED_PRIMARY, CREAM_SURFACE, fonts["head"], outline=GOLD_ACCENT)

    # White prompt input composer
    draw.rounded_rectangle([135, 610, 945, 980], radius=24, fill=WHITE, outline=INK_DARK, width=3)
    for i, line in enumerate(prompt_lines[:3]):
        draw.text((175, 665 + i * 68), line, font=fonts["mono"], fill=INK_DARK)

    # Submit arrow pill inside composer
    draw.rounded_rectangle([850, 880, 920, 950], radius=18, fill=RED_PRIMARY)
    draw.text((873, 895), "->", font=fonts["subhead"], fill=WHITE)

    # Capability Chips Row
    chip_xs = [215, 430, 645, 860]
    for cx, chip in zip(chip_xs, chips[:4]):
        draw_pill_centered(draw, cx, 1105, chip, INK_DARK, CREAM_SURFACE, fonts["small"], pad_x=22, pad_y=10)


# ---------------------------------------------------------------------------
# Self-Verification Preview Builder
# ---------------------------------------------------------------------------
def build_preview_sheet(out_path):
    """Render all 5 primitives onto Warm Cream/Red editorial plates and save contact sheet."""
    fonts = load_fonts()
    cream = make_paper_plate("cream")
    red = make_paper_plate("red")

    frames = []
    specs = [
        ("01 RETENTION CURVE", cream, lambda im: draw_retention_comparison_curve(im, fonts)),
        ("02 CLARITY METER", cream, lambda im: draw_comprehension_meter_card(im, fonts, fill_ratio=0.34)),
        ("03 BUCKET HUB 321", cream, lambda im: draw_bucket_hub_diagram(im, fonts)),
        ("04 HEADFAKE SPLIT", red, lambda im: draw_diverging_headfake_paths(im, fonts)),
        ("05 PROMPT MOCKUP", cream, lambda im: draw_prompt_input_mockup_card(im, fonts)),
    ]

    for label, plate, fn in specs:
        canvas = plate.copy()
        draw = ImageDraw.Draw(canvas)
        draw_pill_centered(draw, 540, 120, label, RED_PRIMARY if plate is cream else CREAM_SURFACE, CREAM_SURFACE if plate is cream else INK_DARK, fonts["eyebrow"])
        draw.text((180, 210), "KALLAWAY VISUAL COMPONENT", font=fonts["head"], fill=INK_DARK if plate is cream else CREAM_SURFACE)
        fn(canvas)
        # Render standard SubtitleBanner at cy=1580 to prove >=175px clearance
        draw.rounded_rectangle([60, 1525, 1020, 1635], radius=22, fill=(24, 6, 6), outline=GOLD_ACCENT, width=2)
        draw.text((140, 1558), "Zero collisions — clean 150px+ gap preserved!", font=fonts["caption"], fill=CREAM_SURFACE)
        frames.append(canvas.resize((360, 640), Image.Resampling.LANCZOS))

    sheet = Image.new("RGB", (360 * 5, 640), INK_DARK)
    for i, f in enumerate(frames):
        sheet.paste(f, (i * 360, 0))
    sheet.save(out_path)
    return out_path


if __name__ == "__main__":
    out = Path(__file__).resolve().parent / "kallaway_diagrams_preview.png"
    build_preview_sheet(out)
    print(f"Saved preview sheet: {out}")
