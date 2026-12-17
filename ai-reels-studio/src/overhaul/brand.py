import json
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

from .engine import cubic, ease_in_out, ease_out, font, rgb
from .safe_layout import BRAND_BOX


ROOT = Path(__file__).resolve().parents[2]
BRAND = json.loads((ROOT / "config" / "brand.json").read_text(encoding="utf-8"))
PALETTE = BRAND["colors"]
WHITE = PALETTE["offwhite"]
CYAN = PALETTE["cyan"]
BLUE = PALETTE["blue"]
VIOLET = PALETTE["violet"]
MIDNIGHT = PALETTE["midnight"]
WORDMARK = "SHYAM DECODE"
TAGLINE = "AI & TECH, DECODED."
HANDLE = "@shyam.decode"


def _alpha(color, opacity):
    return (*rgb(color), max(0, min(255, int(opacity))))


def _composite(image, overlay):
    if image.mode == "RGBA":
        image.alpha_composite(overlay)
        return image
    image.paste(Image.alpha_composite(image.convert("RGBA"), overlay).convert(image.mode))
    return image


def _measure(draw, text, typeface, tracking):
    widths = [draw.textlength(character, font=typeface) for character in text]
    return widths, sum(widths) + tracking * max(0, len(text) - 1)


class BrandBug:
    def __init__(self, x=72, y=248):
        self.x = x
        self.y = y

    def draw(self, layer, time, opacity=255, persistent=False):
        draw = ImageDraw.Draw(layer)
        x, y = self.x, self.y
        fade = 1.0 if persistent else 1 - ease_in_out((time - 0.65) / 0.24)
        alpha = max(0, min(255, int(opacity * fade)))
        if alpha <= 0:
            return
        if persistent:
            box = BRAND_BOX
            x, y = box.left + 8, (box.top + box.bottom) // 2
            draw.rounded_rectangle((box.left, box.top, box.right, box.bottom),
                                   radius=20, fill=_alpha(MIDNIGHT, 224))

        draw.line([(x + 20, y - 8), (x + 9, y), (x + 20, y + 8)],
                  fill=_alpha(CYAN, alpha), width=4, joint="curve")
        draw.line([(x + 40, y - 8), (x + 51, y), (x + 40, y + 8)],
                  fill=_alpha(VIOLET, alpha), width=4, joint="curve")
        draw.line([(x + 35, y - 8), (x + 27, y + 8)],
                  fill=_alpha(WHITE, alpha), width=3)
        draw.ellipse((x + 49, y - 18, x + 55, y - 12),
                     fill=_alpha(CYAN, alpha))

        size = 18
        typeface = font(size)
        tracking = 0.6
        widths, _ = _measure(draw, WORDMARK, typeface, tracking)
        cursor = x + 70
        glyph_specs = []
        for index, character in enumerate(WORDMARK):
            if index < 5:
                start = 0.04 + index * 0.032
            elif index == 5:
                start = 0.20
            else:
                start = 0.24 + (index - 6) * 0.018
            progress = ease_out((time - start) / 0.12)
            center = cursor + widths[index] / 2
            color = WHITE if index < 5 else CYAN
            glyph_specs.append((character, center, color, progress))
            cursor += widths[index] + tracking

        for character, center, color, progress in glyph_specs:
            if progress <= 0:
                continue
            draw.text((center, y), character, font=typeface,
                      fill=_alpha(color, alpha * progress), anchor="mm")


class BrandIntro:
    def __init__(self, bug=None):
        self.bug = bug or BrandBug()

    def draw(self, image, time):
        if time < 0 or time >= 0.9:
            return image
        layer = Image.new("RGBA", image.size, (0, 0, 0, 0))
        self.bug.draw(layer, time)
        return _composite(image, layer)


