import math
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import sys
ROOT = Path(__file__).resolve().parents[2]
_REPO_ROOT = Path(__file__).resolve().parents[3]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))
from shared.fonts import resolve_font_path

W, H = 1080, 1920
FONT = resolve_font_path("sans") or "DejaVuSans.ttf"
FONT_BOLD = resolve_font_path("sans_bold") or "DejaVuSans-Bold.ttf"
_fonts = {}

COLORS = {
    "night": "#080F23", "navy": "#111D38", "cyan": "#35E9DD",
    "blue": "#6E7BFF", "violet": "#875BFF", "white": "#F8FAFF",
    "muted": "#AEB8D0", "gold": "#F4C861", "coral": "#FF5868",
    "ink": "#14203A", "mint": "#B7FFF7", "paper": "#F5F7FF",
}


def rgb(color):
    color = color.lstrip("#")
    return tuple(int(color[i:i + 2], 16) for i in (0, 2, 4))


def font(size, bold=True):
    size = max(10, int(size))
    key = (size, bold)
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(FONT_BOLD if bold else FONT, size)
    return _fonts[key]


def ease_out(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def ease_in_out(t):
    t = max(0.0, min(1.0, t))
    return 0.5 - 0.5 * math.cos(math.pi * t)


def lerp(a, b, t):
    return a + (b - a) * t


@lru_cache(maxsize=24)
def gradient(top, bottom, glow_color, glow_x, glow_y):
    c0, c1, cg = map(lambda x: np.array(rgb(x), dtype=np.float32), (top, bottom, glow_color))
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    base = c0[None, None, :] * (1 - y) + c1[None, None, :] * y
    xs = np.arange(W, dtype=np.float32)[None, :]
    ys = np.arange(H, dtype=np.float32)[:, None]
    r2 = ((xs - glow_x) ** 2 + (ys - glow_y) ** 2) / (520.0 ** 2)
    intensity = np.exp(-r2 * 1.8)[:, :, None] * 0.20
    pixels = np.clip(base + (cg[None, None, :] - base) * intensity, 0, 255).astype(np.uint8)
    return Image.fromarray(pixels, "RGB")


def backdrop(kind):
    palette = {
        "night": (COLORS["night"], "#11182E", COLORS["blue"], 820, 540),
        "paper": ("#F8FAFF", "#DDFBF8", COLORS["cyan"], 250, 500),
        "violet": ("#1B1040", "#44256A", COLORS["violet"], 860, 680),
        "model": ("#081B2E", "#123D59", COLORS["cyan"], 500, 300),
        "gold": ("#261C35", "#583B4C", COLORS["gold"], 760, 420),
        "answer": ("#F9FCFF", "#DAF9F4", COLORS["blue"], 750, 520),
        "warning": ("#240E20", "#721C3D", COLORS["coral"], 540, 800),
        "verify": ("#EAF4FF", "#F8FBFF", COLORS["cyan"], 270, 700),
        "final": (COLORS["night"], "#162044", COLORS["violet"], 540, 620),
    }
    return gradient(*palette[kind]).copy()


class Camera:
    def __init__(self, x=0, y=0, z=0, yaw=0, pitch=0, focal=1500):
        self.x, self.y, self.z = x, y, z
        self.yaw, self.pitch, self.focal = yaw, pitch, focal

    def project(self, x, y, z=0):
        x -= W / 2 + self.x
        y -= H / 2 + self.y
        z -= self.z
        cy, sy = math.cos(self.yaw), math.sin(self.yaw)
        x, z = x * cy - z * sy, x * sy + z * cy
        cp, sp = math.cos(self.pitch), math.sin(self.pitch)
        y, z = y * cp - z * sp, y * sp + z * cp
        scale = self.focal / max(200, self.focal + z)
        return W / 2 + x * scale, H / 2 + y * scale, scale


def title(draw, value, y=250, size=84, color=None, anchor="mm"):
    draw.text((W / 2, y), value, font=font(size), fill=rgb(color or COLORS["white"]),
              anchor=anchor, stroke_width=0)


def multiline(draw, value, center, size=72, color=None, line_gap=10, align="center"):
    f = font(size)
    lines = value.split("\n")
    heights = [draw.textbbox((0, 0), line, font=f)[3] for line in lines]
    total = sum(heights) + line_gap * (len(lines) - 1)
    y = center[1] - total / 2
    for line, height in zip(lines, heights):
        draw.text((center[0], y), line, font=f, fill=rgb(color or COLORS["white"]),
                  anchor="ma" if align == "center" else "la")
        y += height + line_gap


def rounded(draw, box, fill, outline=None, radius=28, width=3):
    draw.rounded_rectangle(box, radius=radius, fill=fill,
                           outline=outline, width=width if outline else 1)


def glow_line(image, points, color, width=8, blur=25):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    draw.line(points, fill=(*rgb(color), 170), width=width * 4, joint="curve")
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    image.alpha_composite(layer) if image.mode == "RGBA" else None
    draw_main = ImageDraw.Draw(image)
    draw_main.line(points, fill=rgb(color), width=width, joint="curve")


def cubic(p0, p1, p2, p3, t):
    u = 1 - t
    return (
        u**3*p0[0] + 3*u*u*t*p1[0] + 3*u*t*t*p2[0] + t**3*p3[0],
        u**3*p0[1] + 3*u*u*t*p1[1] + 3*u*t*t*p2[1] + t**3*p3[1],
    )


def cubic_path(p0, p1, p2, p3, steps=48):
    return [cubic(p0, p1, p2, p3, i / (steps - 1)) for i in range(steps)]


def project_card(draw, camera, center, size, depth, label=None, fill=None,
                 edge=None, text_color=None, yaw=0.0, pitch=0.0, text_size=54):
    cx, cy = center
    w, h = size
    cyaw, syaw = math.cos(yaw), math.sin(yaw)
    cp, sp = math.cos(pitch), math.sin(pitch)
    corners = []
    for x, y in [(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)]:
        rx = x * cyaw
        rz = -x * syaw
        ry = y * cp - rz * sp
        rz = y * sp + rz * cp
        px, py, _ = camera.project(cx + rx, cy + ry, depth + rz)
        corners.append((int(px), int(py)))
    draw.polygon(corners, fill=fill or rgb(COLORS["navy"]))
    if edge:
        draw.line(corners + [corners[0]], fill=rgb(edge), width=5, joint="curve")
    if label:
        px, py, scale = camera.project(cx, cy, depth)
        size_px = int(text_size * scale)
        draw.text((px, py), label, font=font(size_px), fill=rgb(text_color or COLORS["white"]),
                  anchor="mm")
    return corners


def token(draw, camera, x, y, z, label, size=(280, 150), accent=None,
          yaw=0.0, pitch=0.0, text_size=62):
    accent = accent or COLORS["violet"]
    return project_card(draw, camera, (x, y), size, z, label,
                        fill=rgb(COLORS["navy"]), edge=accent,
                        text_color=COLORS["white"], yaw=yaw, pitch=pitch,
                        text_size=text_size)


def caption(draw, value):
    words = value.split()
    if not words:
        return
    if len(words) > 6:
        value = " ".join(words[:6])
    f = font(58)
    box = draw.textbbox((0, 0), value, font=f, anchor="mm")
    w = min(960, box[2] - box[0] + 64)
    rounded(draw, (W/2-w/2, 1595, W/2+w/2, 1705), (*rgb(COLORS["night"]), 228),
            COLORS["cyan"], 28, 3)
    draw.text((W/2, 1650), value, font=f, fill=rgb(COLORS["white"]), anchor="mm")


def arrow(draw, points, color, width=8, head=28):
    draw.line(points, fill=rgb(color), width=width, joint="curve")
    if len(points) > 1:
        x, y = points[-1]
        px, py = points[-2]
        a = math.atan2(y-py, x-px)
        p1 = (x-head*math.cos(a-0.55), y-head*math.sin(a-0.55))
        p2 = (x-head*math.cos(a+0.55), y-head*math.sin(a+0.55))
        draw.polygon([(x,y),p1,p2], fill=rgb(color))


def vignette(image, strength=0.32):
    xs = np.linspace(-1, 1, W, dtype=np.float32)[None, :]
    ys = np.linspace(-1, 1, H, dtype=np.float32)[:, None]
    mask = np.clip(1 - strength * (xs * xs + ys * ys), 0.55, 1.0)
    arr = np.asarray(image).astype(np.float32)
    arr *= mask[:, :, None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
