"""Procedural token scene. Draw order and transforms depend only on frame state."""
from dataclasses import dataclass
from functools import lru_cache
import json
import math

from PIL import ImageDraw

from .engine import backdrop, cubic, ease_in_out, ease_out, font, lerp, rgb, rounded
from .timeline import EVENTS, ROOT, compile_frame
from .captions import load_cues

BRAND = json.loads((ROOT / "config/brand.json").read_text(encoding="utf-8"))
TEXT = BRAND["colors"]["offwhite"]
SUBTLE = BRAND["colors"]["muted"]
ACCENT = BRAND["colors"]["cyan"]
CAPTION_BG = "#101A2D"
RAIL = (148, 1094, 932, 1300)
CAPTION = (148, 1340, 932, 1510)
SLOT_CENTER = (702, 1197)
TRAVEL_START = EVENTS["travel"] - EVENTS["start"]
DOCK_FRAME = EVENTS["dock"] - EVENTS["start"]
PHRASE_LINES = {
    "Model context se agle token": ("Model context se", "agle token"),
    "ke options estimate karta hai.": ("ke options estimate", "karta hai."),
    "Ek token output mein judta hai.": ("Ek token output", "mein judta hai."),
}


def wrap_caption(phrase):
    words = phrase.split()
    if font(62).getlength(phrase) <= 730:
        return (phrase,)
    index = min(range(1, len(words)), key=lambda i: abs(
        font(62).getlength(" ".join(words[:i])) - font(62).getlength(" ".join(words[i:]))))
    return (" ".join(words[:index]), " ".join(words[index:]))


@dataclass(frozen=True)
class Chip:
    identity: str
    center: tuple
    width: float
    height: float
    text_size: float

    @property
    def bounds(self):
        x, y = self.center
        return (round(x - self.width / 2), round(y - self.height / 2),
                round(x + self.width / 2), round(y + self.height / 2))


def selected_chip(state):
    frame = state.frame - EVENTS["start"]
    # Keep the same chip object identity through comparison, flight, and the reply slot.
    anticipation = math.sin(math.pi * (frame - (TRAVEL_START - 6)) / 6) if TRAVEL_START - 6 < frame < TRAVEL_START else 0
    phase = ease_in_out((frame - TRAVEL_START) / (DOCK_FRAME - TRAVEL_START))
    center = cubic((540, 567), (555, 721), (744, 1030), SLOT_CENTER, phase)
    return Chip(state.first_token_id, (center[0], center[1] - 15 * anticipation),
                lerp(784, 292, phase) - 14 * anticipation,
                lerp(156, 142, phase), lerp(90, 82, phase))


def color_mix(first, second, factor):
    return tuple(round(lerp(a, b, factor)) for a, b in zip(rgb(first), rgb(second)))


def overlaps(left, right):
    return (left[0] < right[2] and left[2] > right[0]
            and left[1] < right[3] and left[3] > right[1])


class FrameDrawing:
    def __init__(self):
        self.image = backdrop("night")
        self.draw = ImageDraw.Draw(self.image)
        self.glyphs = {}
        self.faces = {}

    def label(self, name, value, position, size, color, anchor="mm"):
        typeface = font(size)
        self.glyphs[name] = self.draw.textbbox(position, value, font=typeface, anchor=anchor)
        self.draw.text(position, value, font=typeface, fill=rgb(color), anchor=anchor)

    def card(self, name, bounds, fill, edge, width=3, radius=30):
        self.faces[name] = bounds
        rounded(self.draw, bounds, fill, edge, radius, width)


def comparison_bar(drawing, x, y, amount, bright):
    drawing.draw.rounded_rectangle((x, y, x + 144, y + 10), 5, fill=rgb("#35455E"))
    if amount >= 10:
        drawing.draw.rounded_rectangle((x, y, x + round(amount), y + 10), 5,
                                       fill=rgb(ACCENT if bright else "#829BBC"))


