"""Run Editorial Motion V4 Benchmarks A, B, C + Optimization Checks + Blind A/B Review."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

from editorial_v4.benchmarks.specs import (
    build_benchmark_a_jules,
    build_benchmark_b_elevenlabs,
    build_benchmark_c_claude,
)
from editorial_v4.config import MM_DIR, ROOT
from editorial_v4.pipeline import render_v4_reel
from editorial_v4.qa_gate import run_v4_qa

OUT_ROOT = ROOT / "experimental" / "editorial_v4_benchmarks"
LOOK_PY = MM_DIR / "scripts" / "look.py"
STUDIO_QA_PY = ROOT / "qa" / "reel-quality" / "qa.py"
BLIND_PY = MM_DIR / "scripts" / "blind_review.py"

BENCHMARKS = {
    "A": {
        "dir": "bench_a_jules",
        "label": "Benchmark A — AI Agent Workflow (Google Jules)",
        "builder": build_benchmark_a_jules,
        "vo_wav": ROOT / "episodes" / "ep019-google-jules" / "audio" / "ep019_master_voice.wav",
        "existing_mp4": ROOT / "episodes" / "ep019-google-jules" / "outputs" / "ep019_google_jules_voice_master.mp4",
        "existing_srt": None,
        "existing_kind": "ep019_hybrid_v2",
    },
    "B": {
        "dir": "bench_b_elevenlabs",
        "label": "Benchmark B — Premium AI Tool Demo (ElevenLabs 80 Lakh)",
        "builder": build_benchmark_b_elevenlabs,
        "vo_wav": ROOT / "episodes" / "ep020-elevenlabs-80lakh" / "audio" / "ep020_master_voice.wav",
        "existing_mp4": None,  # Generated cleanly into OUT_ROOT from existing render_ep020_voice_master.py
        "existing_srt": None,
        "existing_kind": "ep020_v3_pillow_director",
    },
    "C": {
        "dir": "bench_c_claude",
        "label": "Benchmark C — Coding & Setup Tutorial (Claude 18 Models)",
        "builder": build_benchmark_c_claude,
        "vo_wav": ROOT / "episodes" / "ep017-claude-free-models" / "audio" / "ep017_master_voice.wav",
        "existing_mp4": ROOT / "episodes" / "ep017-claude-free-models" / "ep017_claude_free_models_master_voice.mp4",
        "existing_srt": None,
        "existing_kind": "ep017_v2_pillow",
    },
}


def prepare_existing_baseline(key: str, cfg: dict[str, Any], b_dir: Path) -> Path:
    dest = b_dir / "existing_baseline.mp4"
    if dest.exists() and dest.stat().st_size > 100_000:
        return dest
    if cfg["existing_mp4"] and Path(cfg["existing_mp4"]).exists():
        shutil.copy2(cfg["existing_mp4"], dest)
        return dest

    if key == "B":
        # Execute existing ep020 V3 renderer with output redirected strictly into experimental folder
        ep20_src = ROOT / "episodes" / "ep020-elevenlabs-80lakh" / "source"
        runner = f"""
