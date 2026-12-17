"""
SHYAM_WARM_RED_EDITORIAL_V2 — Permanent Shared Core Renderer & QA Guardrails.
Locked tokens from brand/shyam_decode_editorial_v2/01_GLOBAL_BRAND_BIBLE.md & policy.json.
"""

import json
import math
import os
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

_REPO_ROOT = Path(os.environ.get("SHYAM_DECODE_ROOT", Path(__file__).resolve().parents[3]))
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))
from shared.fonts import load_font, resolve_font_path

W, H = 1080, 1920

# Locked SHYAM_WARM_RED_EDITORIAL_V2 Palette
CREAM = (236, 215, 148)         # #ECD794
CREAM_SURFACE = (248, 232, 191) # #F8E8BF
SHADOW_TAN = (210, 185, 125)    # #D2B97D
RED = (174, 8, 5)               # #AE0805
DEEP_RED = (147, 0, 0)          # #930000
INK = (36, 8, 6)                # #240806
INK_MUTED = (96, 62, 54)
IVORY = (248, 232, 191)         # #F8E8BF
GOLD = (235, 175, 30)           # #EBAF1E
GREEN = (22, 138, 53)           # #168A35
WHITE = (255, 255, 255)
DARK_CARD = (42, 12, 10)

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
F_HEAD_LG = fnt(FONT_BLACK, 54)
F_HEAD_MD = fnt(FONT_BLACK, 44)
F_CARD_TITLE = fnt(FONT_BLACK, 32)
F_CARD_SUB = fnt(FONT_BOLD, 25)
F_BUCKET_TITLE = fnt(FONT_BLACK, 26)
F_BADGE = fnt(FONT_BLACK, 23)
F_SUBTITLE = fnt(FONT_BOLD, 34)
F_FOOTER = fnt(FONT_BOLD, 20)
F_MONO = fnt(FONT_MONO, 21)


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
    return _cubic_bezier_y(t, 0.34, 1.18, 0.64, 1.0)


def ease_in_out(t):
    return _cubic_bezier_y(t, 0.65, 0.0, 0.35, 1.0)


