"""
Editorial Motion Graphics Engine v2.5 (Shyam.Decode)
Implements Creative Review V2.4 Corrections:
- 1. Accurate hypothetical-data disclosure:
     - Renders "ILLUSTRATIVE RETENTION MODEL" directly on canvas.
     - Callout badge clearly indicates model drop: "▼ -82% DROP (MODEL)".
     - Removed unsupported causal claims like "PROOF HOLDS THEM".
     - Uses honest observed pattern: "OBSERVED PATTERN: EARLY PREAMBLE DROPS RETENTION."
- 2. Consistent narrative structure and terminology:
     - The 3 elements are named PROOF, MECHANICS, CONTEXT.
     - Flawed sequence: [01 / MECHANICS] [02 / CONTEXT] [03 / PROOF].
     - Restructured sequence: [01 / PROOF] [02 / MECHANICS] [03 / CONTEXT].
     - Matches takeaway 1:1: "PROOF FIRST. MECHANICS SECOND."
- 3. Enhanced editorial visual authorship:
     - Reduced bordered card aesthetic; elevated architectural editorial columns.
     - Stronger scale contrast, high negative space, restrained color accents.
- 4. Full 360px mobile legibility and 2.033s static reading hold on takeaway.
- 5. Strictly silent outro after F210.
"""
import json
import math
from pathlib import Path
from functools import lru_cache
from typing import List, Tuple, Dict
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
MANIFEST_PATH = ROOT / "production" / "scene-manifest.json"

W_CANVAS = 720
H_CANVAS = 1280
FPS = 30
TOTAL_FRAMES = 240

COLOR_OBSIDIAN = (14, 17, 23, 255)
COLOR_PAPER_WARM = (244, 235, 212, 255)
COLOR_TEXT_IVORY = (245, 242, 235, 255)
COLOR_TEXT_INK = (16, 20, 29, 255)
COLOR_MUTED_LIGHT = (138, 144, 157, 255)
COLOR_MUTED_DARK = (96, 102, 116, 255)
COLOR_CORAL = (255, 90, 54, 255)        # Drop / Failure semantic accent
COLOR_EMERALD = (11, 110, 89, 255)      # Proof / Solution semantic accent
COLOR_SLATE_LINE = (38, 44, 58, 255)
COLOR_RULE_LIGHT = (218, 210, 196, 255)

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[3]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))
from shared.fonts import load_font

@lru_cache(maxsize=32)
def font_sans(size: int, bold: bool = True):
    return load_font("sans_bold" if bold else "sans", size)

@lru_cache(maxsize=32)
def font_mono(size: int, bold: bool = True):
    return load_font("mono_bold" if bold else "mono", size)


# ---------------------------------------------------------------------------
# Deterministic Easing
# ---------------------------------------------------------------------------

def make_cubic_bezier(x1: float, y1: float, x2: float, y2: float):
    def sample_x(t: float) -> float:
        return 3.0 * (1.0 - t)**2 * t * x1 + 3.0 * (1.0 - t) * t**2 * x2 + t**3
    def sample_y(t: float) -> float:
        return 3.0 * (1.0 - t)**2 * t * y1 + 3.0 * (1.0 - t) * t**2 * y2 + t**3
    def sample_dx(t: float) -> float:
        return 3.0 * (1.0 - t)**2 * x1 + 6.0 * (1.0 - t) * t * (x2 - x1) + 3.0 * t**2 * (1.0 - x2)
    def solve(x: float) -> float:
        if x <= 0.0: return 0.0
        if x >= 1.0: return 1.0
        t = x
        for _ in range(12):
            dx = sample_dx(t)
            if abs(dx) < 1e-6: break
            diff = sample_x(t) - x
            if abs(diff) < 1e-6: break
            t -= diff / dx
            t = max(0.0, min(1.0, t))
        return max(0.0, min(1.0, sample_y(t)))
    return solve

ease_enter = make_cubic_bezier(0.0, 0.0, 0.3, 1.0)
ease_smooth = make_cubic_bezier(0.25, 0.0, 0.25, 1.0)

def progress_at_frame(frame: int, start_frame: int, duration_frames: int, ease: str = "enter") -> float:
    if duration_frames <= 0:
        return 1.0 if frame >= start_frame else 0.0
    if frame <= start_frame:
        return 0.0
    if frame >= start_frame + duration_frames:
        return 1.0
    t = (frame - start_frame) / float(duration_frames)
    solvers = {"enter": ease_enter, "smooth": ease_smooth}
    return solvers.get(ease, ease_enter)(t)


