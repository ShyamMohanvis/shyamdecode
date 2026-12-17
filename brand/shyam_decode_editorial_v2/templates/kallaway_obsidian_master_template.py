"""
EP018: 1 AI System -> 2 Pages (Shyam Decode + PramaanKatha)
VOICE-SYNCED KALLAWAY REDESIGN MASTER (With Viraj Voiceover @ -16.0 LUFS)
Syncs every beat, active spotlight, diagram reveal, and caption directly to voice_timestamps.json.
1080x1920 @ 30 FPS | 46.154s | Rec.709 bt709
"""

import os
import json
import math
import subprocess
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------------------
# PATHS & TIMESTAMPS
# ---------------------------------------------------------------------------
ROOT = os.environ.get("SHYAM_DECODE_ROOT", str(Path(__file__).resolve().parents[3]))
EP_DIR = os.path.join(ROOT, "episodes", "ep018-ai-workflow-system")
OUT_DIR = os.path.join(EP_DIR, "outputs")
QA_DIR = os.path.join(EP_DIR, "qa_stills_voice")
AUDIO_WAV = os.path.join(EP_DIR, "audio", "ep018_master_voice.wav")
TS_JSON = os.path.join(EP_DIR, "audio", "voice_timestamps.json")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(QA_DIR, exist_ok=True)

with open(TS_JSON, "r", encoding="utf-8") as f:
    TS_DATA = json.load(f)

DURATION = TS_DATA["total_duration"]
FPS = 30
TOTAL_FRAMES = int(round(DURATION * FPS))
CHUNKS = TS_DATA["chunks"]

SHYAM_VID = os.path.join(ROOT, "episodes", "ep017-claude-free-models", "distribution-package", "ep017_claude_free_models_master_voice.mp4")
PRAMAAN_VID = os.path.join(ROOT, "outputs", "reels", "pramaankatha", "distribution-package", "pramaankatha_review_v9.mp4")
LOGO_PATH = os.path.join(ROOT, "ai-reels-studio", "assets", "Shyam_Decoded_Professional_Brand_Kit_V1", "Shyam_Decoded_Brand_Kit", "02_PROFILE", "profile_dark_1024.png")

YT_PROOF = os.path.join(ROOT, "episodes", "ep017-claude-free-models", "distribution-package", "yt_scheduled_confirmation_ep017.png")
DM_PROOF = os.path.join(ROOT, "episodes", "ep017-claude-free-models", "distribution-package", "ig_automation_bound_to_live_reel_proof.png")

OUT_MP4 = os.path.join(OUT_DIR, "ep018_ai_workflow_voice_master.mp4")
QA_SHEET = os.path.join(OUT_DIR, "ep018_voice_qa_sheet.png")

# ---------------------------------------------------------------------------
# TOKENS (OKLCH-Balanced Obsidian & Alabaster Editorial Tech Palette)
# ---------------------------------------------------------------------------
W, H = 1080, 1920

CREAM = (244, 239, 230)
CREAM_SHADOW = (212, 205, 192)
RED = (224, 62, 45)
RED_DARK = (10, 12, 16)
INK = (22, 25, 32)
INK_MUTED = (112, 118, 130)
IVORY = (255, 253, 249)
GOLD = (245, 184, 46)
GREEN = (24, 169, 87)
WHITE = (255, 255, 255)
DEVICE_DARK = (20, 23, 30)
OBSIDIAN_BASE = (14, 16, 22)

import sys
from pathlib import Path

_REPO_ROOT = Path(os.environ.get("SHYAM_DECODE_ROOT", Path(__file__).resolve().parents[3]))
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))
from shared.fonts import load_font, resolve_font_path

FONT_BLACK = resolve_font_path("black") or "DejaVuSans-Bold.ttf"
FONT_BOLD = resolve_font_path("sans_bold") or "DejaVuSans-Bold.ttf"
FONT_MONO = resolve_font_path("mono_bold") or "DejaVuSansMono-Bold.ttf"


def fnt(path, size):
    if path and Path(path).is_file():
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            pass
    return load_font("sans_bold", size)


F_EYEBROW = fnt(FONT_BOLD, 23)
F_HEAD_LG = fnt(FONT_BLACK, 56)
F_HEAD_MD = fnt(FONT_BLACK, 44)
F_CARD_TITLE = fnt(FONT_BLACK, 34)
F_CARD_SUB = fnt(FONT_BOLD, 26)
F_BUCKET_TITLE = fnt(FONT_BLACK, 27)
F_BADGE = fnt(FONT_BLACK, 24)
F_SUBTITLE = fnt(FONT_BOLD, 34)
F_FOOTER = fnt(FONT_BOLD, 20)
F_MONO = fnt(FONT_MONO, 22)


# ---------------------------------------------------------------------------
# EASING CURVES
# ---------------------------------------------------------------------------
def _cubic_bezier_y(t, p1x, p1y, p2x, p2y):
    t = max(0.0, min(1.0, t))
    if t <= 0.0:
        return 0.0
    if t >= 1.0:
        return 1.0
    u = t
    for _ in range(5):
        x_u = 3 * (1 - u) ** 2 * u * p1x + 3 * (1 - u) * u ** 2 * p2x + u ** 3
        dx = 3 * (1 - u) ** 2 * p1x + 6 * (1 - u) * u * (p2x - p1x) + 3 * u ** 2 * (1 - p2x)
        if abs(dx) < 1e-6:
            break
        u = max(0.0, min(1.0, u - (x_u - t) / dx))
    return 3 * (1 - u) ** 2 * u * p1y + 3 * (1 - u) * u ** 2 * p2y + u ** 3


