"""
camera_director.py — Reusable Dynamic Camera & Editorial Compositor
===================================================================
Permanent pipeline module for Shyam Decode browser-recorded Reels.

Provides:
- CameraKeyframe & CameraTrack: smooth quintic/cubic easing for (cx, cy, zoom)
- Safe viewport clamping so UI elements never clip outside the 9:16 frame
- Zero-RAM forward-streaming DesktopClip reader
- Smooth masked wipe & crossfade transitions between cuts
- Animated focus highlight & click-ripple overlays
- Warm Cream (#ECD794) & Deep Red (#AE0805) editorial plate generators
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont


# ─── Editorial V2 Palette ────────────────────────────────────────────────────
CREAM      = (236, 215, 148)  # #ECD794
CREAM_SHAD = (210, 185, 125)  # #D2B97D
RED        = (174, 8, 5)      # #AE0805
RED_DEEP   = (147, 0, 0)      # #930000
INK        = (36, 8, 6)       # #240806
IVORY      = (248, 232, 191)  # #F8E8BF
GOLD       = (245, 184, 46)   # #F5B82E
DARK_CARD  = (20, 18, 22)
WHITE      = (255, 255, 255)
GREEN      = (34, 197, 94)


def ease_quint_in_out(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 16 * x**5 if x < 0.5 else 1 - ((-2 * x + 2) ** 5) / 2


def ease_cubic_out(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 1.0 - (1.0 - x) ** 3


def ease_cubic_in_out(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 4 * x**3 if x < 0.5 else 1 - ((-2 * x + 2) ** 3) / 2


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


@dataclass
class CameraKeyframe:
    """Single camera target at local time `t` (seconds)."""
    t: float
    cx: float       # center X in source desktop pixels
    cy: float       # center Y in source desktop pixels
    zoom: float     # 1.0 = full height fit; 2.0 = 2x zoomed in
    src_t: float    # corresponding timestamp in source MP4


class CameraTrack:
    """Interpolates smooth, clamped camera crops across keyframes."""

    def __init__(self, keyframes: list[CameraKeyframe], src_w: int = 1920, src_h: int = 1080):
        self.keyframes = sorted(keyframes, key=lambda k: k.t)
        self.src_w = src_w
        self.src_h = src_h

    def sample(self, local_t: float, out_w: int, out_h: int) -> tuple[float, float, float, float, float]:
        """Return (src_t, cx, cy, crop_w, crop_h) with smooth easing and boundary clamping."""
        kfs = self.keyframes
        if local_t <= kfs[0].t:
            k = kfs[0]
            cx, cy, zoom, src_t = k.cx, k.cy, k.zoom, k.src_t
        elif local_t >= kfs[-1].t:
            k = kfs[-1]
            cx, cy, zoom, src_t = k.cx, k.cy, k.zoom, k.src_t
        else:
            k0, k1 = kfs[0], kfs[-1]
            for i in range(len(kfs) - 1):
                if kfs[i].t <= local_t <= kfs[i + 1].t:
                    k0, k1 = kfs[i], kfs[i + 1]
                    break
            span = max(1e-4, k1.t - k0.t)
            p = ease_cubic_in_out((local_t - k0.t) / span)
            cx = lerp(k0.cx, k1.cx, p)
            cy = lerp(k0.cy, k1.cy, p)
            zoom = lerp(k0.zoom, k1.zoom, p)
            src_t = lerp(k0.src_t, k1.src_t, (local_t - k0.t) / span)

        # Base crop height at zoom=1.0 is src_h; higher zoom = smaller crop window
        aspect = out_w / float(out_h)
        crop_h = min(float(self.src_h), float(self.src_h) / max(0.8, zoom))
        crop_w = crop_h * aspect
        if crop_w > self.src_w:
            crop_w = float(self.src_w)
            crop_h = crop_w / aspect

        # Clamp center so crop box stays strictly inside source frame
        cx = max(crop_w / 2.0, min(self.src_w - crop_w / 2.0, cx))
        cy = max(crop_h / 2.0, min(self.src_h - crop_h / 2.0, cy))
        return src_t, cx, cy, crop_w, crop_h


class DesktopClip:
    """Zero-RAM forward-streaming clip reader (<10MB RAM)."""

    def __init__(self, path: Path):
        self.path = path
        self.cap = cv2.VideoCapture(str(path))
        self.fps = self.cap.get(cv2.CAP_PROP_FPS) or 25.0
        self.total = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 1
        self.src_w = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH)) or 1920
        self.src_h = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT)) or 1080
        self.cur_idx = -1
        self.cur_img: Optional[Image.Image] = None

    def _get_pil(self, target_idx: int) -> Image.Image:
        target_idx = max(0, min(self.total - 1, target_idx))
        if target_idx < self.cur_idx:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, target_idx)
            self.cur_idx = target_idx - 1
        while self.cur_idx < target_idx:
            ok, frame = self.cap.read()
            if not ok or frame is None:
                break
            self.cur_idx += 1
            if self.cur_idx == target_idx:
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                self.cur_img = Image.fromarray(rgb)
        return self.cur_img or Image.new("RGB", (self.src_w, self.src_h), DARK_CARD)

    def render_track(
        self,
        track: CameraTrack,
        local_t: float,
        out_w: int,
        out_h: int,
        blur_boxes: Optional[list[tuple[int, int, int, int]]] = None,
    ) -> Image.Image:
        src_t, cx, cy, cw, ch = track.sample(local_t, out_w, out_h)
        idx = int(round(src_t * self.fps))
        img = self._get_pil(idx)
        if blur_boxes:
            img = img.copy()
            for bx1, by1, bx2, by2 in blur_boxes:
                bx1c, by1c = max(0, bx1), max(0, by1)
                bx2c, by2c = min(self.src_w, bx2), min(self.src_h, by2)
                if bx2c > bx1c and by2c > by1c:
                    patch = img.crop((bx1c, by1c, bx2c, by2c)).filter(ImageFilter.GaussianBlur(radius=14))
                    img.paste(patch, (bx1c, by1c))
        x1 = int(max(0, min(self.src_w - cw, cx - cw / 2.0)))
        y1 = int(max(0, min(self.src_h - ch, cy - ch / 2.0)))
        x2 = int(min(self.src_w, x1 + cw))
        y2 = int(min(self.src_h, y1 + ch))
        return img.crop((x1, y1, x2, y2)).resize((out_w, out_h), Image.Resampling.LANCZOS)


def wipe_transition(img_a: Image.Image, img_b: Image.Image, progress: float, direction: str = "left") -> Image.Image:
    """Smooth masked horizontal wipe from img_a to img_b."""
    p = ease_cubic_in_out(progress)
    if p <= 0.0:
        return img_a
    if p >= 1.0:
        return img_b
    w, h = img_a.size
    out = img_a.copy()
    cut_x = int(w * p)
    if direction == "left":
        crop_b = img_b.crop((0, 0, cut_x, h))
        out.paste(crop_b, (0, 0))
        ImageDraw.Draw(out).line((cut_x, 0, cut_x, h), fill=GOLD, width=5)
    else:
        crop_b = img_b.crop((w - cut_x, 0, w, h))
        out.paste(crop_b, (w - cut_x, 0))
        ImageDraw.Draw(out).line((w - cut_x, 0, w - cut_x, h), fill=GOLD, width=5)
    return out


def make_editorial_plate(w: int, h: int, light: bool) -> Image.Image:
    """Clean Cream (#ECD794) or Deep Red (#AE0805) vignette plate."""
    bg = Image.new("RGB", (w, h), CREAM if light else RED)
    arr = np.array(bg, dtype=np.int16)
    yy, xx = np.mgrid[0:h, 0:w]
    dist = np.sqrt(((xx - w / 2) / (w * 0.65)) ** 2 + ((yy - h * 0.42) / (h * 0.65)) ** 2)
    vign = np.clip(dist, 0, 1.3)
    delta = (1.0 - vign * 0.12)[:, :, None] if light else (1.05 - vign * 0.30)[:, :, None]
    return Image.fromarray(np.clip(arr * delta, 0, 255).astype(np.uint8))


def paste_immersive_viewport(
    canvas: Image.Image,
    viewport_img: Image.Image,
    box: tuple[int, int, int, int],
    radius: int = 24,
    light_bg: bool = False,
    badge_text: str = "",
    font_bold_path: str | None = None,
):
    """Composite rounded, shadowed browser viewport onto editorial plate."""
    x1, y1, x2, y2 = box
    cw, ch = x2 - x1, y2 - y1
    draw = ImageDraw.Draw(canvas)

    shad_col = CREAM_SHAD if light_bg else (65, 4, 3)
    draw.rounded_rectangle((x1 + 8, y1 + 12, x2 + 8, y2 + 12), radius=radius, fill=shad_col)

    mask = Image.new("L", (cw, ch), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, cw, ch), radius=radius, fill=255)
    if viewport_img.size != (cw, ch):
        viewport_img = viewport_img.resize((cw, ch), Image.Resampling.LANCZOS)
    canvas.paste(viewport_img, (x1, y1), mask)

    border_col = INK if light_bg else IVORY
    draw.rounded_rectangle((x1, y1, x2, y2), radius=radius, outline=border_col, width=4)

    if badge_text:
        if font_bold_path and Path(font_bold_path).is_file():
            f = ImageFont.truetype(font_bold_path, 23)
        else:
            from shared.fonts import load_font
            f = load_font("sans_bold", 23)
        tw = draw.textbbox((0, 0), badge_text, font=f)[2]
        bw = tw + 34
        bx1, by1 = x1 + 20, y1 + 16
        draw.rounded_rectangle((bx1, by1, bx1 + bw, by1 + 44), radius=14, fill=RED, outline=IVORY, width=2)
        draw.text((bx1 + bw // 2, by1 + 22), badge_text, font=f, fill=IVORY, anchor="mm")
