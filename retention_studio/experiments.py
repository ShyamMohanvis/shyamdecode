"""
Phase 10: Controlled Audience Experiment Framework.
Never declares winners from tiny samples (< min_reach) or confounded comparisons.
"""

import time
from typing import Any

from retention_store import RetentionStore


def create_experiment(
    store: RetentionStore,
    experiment_id: str,
    episode_id: str,
    hypothesis: str,
    primary_variable: str,
    primary_metric: str,
    variant_a_sha256: str,
    variant_b_sha256: str,
    min_reach: int = 1000,
    window_hours: int = 72,
) -> dict[str, Any]:
    if variant_a_sha256 == variant_b_sha256:
        raise ValueError("Experiment variants must have distinct video_sha256 hashes")
    if min_reach < 1000:
        raise ValueError("min_reach must be >= 1000 to avoid tiny-sample false winners")
    ts = int(time.time())
    store.execute(
        """INSERT OR REPLACE INTO experiments
        (experiment_id, episode_id, hypothesis, primary_variable, primary_metric, min_reach, window_hours, variant_a_sha256, variant_b_sha256, decision, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'PLANNED', ?)""",
        (experiment_id, episode_id, hypothesis, primary_variable, primary_metric, min_reach, window_hours, variant_a_sha256, variant_b_sha256, ts),
    )
    return store.query("SELECT * FROM experiments WHERE experiment_id = ?", (experiment_id,))[0]


def evaluate_experiment(
    store: RetentionStore,
    experiment_id: str,
    snap_a: dict[str, Any],
    snap_b: dict[str, Any],
) -> str:
    rows = store.query("SELECT * FROM experiments WHERE experiment_id = ?", (experiment_id,))
    if not rows:
        raise ValueError(f"Unknown experiment_id: {experiment_id}")
    exp = rows[0]

    if snap_a.get("platform") != snap_b.get("platform") or snap_a.get("age_cohort") != snap_b.get("age_cohort"):
        raise ValueError("Non-comparable variants: platform and age_cohort must match")

    reach_a = snap_a.get("reach") or 0
    reach_b = snap_b.get("reach") or 0
    if reach_a < exp["min_reach"] or reach_b < exp["min_reach"]:
        decision = "INSUFFICIENT_DATA"
    else:
        ma = snap_a.get(exp["primary_metric"])
        mb = snap_b.get(exp["primary_metric"])
        if ma is None or mb is None:
            decision = "INSUFFICIENT_DATA"
        elif mb > ma * 1.05:
            decision = "DESCRIPTIVE_IMPROVEMENT"
        elif abs(mb - ma) <= ma * 0.05:
            decision = "INCONCLUSIVE"
        else:
            decision = "TRADEOFF_OR_NO_IMPROVEMENT"

    store.execute("UPDATE experiments SET decision = ? WHERE experiment_id = ?", (decision, experiment_id))
    return decision
