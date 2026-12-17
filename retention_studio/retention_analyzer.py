"""
Phase 3: Deep Retention Intelligence Engine.
Aligns real audience retention curves with scene boundaries, narration timestamps,
and QA defects. Never invents missing curves; restricts to aggregates when absent.
"""

import time
from statistics import median
from typing import Any

from retention_store import RetentionStore


def _interp_pct(curve: list[dict[str, Any]], t: float) -> float | None:
    if not curve:
        return None
    pts = sorted(curve, key=lambda x: x["second_offset"])
    if t <= pts[0]["second_offset"]:
        return float(pts[0]["retention_pct"])
    if t >= pts[-1]["second_offset"]:
        return float(pts[-1]["retention_pct"])
    for a, b in zip(pts, pts[1:]):
        if a["second_offset"] <= t <= b["second_offset"]:
            span = b["second_offset"] - a["second_offset"]
            if span <= 1e-6:
                return float(a["retention_pct"])
            w = (t - a["second_offset"]) / span
            return float(a["retention_pct"]) * (1.0 - w) + float(b["retention_pct"]) * w
    return None


def analyze_reel_retention(
    store: RetentionStore,
    reel_id: str,
    age_cohort: str = "72h",
    attention_plan: dict[str, Any] | None = None,
) -> dict[str, Any]:
    reel = store.get_reel(reel_id)
    if not reel:
        raise ValueError(f"Unknown reel_id: {reel_id}")

    snaps = store.query(
        "SELECT * FROM retention_snapshots WHERE reel_id = ? AND age_cohort = ? ORDER BY observed_at DESC LIMIT 1",
        (reel_id, age_cohort),
    )
    if not snaps:
        return {
            "reel_id": reel_id,
            "age_cohort": age_cohort,
            "curve_status": "UNAVAILABLE_NO_SNAPSHOT",
            "aggregate_status": "UNKNOWN",
            "findings": [],
            "note": "No authorized audience snapshot recorded for this cohort; no retention claims permitted.",
        }

    snap = snaps[0]
    cohort_rows = store.query(
        """SELECT s.* FROM retention_snapshots s
           JOIN reel_registry r ON r.reel_id = s.reel_id
           WHERE r.platform = ? AND r.format = ? AND s.age_cohort = ? AND s.reel_id != ?""",
        (reel["platform"], reel["format"], age_cohort, reel_id),
    )
    cohort_watch = [r["avg_watch_fraction"] for r in cohort_rows if r.get("avg_watch_fraction") is not None]
    cohort_median_watch = median(cohort_watch) if cohort_watch else None

    curve = store.query(
        "SELECT second_offset, retention_pct, replay_index FROM retention_curves WHERE snapshot_id = ? ORDER BY second_offset ASC",
        (snap["snapshot_id"],),
    )
    if not curve:
        return {
            "reel_id": reel_id,
            "snapshot_id": snap["snapshot_id"],
            "age_cohort": age_cohort,
            "curve_status": "UNAVAILABLE_RESTRICTED_TO_AGGREGATE",
            "aggregate_metrics": {
                "views": snap["views"],
                "reach": snap["reach"],
                "avg_watch_fraction": snap["avg_watch_fraction"],
                "completion_rate": snap["completion_rate"],
                "shares": snap["shares"],
                "saves": snap["saves"],
            },
            "cohort_median_watch_fraction": cohort_median_watch,
            "cohort_sample_size": len(cohort_watch),
            "findings": [
                {
                    "finding_type": "OBSERVATION",
                    "pattern_tag": "aggregate_only",
                    "evidence_note": f"Retention curve unavailable on {reel['platform']}; analysis restricted to aggregate metrics.",
                }
            ],
        }

    scenes = (attention_plan or {}).get("scenes", [])
    findings: list[dict[str, Any]] = []
    ts = int(time.time())

    # 1. Early abandonment (0-3s)
    p0 = _interp_pct(curve, 0.0)
    p3 = _interp_pct(curve, min(3.0, reel["duration_seconds"]))
    if p0 is not None and p3 is not None:
        drop_3s = p0 - p3
        if drop_3s >= 25.0:
            findings.append({
                "scene_id": scenes[0]["id"] if scenes else "0_3s",
                "start_seconds": 0.0,
                "end_seconds": 3.0,
                "purpose": "orient",
                "finding_type": "OBSERVATION",
                "pattern_tag": "early_abandonment",
                "retention_delta_pct": round(-drop_3s, 2),
                "evidence_note": f"Observed {drop_3s:.1f}pp drop in 0-3s ({p0:.1f}% -> {p3:.1f}%); inspect opening footage before assigning cause.",
            })

    # 2. Scene-by-scene alignment
    for sc in scenes:
        a, b = float(sc["start"]), float(sc["end"])
        pa = _interp_pct(curve, a)
        pb = _interp_pct(curve, b)
        if pa is None or pb is None:
            continue
        delta = pb - pa
        tag = "normal_decay"
        if delta >= 2.0:
            tag = "replay_spike"
        elif delta <= -8.0:
            tag = "late_abandonment" if a >= reel["duration_seconds"] - 6.0 else "unusual_dip"
        elif (b - a) >= 4.0 and abs(delta) < 3.0:
            tag = "sustained_attention"

        if tag != "normal_decay":
            findings.append({
                "scene_id": sc["id"],
                "start_seconds": a,
                "end_seconds": b,
                "purpose": sc.get("purpose", "unknown"),
                "finding_type": "OBSERVATION",
                "pattern_tag": tag,
                "retention_delta_pct": round(delta, 2),
                "evidence_note": f"Scene {sc['id']} ({a:.1f}-{b:.1f}s) retention moved {delta:+.1f}pp ({pa:.1f}% -> {pb:.1f}%).",
            })
            aid = f"sa:{reel_id}:{sc['id']}:{age_cohort}"
            store.execute(
                """INSERT OR REPLACE INTO scene_analysis
                (analysis_id, reel_id, scene_id, start_seconds, end_seconds, purpose, finding_type, pattern_tag, retention_delta_pct, evidence_note, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (aid, reel_id, sc["id"], a, b, sc.get("purpose", "unknown"), "OBSERVATION", tag, round(delta, 2), f"Scene {sc['id']} {delta:+.1f}pp", ts),
            )

    return {
        "reel_id": reel_id,
        "snapshot_id": snap["snapshot_id"],
        "age_cohort": age_cohort,
        "curve_status": "AVAILABLE",
        "cohort_median_watch_fraction": cohort_median_watch,
        "cohort_sample_size": len(cohort_watch),
        "findings": findings,
    }