class LogoReveal:
    DURATION = 2.5

    def __init__(self, width=1080, height=1920):
        self.width = int(width)
        self.height = int(height)
        self.size = max(24, round(self.width * 0.082))
        self.typeface = font(self.size)
        probe = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
        self.tracking = self.size * 0.012
        widths, self.word_width = _measure(
            probe, WORDMARK, self.typeface, self.tracking)
        self.word_positions = []
        cursor = (self.width - self.word_width) / 2
        for character, glyph_width in zip(WORDMARK, widths):
            self.word_positions.append(
                (cursor + glyph_width / 2, self.height * 0.425))
            cursor += glyph_width + self.tracking
        self.word_left = (self.width - self.word_width) / 2
        self.word_right = self.word_left + self.word_width
        self.tagline_size = max(18, round(self.size * 0.42))
        self.tagline_font = font(self.tagline_size)
        self.tagline_tracking = self.tagline_size * 0.035
        _, self.tagline_width = _measure(
            probe, TAGLINE, self.tagline_font, self.tagline_tracking)
        self.tagline_y = self.height * 0.425 + self.size * 1.28
        self.handle_size = max(28, round(self.size * 0.58))
        self.handle_font = font(self.handle_size)
        self.handle_tracking = self.handle_size * 0.025
        _, self.handle_width = _measure(
            probe, HANDLE, self.handle_font, self.handle_tracking)
        self.handle_y = self.tagline_y + self.tagline_size * 1.55
        if self.word_width > self.width * 0.90:
            raise ValueError("Brand wordmark exceeds the horizontal safe area.")
        if self.tagline_width > self.width * 0.90:
            raise ValueError("Brand tagline exceeds the horizontal safe area.")
        if self.handle_width > self.width * 0.90:
            raise ValueError("Brand handle exceeds the horizontal safe area.")

    def _default_sources(self):
        return [
            (self.width * 0.16, self.height * 0.31),
            (self.width * 0.36, self.height * 0.31),
            (self.width * 0.62, self.height * 0.31),
            (self.width * 0.84, self.height * 0.31),
            (self.width * 0.50, self.height * 0.40),
        ]

    def _draw_fragments(self, layer, time, source_positions):
        if time >= 0.62:
            return
        draw = ImageDraw.Draw(layer)
        progress = ease_in_out(time / 0.60)
        symbols = ("<", "0", "1", "/", ">", "{", "}", "0", "1", "[", "]")
        colors = (CYAN, WHITE, BLUE, VIOLET, CYAN, WHITE)
        count = 18
        for index in range(count):
            source = source_positions[index % len(source_positions)]
            source_cycle = index // len(source_positions)
            sx = source[0] + ((source_cycle % 3) - 1) * self.width * 0.016
            sy = source[1] + ((source_cycle % 4) - 1.5) * self.height * 0.006
            target_index = (index * 5 + index // 3) % len(self.word_positions)
            tx, ty = self.word_positions[target_index]
            depth = 0.35 + (index % 5) * 0.16
            arc = self.height * (0.045 + depth * 0.025)
            p1 = (sx + (tx - sx) * 0.28, sy - arc)
            p2 = (sx + (tx - sx) * 0.75, ty + arc * 0.18)
            x, y = cubic((sx, sy), p1, p2, (tx, ty), progress)
            drift = math.sin(progress * math.pi + index * 1.7) * self.width * 0.003
            x += drift
            opacity = int(235 * (1 - ease_out((time - 0.42) / 0.20)))
            if opacity <= 0:
                continue
            if progress > 0.06:
                trail_t = max(0, progress - 0.11)
                trail_x, trail_y = cubic((sx, sy), p1, p2, (tx, ty), trail_t)
                draw.line((trail_x, trail_y, x, y),
                          fill=_alpha(colors[index % len(colors)], opacity // 3),
                          width=max(1, round(2 * depth)))
            typeface = font(max(12, round(self.size * (0.46 + depth * 0.25))))
            draw.text((x, y), symbols[index % len(symbols)], font=typeface,
                      fill=_alpha(colors[index % len(colors)], opacity), anchor="mm")

    def _glyph_progress(self, index, time):
        if index < 5:
            return ease_out((time - (0.50 + index * 0.04)) / 0.12)
        if index == 5:
            return ease_out((time - 0.78) / 0.12)
        return ease_out((time - (0.90 + (index - 6) * 0.032)) / 0.105)

    def _draw_wordmark(self, layer, time):
        draw = ImageDraw.Draw(layer)
        pulse = max(0.0, math.sin(math.pi * max(0.0, min(1.0, (time - 0.78) / 0.16))))
        for index, (character, (x, y)) in enumerate(zip(WORDMARK, self.word_positions)):
            progress = self._glyph_progress(index, time)
            if progress <= 0:
                continue
            if index < 5:
                color = WHITE
            elif index == 5:
                color = CYAN
            else:
                color = CYAN
            scale = 0.78 + 0.22 * progress
            if index == 5:
                scale *= 1 + 0.32 * pulse
                color = "#B7FFF7" if pulse > 0.3 else CYAN
            glyph_font = font(max(12, round(self.size * scale)))
            offset_y = (1 - progress) * self.size * 0.20
            offset_x = (1 - progress) * ((index % 3) - 1) * self.size * 0.11
            draw.text((x + offset_x, y + offset_y), character,
                      font=glyph_font,
                      fill=_alpha(color, 255 * progress), anchor="mm")

    def _draw_sweep(self, layer, time):
        if not 1.18 <= time <= 1.72:
            return
        progress = ease_in_out((time - 1.18) / 0.54)
        x = self.word_left - self.size * 0.18 + (
            self.word_width + self.size * 0.36) * progress
        sweep = Image.new("RGBA", layer.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(sweep)
        top = self.height * 0.425 - self.size * 0.62
        bottom = self.height * 0.425 + self.size * 0.62
        draw.line((x, top, x, bottom), fill=_alpha(CYAN, 104),
                  width=max(6, self.size // 9))
        glow = sweep.filter(ImageFilter.GaussianBlur(max(5, self.size // 4)))
        layer.alpha_composite(glow)

    def _draw_tagline(self, layer, time):
        if time < 1.40:
            return
        draw = ImageDraw.Draw(layer)
        widths, _ = _measure(
            draw, TAGLINE, self.tagline_font, self.tagline_tracking)
        cursor = (self.width - self.tagline_width) / 2
        for index, (character, glyph_width) in enumerate(zip(TAGLINE, widths)):
            progress = ease_out((time - (1.40 + index * 0.016)) / 0.09)
            if progress <= 0:
                cursor += glyph_width + self.tagline_tracking
                continue
            x = cursor + glyph_width / 2
            y = self.tagline_y + (1 - progress) * self.tagline_size * 0.4
            draw.text((x, y), character, font=self.tagline_font,
                      fill=_alpha(CYAN, 255 * progress), anchor="mm")
            cursor += glyph_width + self.tagline_tracking

    def _draw_handle(self, layer, time):
        if time < 1.62:
            return
        draw = ImageDraw.Draw(layer)
        widths, _ = _measure(
            draw, HANDLE, self.handle_font, self.handle_tracking)
        cursor = (self.width - self.handle_width) / 2
        line_width = min(self.handle_width * 0.82, self.width * 0.44)
        line_left = (self.width - line_width) / 2
        reveal = ease_out((time - 1.62) / 0.18)
        draw.rounded_rectangle(
            (line_left,
             self.handle_y - self.handle_size * 0.86,
             line_left + line_width * reveal,
             self.handle_y - self.handle_size * 0.86 + max(4, round(self.size * 0.035))),
            radius=3,
            fill=_alpha(CYAN, int(255 * reveal)),
        )
        for index, (character, glyph_width) in enumerate(zip(HANDLE, widths)):
            progress = ease_out((time - (1.68 + index * 0.012)) / 0.08)
            if progress <= 0:
                cursor += glyph_width + self.handle_tracking
                continue
            x = cursor + glyph_width / 2
            y = self.handle_y + (1 - progress) * self.handle_size * 0.32
            draw.text((x, y), character, font=self.handle_font,
                      fill=_alpha(WHITE, int(255 * progress)), anchor="mm")
            cursor += glyph_width + self.handle_tracking

    def render(self, time, source_positions=None):
        layer = Image.new("RGBA", (self.width, self.height), (0, 0, 0, 0))
        if time < 0 or time > self.DURATION:
            return layer
        sources = source_positions or self._default_sources()
        self._draw_fragments(layer, time, sources)
        self._draw_wordmark(layer, time)
        self._draw_sweep(layer, time)
        self._draw_tagline(layer, time)
        self._draw_handle(layer, time)
        return layer


class BrandOutro:
    DURATION = LogoReveal.DURATION

    def __init__(self):
        self.reveal = LogoReveal()

    def draw(self, image, time, source_positions=None):
        if time < 0 or time > self.DURATION:
            return image
        layer = self.reveal.render(time, source_positions)
        return _composite(image, layer)