def compose(state, phrase):
    frame = state.frame - EVENTS["start"]
    select = EVENTS["select"] - EVENTS["start"]
    compare = EVENTS["compare"] - EVENTS["start"]
    withdraw_end = EVENTS["withdraw_end"] - EVENTS["start"]
    art = FrameDrawing()
    if state.frame >= EVENTS["repeat"]:
        heading = "REPEAT THE PROCESS"
    elif state.frame >= EVENTS["result_title"]:
        heading = "ONE TOKEN ADDED"
    else:
        heading = "NEXT TOKEN?"
    art.label("heading", heading, (540, 358), 74, TEXT)
    art.label("key", "ILLUSTRATIVE EXAMPLE", (540, 428), 33, "#A5B8D9")

    is_docked = bool(state.tokens)
    art.card("rail", RAIL, rgb("#0D192E"), "#375270", 4)
    art.label("reply", "REPLY", (192, 1161), 45, TEXT, "lm")
    art.label("count", f"{len(state.tokens)} TOKEN" + ("S" if len(state.tokens) != 1 else ""), (192, 1231),
              34, ACCENT if is_docked else SUBTLE, "lm")
    sx, sy = SLOT_CENTER
    if not is_docked:
        rounded(art.draw, (sx - 146, sy - 71, sx + 146, sy + 71),
                rgb("#111F37"), "#4C6482", 23, 3)

    # Readable comparison holds for one full second before the alternatives withdraw.
    withdraw = ease_in_out((frame - select - 1) / (withdraw_end - select - 1))
    if frame < withdraw_end:
        amount = ease_out((frame - compare) / 19)
        for name, y, score in zip(EVENTS["candidates"][1:], (753, 927), (98, 58)):
            lift = round(19 * withdraw)
            bottom, top = y + 72 - lift, y - 72 - lift
            art.card(name, (148, top, 932, bottom),
                     color_mix("#152541", "#0B132A", withdraw),
                     "#526987" if withdraw < 0.55 else "#25344F", 3)
            # Hide a secondary label as a unit before its contrast would become marginal.
            if withdraw < 0.82:
                art.label(name, name, (335, y - lift), 75,
                          "#D5E1F1" if withdraw < 0.45 else "#8FA4C2")
            if compare <= frame < select + 14:
                comparison_bar(art, 726, y - 5 - lift, score * amount, False)

    chip = selected_chip(state)
    emphasis = ease_out((frame - select + 1) / 8)
    art.card(chip.identity, chip.bounds,
             color_mix("#173352", "#124754", emphasis),
             "#80BEDA" if frame < select else ACCENT,
             5 if frame < select else 7, radius=26)
    art.label(chip.identity, EVENTS["token"]["text"],
              (chip.center[0] - (205 * (1 - ease_in_out((frame - 74) / 19))),
               chip.center[1]), chip.text_size, TEXT)
    if compare <= frame <= select:
        comparison_bar(art, 726, 562, 142 * ease_out((frame - compare) / 19), True)
    if select < frame < TRAVEL_START - 5:
        art.draw.line([(782, 569), (798, 585), (827, 552)], fill=rgb(ACCENT),
                      width=7, joint="curve")

    for index, word in enumerate(state.tokens[1:]):
        x = 200 + (index % 2) * 345
        y = 824 + (index // 2) * 97
        art.card(f"reply-{index + 2:02d}", (x, y, x + 315, y + 76),
                 rgb("#124754"), ACCENT, 4, 20)
        art.label(f"reply-{index + 2:02d}", word, (x + 157, y + 38), 49, TEXT)
    if state.active_cycle:
        start, dock, word = state.active_cycle
        travel = ease_in_out((state.frame - start) / (dock - start))
        index = len(state.tokens) - 1
        x = 200 + (index % 2) * 345 + 157
        y = 824 + (index // 2) * 97 + 38
        cx, cy = lerp(540, x, travel), lerp(580, y, travel)
        art.card("incoming", (round(cx-157), round(cy-38), round(cx+158), round(cy+38)),
                 rgb("#124754"), ACCENT, 4, 20)
        art.label("incoming", word, (cx, cy), 49, TEXT)
    if phrase:
        art.card("caption", CAPTION, rgb(CAPTION_BG), "#344963", 3)
        for index, line in enumerate((PHRASE_LINES.get(phrase) or wrap_caption(phrase))):
            art.label(f"caption {index + 1}", line, (540, 1390 + index * 69), 62, TEXT)
    return art, chip


class PersistentBrandMark:
    size = 45

    @classmethod
    def bounds(cls, draw, anchor):
        return draw.textbbox(tuple(anchor), BRAND["handle"], font=font(cls.size), anchor="mm")

    @classmethod
    def paint(cls, art, anchor):
        art.label("mark", BRAND["handle"], tuple(anchor), cls.size, ACCENT)


@lru_cache(maxsize=8)
def placement(cues_key):
    from bisect import bisect_right
    starts = [cue[0] for cue in cues_key]
    masks = [box for profile in EVENTS["platforms"].values() for box in profile]
    collisions = [0] * len(EVENTS["anchors"])
    for frame in range(EVENTS["start"], EVENTS["end"]):
        state = compile_frame(frame)
        i = bisect_right(starts, state.time) - 1
        phrase = cues_key[i][2] if i >= 0 and state.time < cues_key[i][1] else None
        art, _ = compose(state, phrase)
        regions = masks + list(art.glyphs.values()) + list(art.faces.values())
        for j, anchor in enumerate(EVENTS["anchors"]):
            x1,y1,x2,y2 = PersistentBrandMark.bounds(art.draw, anchor)
            guarded = (x1-12,y1-12,x2+12,y2+12)
            if min(x1, 1080-x2) < 120 or any(overlaps(guarded, box) for box in regions):
                collisions[j] += 1
    return tuple(collisions)


def draw_frame(state, phrase, cues):
    art, _ = compose(state, phrase)
    key = tuple((cue["start"], cue["end"], cue["text"]) for cue in cues)
    if not cues:
        defaults = load_cues(ROOT / "review/captions_final.json")
        key = tuple((cue["start"], cue["end"], cue["text"]) for cue in defaults)
    # Keep placement identical between clean and captioned frames for the same cue map.
    hits = placement(key)
    anchor = next((p for p, n in zip(EVENTS["anchors"], hits) if n == 0), None)
    if anchor is None:
        raise ValueError(f"No safe persistent mark placement: {hits}")
    PersistentBrandMark.paint(art, anchor)
    return art.image
