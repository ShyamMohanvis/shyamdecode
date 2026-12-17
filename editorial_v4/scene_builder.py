"""Editorial Motion V4 Scene Builder.

Reads a structured Episode V4 Spec, queries the SQLite FTS5 Motion Intelligence
Library for the top 3-5 code-only techniques per scene, validates SRT captions,
and emits:
  - editable HTML source (`index.html`)
  - storyboard + attribution ledger (`STORYBOARD.md`)
  - validated subtitles (`subtitles.srt`)
  - SFX event manifest (`sfx_events.json` ready for `mix.py`)
"""

from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Any

from editorial_v4.config import MM_DIR, ROOT, require_experimental_enabled
from editorial_v4.intelligence.query_intel import retrieve_scene_techniques

V4_CSS = ROOT / "editorial_v4" / "v4.css"
V4_JS = ROOT / "editorial_v4" / "components.js"
GSAP_JS = MM_DIR / "runtime" / "vendor" / "gsap.min.js"
MOTION_JS = MM_DIR / "runtime" / "motion.js"
HERO3D_JS = MM_DIR / "runtime" / "hero3d" / "hero3d.js"


def _fmt_srt_ts(sec: float) -> str:
    ms = max(0, int(round(sec * 1000)))
    hh, rem = divmod(ms, 3_600_000)
    mm, rem = divmod(rem, 60_000)
    ss, ms_rem = divmod(rem, 1000)
    return f"{hh:02d}:{mm:02d}:{ss:02d},{ms_rem:03d}"


def _wrap_max2(text: str, max_line_chars: int = 42) -> str:
    clean = " ".join(text.split())
    if len(clean) <= max_line_chars:
        return clean
    words = clean.split(" ")
    line1, line2 = [], []
    for w in words:
        cand = " ".join(line1 + [w])
        if not line2 and len(cand) <= max_line_chars:
            line1.append(w)
        else:
            line2.append(w)
    if line2:
        l2 = " ".join(line2)[:max_line_chars]
        return " ".join(line1) + "\n" + l2
    return clean[:max_line_chars]


def build_srt(captions: list[dict[str, Any]], total_duration: float) -> tuple[str, list[dict[str, Any]]]:
    """Emit valid SRT and audit characters-per-second (CPS) per chunk."""
    srt_lines: list[str] = []
    audit: list[dict[str, Any]] = []
    for idx, c in enumerate(captions, start=1):
        start = max(0.0, float(c["start"]))
        end = min(total_duration, float(c["end"]))
        dur = max(0.8, end - start)
        wrapped = _wrap_max2(c["plain_text"], 42)
        flat_len = len(wrapped.replace("\n", " "))
        cps = round(flat_len / dur, 2)
        audit.append({"id": c["id"], "dur": round(dur, 2), "chars": flat_len, "cps": cps})
        srt_lines.append(f"{idx}\n{_fmt_srt_ts(start)} --> {_fmt_srt_ts(end)}\n{wrapped}\n")
    return "\n".join(srt_lines), audit


def _render_storyboard_md(spec: dict[str, Any], scene_intel: list[dict[str, Any]]) -> str:
    lines = [
        f"# {spec['title']} — Editorial Motion V4 Storyboard",
        "",
        f"- **Episode ID:** `{spec['episode_id']}`",
        f"- **Duration:** `{spec['duration']:.2f}s` @ `{spec.get('fps', 30)} FPS` (`1080×1920`, `bt709`)",
        f"- **Renderer:** Editorial Motion V4 (Code-Only HTML/GSAP/Three.js + Motionmaxxing Runtime)",
        f"- **Deterministic Seed:** `{spec.get('seed', 20260401)}`",
        "",
        "## Scene Breakdown & Retrieved Motion Intelligence (Top 3-5 per Scene)",
        "",
    ]
    for sc, intel in zip(spec["scenes"], scene_intel):
        lines.append(
            f"### `{sc['id']}` ({sc['start']:.2f}s – {sc['end']:.2f}s) · Component: `{sc['component']}` · Plate: `{'DEEP RED' if sc.get('is_red') else 'WARM CREAM'}`"
        )
        lines.append(f"- **Eyebrow:** {sc.get('eyebrow', '')}")
        lines.append(
            "- **Headline:** " + " / ".join(ln["text"] for ln in sc.get("headline_lines", []))
        )
        if sc.get("hero3d"):
            lines.append(f"- **3D Hero Object:** `{sc['hero3d']}`")
        lines.append("- **Retrieved FTS5 Techniques:**")
        for t in intel:
            lines.append(
                f"  - `{t['id']}` ({t['primary_domain']}) — {t['principles']} "
                f"[Attribution: {t['attribution_author']} via `{t['source_repo']}` ({t['source_url']}); {t['license_note']}]"
            )
        lines.append("")
    return "\n".join(lines)


