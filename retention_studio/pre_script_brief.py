"""
Phase 5: Mandatory Pre-Script Retention Intelligence Engine.
Executes the 12-step pre-script workflow, saves brief to D1/SQLite, and never
claims retention optimization when authorized audience data is absent.
"""

import argparse
import json
import os
import sys
import time
from pathlib import Path
from typing import Any

ROOT = Path(os.environ.get("SHYAM_DECODE_ROOT", Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(ROOT / "retention_studio"))

from analytics_collector import probe_api_capabilities
from learning_memory import get_active_learnings
from retention_analyzer import analyze_reel_retention
from retention_store import RetentionStore


def generate_pre_script_brief(
    store: RetentionStore,
    episode_id: str,
    topic: str,
    fmt: str,
    evidence_paths: list[str] | None = None,
    out_json: Path | None = None,
) -> dict[str, Any]:
    if fmt not in {"tutorial", "reveal", "showcase"}:
        raise ValueError(f"Invalid format: {fmt}")

    # 1. Probe authorized audience APIs
    api_caps = probe_api_capabilities()

    # 2-5. Load historical reels, snapshots & retention analyses
    hist_reels = store.query("SELECT * FROM reel_registry WHERE format = ? OR episode_id != ? ORDER BY created_at DESC LIMIT 10", (fmt, episode_id))
    snaps = store.query("SELECT * FROM retention_snapshots ORDER BY observed_at DESC LIMIT 20")
    data_status = "AUDIENCE_BACKED" if snaps else "PROVISIONAL_NO_AUDIENCE_DATA"

    retention_summaries = []
    for r in hist_reels[:3]:
        if snaps:
            retention_summaries.append(analyze_reel_retention(store, r["reel_id"], age_cohort="72h"))

    # 4. Hook intelligence
    hooks = store.query("SELECT * FROM hook_intelligence ORDER BY created_at DESC LIMIT 10")

    # 6. Historical defects
    defects = store.query("SELECT * FROM defect_tracker ORDER BY updated_at DESC LIMIT 20")

    # 7-8. 26 principles & creative learnings
    principles = store.query("SELECT principle_id, name, adult_execution FROM attention_principles WHERE active = 1 ORDER BY principle_id ASC")
    learnings = get_active_learnings(store, fmt=fmt)

    # 9. Repeat / Avoid / Test
    repeat_rules = [
        "Open within 0-3s with tangible verified output inside 3:4 Frame-0 safe zone.",
        "Use Warm Cream (#ECD794) + Deep Red (#AE0805) editorial hierarchy and Latin Hinglish captions <=17 CPS.",
        "End on a complete audible thought with one clear CTA.",
    ] + [l["production_instruction"] for l in learnings if l["evidence_level"] in ("L3_CONTROLLED_TEST", "L4_REPLICATED_FINDING")][:3]

    avoid_defects = [
        "Unsupported numeric claims (e.g. '5+ hrs saved') without timed logs.",
        "Fake CLI commands, PRIVATE REVIEW banners, or wrong-episode screenshots.",
        "Truncated final narration ending with '...' or 'toh'.",
    ] + [f"{d['episode_id']} {d['gate_id']}: {d['root_cause']}" for d in defects[:3]]

    test_hypothesis = (
        "Show verified 0-3s output + tightly cropped authentic UI proof with <=17 CPS captions; "
        "measure 72h completion & shares once authorized Insights are connected."
    )

    ts = int(time.time())
    brief_id = f"brief:{episode_id}:{ts}"
    brief = {
        "brief_id": brief_id,
        "episode_id": episode_id,
        "topic": topic,
        "format": fmt,
        "data_status": data_status,
        "api_capabilities": api_caps,
        "comparable_episodes": [r["episode_id"] for r in hist_reels],
        "hook_intelligence": hooks,
        "retention_summaries": retention_summaries,
        "repeat_rules": repeat_rules,
        "avoid_defects": avoid_defects,
        "test_hypothesis": test_hypothesis,
        "applicable_principles_count": len(principles),
        "learnings_applied": [l["learning_id"] for l in learnings],
        "evidence_sources": evidence_paths or [],
        "limitation": "Provisional brief from production/QA history; live audience retention curves not yet available." if data_status == "PROVISIONAL_NO_AUDIENCE_DATA" else "Backed by recorded platform snapshots.",
        "created_at": ts,
    }

    store.execute(
        """INSERT OR REPLACE INTO pre_script_briefs
        (brief_id, episode_id, topic, format, data_status, comparable_episodes, repeat_rules, avoid_defects, test_hypothesis, evidence_sources, brief_json, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            brief_id, episode_id, topic, fmt, data_status,
            json.dumps(brief["comparable_episodes"]),
            json.dumps(repeat_rules),
            json.dumps(avoid_defects),
            test_hypothesis,
            json.dumps(evidence_paths or []),
            json.dumps(brief, ensure_ascii=False),
            ts,
        ),
    )

    if out_json:
        out_json.parent.mkdir(parents=True, exist_ok=True)
        out_json.write_text(json.dumps(brief, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return brief


def main():
    ap = argparse.ArgumentParser(description="Generate mandatory DECODE pre-script brief")
    ap.add_argument("--episode", required=True)
    ap.add_argument("--topic", required=True)
    ap.add_argument("--format", required=True, choices=["tutorial", "reveal", "showcase"])
    ap.add_argument("--evidence", nargs="*", default=[])
    ap.add_argument("--out")
    args = ap.parse_args()

    store = RetentionStore()
    out_p = Path(args.out) if args.out else None
    brief = generate_pre_script_brief(store, args.episode, args.topic, args.format, args.evidence, out_p)
    print(f"BRIEF_CREATED: {brief['brief_id']} ({brief['data_status']})")


if __name__ == "__main__":
    main()