# ---------------------------------------------------------------------------
# Scene 1: The Retention Cliff (F0 to F89 / 3.000s)
# ---------------------------------------------------------------------------

def render_scene_1(frame: int) -> Image.Image:
    """
    Scene 1: Large-scale typographic hook and single dominant retention cliff.
    Direct on-canvas disclosure: 'ILLUSTRATIVE RETENTION MODEL'
    Factually honest headline: 'WHY TECH REELS DROP VIEWERS'
    No unsupported causal guarantees.
    """
    im = Image.new("RGBA", (W_CANVAS, H_CANVAS), COLOR_OBSIDIAN)
    d = ImageDraw.Draw(im, "RGBA")
    
    p_title = progress_at_frame(frame, 0, 12, "enter")
    p_curve = progress_at_frame(frame, 12, 24, "enter")
    p_cliff = progress_at_frame(frame, 36, 10, "enter")
    p_takeaway = progress_at_frame(frame, 46, 12, "enter")
    
    # 1. Typographic Hook (Large scale: 50px bold)
    top_y = 195
    f_h1 = font_sans(50, True)
    
    # Actual rendered canvas disclosure of hypothetical model
    d.text((54, top_y), "ILLUSTRATIVE RETENTION MODEL", font=font_mono(15, True), fill=COLOR_MUTED_LIGHT)
    
    # Factually sound headline
    d.text((54, top_y + 36), "WHY TECH REELS", font=f_h1, fill=COLOR_TEXT_IVORY)
    d.text((54, top_y + 96), "DROP VIEWERS", font=f_h1, fill=COLOR_CORAL)
    
    d.line((54, top_y + 160, 626, top_y + 160), fill=COLOR_SLATE_LINE, width=2)
    
    # 2. Retention Telemetry Curve (Y = 390 to 670)
    gx0, gx1 = 54, 626
    gw = gx1 - gx0
    gy_100 = 405
    gy_18 = 625
    gh = gy_18 - gy_100
    
    f_axis = font_mono(15, True)
    d.line((gx0, gy_100, gx1, gy_100), fill=(COLOR_SLATE_LINE[0], COLOR_SLATE_LINE[1], COLOR_SLATE_LINE[2], 160), width=1)
    d.line((gx0, gy_18, gx1, gy_18), fill=(80, 90, 110, 220), width=2)
    
    d.text((gx0, gy_100 - 22), "100% HOOK START", font=f_axis, fill=COLOR_TEXT_IVORY)
    d.text((gx0, gy_18 + 10), "18% RESIDUAL", font=f_axis, fill=COLOR_CORAL)
    
    # Timestamp markers
    d.text((gx0, gy_18 + 36), "0:00", font=f_axis, fill=COLOR_MUTED_LIGHT)
    d.text((gx0 + int(gw * 0.28), gy_18 + 36), "0:03 (PREAMBLE)", font=font_mono(15, True), fill=COLOR_CORAL)
    d.text((gx1 - 45, gy_18 + 36), "0:30", font=f_axis, fill=COLOR_MUTED_LIGHT)
    
    # Exact curve: 100% -> 18% (-82% drop on this model)
    n_pts = 90
    max_idx = int(n_pts * min(1.0, max(0.0, p_curve)))
    pts = []
    
    for i in range(max_idx + 1):
        t = i / float(n_pts)
        px = gx0 + t * gw
        if t < 0.28:
            ret = 1.0 - 0.04 * (t / 0.28)
        elif t < 0.44:
            drop_t = (t - 0.28) / 0.16
            ret = 0.96 - 0.78 * (1.0 - math.cos(drop_t * math.pi)) / 2.0
        else:
            ret = 0.18
            
        py = gy_18 - (ret - 0.18) / (1.0 - 0.18) * gh
        pts.append((px, py))
        
    if len(pts) > 1:
        split_idx = int(0.28 * n_pts)
        for i in range(len(pts) - 1):
            seg_col = COLOR_TEXT_IVORY if i < split_idx else COLOR_CORAL
            d.line((pts[i], pts[i+1]), fill=seg_col, width=6)
            
        last_pt = pts[-1]
        pt_col = COLOR_TEXT_IVORY if len(pts) <= split_idx else COLOR_CORAL
        d.ellipse((last_pt[0] - 6, last_pt[1] - 6, last_pt[0] + 6, last_pt[1] + 6), fill=pt_col)
    
    # Drop callout badge
    if p_cliff > 0.05:
        cliff_x = gx0 + int(gw * 0.28)
        cliff_y_top = gy_100 + 10
        
        for dy in range(cliff_y_top, gy_18, 8):
            d.line((cliff_x, dy, cliff_x, dy + 4), fill=COLOR_CORAL, width=2)
            
        callout_x0 = cliff_x + 18
        callout_y0 = gy_100 + int(gh * 0.20)
        w_box, h_box = 260, 84
        
        d.rounded_rectangle((callout_x0, callout_y0, callout_x0 + w_box, callout_y0 + h_box),
                            radius=6, fill=(28, 20, 22, 250), outline=COLOR_CORAL, width=2)
        d.text((callout_x0 + 18, callout_y0 + 14), "▼ -82% DROP (MODEL)", font=font_sans(22, True), fill=COLOR_CORAL)
        d.text((callout_x0 + 18, callout_y0 + 48), "At 0:03 setup preamble", font=font_sans(16, False), fill=COLOR_TEXT_IVORY)
    
    # 3. Bottom Observation (Factual pattern, no unsupported guarantees)
    if p_takeaway > 0.05:
        takeaway_y = 750
        d.line((54, takeaway_y, 626, takeaway_y), fill=COLOR_SLATE_LINE, width=1)
        d.ellipse((54, takeaway_y + 22, 64, takeaway_y + 32), fill=COLOR_CORAL)
        d.text((74, takeaway_y + 27), "OBSERVED PATTERN: EARLY PREAMBLE DROPS RETENTION.", font=font_sans(18, True), fill=COLOR_TEXT_IVORY, anchor="lm")

    return im