def build_episode_v4(spec: dict[str, Any], out_dir: Path) -> dict[str, Path]:
    """Generate editable HTML, storyboard, SRT, SFX events manifest, and spec JSON."""
    cfg = require_experimental_enabled(brand_id="shyam-decode")
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Retrieve top 3-4 code-only techniques per scene from FTS5 DB
    scene_intel: list[list[dict[str, Any]]] = []
    for sc in spec["scenes"]:
        query_str = sc.get("intel_query") or f"{sc.get('component', '')} {sc.get('eyebrow', '')}"
        dom = sc.get("intel_domain")
        hits = retrieve_scene_techniques(query_str, domain=dom, code_only=True, limit=4)
        scene_intel.append(hits)

    # 2. Build runtime spec payload passed into window.EditorialV4.createEditorialFilm
    film_spec = {
        "episode_id": spec["episode_id"],
        "title": spec["title"],
        "fps": spec.get("fps", cfg["canvas"]["fps"]),
        "width": cfg["canvas"]["width"],
        "height": cfg["canvas"]["height"],
        "duration": float(spec["duration"]),
        "seed": int(spec.get("seed", cfg["rendering"]["deterministic_seed"])),
        "hero3d_module_url": HERO3D_JS.as_uri(),
        "scenes": spec["scenes"],
        "captions": spec["captions"],
        "evidence_media_map": spec.get("evidence_media_map", {}),
    }

    html_doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=1080, height=1920, initial-scale=1.0" />
  <title>{html.escape(spec['title'])} — Editorial Motion V4</title>
  <link rel="stylesheet" href="{V4_CSS.as_uri()}" />
  <style>
    /* Editable per-episode tweaks can be placed right here without touching the engine */
  </style>
</head>
<body>
  <div id="main" data-composition-id="main" data-start="0" data-duration="{film_spec['duration']}" data-width="1080" data-height="1920"></div>

  <script src="{GSAP_JS.as_uri()}"></script>
  <script src="{MOTION_JS.as_uri()}"></script>
  <script src="{V4_JS.as_uri()}"></script>
  <script>
    const FILM_SPEC = {json.dumps(film_spec, ensure_ascii=False, indent=2)};
    const filmHandle = window.EditorialV4.createEditorialFilm(FILM_SPEC);
    window.__ready = filmHandle.readyPromise;
    window.__duration = FILM_SPEC.duration;
  </script>
</body>
</html>
"""

    index_path = out_dir / "index.html"
    index_path.write_text(html_doc, encoding="utf-8")

    spec_path = out_dir / "v4_spec.json"
    spec_path.write_text(json.dumps(film_spec, indent=2, ensure_ascii=False), encoding="utf-8")

    sb_path = out_dir / "STORYBOARD.md"
    sb_path.write_text(_render_storyboard_md(spec, scene_intel), encoding="utf-8")

    srt_text, srt_audit = build_srt(spec["captions"], float(spec["duration"]))
    srt_path = out_dir / "subtitles.srt"
    srt_path.write_text(srt_text, encoding="utf-8")

    sfx_path = out_dir / "sfx_events.json"
    sfx_path.write_text(json.dumps(spec.get("sfx_events", []), indent=2), encoding="utf-8")

    audit_path = out_dir / "build_metadata.json"
    audit_path.write_text(
        json.dumps(
            {
                "episode_id": spec["episode_id"],
                "feature_flag": cfg["feature_flag"],
                "caption_audit": srt_audit,
                "scene_intel_ids": [[h["id"] for h in lst] for lst in scene_intel],
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    return {
        "index_html": index_path,
        "spec_json": spec_path,
        "storyboard": sb_path,
        "srt": srt_path,
        "sfx_events": sfx_path,
        "build_metadata": audit_path,
    }