def ease_headline(t):
    return _cubic_bezier_y(t, 0.22, 1.0, 0.36, 1.0)


def ease_ui_card(t):
    return _cubic_bezier_y(t, 0.16, 1.0, 0.30, 1.0)


def ease_pop_subtle(t):
    return _cubic_bezier_y(t, 0.34, 1.22, 0.64, 1.0)


def ease_in_out(t):
    return _cubic_bezier_y(t, 0.65, 0.0, 0.35, 1.0)


# ---------------------------------------------------------------------------
# COLOR GRADING ENGINE (color-motion §3 & §5)
# ---------------------------------------------------------------------------
_x = np.linspace(0.0, 1.0, 256)
_s = 0.5 + 0.5 * np.tanh(2.55 * (_x - 0.5)) / np.tanh(2.55 * 0.5)
_s = 0.65 * _s + 0.35 * _x
_hi_w = np.clip((_x - 0.45) / 0.55, 0.0, 1.0)
_sh_w = np.clip((0.45 - _x) / 0.45, 0.0, 1.0)
LUT_R = np.clip(np.round((_s + 0.022 * _hi_w + 0.012 * _sh_w) * 255), 0, 255).astype(np.uint8)
LUT_G = np.clip(np.round((_s + 0.008 * _hi_w - 0.006 * _sh_w) * 255), 0, 255).astype(np.uint8)
LUT_B = np.clip(np.round((_s - 0.020 * _hi_w - 0.010 * _sh_w) * 255), 0, 255).astype(np.uint8)


def grade_pil_image(im):
    arr = np.asarray(im, dtype=np.uint8)
    out = np.empty_like(arr)
    out[..., 0] = LUT_R[arr[..., 0]]
    out[..., 1] = LUT_G[arr[..., 1]]
    out[..., 2] = LUT_B[arr[..., 2]]
    return Image.fromarray(out, mode="RGB")