import sys
from pathlib import Path
sys.path.insert(0, r"{ep20_src}")
import render_ep020_voice_master as m
m.OUT_MP4 = Path(r"{dest}")
m.QA_DIR = Path(r"{b_dir / 'existing_qa_stills'}")
m.QA_DIR.mkdir(parents=True, exist_ok=True)
m.QA_SHEET = Path(r"{b_dir / 'existing_qa_sheet.png'}")
m.MOBILE_QA = Path(r"{b_dir / 'existing_mobile_360px.png'}")
m.QA_JSON = Path(r"{b_dir / 'existing_render_report.json'}")
m.main()
"""
        subprocess.run(["python", "-c", runner], check=True)
        return dest

    raise FileNotFoundError(f"Missing baseline MP4 for benchmark {key}")


def audit_existing_baseline(mp4_path: Path, expected_dur: float, qa_dir: Path) -> dict[str, Any]:
    qa_dir.mkdir(parents=True, exist_ok=True)
    look_dir = qa_dir / "look"
    look_dir.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "python", str(LOOK_PY),
            str(mp4_path),
            "--out", str(look_dir),
            "--expect", f"{expected_dur:.2f}",
            "--expect-audio",
        ],
        check=True,
    )
    look_gates = json.loads((look_dir / "gates.json").read_text(encoding="utf-8"))
    studio_qa_json = qa_dir / "studio_qa_report.json"
    subprocess.run(
        [
            "python", str(STUDIO_QA_PY), "audit",
            "--video", str(mp4_path),
            "--episode", qa_dir.parent.name,
            "--out", str(studio_qa_json),
        ],
        check=False,
    )
    studio_qa = json.loads(studio_qa_json.read_text(encoding="utf-8")) if studio_qa_json.exists() else {}
    raw_checks = studio_qa.get("checks", [])
    if isinstance(raw_checks, dict):
        status_map = {k: v.get("status") for k, v in raw_checks.items() if isinstance(v, dict)}
    else:
        status_map = {c["id"]: c.get("status") for c in raw_checks if isinstance(c, dict)}
    out = {
        "mp4": str(mp4_path),
        "look_gates": look_gates,
        "studio_tech_status": status_map,
    }
    (qa_dir / "existing_qa_report.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    return out


def verify_optimizations(b_dir: Path, spec: dict[str, Any], vo_wav: Path) -> dict[str, Any]:
    """Measure draft vs selective-scene vs PNG lossless transport on Benchmark A."""
    opt_dir = b_dir / "optimization_checks"
    opt_dir.mkdir(parents=True, exist_ok=True)

    # 1. Low-res draft full run
    draft_mp4 = opt_dir / "draft_0.5x.mp4"
    draft_res = render_v4_reel(spec, vo_wav, opt_dir / "draft_src", draft_mp4, fmt="jpeg", draft=True)

    # 2. Lossless PNG test on Scene 1 (6.49s) vs JPEG test on Scene 1
    png_prof = opt_dir / "s01_png_profile.json"
    jpg_prof = opt_dir / "s01_jpg_profile.json"
    idx_html = opt_dir / "draft_src" / "index.html"
    subprocess.run([
        "node", str(ROOT / "editorial_v4" / "renderer.mjs"),
        str(idx_html), str(opt_dir / "s01_png.mp4"),
        "--format", "png", "--from", "0", "--to", "6.493", "--profile-out", str(png_prof), "--skip-selftest",
    ], check=True)
    subprocess.run([
        "node", str(ROOT / "editorial_v4" / "renderer.mjs"),
        str(idx_html), str(opt_dir / "s01_jpg.mp4"),
        "--format", "jpeg", "--from", "0", "--to", "6.493", "--profile-out", str(jpg_prof), "--skip-selftest",
    ], check=True)

    summary = {
        "draft_full_profile": draft_res["profile"],
        "scene1_png_lossless_profile": json.loads(png_prof.read_text(encoding="utf-8")),
        "scene1_jpeg_default_profile": json.loads(jpg_prof.read_text(encoding="utf-8")),
    }
    (opt_dir / "optimization_report.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Editorial Motion V4 Production Benchmarks")
    parser.add_argument("--only", nargs="+", choices=["A", "B", "C"], default=["A", "B", "C"])
    parser.add_argument("--draft", action="store_true", help="Run fast 0.5x draft renders instead of full 1080x1920")
    parser.add_argument("--verify-opt", action="store_true", help="Run draft/PNG-vs-JPEG optimization test on first benchmark")
    parser.add_argument("--skip-existing", action="store_true", help="Skip auditing existing baseline renders")
    args = parser.parse_args()

    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    summary_path = OUT_ROOT / ("draft_summary.json" if args.draft else "benchmark_summary.json")
    if summary_path.exists() and not args.draft:
        try:
            report: dict[str, Any] = json.loads(summary_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            report = {"benchmarks": {}}
    else:
        report = {"benchmarks": {}}
    report.setdefault("benchmarks", {})

    for idx, key in enumerate(args.only):
        cfg = BENCHMARKS[key]
        b_dir = OUT_ROOT / cfg["dir"]
        b_dir.mkdir(parents=True, exist_ok=True)
        spec = cfg["builder"]()

        print(f"\n=== {cfg['label']} ===")
        if args.verify_opt and idx == 0:
            report["optimization_checks"] = verify_optimizations(b_dir, spec, cfg["vo_wav"])

        # Render Editorial Motion V4
        v4_src_dir = b_dir / "v4_source"
        v4_mp4 = b_dir / ("v4_reel_draft.mp4" if args.draft else "v4_reel.mp4")
        v4_res = render_v4_reel(spec, cfg["vo_wav"], v4_src_dir, v4_mp4, fmt="jpeg", draft=args.draft)

        v4_qa = None
        if not args.draft:
            v4_qa = run_v4_qa(
                mp4_path=v4_mp4,
                index_html=Path(v4_res["artifacts"]["index_html"]),
                srt_path=Path(v4_res["artifacts"]["srt"]),
                inspect_json=v4_src_dir / "render_inspect.json",
                expected_duration=float(spec["duration"]),
                qa_dir=b_dir / "v4_qa",
            )

        # Existing baseline render & QA
        ex_qa = None
        ex_mp4 = None
        if not args.skip_existing and not args.draft:
            ex_mp4 = prepare_existing_baseline(key, cfg, b_dir)
            ex_qa = audit_existing_baseline(ex_mp4, float(spec["duration"]), b_dir / "existing_qa")

        report["benchmarks"][key] = {
            "label": cfg["label"],
            "duration_s": spec["duration"],
            "v4_render": v4_res,
            "v4_qa": v4_qa,
            "existing_mp4": str(ex_mp4) if ex_mp4 else None,
            "existing_qa": ex_qa,
        }

    # Build Blind A/B Review Page across ALL completed full benchmarks in summary
    if not args.draft:
        review_rounds: list[tuple[str, str, str]] = []
        for k in ("A", "B", "C"):
            entry = report["benchmarks"].get(k)
            if not entry:
                continue
            ex_p = entry.get("existing_mp4")
            v4_p = (entry.get("v4_render") or {}).get("mp4")
            if ex_p and v4_p and Path(ex_p).exists() and Path(v4_p).exists():
                review_rounds.append((entry["label"], ex_p, v4_p))

        if review_rounds:
            review_dir = OUT_ROOT / "blind_review"
            cmd = [
                "python", str(BLIND_PY), str(review_dir),
                "--title", "Shyam Decode — Existing Renderer vs Editorial Motion V4 (Blind A/B)",
            ]
            for rname, a_path, b_path in review_rounds:
                cmd.extend(["--round", rname, f"{a_path}={rname} (Existing)", f"{b_path}={rname} (Editorial V4)"])
            subprocess.run(cmd, check=True)
            report["blind_review_html"] = str(review_dir / "index.html")

    summary_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"\nWrote benchmark summary: {summary_path}")


if __name__ == "__main__":
    main()
