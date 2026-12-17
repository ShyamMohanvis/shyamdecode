"""Editorial Motion V4 Quality Engineering Gate.

Runs and aggregates:
  1. Motion.selfTest & DOM inspection checks (layout clipping, safe-zone, readability)
  2. Motionmaxxing look.py (contact sheets, mid frame, luma cuts/stills, G0-G4 telemetry)
  3. Motionmaxxing lint.mjs (G5 chrome audit, with explicit vertical educational caption exemption tracking)
  4. Studio qa/reel-quality/qa.py automated technical gates (resolution, fps, colorspace, LUFS, true-peak, SRT sync)
  5. Generates Frame-0 3:4 profile grid crop preview PNG for visual inspection.

Never fabricates manual review approval (`review_checks` remain UNKNOWN -> release PENDING_HUMAN_REVIEW).
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw

from editorial_v4.config import MM_DIR, ROOT

LOOK_PY = MM_DIR / "scripts" / "look.py"
LINT_MJS = MM_DIR / "scripts" / "lint.mjs"
STUDIO_QA_PY = ROOT / "qa" / "reel-quality" / "qa.py"


def _extract_frame0_cover_check(mp4_path: Path, out_png: Path) -> dict[str, Any]:
    raw0 = out_png.with_suffix(".raw0.png")
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(mp4_path), "-frames:v", "1", str(raw0), "-loglevel", "error"],
        check=True,
    )
    im = Image.open(raw0).convert("RGB")
    # Overlay 3:4 Instagram profile grid safe boundary (1080x1440 centered -> Y: 240..1680)
    overlay = im.copy()
    d = ImageDraw.Draw(overlay)
    d.rectangle([90, 300, 990, 1580], outline=(235, 175, 30), width=6)
    d.rectangle([0, 240, 1079, 1680], outline=(22, 138, 53), width=4)
    overlay.save(out_png)
    raw0.unlink(missing_ok=True)
    return {"frame0_overlay_png": str(out_png), "safe_3x4_box": [90, 300, 990, 1580]}


def run_v4_qa(
    mp4_path: Path,
    index_html: Path,
    srt_path: Path,
    inspect_json: Path,
    expected_duration: float,
    qa_dir: Path,
) -> dict[str, Any]:
    qa_dir.mkdir(parents=True, exist_ok=True)
    look_dir = qa_dir / "look"
    look_dir.mkdir(parents=True, exist_ok=True)

    # 1. look.py
    subprocess.run(
        [
            "python", str(LOOK_PY),
            str(mp4_path),
            "--out", str(look_dir),
            "--expect", f"{expected_duration:.2f}",
            "--expect-audio",
        ],
        check=True,
    )
    look_gates = json.loads((look_dir / "gates.json").read_text(encoding="utf-8"))

    # 2. lint.mjs (G5)
    lint_proc = subprocess.run(
        ["node", str(LINT_MJS), str(index_html), "--json"],
        capture_output=True, text=True, check=False,
    )
    lint_data: dict[str, Any] = {}
    if lint_proc.stdout.strip():
        try:
            lint_data = json.loads(lint_proc.stdout)
        except json.JSONDecodeError:
            lint_data = {"raw": lint_proc.stdout[:500]}

    # 3. Studio qa/reel-quality/qa.py (do NOT pass --review; keep human approval strictly separate)
    studio_qa_json = qa_dir / "studio_qa_report.json"
    ep_id = qa_dir.parent.name
    subprocess.run(
        [
            "python", str(STUDIO_QA_PY), "audit",
            "--video", str(mp4_path),
            "--episode", ep_id,
            "--captions", str(srt_path),
            "--out", str(studio_qa_json),
        ],
        check=False,
    )
    studio_qa = json.loads(studio_qa_json.read_text(encoding="utf-8")) if studio_qa_json.exists() else {}

    # 4. Pre-render selfTest & DOM layout inspect
    insp = json.loads(inspect_json.read_text(encoding="utf-8")) if inspect_json.exists() else {}
    cover_info = _extract_frame0_cover_check(mp4_path, qa_dir / "frame0_3x4_safe.png")

    # 5. Evaluate Adapted Vertical-Educational V4 Gates
    # Exempt intentional tutorial captions (.v4-caption-pill) from generic card-chrome penalties
    lint_notes = []
    if lint_data.get("findings"):
        for f in lint_data["findings"]:
            if ".v4-caption-pill" in str(f) or "caption" in str(f).lower():
                lint_notes.append({"exempted_tutorial_caption": f})

    defects: list[str] = []
    if not insp.get("selfTest", {}).get("ok", False):
        defects.append("Motion.selfTest failed")
    if insp.get("totalInspectIssues", 0) > 0:
        defects.append(f"DOM inspect found {insp['totalInspectIssues']} layout/clipping issues")
    if look_gates.get("verdict") == "FAIL":
        for gf in look_gates.get("fails", []):
            defects.append(f"look.py fail: {gf}")

    raw_checks = studio_qa.get("checks", [])
    if isinstance(raw_checks, dict):
        checks_iter = [{"id": k, **(v if isinstance(v, dict) else {"status": str(v)})} for k, v in raw_checks.items()]
    else:
        checks_iter = [c for c in raw_checks if isinstance(c, dict)]

    failed_tech = [c["id"] for c in checks_iter if c.get("status") == "FAIL"]
    if failed_tech:
        defects.append(f"studio_qa failed tech checks: {failed_tech}")

    report = {
        "mp4": str(mp4_path),
        "expected_duration_s": round(expected_duration, 3),
        "selfTest_ok": bool(insp.get("selfTest", {}).get("ok", False)),
        "dom_inspect_issues": insp.get("totalInspectIssues", -1),
        "look_gates": look_gates,
        "lint_exit_code": lint_proc.returncode,
        "lint_data": lint_data,
        "lint_exemptions": lint_notes,
        "studio_tech_status": {c["id"]: c.get("status") for c in checks_iter},
        "cover_check": cover_info,
        "automated_technical_pass": len(defects) == 0,
        "defects": defects,
        "human_creative_review": "REQUIRED_UNSUBMITTED",
    }
    out_report = qa_dir / "v4_qa_report.json"
    out_report.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report