def make_obsidian_mesh_plate():
    yy, xx = np.mgrid[0:H, 0:W]
    g1 = np.exp(-(((xx - W * 0.25) / (W * 0.55)) ** 2 + ((yy - H * 0.26) / (H * 0.35)) ** 2) * 1.6)
    g2 = np.exp(-(((xx - W * 0.78) / (W * 0.60)) ** 2 + ((yy - H * 0.62) / (H * 0.40)) ** 2) * 1.5)
    g3 = np.exp(-(((xx - W * 0.5) / (W * 0.55)) ** 2 + ((yy - 860.0) / (H * 0.42)) ** 2) * 1.4)

    rng = np.random.default_rng(42)
    noise = rng.integers(-4, 5, size=(H // 2, W // 2, 1), dtype=np.int16)
    noise_full = np.repeat(np.repeat(noise, 2, axis=0), 2, axis=1)

    plate = np.zeros((H, W, 3), dtype=np.float32)
    plate[..., 0] = OBSIDIAN_BASE[0] + 34.0 * g1 + 12.0 * g2 + 16.0 * g3
    plate[..., 1] = OBSIDIAN_BASE[1] + 22.0 * g1 + 24.0 * g2 + 14.0 * g3
    plate[..., 2] = OBSIDIAN_BASE[2] + 8.0 * g1 + 52.0 * g2 + 22.0 * g3
    return Image.fromarray(np.clip(plate + noise_full, 0, 255).astype(np.uint8), mode="RGB")


def make_alabaster_plate():
    yy, xx = np.mgrid[0:H, 0:W]
    dx = (xx - W * 0.5) / (W * 0.62)
    dy = (yy - 840.0) / (H * 0.46)
    dist2 = dx * dx + dy * dy
    spotlight = np.exp(-dist2 * 1.45) * 0.035
    vignette = np.clip(dist2 - 0.55, 0.0, 1.5) * 0.09

    rng = np.random.default_rng(42)
    noise = rng.integers(-4, 5, size=(H // 2, W // 2, 1), dtype=np.int16)
    noise_full = np.repeat(np.repeat(noise, 2, axis=0), 2, axis=1)

    plate = np.zeros((H, W, 3), dtype=np.float32)
    for c in range(3):
        plate[..., c] = CREAM[c] * (1.0 + spotlight - vignette)
    return Image.fromarray(np.clip(plate + noise_full, 0, 255).astype(np.uint8), mode="RGB")


PLATE_CREAM = make_alabaster_plate()
PLATE_DARK = make_obsidian_mesh_plate()

_yy, _xx = np.mgrid[0:H, 0:W]
_v_dx = (_xx - W * 0.5) / (W * 0.58)
_v_dy = (_yy - H * 0.48) / (H * 0.55)
_v_dist = np.sqrt(_v_dx ** 2 + _v_dy ** 2)
VIGNETTE_MAP = np.clip(1.0 - np.clip(_v_dist - 0.72, 0.0, 1.0) * 0.18, 0.82, 1.0)[..., None].astype(np.float32)


# ---------------------------------------------------------------------------
# DRAWING PRIMITIVES
# ---------------------------------------------------------------------------
def draw_rounded_card(img, box, fill, border_color, shadow_color, radius=24, border_w=3, offset_y=14, shadow_dx=8):
    x1, y1, x2, y2 = [int(v) for v in box]
    if x2 <= x1 or y2 <= y1:
        return
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([x1 + shadow_dx, y1 + offset_y, x2 + shadow_dx, y2 + offset_y], radius=radius, fill=shadow_color)
    d.rounded_rectangle([x1, y1, x2, y2], radius=radius, fill=fill, outline=border_color, width=border_w)


def draw_centered_text(d, y, text, font, fill, x_center=W // 2):
    bbox = d.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    d.text((x_center - tw // 2, y), text, font=font, fill=fill)
    return tw


def draw_pill_centered(d, cx, cy, text, bg, fg, font, pad_x=28, pad_y=13, outline=None, shadow_col=None):
    bb = d.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    w, h = tw + pad_x * 2, th + pad_y * 2
    x0, y0 = cx - w // 2, cy - h // 2
    if shadow_col:
        d.rounded_rectangle([x0 + 5, y0 + 8, x0 + w + 5, y0 + h + 8], radius=h // 2, fill=shadow_col)
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=h // 2, fill=bg, outline=outline, width=2 if outline else 0)
    tx = cx - (bb[0] + bb[2]) // 2
    ty = cy - (bb[1] + bb[3]) // 2
    d.text((tx, ty), text, font=font, fill=fg)
    return (x0, y0, x0 + w, y0 + h)


def draw_eyebrow(d, label, is_dark_plate, local_f):
    p = ease_headline(local_f / 5.0)
    dy = int((1.0 - p) * 16)
    pill_w = max(250, int(d.textlength(label, font=F_EYEBROW)) + 52)
    x1 = (W - pill_w) // 2
    y1, y2 = 96 + dy, 138 + dy
    bg = (28, 32, 42) if is_dark_plate else INK
    border = GOLD if is_dark_plate else RED
    txt_col = GOLD if is_dark_plate else IVORY
    d.rounded_rectangle([x1, y1, x1 + pill_w, y2], radius=21, fill=bg, outline=border, width=2)
    draw_centered_text(d, y1 + 8, label, F_EYEBROW, txt_col)


def draw_headline_kinetic(img, lines, is_dark_plate, local_f):
    d = ImageDraw.Draw(img)
    font = F_HEAD_LG if len(lines) <= 2 else F_HEAD_MD
    y_base = 160
    for idx, line in enumerate(lines):
        start_f = idx * 3
        p = ease_headline((local_f - start_f) / 7.0)
        dy = int((1.0 - p) * 28)
        col = (IVORY if idx == 0 else GOLD) if is_dark_plate else (INK if idx == 0 else RED)

        strip_h = 76
        strip = Image.new("RGBA", (W, strip_h), (0, 0, 0, 0))
        sd = ImageDraw.Draw(strip)
        tw = draw_centered_text(sd, dy, line, font, col + (int(255 * min(1.0, p * 1.4)),))
        img.paste(strip, (0, y_base), strip)

        if idx == len(lines) - 1:
            ul_p = ease_headline((local_f - (start_f + 6)) / 10.0)
            if ul_p > 0.01:
                ul_w = int(tw * ul_p)
                ul_x1 = (W - tw) // 2
                ul_y = y_base + 64
                ul_col = GOLD if is_dark_plate else RED
                d.rounded_rectangle([ul_x1, ul_y, ul_x1 + ul_w, ul_y + 4], radius=2, fill=ul_col)

        y_base += 68


def draw_subtitle_rich(d, segments):
    x1, y1, x2, y2 = 60, 1525, 1020, 1635
    d.rounded_rectangle([x1, y1, x2, y2], radius=22, fill=(18, 20, 28), outline=GOLD, width=2)
    total_w = sum(d.textlength(txt, font=F_SUBTITLE) for txt, _ in segments)
    curr_x = (W - total_w) / 2
    ty = y1 + 32
    for txt, is_gold in segments:
        d.text((curr_x, ty), txt, font=F_SUBTITLE, fill=GOLD if is_gold else IVORY)
        curr_x += d.textlength(txt, font=F_SUBTITLE)


def draw_footer_rail(d, stage_pos, is_dark_plate):
    stages = ["WORKFLOW", "SYSTEM", "BLUEPRINT"]
    y_rail = 1750
    xs = [240, 540, 840]
    track_bg = (52, 58, 72) if is_dark_plate else CREAM_SHADOW
    track_fg = GOLD if is_dark_plate else RED

    d.line([(xs[0], y_rail), (xs[2], y_rail)], fill=track_bg, width=4)
    prog_x = xs[0] + (xs[2] - xs[0]) * (max(0.0, min(2.0, stage_pos)) / 2.0)
    d.line([(xs[0], y_rail), (int(prog_x), y_rail)], fill=track_fg, width=4)

    active_idx = int(round(stage_pos))
    for i, (st, x) in enumerate(zip(stages, xs)):
        is_act = i <= stage_pos + 0.05
        dot_col = track_fg if is_act else track_bg
        r = 11 if i == active_idx else 7
        d.ellipse([x - r, y_rail - r, x + r, y_rail + r], fill=dot_col)
        lbl_col = track_fg if i == active_idx else (IVORY if is_dark_plate else INK)
        draw_centered_text(d, y_rail - 34, st, F_FOOTER, lbl_col, x_center=x)
    draw_centered_text(d, 1785, "@shyam.decode", F_FOOTER, IVORY if is_dark_plate else INK)


def draw_pointer_cursor(d, x, y, clicking=False):
    s = 0.85 if clicking else 1.0
    pts = [
        (x, y),
        (x, y + int(34 * s)),
        (x + int(10 * s), y + int(25 * s)),
        (x + int(18 * s), y + int(40 * s)),
        (x + int(24 * s), y + int(37 * s)),
        (x + int(16 * s), y + int(22 * s)),
        (x + int(27 * s), y + int(22 * s)),
    ]
    d.polygon(pts, fill=WHITE, outline=INK, width=3)


def load_video_frames_graded(path, target_w, target_h, max_frames=360, start_sec=1.5):
    cap = cv2.VideoCapture(path)
    src_fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    cap.set(cv2.CAP_PROP_POS_FRAMES, int(start_sec * src_fps))
    frames = []
    while len(frames) < max_frames:
        ok, frame = cap.read()
        if not ok:
            break
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        pil_img = Image.fromarray(rgb)
        sw, sh = pil_img.size
        scale = max(target_w / sw, target_h / sh)
        nw, nh = int(sw * scale), int(sh * scale)
        pil_img = pil_img.resize((nw, nh), Image.Resampling.LANCZOS)
        left = (nw - target_w) // 2
        top = (nh - target_h) // 2
        cropped = pil_img.crop((left, top, left + target_w, top + target_h))
        frames.append(grade_pil_image(cropped))
    cap.release()
    return frames


def paste_rounded(base, fg, pos, radius=18):
    mask = Image.new("L", fg.size, 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle([0, 0, fg.size[0], fg.size[1]], radius=radius, fill=255)
    base.paste(fg, pos, mask)


def dim_image(im, factor=0.68):
    arr = np.asarray(im, dtype=np.float32) * factor
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGB")


# ---------------------------------------------------------------------------
# PRELOAD & GRADE REAL ASSETS
# ---------------------------------------------------------------------------
print("Preloading & color-grading real video clips & proof assets...")
SHYAM_FRAMES = load_video_frames_graded(SHYAM_VID, 470, 860, max_frames=360, start_sec=1.5)
PRAMAAN_FRAMES = load_video_frames_graded(PRAMAAN_VID, 470, 860, max_frames=360, start_sec=1.5)

LOGO_RAW = Image.open(LOGO_PATH).convert("RGBA").resize((180, 180), Image.Resampling.LANCZOS)
LOGO_MASK = Image.new("L", (180, 180), 0)
ImageDraw.Draw(LOGO_MASK).ellipse([0, 0, 180, 180], fill=255)

YT_PROOF_RAW = grade_pil_image(Image.open(YT_PROOF).convert("RGB"))
DM_PROOF_RAW = grade_pil_image(Image.open(DM_PROOF).convert("RGB"))


# ---------------------------------------------------------------------------
# VOICE-SYNCHRONIZED CAPTIONS (Driven dynamically by voice_timestamps.json!)
# ---------------------------------------------------------------------------
CAPTION_MAP = [
    (CHUNKS[0]["start"], (CHUNKS[0]["start"] + CHUNKS[0]["end"]) / 2, [("Manual editing ", False), ("BAND KARO!", True)]),
    ((CHUNKS[0]["start"] + CHUNKS[0]["end"]) / 2, CHUNKS[0]["end"], [("1 AI system", True), (" = 2 pages!", False)]),
    (CHUNKS[1]["start"], CHUNKS[1]["end"], [("Yeh hai ", False), ("Shyam Decode ", True), ("ka tutorial...", False)]),
    (CHUNKS[2]["start"], CHUNKS[2]["end"], [("aur yeh ", False), ("PramaanKatha ", True), ("ki animation.", False)]),
    (CHUNKS[3]["start"], CHUNKS[3]["end"], [("Dono ka ", False), ("content alag", True), (" hai...", False)]),
    (CHUNKS[4]["start"], CHUNKS[4]["end"], [("Rules ", False), ("AI mein pehle se LOCK", True), (" hain!", False)]),
    (CHUNKS[5]["start"], CHUNKS[5]["end"], [("Baar baar ", False), ("AI ko samjhana", True), (" nahi padta!", False)]),
    (CHUNKS[6]["start"], CHUNKS[6]["end"], [("Sab ", False), ("1 connected workflow", True), (" mein hota hai.", False)]),
    (CHUNKS[7]["start"], CHUNKS[7]["end"], [("Mera ", False), ("favourite part", True), (" yeh bhi nahi!", False)]),
    (CHUNKS[8]["start"], CHUNKS[8]["end"], [("IG, YT, FB par ", False), ("0 manual upload!", True)]),
    (CHUNKS[9]["start"], CHUNKS[9]["end"], [("Khud ", False), ("golden time publish", True), (" + DM set!", False)]),
    (CHUNKS[10]["start"], CHUNKS[10]["end"], [("Follow karke comment karo ", False), ("WORKFLOW!", True)]),
    (CHUNKS[11]["start"], DURATION + 0.1, [("Poora ", False), ("blueprint DM", True), (" kar dunga!", False)]),
]


def get_caption_segments(t):
    for s, e, segs in CAPTION_MAP:
        if s <= t < e:
            return segs
    return CAPTION_MAP[-1][2]


# ---------------------------------------------------------------------------
# EXACT VOICE-SYNCED BEATS (Driven by voice_timestamps.json!)
# ---------------------------------------------------------------------------
BEAT_STARTS = [
    CHUNKS[0]["start"],   # Beat 0: 0.000s (01_hook)
    CHUNKS[1]["start"],   # Beat 1: 6.211s (02_shyam + 03_pramaan)
    CHUNKS[3]["start"],   # Beat 2: 10.904s (04_content + 05_rules)
    CHUNKS[5]["start"],   # Beat 3: 17.163s (06_noprompt + 07_pipeline)
    CHUNKS[7]["start"],   # Beat 4: 26.351s (08_interrupt + 09_noupload + 10_goldendm)
    CHUNKS[10]["start"],  # Beat 5: 37.021s (11_cta + 12_loop)
]

BEATS = [
    (BEAT_STARTS[0], BEAT_STARTS[1], True, "01 · 1 SYSTEM = 2 PAGES", ["MANUAL UPLOADING", "BAND KARO!"], 0.0),
    (BEAT_STARTS[1], BEAT_STARTS[2], False, "02 · DUAL PAGE PROOF", ["SHYAM DECODE VS", "PRAMAANKATHA"], 0.35),
    (BEAT_STARTS[2], BEAT_STARTS[3], False, "03 · THE HEADFAKE", ["ZERO RE-PROMPTING", "LOCKED BRAND RULES"], 1.0),
    (BEAT_STARTS[3], BEAT_STARTS[4], True, "04 · 1 HUB = 3 PILLARS", ["CONNECTED", "1 AI WORKFLOW"], 1.4),
    (BEAT_STARTS[4], BEAT_STARTS[5], False, "05 · AUTO-DISTRIBUTION", ["0 MANUAL UPLOADS", "GOLDEN TIME PUBLISH"], 2.0),
    (BEAT_STARTS[5], DURATION, True, "06 · GET THE BLUEPRINT", ["COMMENT", '"WORKFLOW" BELOW'], 2.0),
]


def render_beat_image(idx, b_idx):
    t = idx / FPS
    b_start, b_end, is_dark, eyebrow, headlines, target_stage = BEATS[b_idx]
    local_t = max(0.0, t - b_start)
    local_f = int(round(local_t * FPS))

    prev_stage = BEATS[b_idx - 1][5] if b_idx > 0 else target_stage
    rail_p = ease_in_out(local_f / 14.0)
    stage_pos = prev_stage + (target_stage - prev_stage) * rail_p

    img = (PLATE_DARK if is_dark else PLATE_CREAM).copy()
    d = ImageDraw.Draw(img)

    draw_eyebrow(d, eyebrow, is_dark, local_f)
    draw_headline_kinetic(img, headlines, is_dark, local_f)

    # -----------------------------------------------------------------------
    # KALLAWAY VOICE-SYNCED ALTERNATING GEOMETRY
    # -----------------------------------------------------------------------
    if b_idx in (0, 1):
        p_l = ease_ui_card(local_f / 8.0) if b_idx == 0 else 1.0
        p_r = ease_ui_card((local_f - 3) / 8.0) if b_idx == 0 else 1.0
        dy_l = int((1.0 - p_l) * 36)
        dy_r = int((1.0 - p_r) * 36)

        s_frame = SHYAM_FRAMES[idx % len(SHYAM_FRAMES)]
        p_frame = PRAMAAN_FRAMES[idx % len(PRAMAAN_FRAMES)]

        # Voice-synced active spotlight in Beat 1!
        focus_left = (b_idx == 1 and t < CHUNKS[2]["start"])
        focus_right = (b_idx == 1 and t >= CHUNKS[2]["start"])

        if focus_left:
            p_frame = dim_image(p_frame, 0.62)
            dy_l -= 10
        elif focus_right:
            s_frame = dim_image(s_frame, 0.62)
            dy_r -= 10

        lx, ly = 50, 385 + dy_l
        d.rounded_rectangle([lx + 8, ly + 12, lx + 478, ly + 872], radius=24, fill=RED_DARK if is_dark else CREAM_SHADOW)
        paste_rounded(img, s_frame, (lx, ly), radius=24)
        d.rounded_rectangle([lx, ly, lx + 470, ly + 860], radius=24, outline=GOLD if (is_dark or focus_left) else INK, width=4 if focus_left else 3)
        draw_pill_centered(d, lx + 235, ly + 860, "@shyam.decode", INK, GOLD, F_BADGE, pad_x=22, pad_y=9, outline=GOLD)

        rx, ry = 560, 385 + dy_r
        d.rounded_rectangle([rx + 8, ry + 12, rx + 478, ry + 872], radius=24, fill=RED_DARK if is_dark else CREAM_SHADOW)
        paste_rounded(img, p_frame, (rx, ry), radius=24)
        d.rounded_rectangle([rx, ry, rx + 470, ry + 860], radius=24, outline=GOLD if (is_dark or focus_right) else INK, width=4 if focus_right else 3)
        draw_pill_centered(d, rx + 235, ry + 860, "@pramaankatha", INK, GOLD, F_BADGE, pad_x=22, pad_y=9, outline=GOLD)

        d.line([(540, 410), (540, 1220)], fill=GOLD if is_dark else RED, width=4)
        draw_pill_centered(d, 540, 815, "1 SYSTEM", GOLD if is_dark else INK, INK if is_dark else GOLD, F_FOOTER, pad_x=18, pad_y=10, outline=INK if is_dark else GOLD)

    elif b_idx == 2:
        # Beat 2 (10.904 -> 17.163): Voice-synced DivergingHeadfakePaths!
        # Left dashed path draws during 04_content; Right green curve shoots up at 05_rules!
        left_p = ease_ui_card(local_t / 1.4)
        right_p = ease_ui_card((t - CHUNKS[4]["start"]) / 1.8) if t >= CHUNKS[4]["start"] else 0.0

        left_pts = []
        for s in range(25):
            u = s / 24.0
            lx = (1 - u) ** 2 * 540 + 2 * (1 - u) * u * 410 + u ** 2 * 250
            ly = (1 - u) ** 2 * 1185 + 2 * (1 - u) * u * 920 + u ** 2 * 620
            left_pts.append((lx, ly))

        max_idx_l = int(left_p * (len(left_pts) - 1))
        for i in range(0, max_idx_l, 2):
            if i + 1 <= max_idx_l:
                d.line([left_pts[i], left_pts[i + 1]], fill=INK_MUTED, width=8)

        if left_p > 0.65:
            draw_pill_centered(d, 255, 520, "[X] RE-PROMPT", RED, WHITE, F_BADGE, shadow_col=CREAM_SHADOW)
            draw_centered_text(d, 445, "5+ hrs wasted", F_FOOTER, INK_MUTED, x_center=255)

        if right_p > 0.02:
            right_pts = []
            for s in range(25):
                u = s / 24.0
                rx = (1 - u) ** 2 * 540 + 2 * (1 - u) * u * 720 + u ** 2 * 830
                ry = (1 - u) ** 2 * 1185 + 2 * (1 - u) * u * 960 + u ** 2 * 600
                right_pts.append((rx, ry))

            max_idx_r = max(1, int(right_p * (len(right_pts) - 1)))
            drawn_r = right_pts[:max_idx_r + 1]
            if len(drawn_r) >= 2:
                d.line(drawn_r, fill=GREEN, width=13, joint="curve")
            for idx_pt in (8, 16, len(drawn_r) - 1):
                if idx_pt < len(drawn_r):
                    px, py = drawn_r[idx_pt]
                    d.ellipse([px - 11, py - 11, px + 11, py + 11], fill=GOLD, outline=INK, width=3)

            if right_p > 0.65:
                draw_pill_centered(d, 820, 520, "[OK] 1 SYSTEM", GREEN, WHITE, F_BADGE, shadow_col=CREAM_SHADOW)
                draw_centered_text(d, 445, "0 re-prompting", F_FOOTER, GREEN, x_center=820)

        draw_pill_centered(d, 540, 1220, "NEW IDEA", INK, IVORY, F_CARD_TITLE, outline=GOLD, shadow_col=CREAM_SHADOW)

    elif b_idx == 3:
        # Beat 3 (17.163 -> 26.351): Kallaway PromptInputMockup Header + BucketHubDiagram
        hub_p = ease_pop_subtle(local_f / 8.0)
        dy = int((1.0 - min(1.0, hub_p)) * 24)

        # Command Prompt Hub (typing "/workflow --2pages --auto" during 06_noprompt!)
        draw_rounded_card(img, (180, 415 + dy, 900, 625 + dy), DEVICE_DARK, GOLD, RED_DARK, radius=28, border_w=4)
        draw_centered_text(d, 450 + dy, "1 AI WORKFLOW", F_HEAD_MD, GOLD)
        d.rounded_rectangle([220, 525 + dy, 860, 595 + dy], radius=14, fill=(12, 14, 18), outline=(58, 66, 82), width=2)
        cmd_str = "/run --pages=2 --auto-publish"
        typed_n = min(len(cmd_str), int((local_t / 2.2) * len(cmd_str)) + 1)
        blink = "_" if (idx // 7) % 2 == 0 and local_t < 3.0 else ""
        draw_centered_text(d, 547 + dy, cmd_str[:typed_n] + blink, F_MONO, IVORY)

        buckets = [
            ("01", "SCRIPT + VOICE", RED),
            ("02", "9:16 + 3D", GOLD),
            ("03", "AUTO-PUBLISH", GREEN),
        ]
        centers_x = [195, 540, 885]
        card_w = 295

        # Pillars fire cleanly right when 07_pipeline begins (21.010s)!
        pipe_t = max(0.0, t - CHUNKS[6]["start"])
        for i, (cx, (num, title, accent_col)) in enumerate(zip(centers_x, buckets)):
            wire_p = ease_ui_card((pipe_t - i * 1.1) / 0.65) if t >= CHUNKS[6]["start"] else 0.0
            card_p = ease_pop_subtle((pipe_t - (0.35 + i * 1.1)) / 0.5) if t >= CHUNKS[6]["start"] else 0.0

            y_start = 625 + dy
            y_mid = 735 + dy
            y_end = 845 + dy
            if wire_p > 0.01:
                if wire_p <= 0.35:
                    s = wire_p / 0.35
                    pt = (540, int(y_start + (y_mid - y_start) * s))
                    d.line([(540, y_start), pt], fill=GOLD, width=6)
                elif wire_p <= 0.70:
                    s = (wire_p - 0.35) / 0.35
                    pt = (int(540 + (cx - 540) * s), y_mid)
                    d.line([(540, y_start), (540, y_mid)], fill=GOLD, width=6)
                    d.line([(540, y_mid), pt], fill=GOLD, width=6)
                else:
                    s = (wire_p - 0.70) / 0.30
                    pt = (cx, int(y_mid + (y_end - y_mid) * s))
                    d.line([(540, y_start), (540, y_mid), (cx, y_mid)], fill=GOLD, width=6)
                    d.line([(cx, y_mid), pt], fill=GOLD, width=6)
                if wire_p < 0.98:
                    d.ellipse([pt[0] - 10, pt[1] - 10, pt[0] + 10, pt[1] + 10], fill=WHITE, outline=GOLD, width=3)
                else:
                    d.ellipse([cx - 9, y_end - 9, cx + 9, y_end + 9], fill=GOLD, outline=INK, width=2)

            if card_p > 0.02:
                cdy = int((1.0 - min(1.0, card_p)) * 22)
                x0, x1 = cx - card_w // 2, cx + card_w // 2
                y_top = y_end + cdy
                y_bot = 1195 + dy + cdy
                draw_rounded_card(img, (x0, y_top, x1, y_bot), IVORY, accent_col, RED_DARK, radius=24, border_w=3)
                d.rounded_rectangle([x0 + 36, y_top + 18, x1 - 36, y_top + 26], radius=4, fill=accent_col)

                icy = y_top + 115
                if i == 0:
                    heights = [22, 46, 64, 38, 54, 26]
                    for b_k, bh in enumerate(heights):
                        bx = cx - 48 + b_k * 18
                        d.rounded_rectangle([bx, icy - bh // 2, bx + 10, icy + bh // 2], radius=5, fill=accent_col)
                elif i == 1:
                    d.rounded_rectangle([cx - 28, icy - 44, cx + 28, icy + 44], radius=10, fill=INK, outline=accent_col, width=3)
                    d.polygon([(cx - 10, icy - 16), (cx - 10, icy + 16), (cx + 16, icy)], fill=GOLD)
                else:
                    d.ellipse([cx - 12, icy + 12, cx + 12, icy + 36], fill=accent_col)
                    d.arc([cx - 32, icy - 10, cx + 32, icy + 54], start=220, end=320, fill=accent_col, width=6)
                    d.arc([cx - 52, icy - 32, cx + 52, icy + 76], start=220, end=320, fill=accent_col, width=6)

                draw_pill_centered(d, cx, y_top + 210, num, accent_col, INK if accent_col == GOLD else WHITE, F_FOOTER, pad_x=20, pad_y=6)
                draw_centered_text(d, y_top + 265, title, F_BUCKET_TITLE, INK, x_center=cx)

    elif b_idx == 4:
        # Beat 4 (26.351 -> 37.021): Browser swaps cleanly right at 10_goldendm (33.342s)!
        in_p = ease_ui_card(local_f / 9.0)
        dy_c = int((1.0 - in_p) * 32)

        dm_start = CHUNKS[9]["start"]  # 33.342s
        show_second = t >= dm_start
        trans_f = int(round((t - dm_start) * FPS))
        slide_p = ease_ui_card(trans_f / 12.0) if show_second else 0.0

        drift_t = (t - dm_start) if show_second else local_t
        kb_scale = 1.0 + 0.035 * min(1.0, drift_t / 4.5)

        raw_img = DM_PROOF_RAW if show_second else YT_PROOF_RAW
        sw, sh = raw_img.size
        base_scale = min(920 / sw, 640 / sh) * kb_scale
        nw, nh = int(sw * base_scale), int(sh * base_scale)
        zoomed = raw_img.resize((nw, nh), Image.Resampling.LANCZOS)
        vp_w, vp_h = min(920, nw), min(640, nh)
        cl, ct = (nw - vp_w) // 2, (nh - vp_h) // 2
        vp_img = zoomed.crop((cl, ct, cl + vp_w, ct + vp_h))

        win_w = vp_w + 44
        win_x1 = (W - win_w) // 2
        win_y1 = 485 + dy_c
        win_y2 = win_y1 + 78 + vp_h + 24
        draw_rounded_card(img, (win_x1, win_y1, win_x1 + win_w, win_y2), DEVICE_DARK, GOLD, CREAM_SHADOW, radius=26, border_w=3)

        for d_i, d_col in enumerate([(220, 70, 60), (245, 196, 67), (35, 175, 85)]):
            d.ellipse([win_x1 + 28 + d_i * 26, win_y1 + 28, win_x1 + 44 + d_i * 26, win_y1 + 44], fill=d_col)

        url_txt = "COMMENT-TO-DM AUTOMATION · LIVE" if show_second else "YOUTUBE STUDIO · SCHEDULED"
        d.rounded_rectangle([win_x1 + 145, win_y1 + 18, win_x1 + win_w - 28, win_y1 + 56], radius=14, fill=(32, 36, 46))
        draw_centered_text(d, win_y1 + 26, url_txt, F_FOOTER, GOLD, x_center=win_x1 + 145 + (win_w - 173) // 2)

        px = win_x1 + 22 + (int((1.0 - slide_p) * 35) if show_second else 0)
        py = win_y1 + 74
        paste_rounded(img, vp_img, (px, py), radius=14)

    else:
        # Beat 5 (37.021 -> 46.154): Voice-Synced Comment + Follow-Gate!
        p1 = ease_ui_card(local_f / 8.0)
        dy = int((1.0 - p1) * 28)

        draw_rounded_card(img, (95, 470 + dy, 985, 1180 + dy), IVORY, GOLD, RED_DARK, radius=28)

        d.rounded_rectangle([140, 520 + dy, 745, 616 + dy], radius=18, fill=WHITE, outline=INK, width=2)
        kw = "WORKFLOW"
        typed_chars = min(len(kw), int((local_t / 1.5) * len(kw)) + 1)
        cursor_blink = "|" if (idx // 8) % 2 == 0 and local_t < 1.8 else ""
        d.text((170, 546 + dy), kw[:typed_chars] + cursor_blink, font=F_CARD_TITLE, fill=INK)

        post_dip = 1.90 <= local_t < 2.05
        post_pressed = local_t >= 2.05
        post_pad = -4 if post_dip else (2 if 2.05 <= local_t < 2.20 else 0)
        post_bg = GOLD if post_pressed else RED
        post_txt = INK if post_pressed else WHITE
        d.rounded_rectangle([765 - post_pad, 520 + dy - post_pad, 940 + post_pad, 616 + dy + post_pad], radius=18, fill=post_bg, outline=INK, width=2)
        draw_centered_text(d, 550 + dy, "POSTED" if post_pressed else "POST", F_CARD_TITLE if not post_pressed else F_BADGE, post_txt, x_center=852)

        if 2.05 <= local_t <= 2.65:
            rp = (local_t - 2.05) / 0.60
            rad = int(12 + rp * 48)
            d.ellipse([852 - rad, 568 + dy - rad, 852 + rad, 568 + dy + rad], outline=GOLD, width=4)

        d.line([(160, 668 + dy), (920, 668 + dy)], fill=CREAM_SHADOW, width=2)

        # Follow snap synced to end of "warna DM nahi jaayega" (~3.45s into Beat 5)
        f_dip = 3.35 <= local_t < 3.50
        followed = local_t >= 3.50
        ring_col = GREEN if followed else RED
        img.paste(LOGO_RAW, (450, 710 + dy), LOGO_MASK)
        d.ellipse([446, 706 + dy, 634, 894 + dy], outline=ring_col, width=5)
        draw_centered_text(d, 920 + dy, "@shyam.decode", F_CARD_TITLE, INK)

        f_pad = -5 if f_dip else (3 if 3.50 <= local_t < 3.65 else 0)
        btn_bg = GREEN if followed else RED
        btn_lbl = "FOLLOWING [OK]" if followed else "FOLLOW"
        d.rounded_rectangle([240 - f_pad, 1015 + dy - f_pad, 840 + f_pad, 1110 + dy + f_pad], radius=22, fill=btn_bg, outline=INK, width=2)
        draw_centered_text(d, 1042 + dy, btn_lbl, F_CARD_TITLE, WHITE)

        if 3.50 <= local_t <= 4.30:
            rp = (local_t - 3.50) / 0.80
            rad = int(15 + rp * 65)
            d.ellipse([540 - rad, 1062 + dy - rad, 540 + rad, 1062 + dy + rad], outline=GOLD, width=4)

        if 1.1 <= local_t <= 4.0:
            if local_t < 2.20:
                arc_p = ease_in_out((local_t - 1.1) / 0.7)
                cx = int(720 + (852 - 720) * arc_p)
                cy = int(660 + (568 - 660) * arc_p - math.sin(arc_p * math.pi) * 28)
            elif local_t < 3.35:
                arc_p = ease_in_out((local_t - 2.20) / 1.1)
                cx = int(852 + (540 - 852) * arc_p + math.sin(arc_p * math.pi) * 90)
                cy = int(568 + (1062 - 568) * arc_p)
            else:
                cx, cy = 540, 1062
            draw_pointer_cursor(d, cx, cy, clicking=(post_dip or f_dip))

    draw_subtitle_rich(d, get_caption_segments(t))
    draw_footer_rail(d, stage_pos, is_dark)
    return img


def render_frame(idx):
    t = idx / FPS
    b_idx = 0
    for i, b in enumerate(BEATS):
        if b[0] <= t < b[1]:
            b_idx = i
            break
    if t >= BEATS[-1][0]:
        b_idx = len(BEATS) - 1

    b_start = BEATS[b_idx][0]
    local_f = int(round((t - b_start) * FPS))

    curr_img = render_beat_image(idx, b_idx)

    if b_idx > 0 and local_f < 4 and BEATS[b_idx][2] != BEATS[b_idx - 1][2]:
        prev_img = render_beat_image(max(0, idx - 1), b_idx - 1)
        wipe_p = ease_headline((local_f + 1) / 4.0)
        cut_y = int(H * wipe_p)
        out_arr = np.array(prev_img)
        curr_arr = np.array(curr_img)
        out_arr[:cut_y, :, :] = curr_arr[:cut_y, :, :]
        if 4 <= cut_y < H - 4:
            out_arr[cut_y - 3:cut_y + 1, :, :] = GOLD
    else:
        out_arr = np.array(curr_img)

    return np.clip(out_arr.astype(np.float32) * VIGNETTE_MAP, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------------------
# STREAM TO FFMPEG + MUX NORMALIZED VIRAJ AUDIO (-16.0 LUFS, bt709)
# ---------------------------------------------------------------------------
print(f"Rendering {TOTAL_FRAMES} voice-synced Kallaway frames ({DURATION:.2f}s @ {FPS}fps) to {OUT_MP4}...")
cmd = [
    "ffmpeg", "-y",
    "-f", "rawvideo", "-vcodec", "rawvideo",
    "-s", f"{W}x{H}", "-pix_fmt", "rgb24", "-r", str(FPS),
    "-i", "-",
    "-i", AUDIO_WAV,
    "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
    "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
    "-c:a", "aac", "-b:a", "192k", "-shortest",
    "-movflags", "+faststart",
    OUT_MP4
]

proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
qa_times = [0.6, 5.2, 7.5, 12.5, 16.0, 20.5, 26.5, 30.5, 36.2]
qa_frame_indices = {int(round(qt * FPS)): i for i, qt in enumerate(qa_times)}

for idx in range(TOTAL_FRAMES):
    frame = render_frame(idx)
    proc.stdin.write(frame.tobytes())
    if idx in qa_frame_indices:
        q_i = qa_frame_indices[idx]
        Image.fromarray(frame).save(os.path.join(QA_DIR, f"qa_{q_i:02d}.png"))

proc.stdin.close()
ret = proc.wait()
if ret != 0:
    raise RuntimeError(f"FFmpeg exited with code {ret}")

print("Building 3x3 QA contact sheet...")
tiles = []
for i in range(9):
    im = Image.open(os.path.join(QA_DIR, f"qa_{i:02d}.png")).resize((360, 640), Image.Resampling.LANCZOS)
    tiles.append(im)

sheet = Image.new("RGB", (360 * 3, 640 * 3), (20, 20, 20))
for i, tile in enumerate(tiles):
    r, c = divmod(i, 3)
    sheet.paste(tile, (c * 360, r * 640))
sheet.save(QA_SHEET)
print("DONE! Saved:", OUT_MP4)
print("QA Sheet:", QA_SHEET)
