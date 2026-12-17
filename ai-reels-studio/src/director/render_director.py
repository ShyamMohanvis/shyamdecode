"""Low-Level Render Harness for Script-Specific Shyam Decode Compositions.

Provides reusable Motion/HTML5 shell, typography/style tokens (SHYAM_HYBRID_NAVY_KALLAWAY),
lint.mjs verification, and Chromium render.mjs encoding — without imposing fixed templates.
"""

from __future__ import annotations

import html
import json
import subprocess
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
MOTION_RUNTIME = (ROOT / ".agents" / "skills" / "motionmaxxing" / "runtime").as_posix()
LINT_SCRIPT = ROOT / ".agents" / "skills" / "motionmaxxing" / "scripts" / "lint.mjs"
RENDER_SCRIPT = ROOT / ".agents" / "skills" / "motionmaxxing" / "scripts" / "render.mjs"


def build_custom_film_html(
    title: str,
    duration_s: float,
    body_html: str,
    script_js: str,
    extra_css: str = "",
) -> str:
    """Wrap episode-specific HTML/SVG/Canvas2D visuals in the approved SHYAM_HYBRID_NAVY_KALLAWAY shell."""
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{html.escape(title)}</title>
<meta name="viewport" content="width=1080, height=1920">
<link rel="stylesheet" href="file:///{MOTION_RUNTIME}/fonts.css">
<style>
:root {{
  --font: "Inter", system-ui, -apple-system, sans-serif;
  --serif: Georgia, "Times New Roman", serif;
  --mono: Consolas, "Cascadia Mono", monospace;
  --navy: #080B14;
  --card: rgba(13, 19, 34, 0.94);
  --blue: #3B82F6;
  --cyan: #38BDF8;
  --emerald: #22C55E;
  --red: #EF4444;
  --amber: #F59E0B;
  --ivory: #F8FAFC;
  --muted: #94A3B8;
}}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #000; }}
#main {{ position: absolute; inset: 0; width: 1080px; height: 1920px; overflow: hidden; background: var(--navy); font-family: var(--font); color: var(--ivory); -webkit-font-smoothing: antialiased; }}
#bgCanvas {{ position: absolute; inset: 0; width: 1080px; height: 1920px; pointer-events: none; z-index: 1; }}
#stage {{ position: absolute; inset: 0; width: 1080px; height: 1920px; z-index: 10; pointer-events: none; }}
.ref-kicker {{ font-size: 31px; font-weight: 560; color: var(--muted); text-align: center; }}
.ref-sans {{ font-size: 78px; line-height: 86px; font-weight: 800; letter-spacing: -0.04em; text-align: center; color: #FFFFFF; }}
.ref-serif {{ font-family: var(--serif); font-style: italic; font-weight: 400; font-size: 74px; line-height: 84px; text-align: center; color: #F1F5F9; }}
#capWrap {{ position: absolute; left: 0; right: 0; top: 1525px; display: flex; justify-content: center; z-index: 90; pointer-events: none; }}
#capBox {{ display: inline-flex; padding: 15px 34px; border-radius: 20px; background: rgba(11, 15, 25, 0.92); border: 1.5px solid rgba(255,255,255,0.16); box-shadow: 0 14px 36px rgba(0,0,0,0.55); font-size: 36px; font-weight: 800; color: #F8FAFC; white-space: nowrap; }}
.hi {{ color: #FBBF24; margin: 0 7px; }}
{extra_css}
</style>
</head>
<body>
<div id="main" data-composition-id="main" data-start="0" data-duration="{duration_s:.3f}" data-width="1080" data-height="1920">
  <canvas id="bgCanvas" width="270" height="480"></canvas>
  <div id="stage">{body_html}</div>
  <div id="capWrap" data-ui="captured"><div id="capBox"><span id="capTxt"></span></div></div>
</div>
<script src="file:///{MOTION_RUNTIME}/vendor/gsap.min.js"></script>
<script src="file:///{MOTION_RUNTIME}/motion.js"></script>
<script>
const DUR = {duration_s:.3f}, FPS = 30;
const M = window.__M = Motion.film({{ fps: FPS, duration: DUR, width: 1080, height: 1920, clock: 'smooth' }});
function clamp01(v) {{ return v < 0 ? 0 : v > 1 ? 1 : v; }}
function easeIO(t) {{ t = clamp01(t); return t < 0.5 ? 4*t*t*t : 1 - Math.pow(-2*t+2, 3)/2; }}
function easeOut(t) {{ t = clamp01(t); return 1 - Math.pow(1 - t, 3.2); }}
function prog(f, s, d) {{ return clamp01((f - s) / Math.max(1, d)); }}
function drawBg(bctx, f, mRed, mGreen, px, py) {{
  const mBlue = Math.max(0, 1 - mRed - mGreen);
  const sr = Math.round(59*mBlue + 239*mRed + 34*mGreen);
  const sg = Math.round(130*mBlue + 68*mRed + 197*mGreen);
  const sb = Math.round(246*mBlue + 68*mRed + 94*mGreen);
  bctx.fillStyle = '#080B14';
  bctx.fillRect(0, 0, 270, 480);
  const rg = bctx.createRadialGradient(135, 200, 12, 135, 200, 220);
  rg.addColorStop(0, `rgba(${{sr}},${{sg}},${{sb}},0.24)`);
  rg.addColorStop(1, 'rgba(8,11,20,0)');
  bctx.fillStyle = rg;
  bctx.fillRect(0, 0, 270, 480);
  bctx.fillStyle = 'rgba(148,163,184,0.20)';
  const ox = ((-px*0.3)%12+12)%12, oy = ((-py*0.3)%12+12)%12;
  for (let x = ox; x < 270; x += 12) for (let y = oy; y < 480; y += 12) bctx.fillRect(x, y, 1.6, 1.6);
}}
{script_js}
window.__ready = Motion.loaded().then(() => {{ if (typeof window.__seek === 'function') window.__seek(0); return M; }});
</script>
</body>
</html>"""


def lint_and_render_html(
    episode_id: str,
    html_src: str,
    out_dir: Path,
    audio_path: Path | None = None,
    render_video: bool = True,
) -> dict[str, Any]:
    """Write custom HTML, run lint.mjs (Gate G5), and encode MP4 via render.mjs."""
    out_dir.mkdir(parents=True, exist_ok=True)
    html_path = out_dir / "index.html"
    html_path.write_text(html_src, encoding="utf-8")

    lint_res = subprocess.run(
        ["node", str(LINT_SCRIPT), str(html_path)],
        capture_output=True, text=True, check=True,
    )
    mp4_path = out_dir / f"{episode_id}.mp4"
    if render_video:
        cmd = ["node", str(RENDER_SCRIPT), str(html_path), str(mp4_path), "--fps", "30", "--format", "jpeg"]
        if audio_path and audio_path.is_file():
            cmd.extend(["--audio", str(audio_path)])
        subprocess.run(cmd, capture_output=True, text=True, check=True)

    return {
        "episode_id": episode_id,
        "html_path": str(html_path),
        "mp4_path": str(mp4_path) if render_video else None,
        "lint_passed": "GATE G5: PASS" in lint_res.stdout,
    }
