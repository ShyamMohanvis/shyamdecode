"""Brand typography, safe guides, motion and the shared outro."""
import hashlib
import json
import os
import subprocess
import tempfile
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, features

from ..engine import ROOT, ease_out, ease_in_out

BRAND = json.loads((ROOT / "config/shyam_brand.v1.json").read_text(encoding="utf-8-sig"))
W, H = BRAND["canvas"]
FPS = BRAND["fps"]
PALETTE = BRAND["palette"]
LAYOUT = BRAND["layout"]


def progress(frame, preset, duration=None):
    count, curve = BRAND["motion"][preset]
    t = max(0.0, min(1.0, frame / (duration or count)))
    return {"out": ease_out, "smooth": ease_in_out, "in": lambda x: x**3,
            "linear": lambda x: x}[curve](t)


@lru_cache(maxsize=96)
def font(size):
    path = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts" / BRAND["type"]["file"]
    if path.is_file():
        return ImageFont.truetype(str(path), size, index=1)
    import sys
    repo_root = Path(__file__).resolve().parents[4]
    if str(repo_root) not in sys.path:
        sys.path.insert(0, str(repo_root))
    from shared.fonts import load_font
    return load_font("sans_bold", size)


@lru_cache(maxsize=192)
def text_layer(text, size, color):
    if any("\u0900" <= char <= "\u097f" for char in text) and not features.check_feature("raqm"):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            job = root / "text.json"
            job.write_text(json.dumps({"text": text, "size": size, "color": color},
                                      ensure_ascii=False), encoding="utf-8")
            target = root / "text.png"
            subprocess.run(["powershell", "-NoProfile", "-File",
                            str(Path(__file__).with_name("shape_text.ps1")),
                            str(job), str(target)], check=True)
            with Image.open(target) as im:
                layer = im.convert("RGBA")
        return layer.crop(layer.getbbox())
    f = font(size)
    left, top, right, bottom = f.getbbox(text)
    layer = Image.new("RGBA", (max(1, right-left), max(1, bottom-top)))
    ImageDraw.Draw(layer).text((-left, -top), text, font=f, fill=color)
    return layer


def put(im, text, y, role="headline", color="caption_text", x=360, width=600):
    size = BRAND["type"][role]
    layer = text_layer(text, size, PALETTE[color])
    while layer.width > width and size > 24:
        size -= 2
        layer = text_layer(text, size, PALETTE[color])
    if layer.width > width:
        raise ValueError(f"Text does not fit {role}: {text}")
    im.paste(layer, (round(x-layer.width/2), round(y)), layer)


@lru_cache(maxsize=12)
def field(role):
    y, x = np.ogrid[:H, :W]
    t = np.maximum(0, 1-((x-360)/510)**2-((y-625)/570)**2)**2
    ink = np.array(Image.new("RGB",(1,1),PALETTE["ink"]).getpixel((0,0)))
    hue = np.array(Image.new("RGB",(1,1),PALETTE[role]).getpixel((0,0)))
    return Image.fromarray(np.rint(ink + t[..., None]*(hue-ink)).astype("uint8"))


def outro(frame, size=None):
    width, height = size or (W, H)
    scale = width / W
    handle_size = round(BRAND["type"]["handle"] * scale)
    mark = text_layer(BRAND["outro"]["handle"], handle_size, PALETTE["caption_text"])
    if (width, height) == (W, H):
        image = field("secondary").copy()
    else:
        image = field("secondary").resize((width, height), Image.Resampling.LANCZOS)
    p = progress(frame, BRAND["outro"]["reveal"])
    edge = round(mark.width * p)
    if edge > 0:
        clip = mark.crop((0, 0, edge, mark.height))
        image.paste(clip, (round((width - mark.width) / 2 - 24 * scale * (1 - p)), (height - mark.height) // 2), clip)
    return image


def guides(image):
    result = image.copy()
    draw = ImageDraw.Draw(result)
    for box in LAYOUT["overlay_simulation"]:
        draw.rectangle(box, outline=PALETTE["warning"], width=3)
    draw.rectangle(LAYOUT["safe"], outline=PALETTE["accent"], width=2)
    return result