# ---------------------------------------------------------------------------
# Scene 2: The Editorial Fix (F90 to F209 / 4.000s / 120 frames)
# ---------------------------------------------------------------------------

def render_scene_2(frame: int) -> Image.Image:
    """
    Scene 2: Restructured Narrative Alignment
      - Consistent terminology: PROOF, MECHANICS, CONTEXT
      - Flawed order: [MECHANICS] [CONTEXT] [PROOF]
      - Reordered order: [PROOF] [MECHANICS] [CONTEXT]
      - Perfectly matches takeaway: "PROOF FIRST. MECHANICS SECOND."
      - Simplified single-action reorder (PROOF glides below at Y=455 to Slot 1)
      - Zero collisions across moving and static elements
      - Full 2.033s static hold on takeaway card
    """
    local_f = frame - 90
    im = Image.new("RGBA", (W_CANVAS, H_CANVAS), COLOR_PAPER_WARM)
    d = ImageDraw.Draw(im, "RGBA")
    
    # 1. Headline & Underline (Top safe region: Y = 195 to 284)
    top_y = 195
    d.text((54, top_y), "EDITORIAL PRINCIPLE", font=font_mono(15, True), fill=COLOR_EMERALD)
    d.text((54, top_y + 30), "FRONT-LOAD THE OUTCOME", font=font_sans(39, True), fill=COLOR_TEXT_INK)
    d.line((54, 280, 626, 280), fill=COLOR_EMERALD, width=4)
    
    # 2. Section Label (Y = 302)
    if local_f < 25:
        sub_text = "CONVENTIONAL SEQUENCE (CAUSES DROP-OFF):"
        sub_col = COLOR_MUTED_DARK
    elif local_f < 49:
        sub_text = "RE-ORDERING TIMELINE BLOCKS..."
        sub_col = COLOR_CORAL
    else:
        sub_text = "RESTRUCTURED SEQUENCE (PAYOFF FIRST):"
        sub_col = COLOR_EMERALD
        
    d.text((54, 302), sub_text, font=font_sans(15, True), fill=sub_col)
    
    # 3. Geometry for Editorial Columns
    bw = 176
    bh = 80
    y_base = 350      # Baseline cards sit at Y in [350, 430]
    y_transit = 455   # Clear transit lane at Y in [455, 535] (25px below baseline)
    x1, x2, x3 = 54, 252, 450
    
    # Trajectory staging:
    # 0 to 24 (F90 to F114, 0.80s): Initial hold in [MECHANICS] [CONTEXT] [PROOF]
    # 25 to 28 (F115 to F118, 0.13s): PROOF lowers vertically at x3: y_base -> y_transit
    # 29 to 44 (F119 to F134, 0.53s): PROOF glides left x3 -> x1 along y_transit;
    #                                 MECHANICS & CONTEXT slide right x1 -> x2, x2 -> x3 along y_base
    # 45 to 48 (F135 to F138, 0.13s): PROOF docks vertically at x1: y_transit -> y_base
    # 49 to 119 (F139 to F209, 2.37s): Settled layout: [PROOF] [MECHANICS] [CONTEXT]
    
    if local_f < 25:
        pos_prf = (x3, y_base)
        pos_mec = (x1, y_base)
        pos_ctx = (x2, y_base)
        transit_state = "initial"
    elif local_f < 29:
        t = progress_at_frame(local_f, 25, 4, "smooth")
        pos_prf = (x3, y_base + (y_transit - y_base) * t)
        pos_mec = (x1, y_base)
        pos_ctx = (x2, y_base)
        transit_state = "disengage"
    elif local_f < 45:
        t = progress_at_frame(local_f, 29, 16, "smooth")
        pos_prf = (x3 + (x1 - x3) * t, y_transit)
        pos_mec = (x1 + (x2 - x1) * t, y_base)
        pos_ctx = (x2 + (x3 - x2) * t, y_base)
        transit_state = "transit"
    elif local_f < 49:
        t = progress_at_frame(local_f, 45, 4, "smooth")
        pos_prf = (x1, y_transit + (y_base - y_transit) * t)
        pos_mec = (x2, y_base)
        pos_ctx = (x3, y_base)
        transit_state = "docking"
    else:
        pos_prf = (x1, y_base)
        pos_mec = (x2, y_base)
        pos_ctx = (x3, y_base)
        transit_state = "settled"

    # Block 1: CONTEXT (Stationary or sliding right into Slot 3)
    d.rounded_rectangle((pos_ctx[0], pos_ctx[1], pos_ctx[0] + bw, pos_ctx[1] + bh),
                        radius=8, fill=(255, 255, 255), outline=COLOR_RULE_LIGHT, width=1)
    d.text((pos_ctx[0] + bw // 2, pos_ctx[1] + 26), "CONTEXT", font=font_sans(19, True), fill=COLOR_TEXT_INK, anchor="mm")
    d.text((pos_ctx[0] + bw // 2, pos_ctx[1] + 54), "Why it matters", font=font_sans(14, False), fill=COLOR_MUTED_DARK, anchor="mm")

    # Block 2: MECHANICS (Stationary in Slot 1 or sliding right into Slot 2)
    d.rounded_rectangle((pos_mec[0], pos_mec[1], pos_mec[0] + bw, pos_mec[1] + bh),
                        radius=8, fill=(248, 235, 232) if transit_state == "initial" else (245, 240, 230),
                        outline=(212, 67, 38) if transit_state == "initial" else COLOR_RULE_LIGHT,
                        width=2 if transit_state == "initial" else 1)
    d.text((pos_mec[0] + bw // 2, pos_mec[1] + 26), "MECHANICS", font=font_sans(19, True),
           fill=(176, 40, 16) if transit_state == "initial" else COLOR_TEXT_INK, anchor="mm")
    d.text((pos_mec[0] + bw // 2, pos_mec[1] + 54), "Setup preamble" if transit_state == "initial" else "How it works",
           font=font_sans(14, True if transit_state == "initial" else False),
           fill=(176, 40, 16) if transit_state == "initial" else COLOR_MUTED_DARK, anchor="mm")

    # Block 3: PROOF (Hero block: Slot 3 -> lower transit -> Slot 1)
    if transit_state == "settled":
        # Hero proof highlighted at Slot 1
        d.rounded_rectangle((pos_prf[0], pos_prf[1], pos_prf[0] + bw, pos_prf[1] + bh),
                            radius=8, fill=COLOR_EMERALD, outline=(6, 75, 60), width=2)
        d.text((pos_prf[0] + bw // 2, pos_prf[1] + 26), "PROOF", font=font_sans(20, True), fill=(255, 255, 255), anchor="mm")
        d.text((pos_prf[0] + bw // 2, pos_prf[1] + 54), "Front-loaded outcome", font=font_sans(14, True), fill=(210, 245, 235), anchor="mm")
    else:
        # In transit or initial
        if transit_state in ("transit", "disengage", "docking"):
            d.rounded_rectangle((pos_prf[0] + 3, pos_prf[1] + 4, pos_prf[0] + bw + 3, pos_prf[1] + bh + 4),
                                radius=8, fill=(205, 195, 175, 130))
        d.rounded_rectangle((pos_prf[0], pos_prf[1], pos_prf[0] + bw, pos_prf[1] + bh),
                            radius=8, fill=(255, 255, 255) if transit_state in ("transit", "disengage") else (245, 240, 230),
                            outline=COLOR_EMERALD if transit_state in ("transit", "disengage") else COLOR_RULE_LIGHT,
                            width=2 if transit_state in ("transit", "disengage") else 1)
        d.text((pos_prf[0] + bw // 2, pos_prf[1] + 26), "PROOF", font=font_sans(19, True),
               fill=COLOR_EMERALD if transit_state in ("transit", "disengage") else COLOR_MUTED_DARK, anchor="mm")
        d.text((pos_prf[0] + bw // 2, pos_prf[1] + 54), "Moving to front" if transit_state == "transit" else "Late payoff",
               font=font_sans(14, False), fill=COLOR_MUTED_DARK, anchor="mm")

    # 4. Takeaway Panel: REVEALED AT F149 (local_f >= 59)
    # Holds for full 2.033 seconds (61 frames)
    # Perfectly matches the restructured blocks above: [PROOF] [MECHANICS] [CONTEXT]
    if local_f >= 59:
        takeaway_y = 590
        d.rounded_rectangle((54, takeaway_y, 626, takeaway_y + 130),
                            radius=8, fill=(255, 255, 255), outline=COLOR_RULE_LIGHT, width=1)
        
        d.text((80, takeaway_y + 24), "EDITORIAL TAKEAWAY:", font=font_mono(14, True), fill=COLOR_EMERALD)
        d.text((80, takeaway_y + 54), "PROOF FIRST. MECHANICS SECOND.", font=font_sans(24, True), fill=COLOR_TEXT_INK)
        d.text((80, takeaway_y + 88), "Show the outcome before explaining how it works.", font=font_sans(17, False), fill=COLOR_MUTED_DARK)

    return im


# ---------------------------------------------------------------------------
# Scene 3: Clean Approved Outro (F210 to F239 / 1.000s / 30 frames)
# ---------------------------------------------------------------------------

def render_scene_3(frame: int) -> Image.Image:
    """
    Scene 3: Approved minimalist text-reveal outro with @shyam.decode.
    Strictly follows brand lock (F210 to F239).
    Designated strictly SILENT in brand audio config.
    """
    local_f = frame - 210
    im = Image.new("RGBA", (W_CANVAS, H_CANVAS), COLOR_OBSIDIAN)
    d = ImageDraw.Draw(im, "RGBA")
    
    p_unmask = progress_at_frame(local_f, 0, 16, "enter")
    
    handle_text = "@shyam.decode"
    f_handle = font_sans(38, True)
    
    bbox = d.textbbox((0, 0), handle_text, font=f_handle)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    
    cx = W_CANVAS // 2
    cy = H_CANVAS // 2
    
    x0 = cx - (tw + 20) // 2
    y0 = cy - th // 2
    
    vis_w = int(tw * min(1.0, max(0.0, p_unmask)))
    
    if vis_w > 0:
        mask_im = Image.new("RGBA", (W_CANVAS, H_CANVAS), (0, 0, 0, 0))
        md = ImageDraw.Draw(mask_im, "RGBA")
        md.text((x0, y0), handle_text, font=f_handle, fill=COLOR_TEXT_IVORY)
        
        cropped = mask_im.crop((x0, y0 - 10, x0 + vis_w, y0 + th + 15))
        im.paste(cropped, (x0, y0 - 10), cropped)
        
    if p_unmask > 0.85:
        p_dot = (p_unmask - 0.85) / 0.15
        dot_x = x0 + tw + 12
        dot_y = y0 + th // 2 + 4
        d.ellipse((dot_x - 4, dot_y - 4, dot_x + 4, dot_y + 4), fill=(40, 200, 180, int(255 * p_dot)))
        
    return im
