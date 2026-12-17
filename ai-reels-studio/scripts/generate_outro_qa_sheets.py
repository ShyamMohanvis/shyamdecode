"""Generate contact sheets and old/new comparison sheets for the revised outros."""
import json
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

REVIEW = ROOT / "review"
REVIEW.mkdir(exist_ok=True)

FONT_PATH = Path("C:/Windows/Fonts/Nirmala.ttc")


def get_font(size):
    return ImageFont.truetype(str(FONT_PATH), size, index=1)


def extract_frame_exact(video_path, frame_idx, fps=30):
    # Offset slightly inside the frame interval to avoid boundary round-off
    t = max(0.0, (frame_idx + 0.1) / fps)
    cmd = [
        "ffmpeg", "-v", "error", "-y",
        "-ss", f"{t:.4f}",
        "-i", str(video_path),
        "-vframes", "1",
        "-c:v", "png",
        "-f", "image2pipe",
        "-"
    ]
    try:
        raw = subprocess.check_output(cmd)
        if not raw:
            raise ValueError("Empty output")
    except Exception:
        # Fallback slightly earlier (useful for very last frame)
        t_fallback = max(0.0, (frame_idx - 0.5) / fps)
        cmd[5] = f"{t_fallback:.4f}"
        raw = subprocess.check_output(cmd)

    from io import BytesIO
    return Image.open(BytesIO(raw)).convert("RGB")


def make_outro_contact_sheet(video_cfg, output_path):
    """
    Inspect:
    1. Immediately before outro
    2. First reveal frame
    3. 25% reveal
    4. 50% reveal
    5. 75% reveal
    6. Full handle
    7. Mid hold
    8. Final encoded frame
    """
    v_path = video_cfg["target"]
    start_f = video_cfg["outro_start_frame"]
    total_f = video_cfg["total_frames"]

    check_frames = [
        ("Before Outro", start_f - 1),
        ("Outro Start (0%)", start_f),
        ("Reveal 25%", start_f + 4),
        ("Reveal 50%", start_f + 8),
        ("Reveal 75%", start_f + 12),
        ("Full Handle (100%)", start_f + 16),
        ("Mid Hold", start_f + (total_f - start_f) // 2),
        ("Final Frame", total_f - 1),
    ]

    thumbs = []
    for label, f_idx in check_frames:
        img = extract_frame_exact(v_path, f_idx)
        w, h = img.size
        # Scale to thumbnail height 320
        scale = 320 / h
        thumb = img.resize((round(w * scale), 320), Image.Resampling.LANCZOS)
        
        # Add label card
        card = Image.new("RGB", (thumb.width, thumb.height + 40), (10, 15, 26))
        card.paste(thumb, (0, 0))
        d = ImageDraw.Draw(card)
        d.text((thumb.width // 2, thumb.height + 20), f"{label} (f={f_idx})",
               font=get_font(12), fill="#F3F6FF", anchor="mm")
        thumbs.append(card)

    # 4 columns x 2 rows
    thumb_w, thumb_h = thumbs[0].size
    margin = 16
    grid_w = 4 * thumb_w + 5 * margin
    grid_h = 2 * thumb_h + 3 * margin + 60

    sheet = Image.new("RGB", (grid_w, grid_h), (6, 10, 18))
    d = ImageDraw.Draw(sheet)
    d.text((grid_w // 2, 35), f"SHYAM.DECODED — {video_cfg['id'].upper()} OUTRO INSPECTION (@shyam.decode)",
           font=get_font(20), fill="#43D9F0", anchor="mm")

    for i, thumb in enumerate(thumbs):
        col = i % 4
        row = i // 4
        x = margin + col * (thumb_w + margin)
        y = 60 + margin + row * (thumb_h + margin)
        sheet.paste(thumb, (x, y))

    sheet.save(output_path, quality=95)
    print(f"Saved contact sheet: {output_path}")


def make_comparison_sheet(videos, output_path):
    """Create a side-by-side comparison of old vs new outro hold frames for all 3 videos."""
    rows = []
    for cfg in videos:
        old_img = extract_frame_exact(cfg["source"], cfg["total_frames"] - 5)
        new_img = extract_frame_exact(cfg["target"], cfg["total_frames"] - 5)

        # Scale to width 360
        scale_old = 360 / old_img.width
        thumb_old = old_img.resize((360, round(old_img.height * scale_old)), Image.Resampling.LANCZOS)

        scale_new = 360 / new_img.width
        thumb_new = new_img.resize((360, round(new_img.height * scale_new)), Image.Resampling.LANCZOS)

        # Crop center portion around outro text
        cy_old = thumb_old.height // 2
        crop_old = thumb_old.crop((0, cy_old - 150, 360, cy_old + 150))

        cy_new = thumb_new.height // 2
        crop_new = thumb_new.crop((0, cy_new - 150, 360, cy_new + 150))

        rows.append((cfg["id"].upper(), cfg["title"], crop_old, crop_new))

    # Build canvas
    card_w = 360
    card_h = 300
    sheet_w = 2 * card_w + 60
    sheet_h = len(rows) * (card_h + 60) + 100

    canvas = Image.new("RGB", (sheet_w, sheet_h), (8, 12, 22))
    d = ImageDraw.Draw(canvas)
    d.text((sheet_w // 2, 40), "SHYAM.DECODED — OUTRO HANDLE REVISION (OLD vs NEW)",
           font=get_font(22), fill="#43D9F0", anchor="mm")

    y = 80
    for ep_id, title, c_old, c_new in rows:
        d.text((sheet_w // 2, y + 15), f"{ep_id}: {title}",
               font=get_font(16), fill="#F4EBD4", anchor="mm")
        
        # Left: Old
        d.text((20 + card_w // 2, y + 40), "OLD (@shyamdecoded)",
               font=get_font(14), fill="#FF656C", anchor="mm")
        canvas.paste(c_old, (20, y + 55))
        d.rectangle((20, y + 55, 20 + card_w, y + 55 + card_h), outline="#FF656C", width=2)

        # Right: New
        d.text((40 + card_w + card_w // 2, y + 40), "NEW (@shyam.decode)",
               font=get_font(14), fill="#43D9F0", anchor="mm")
        canvas.paste(c_new, (40 + card_w, y + 55))
        d.rectangle((40 + card_w, y + 55, 40 + 2 * card_w, y + 55 + card_h), outline="#43D9F0", width=2)

        y += card_h + 75

    canvas.save(output_path, quality=95)
    print(f"Saved comparison sheet: {output_path}")


if __name__ == "__main__":
    from scripts.update_video_outros import VIDEOS
    for v in VIDEOS:
        cs_path = REVIEW / f"{v['id']}_outro_contact_sheet.png"
        make_outro_contact_sheet(v, cs_path)
    comp_path = REVIEW / "outro_old_vs_new_comparison.png"
    make_comparison_sheet(VIDEOS, comp_path)
    print("All QA sheets generated successfully!")
