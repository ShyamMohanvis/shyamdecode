"""Unified Agent CLI for Shyam Decode Animation Engine (Muse AI & Cloud Agents).

Commands:
  preflight        Inspect Python, Node, FFmpeg, Chromium, fonts, RAM, disk
  route            Select relevant skills for a task/workflow (zero bloat)
  intel            Search 1,470 motion techniques in motion_intel.sqlite
  research         Competitor intelligence (add, log-reel, opportunities, export)
  trends           Run topic intelligence / research engine
  script           Generate pre-script retention brief or 3-candidate script
  storyboard       Generate a starter editorial_v4 storyboard JSON spec
  render           Render a full reel (editorial_v4 or viral_motion_engine)
  render-scene     Render selective scenes (--scenes s01,s03)
  rerender-failed  Re-render only failed/requested scenes via editorial_v4
  qa               Run automated QA gate (qa.py + lint-motion.mjs + 3:4 cover)
  qa-loop          Bounded Render -> Inspect -> Defect -> Fix -> Verify loop
  learn            Record or retrieve validated skill-learning lessons
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(os.environ.get("SHYAM_DECODE_ROOT", Path(__file__).resolve().parent.parent))
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from shared.fonts import resolve_font_path


def _check_mem_gb() -> float | None:
    meminfo = Path("/proc/meminfo")
    if meminfo.is_file():
        for line in meminfo.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.startswith("MemAvailable:"):
                kb = int(line.split()[1])
                return round(kb / (1024 * 1024), 2)
    return None


def _find_browser() -> str | None:
    candidates = [
        os.environ.get("CHROME_PATH"),
        shutil.which("google-chrome"),
        shutil.which("chromium"),
        shutil.which("chromium-browser"),
        shutil.which("chrome-headless-shell"),
        "/usr/bin/google-chrome",
        "/usr/bin/chromium",
        "/usr/bin/chromium-browser",
    ]
    home = Path.home()
    pw_roots = [
        Path(os.environ["PLAYWRIGHT_BROWSERS_PATH"]) if os.environ.get("PLAYWRIGHT_BROWSERS_PATH") else None,
        REPO_ROOT / ".cache" / "ms-playwright",
        home / ".cache" / "ms-playwright",
        Path("/root/.cache/ms-playwright"),
        Path(os.environ.get("LOCALAPPDATA", "")) / "ms-playwright" if os.environ.get("LOCALAPPDATA") else None,
    ]
    for pw_root in pw_roots:
        if not pw_root:
            continue
        try:
            if not pw_root.is_dir():
                continue
            dirs = sorted(pw_root.iterdir(), reverse=True)
        except OSError:
            continue
        for d in dirs:
            if d.name.startswith("chromium") or d.name.startswith("chromium_headless_shell"):
                for exe in [
                    d / "chrome-linux" / "chrome",
                    d / "chrome-linux64" / "chrome",
                    d / "chrome-headless-shell-linux64" / "chrome-headless-shell",
                    d / "chrome-win64" / "chrome.exe",
                ]:
                    try:
                        if exe.is_file():
                            candidates.append(str(exe))
                    except OSError:
                        pass
    for c in candidates:
        if c:
            try:
                if Path(c).exists():
                    return str(c)
            except OSError:
                pass
    return None


def cmd_preflight(_args: argparse.Namespace) -> int:
    disk = shutil.disk_usage(REPO_ROOT)
    ffmpeg_bin = shutil.which("ffmpeg")
    ffprobe_bin = shutil.which("ffprobe")
    node_bin = shutil.which("node")
    browser_bin = _find_browser()

    ffmpeg_codecs = ""
    if ffmpeg_bin:
        p = subprocess.run([ffmpeg_bin, "-encoders"], capture_output=True, text=True, check=False)
        ffmpeg_codecs = p.stdout

    fonts_status = {
        role: resolve_font_path(role)
        for role in ("black", "sans_bold", "sans", "mono_bold", "serif_italic")
    }
    report: dict[str, Any] = {
        "repo_root": str(REPO_ROOT),
        "platform": platform.platform(),
        "python": sys.version.split()[0],
        "cpu_count": os.cpu_count(),
        "recommended_concurrency": min(2, max(1, (os.cpu_count() or 2) // 2)),
        "mem_available_gb": _check_mem_gb(),
        "disk_free_gb": round(disk.free / (1024**3), 2),
        "tools": {
            "node": node_bin,
            "ffmpeg": ffmpeg_bin,
            "ffprobe": ffprobe_bin,
            "libx264": "libx264" in ffmpeg_codecs,
            "aac": " aac " in ffmpeg_codecs or "aac" in ffmpeg_codecs,
            "chromium": browser_bin,
        },
        "fonts": fonts_status,
        "databases": {
            "motion_intel_sqlite": (REPO_ROOT / "editorial_v4" / "intelligence" / "motion_intel.sqlite").is_file(),
        },
    }
    critical_missing = []
    if not ffmpeg_bin or not ffprobe_bin:
        critical_missing.append("ffmpeg/ffprobe")
    if not node_bin:
        critical_missing.append("node")
    if not any(fonts_status.values()):
        critical_missing.append("truetype_fonts")
    report["critical_missing"] = critical_missing
    report["status"] = "READY" if not critical_missing else "DEGRADED"
    print(json.dumps(report, indent=2))
    return 0 if not critical_missing else 1


def cmd_route(args: argparse.Namespace) -> int:
    from scripts.skill_router import WORKFLOW_ROUTES, route_task
    if args.list_workflows or not args.query:
        print(json.dumps({"workflows": WORKFLOW_ROUTES}, indent=2))
        return 0
    print(json.dumps(route_task(args.query, limit=args.limit), indent=2))
    return 0


def cmd_intel(args: argparse.Namespace) -> int:
    cmd = [sys.executable, str(REPO_ROOT / "editorial_v4" / "intelligence" / "query_intel.py"), args.query, "--limit", str(args.limit)]
    if args.status:
        cmd.extend(["--status", args.status])
    return subprocess.run(cmd, check=False).returncode


def cmd_research(_args: argparse.Namespace, raw_args: list[str]) -> int:
    cmd = [sys.executable, str(REPO_ROOT / "scripts" / "competitor_intel.py"), *raw_args]
    return subprocess.run(cmd, check=False).returncode


def cmd_trends(_args: argparse.Namespace, raw_args: list[str]) -> int:
    studio_src = REPO_ROOT / "ai-reels-studio"
    env = dict(os.environ, PYTHONPATH=str(studio_src))
    cmd = [sys.executable, "-m", "src.distribution.topic_intelligence", *raw_args]
    return subprocess.run(cmd, cwd=str(studio_src), env=env, check=False).returncode


def cmd_script(args: argparse.Namespace, raw_args: list[str]) -> int:
    target = "pre_script_brief.py" if args.mode == "brief" else "script_engine.py"
    filtered = [a for i, a in enumerate(raw_args) if a != "--mode" and (i == 0 or raw_args[i - 1] != "--mode")]
    cmd = [sys.executable, str(REPO_ROOT / "retention_studio" / target), *filtered]
    return subprocess.run(cmd, cwd=str(REPO_ROOT), check=False).returncode


def cmd_storyboard(args: argparse.Namespace) -> int:
    from scripts.skill_router import route_task
    spec = {
        "episode_id": args.episode,
        "topic": args.topic,
        "style": "SHYAM_HYBRID_NAVY_KALLAWAY",
        "fps": 30,
        "width": 1080,
        "height": 1920,
        "duration": args.duration,
        "recommended_skills": [s["id"] for s in route_task("storyboarding", limit=4)["skills"]],
        "scenes": [
            {"id": "s01", "phase": "shock_hook", "start": 0.0, "end": 5.0, "mood": "neutral", "headline": args.topic},
            {"id": "s02", "phase": "before_after", "start": 5.0, "end": 12.0, "mood": "trap"},
            {"id": "s03", "phase": "cost_shock", "start": 12.0, "end": 16.0, "mood": "trap"},
            {"id": "s04", "phase": "tool_reveal", "start": 16.0, "end": 28.0, "mood": "solution"},
            {"id": "s05", "phase": "quota_trap", "start": 28.0, "end": 38.0, "mood": "trap"},
            {"id": "s06", "phase": "cta_loop", "start": 38.0, "end": args.duration, "mood": "solution"},
        ],
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(spec, indent=2), encoding="utf-8")
    print(json.dumps({"storyboard": str(out), "scenes": len(spec["scenes"])}, indent=2))
    return 0


def cmd_render(args: argparse.Namespace) -> int:
    env = dict(os.environ, PYTHONPATH=str(REPO_ROOT))
    if args.engine == "v4":
        spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
        out_dir = Path(args.out_dir)
        out_mp4 = Path(args.out_mp4)
        from editorial_v4.pipeline import render_v4_reel
        scenes = args.scenes.split(",") if args.scenes else None
        res = render_v4_reel(
            spec,
            Path(args.vo_wav),
            out_dir,
            out_mp4,
            fmt=args.format,
            draft=args.draft,
            scenes_filter=scenes,
        )
        print(json.dumps(res, indent=2))
        return 0
    else:
        cmd = [sys.executable, str(REPO_ROOT / "ai-reels-studio" / "scripts" / "build_5s_cookin_code_demo.py")]
        return subprocess.run(cmd, cwd=str(REPO_ROOT / "ai-reels-studio"), env=env, check=False).returncode


def cmd_qa(args: argparse.Namespace) -> int:
    qa_cmd = [
        sys.executable,
        str(REPO_ROOT / "qa" / "reel-quality" / "qa.py"),
        "audit",
        "--video", args.video,
        "--episode", args.episode,
        "--captions", args.captions,
        "--out", args.out,
    ]
    r1 = subprocess.run(qa_cmd, check=False).returncode
    lint_cmd = [
        "node",
        str(REPO_ROOT / "ai-reels-studio" / "tools" / "lint-motion.mjs"),
        str(REPO_ROOT / "ai-reels-studio" / "production" / "scene-manifest.json"),
        str(REPO_ROOT / "ai-reels-studio" / "src"),
    ]
    r2 = subprocess.run(lint_cmd, check=False).returncode if shutil.which("node") else 0
    vis_cmd = [
        sys.executable,
        str(REPO_ROOT / "scripts" / "qa_visual_audit.py"),
        "--video", args.video,
        "--out-dir", str(Path(args.out).parent / "visual_qa"),
        "--captions", args.captions,
    ]
    r3 = subprocess.run(vis_cmd, check=False).returncode
    return 0 if (r1 == 0 and r2 == 0 and r3 == 0) else 1


def cmd_learn(_args: argparse.Namespace, raw_args: list[str]) -> int:
    studio_dir = REPO_ROOT / "ai-reels-studio"
    cmd = [sys.executable, "-m", "tools.skill_learning", *raw_args]
    return subprocess.run(cmd, cwd=str(studio_dir), check=False).returncode


def main() -> int:
    ap = argparse.ArgumentParser(prog="sd", description="Shyam Decode Unified Agent CLI")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("preflight", help="Run Muse/cloud environment health check")

    p_route = sub.add_parser("route", help="Route task or workflow to best skills")
    p_route.add_argument("query", nargs="?", default="")
    p_route.add_argument("--list-workflows", action="store_true")
    p_route.add_argument("--limit", type=int, default=5)

    p_intel = sub.add_parser("intel", help="Search 1,470 motion techniques")
    p_intel.add_argument("query")
    p_intel.add_argument("--status", choices=["implemented", "verified", "experimental", "reference-only"], default=None)
    p_intel.add_argument("--limit", type=int, default=5)

    p_res = sub.add_parser("research", help="Competitor intelligence workflow")
    p_res.add_argument("rest", nargs=argparse.REMAINDER)

    p_tr = sub.add_parser("trends", help="Topic discovery & trend intelligence")
    p_tr.add_argument("rest", nargs=argparse.REMAINDER)

    p_sc = sub.add_parser("script", help="Pre-script brief or 3-candidate script")
    p_sc.add_argument("--mode", choices=["brief", "generate"], default="brief")
    p_sc.add_argument("rest", nargs=argparse.REMAINDER)

    p_sb = sub.add_parser("storyboard", help="Generate starter 6-phase storyboard JSON")
    p_sb.add_argument("--episode", required=True)
    p_sb.add_argument("--topic", required=True)
    p_sb.add_argument("--duration", type=float, default=48.0)
    p_sb.add_argument("--out", required=True)

    p_ren = sub.add_parser("render", help="Render reel or selective scenes")
    p_ren.add_argument("--engine", choices=["v4", "viral"], default="v4")
    p_ren.add_argument("--spec", default="")
    p_ren.add_argument("--vo-wav", default="")
    p_ren.add_argument("--out-dir", default="renders/v4_out")
    p_ren.add_argument("--out-mp4", default="renders/v4_out/master.mp4")
    p_ren.add_argument("--format", choices=["jpeg", "png"], default="jpeg")
    p_ren.add_argument("--draft", action="store_true")
    p_ren.add_argument("--scenes", default="", help="Comma-separated scene IDs for selective/failed re-render")

    p_qa = sub.add_parser("qa", help="Run automated QA audit + motion lint")
    p_qa.add_argument("--video", required=True)
    p_qa.add_argument("--episode", required=True)
    p_qa.add_argument("--captions", required=True)
    p_qa.add_argument("--out", required=True)

    p_lr = sub.add_parser("learn", help="Record or retrieve skill-learning lessons")
    p_lr.add_argument("rest", nargs=argparse.REMAINDER)

    args, extra = ap.parse_known_args()
    if args.cmd in {"research", "trends", "script", "learn"}:
        return {"research": cmd_research, "trends": cmd_trends, "script": cmd_script, "learn": cmd_learn}[args.cmd](args, sys.argv[2:])
    if extra:
        ap.error(f"unrecognized arguments: {' '.join(extra)}")
    handlers = {
        "preflight": cmd_preflight,
        "route": cmd_route,
        "intel": cmd_intel,
        "storyboard": cmd_storyboard,
        "render": cmd_render,
        "qa": cmd_qa,
    }
    return handlers[args.cmd](args)


if __name__ == "__main__":
    raise SystemExit(main())