def make_warm_cream_plate():
    yy, xx = np.mgrid[0:H, 0:W]
    dx = (xx - W * 0.5) / (W * 0.62)
    dy = (yy - 840.0) / (H * 0.46)
    dist2 = dx * dx + dy * dy
    spotlight = np.exp(-dist2 * 1.45) * 0.035
    vignette = np.clip(dist2 - 0.55, 0.0, 1.5) * 0.08

    rng = np.random.default_rng(42)
    noise = rng.integers(-4, 5, size=(H // 2, W // 2, 1), dtype=np.int16)
    noise_full = np.repeat(np.repeat(noise, 2, axis=0), 2, axis=1)

    plate = np.zeros((H, W, 3), dtype=np.float32)
    for c in range(3):
        plate[..., c] = CREAM[c] * (1.0 + spotlight - vignette)
    return Image.fromarray(np.clip(plate + noise_full, 0, 255).astype(np.uint8), mode="RGB")


def make_deep_red_plate():
    yy, xx = np.mgrid[0:H, 0:W]
    dx = (xx - W * 0.5) / (W * 0.60)
    dy = (yy - 820.0) / (H * 0.48)
    dist2 = dx * dx + dy * dy
    center_glow = np.exp(-dist2 * 1.35)
    t = np.clip(1.0 - center_glow, 0.0, 1.0)

    rng = np.random.default_rng(42)
    noise = rng.integers(-4, 5, size=(H // 2, W // 2, 1), dtype=np.int16)
    noise_full = np.repeat(np.repeat(noise, 2, axis=0), 2, axis=1)

    plate = np.zeros((H, W, 3), dtype=np.float32)
    for c in range(3):
        plate[..., c] = RED[c] * (1.0 - t) + DEEP_RED[c] * t
    return Image.fromarray(np.clip(plate + noise_full, 0, 255).astype(np.uint8), mode="RGB")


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


def draw_pill_centered(d, cx, cy, text, bg, fg, font, pad_x=26, pad_y=11, outline=None, shadow_col=None):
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


def draw_eyebrow(d, label, is_red_plate, local_f, y_top=100):
    p = ease_headline(local_f / 5.0)
    dy = int((1.0 - p) * 14)
    pill_w = max(250, int(d.textlength(label, font=F_EYEBROW)) + 52)
    x1 = (W - pill_w) // 2
    y1, y2 = y_top + dy, y_top + 42 + dy
    bg = DARK_CARD if is_red_plate else INK
    border = GOLD if is_red_plate else RED
    txt_col = GOLD if is_red_plate else IVORY
    d.rounded_rectangle([x1, y1, x1 + pill_w, y2], radius=21, fill=bg, outline=border, width=2)
    draw_centered_text(d, y1 + 8, label, F_EYEBROW, txt_col)


def draw_headline_kinetic(img, lines, is_red_plate, local_f, y_start=162):
    d = ImageDraw.Draw(img)
    font = F_HEAD_LG if len(lines) <= 2 else F_HEAD_MD
    y_base = y_start
    for idx, line in enumerate(lines):
        start_f = idx * 3
        p = ease_headline((local_f - start_f) / 7.0)
        dy = int((1.0 - p) * 24)
        col = (IVORY if idx == 0 else GOLD) if is_red_plate else (INK if idx == 0 else RED)

        strip_h = 74
        strip = Image.new("RGBA", (W, strip_h), (0, 0, 0, 0))
        sd = ImageDraw.Draw(strip)
        tw = draw_centered_text(sd, dy, line, font, col + (int(255 * min(1.0, p * 1.4)),))
        img.paste(strip, (0, y_base), strip)

        if idx == len(lines) - 1:
            ul_p = ease_headline((local_f - (start_f + 6)) / 10.0)
            if ul_p > 0.01:
                ul_w = int(tw * ul_p)
                ul_x1 = (W - tw) // 2
                ul_y = y_base + 62
                ul_col = GOLD if is_red_plate else RED
                d.rounded_rectangle([ul_x1, ul_y, ul_x1 + ul_w, ul_y + 4], radius=2, fill=ul_col)

        y_base += 66


def draw_subtitle_rich(d, segments):
    # Locked Subtitle Banner Zone: Y = 1525..1635 (cy = 1580), >= 150px below Hero Y=1340
    x1, y1, x2, y2 = 60, 1525, 1020, 1635
    d.rounded_rectangle([x1, y1, x2, y2], radius=22, fill=INK, outline=GOLD, width=2)
    total_w = sum(d.textlength(txt, font=F_SUBTITLE) for txt, _ in segments)
    curr_x = (W - total_w) / 2
    ty = y1 + 32
    for txt, is_gold in segments:
        d.text((curr_x, ty), txt, font=F_SUBTITLE, fill=GOLD if is_gold else IVORY)
        curr_x += d.textlength(txt, font=F_SUBTITLE)


def draw_footer_rail(d, stage_pos, is_red_plate, stages=("WORKFLOW", "SYSTEM", "BLUEPRINT")):
    y_rail = 1750
    xs = [240, 540, 840]
    track_bg = (108, 16, 14) if is_red_plate else SHADOW_TAN
    track_fg = GOLD if is_red_plate else RED

    d.line([(xs[0], y_rail), (xs[2], y_rail)], fill=track_bg, width=4)
    prog_x = xs[0] + (xs[2] - xs[0]) * (max(0.0, min(2.0, stage_pos)) / 2.0)
    d.line([(xs[0], y_rail), (int(prog_x), y_rail)], fill=track_fg, width=4)

    active_idx = int(round(stage_pos))
    for i, (st, x) in enumerate(zip(stages, xs)):
        is_act = i <= stage_pos + 0.05
        dot_col = track_fg if is_act else track_bg
        r = 11 if i == active_idx else 7
        d.ellipse([x - r, y_rail - r, x + r, y_rail + r], fill=dot_col)
        lbl_col = track_fg if i == active_idx else (IVORY if is_red_plate else INK)
        draw_centered_text(d, y_rail - 34, st, F_FOOTER, lbl_col, x_center=x)
    draw_centered_text(d, 1785, "@shyam.decode", F_FOOTER, IVORY if is_red_plate else INK)


def paste_rounded(base, fg, pos, radius=18):
    mask = Image.new("L", fg.size, 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle([0, 0, fg.size[0], fg.size[1]], radius=radius, fill=255)
    base.paste(fg, pos, mask)


def load_video_frames(path, target_w, target_h, max_frames=360, start_sec=1.5):
    cap = cv2.VideoCapture(str(path))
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
        frames.append(pil_img.crop((left, top, left + target_w, top + target_h)))
    cap.release()
    return frames


def _visible_chars(s):
    return sum(not unicodedata.category(c).startswith("M") and unicodedata.category(c) != "Cf" for c in unicodedata.normalize("NFC", s))


def _fmt_srt_clock(sec):
    ms = int(round(max(0.0, sec) * 1000))
    h, rem = divmod(ms, 3600000)
    m, rem = divmod(rem, 60000)
    s, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def validate_and_export_srt(caption_map, duration, out_srt: Path, max_cps=17.0, min_dur=0.8, max_line_chars=42):
    """Validate caption timings/CPS against policy.json and export exact rendered SRT."""
    lines_out = []
    prev_end = 0.0
    for idx, (start, end, segs) in enumerate(caption_map, 1):
        end_clamped = min(end, duration)
        dur = end_clamped - start
        text = "".join(t for t, _ in segs).strip()
        n = _visible_chars(text)
        cps = n / dur if dur > 0 else 999.0
        if start < prev_end - 0.001 or dur < min_dur:
            raise ValueError(f"Caption cue {idx} invalid duration/overlap: start={start:.3f}, end={end_clamped:.3f}, dur={dur:.3f}")
        if n == 0 or n > max_line_chars:
            raise ValueError(f"Caption cue {idx} length {n} out of range (1..{max_line_chars}): {text!r}")
        if cps > max_cps:
            raise ValueError(f"Caption cue {idx} CPS {cps:.2f} > {max_cps}: {text!r}")
        lines_out.append(f"{idx}\n{_fmt_srt_clock(start)} --> {_fmt_srt_clock(end_clamped)}\n{text}\n")
        prev_end = end_clamped
    out_srt.parent.mkdir(parents=True, exist_ok=True)
    out_srt.write_text("\n".join(lines_out), encoding="utf-8")
    return out_srt


def validate_narration_chunks(chunks):
    """Fail closed if the final narration chunk ends with an incomplete thought or ellipsis."""
    if not chunks:
        raise ValueError("No narration chunks supplied")
    last_text = chunks[-1]["text"].strip()
    if last_text.endswith("...") or last_text.endswith("…"):
        raise ValueError(f"Final narration chunk ends with ellipsis (truncated thought): {last_text!r}")
    for bad_tail in ("तो", "और", "लेकिन", "toh", "aur", "lekin"):
        if re.search(rf"\b{re.escape(bad_tail)}[.!?।]*$", last_text, flags=re.IGNORECASE):
            raise ValueError(f"Final narration chunk ends with incomplete conjunction '{bad_tail}': {last_text!r}")


def enforce_release_gate(video_path: Path, episode: str, captions_srt: Path, review_json: Path | None = None, out_report: Path | None = None, require_pass: bool = True):
    """Run qa.py audit on the final encoded MP4 and fail closed if not PASS (or if require_pass=False, still return report)."""
    qa_root = Path(__file__).resolve().parents[3] / "qa" / "reel-quality"
    qa_py = qa_root / "qa.py"
    policy_json = qa_root / "policy.json"
    if out_report is None:
        out_report = Path(video_path).with_suffix(".qa.json")
    cmd = [
        "python", str(qa_py), "audit",
        "--episode", episode,
        "--video", str(video_path),
        "--captions", str(captions_srt),
        "--policy", str(policy_json),
        "--out", str(out_report),
    ]
    if review_json is not None:
        cmd.extend(["--review", str(review_json)])
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode == 3:
        raise RuntimeError(f"QA engine error (exit 3): {res.stderr.strip()}")
    report = json.loads(Path(out_report).read_text(encoding="utf-8"))
    if require_pass and (res.returncode != 0 or report.get("release") != "PASS"):
        failed = [c["id"] for c in report.get("checks", []) if c["status"] != "PASS"]
        raise RuntimeError(f"Release gate BLOCKED ({report.get('release')}): unresolved checks = {failed}")
    return report


def enforce_publish_gate(video_path: Path, report_path: Path, captions_srt: Path | None = None, review_json: Path | None = None):
    """Fail-closed publishing gate: verifies exact video SHA-256, non-stale policy/engine/inputs, and PASS release status."""
    import sys
    qa_root = Path(__file__).resolve().parents[3] / "qa" / "reel-quality"
    if str(qa_root) not in sys.path:
        sys.path.insert(0, str(qa_root))
    import qa

    video_path = Path(video_path)
    report_path = Path(report_path)
    policy_path = qa_root / "policy.json"
    if not video_path.is_file() or not report_path.is_file():
        raise FileNotFoundError("Video or QA report missing; publishing blocked.")
    if not captions_srt or not Path(captions_srt).is_file():
        raise FileNotFoundError("Exact rendered SRT missing; publishing blocked.")
    if not review_json or not Path(review_json).is_file():
        raise FileNotFoundError("Evidence-bound review JSON missing; publishing blocked.")

    report = qa.load(report_path)
    policy = qa.load(policy_path)
    qa.validate_report(report, policy, qa.sha(policy_path))

    if report.get("video_sha256") != qa.sha(video_path):
        raise ValueError("Video SHA-256 mismatch: video was modified after QA approval.")
    if report.get("caption_sha256") != qa.sha(captions_srt):
        raise ValueError("Caption SRT SHA-256 mismatch: captions changed after QA approval.")
    if report.get("review_sha256") != qa.sha(review_json):
        raise ValueError("Review JSON SHA-256 mismatch: review changed after QA approval.")
    if report.get("release") != "PASS":
        blocked = [c["id"] for c in report.get("checks", []) if c["status"] != "PASS"]
        raise ValueError(f"Draft/unapproved candidate cannot enter publishing queue (release={report.get('release')}, blocked={blocked})")
    return report


def validate_attention_plan(plan_path: Path, out_report: Path | None = None, require_pass: bool = False):
    """Run DECODE attention_check.py validate on an episode's attention_plan.json."""
    plan_path = Path(plan_path)
    if not plan_path.is_file():
        raise FileNotFoundError(f"Attention plan missing: {plan_path}")
    att_py = Path(__file__).resolve().parents[3] / ".agents" / "skills" / "shyam-attention-retention" / "scripts" / "attention_check.py"
    if out_report is None:
        out_report = plan_path.with_name(plan_path.stem + "_report.json")
    res = subprocess.run(["python", str(att_py), "validate", "--plan", str(plan_path), "--out", str(out_report)], capture_output=True, text=True)
    if res.returncode == 3:
        raise RuntimeError(f"Attention plan error (exit 3): {res.stderr.strip()}")
    rep = json.loads(Path(out_report).read_text(encoding="utf-8"))
    if require_pass and res.returncode != 0:
        blocked = [k for k, v in rep.get("checks", {}).items() if v.get("status") != "PASS"]
        raise ValueError(f"Attention plan blocked ({rep.get('decision')}): {blocked}")
    return rep


def reconcile_attention_plan(plan_path: Path, actual_duration: float, tolerance_s: float = 0.15):
    """Verify an observed attention_plan.json matches actual encoded video duration and has zero structural FAILs."""
    plan = json.loads(Path(plan_path).read_text(encoding="utf-8"))
    planned_dur = float(plan.get("duration_seconds", 0.0))
    if abs(planned_dur - actual_duration) > tolerance_s:
        raise ValueError(f"Attention plan duration {planned_dur:.3f}s mismatches encoded duration {actual_duration:.3f}s")
    rep = validate_attention_plan(plan_path, require_pass=False)
    structural_fails = [k for k, v in rep.get("checks", {}).items() if v.get("status") == "FAIL"]
    if structural_fails:
        raise ValueError(f"Attention plan has structural FAILs: {structural_fails}")
    return rep
