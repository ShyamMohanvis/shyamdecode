"""Task-based Skill Router for Shyam Decode (103 skills, zero context bloat).

Selects the top 3-6 relevant skills for a given task or workflow without loading
all 103 SKILL.md files into an agent's context window.

Priority Order (resolves conflicts):
  1. .agents/rules/shyam_decode_video_style.md (SHYAM_HYBRID_NAVY_KALLAWAY standard)
  2. .agents/skills/ (Root Shyam Decode custom & workflow skills)
  3. ai-reels-studio/.agents/skills/ (Studio production, growth & motion skills)
"""

from __future__ import annotations

import argparse
import json
import os
import re
from pathlib import Path
from typing import Any

REPO_ROOT = Path(os.environ.get("SHYAM_DECODE_ROOT", Path(__file__).resolve().parent.parent))

WORKFLOW_ROUTES: dict[str, dict[str, Any]] = {
    "competitor_intelligence": {
        "description": "Discover AI/tech competitors, score Reel outliers, verify claims, and map hooks.",
        "skills": ["shyam-decode-research", "shyam-decode-viral-intelligence", "ig-viral", "ig-audit"],
    },
    "topic_discovery": {
        "description": "Find high-signal AI topics with concrete numbers and verified primary sources.",
        "skills": ["shyam-decode-viral-intelligence", "shyam-decode-research", "ig-viral"],
    },
    "hook_engineering": {
        "description": "Craft <12-word Frame-0 pattern-interrupt hooks and score them.",
        "skills": ["hooks-create", "ig-reel", "ig-human", "shyam-attention-retention"],
    },
    "audience_retention": {
        "description": "Generate evidence-backed pre-script retention brief and pacing plan.",
        "skills": ["shyam-pre-script-retention-intelligence", "shyam-attention-retention", "ig-reel"],
    },
    "scriptwriting": {
        "description": "Write conversational Hinglish/English dual-track scripts with zero AI slop.",
        "skills": ["shyam-reels-scripting", "ig-human", "ig-caption", "shyam-attention-retention"],
    },
    "storyboarding": {
        "description": "Translate script beats into 9:16 spatial layouts and scene manifests.",
        "skills": ["video-shotboard-director", "shot-composition", "shyam-motion-director", "motionmaxxing"],
    },
    "motion_design": {
        "description": "Build deterministic code-only animations (GSAP/Chromium or Pillow/Canvas).",
        "skills": ["motionmaxxing", "reel-reanimate", "shyam-reference-motion", "no-ai-slop", "kinetic-typography"],
    },
    "audio_caption_sync": {
        "description": "Align narration, SFX foley (+/-1 frame), -14/-15 LUFS loudness, and Hinglish captions.",
        "skills": ["shyam-audio-editor", "shyam-sound-qa", "caption-animation", "beat-sync-editing"],
    },
    "visual_qa": {
        "description": "Inspect decoded frames, 3:4 cover safe box, layout collisions, and release gates.",
        "skills": ["reel-quality-gate", "shyam-visual-qa", "shyam-release-gate", "video-release-qa"],
    },
    "recursive_improvement": {
        "description": "Run bounded defect repair and self-repairing checks on failed scenes.",
        "skills": ["shyam-self-repairing", "piv-validate", "reel-quality-gate"],
    },
    "performance_learning": {
        "description": "Record validated lessons and update sanitized retention memory.",
        "skills": ["shyam-self-improving", "ig-audit", "shyam-pre-script-retention-intelligence"],
    },
}


def _scan_skills() -> dict[str, dict[str, Any]]:
    """Index all skills with priority deduplication (root .agents/skills wins over studio)."""
    catalog: dict[str, dict[str, Any]] = {}
    roots = [
        ("studio", REPO_ROOT / "ai-reels-studio" / ".agents" / "skills"),
        ("root", REPO_ROOT / ".agents" / "skills"),
    ]
    for tier, base in roots:
        if not base.is_dir():
            continue
        for d in sorted(base.iterdir()):
            sfile = d / "SKILL.md"
            if not (d.is_dir() and sfile.is_file()):
                continue
            txt = sfile.read_text(encoding="utf-8", errors="ignore")
            name = d.name
            desc = ""
            if txt.startswith("---"):
                parts = txt.split("---", 2)
                if len(parts) >= 3:
                    fm = parts[1]
                    m1 = re.search(r"^name:\s*(.+)$", fm, re.M)
                    m2 = re.search(r"^description:\s*(.+)$", fm, re.M)
                    if m1:
                        name = m1.group(1).strip().strip("\"'")
                    if m2:
                        desc = m2.group(1).strip().strip("\"'")
            catalog[d.name] = {
                "id": d.name,
                "name": name,
                "tier": tier,
                "description": desc,
                "path": sfile.relative_to(REPO_ROOT).as_posix(),
            }
    return catalog


def route_task(query: str, limit: int = 5) -> dict[str, Any]:
    """Route a workflow name or natural-language task query to the best skills."""
    catalog = _scan_skills()
    q = (query or "").strip().lower()

    if q in WORKFLOW_ROUTES:
        wf = WORKFLOW_ROUTES[q]
        resolved = [catalog[s] for s in wf["skills"] if s in catalog]
        return {
            "mode": "workflow",
            "workflow": q,
            "description": wf["description"],
            "priority_rule": ".agents/rules/shyam_decode_video_style.md",
            "skills": resolved[:limit],
        }

    tokens = [t for t in re.findall(r"[a-z0-9_-]{2,}", q) if t not in {"the", "and", "for", "with"}]
    scored: list[tuple[int, dict[str, Any]]] = []

    # Boost workflow matches
    wf_boost: dict[str, int] = {}
    for wf_name, wf in WORKFLOW_ROUTES.items():
        wf_text = (wf_name + " " + wf["description"]).lower()
        hits = sum(1 for t in tokens if t in wf_text)
        if hits:
            for s in wf["skills"]:
                wf_boost[s] = max(wf_boost.get(s, 0), hits * 4)

    for sid, info in catalog.items():
        hay = f"{sid} {info['name']} {info['description']}".lower()
        score = wf_boost.get(sid, 0)
        for t in tokens:
            if t in sid.lower():
                score += 5
            elif t in hay:
                score += 2
        if info["tier"] == "root":
            score += 1
        if score > 0:
            scored.append((score, info))

    scored.sort(key=lambda x: (-x[0], x[1]["id"]))
    return {
        "mode": "search",
        "query": query,
        "priority_rule": ".agents/rules/shyam_decode_video_style.md",
        "skills": [item for _, item in scored[:limit]],
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Route tasks to Shyam Decode skills.")
    ap.add_argument("query", nargs="?", default="", help="Workflow name or task description")
    ap.add_argument("--list-workflows", action="store_true", help="List built-in workflows")
    ap.add_argument("--limit", type=int, default=5)
    args = ap.parse_args()

    if args.list_workflows or not args.query:
        print(json.dumps({"workflows": WORKFLOW_ROUTES}, indent=2))
        return
    print(json.dumps(route_task(args.query, limit=args.limit), indent=2))


if __name__ == "__main__":
    main()
