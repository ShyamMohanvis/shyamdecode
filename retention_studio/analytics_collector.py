"""
Phase 2: Official, Authorized Platform Analytics Collector & API Capability Probe.
Never fabricates missing metrics; enforces units, age cohorts (24h/72h/7d/30d),
duplicate rejection, stale rejection, and Media ID <-> Episode/Hash binding.
"""

import json
import os
import time
from pathlib import Path
from typing import Any

from retention_store import RetentionStore

VALID_COHORTS = {"24h", "72h", "7d", "30d"}
MAX_STALE_SECONDS = 30 * 86400


def probe_api_capabilities() -> dict[str, Any]:
    """Probe available authorized credentials without exposing secret values."""
    env_vars = dict(os.environ)
    root_env = Path(os.environ.get("SHYAM_DECODE_ROOT", Path(__file__).resolve().parent.parent)) / ".env"
    if root_env.is_file():
        for line in root_env.read_text(encoding="utf-8").splitlines():
            if "=" in line and not line.strip().startswith("#"):
                k, v = line.split("=", 1)
                env_vars.setdefault(k.strip(), v.strip())

    ig_ok = bool(env_vars.get("META_PAGE_ACCESS_TOKEN") and env_vars.get("META_IG_USER_ID"))
    yt_ok = bool(env_vars.get("YOUTUBE_OAUTH_TOKEN") or env_vars.get("YOUTUBE_API_KEY"))
    fb_ok = bool(env_vars.get("META_PAGE_ACCESS_TOKEN") and env_vars.get("FB_PAGE_ID"))

    return {
        "probed_at": int(time.time()),
        "instagram": {
            "authorized": ig_ok,
            "available_metrics": ["reach", "views", "avg_watch_seconds", "shares", "saves", "comments"] if ig_ok else [],
            "unavailable_metrics": ["second_by_second_retention_curve"],
            "note": "Live Meta Graph token configured." if ig_ok else "META_PAGE_ACCESS_TOKEN / META_IG_USER_ID not configured locally; live IG pull skipped.",
        },
        "youtube": {
            "authorized": yt_ok,
            "available_metrics": ["views", "avg_watch_fraction", "retention_curve", "shares", "comments", "follows"] if yt_ok else [],
            "unavailable_metrics": [],
            "note": "Live YouTube Analytics token configured." if yt_ok else "YOUTUBE_OAUTH_TOKEN not configured locally; live YT pull skipped.",
        },
        "facebook": {
            "authorized": fb_ok,
            "available_metrics": ["views", "avg_watch_seconds", "shares", "comments"] if fb_ok else [],
            "unavailable_metrics": ["second_by_second_retention_curve"],
            "note": "Live Facebook Page token configured." if fb_ok else "FB_PAGE_ID not configured locally; live FB pull skipped.",
        },
    }


def validate_snapshot_payload(snap: dict[str, Any], reel: dict[str, Any], now_ts: int | None = None) -> None:
    """Reject missing bindings, invalid units, impossible counts, and stale or pre-publication timestamps."""
    now_ts = now_ts or int(time.time())
    if snap.get("platform") != reel["platform"]:
        raise ValueError(f"Platform mismatch: snapshot {snap.get('platform')} != reel {reel['platform']}")
    if snap.get("account_handle") != reel["account_handle"]:
        raise ValueError("Account mismatch between snapshot and reel_registry")
    if snap.get("age_cohort") not in VALID_COHORTS:
        raise ValueError(f"Invalid age_cohort: {snap.get('age_cohort')}")
    if snap.get("video_sha256") and snap["video_sha256"] != reel["video_sha256"]:
        raise ValueError("Video SHA-256 mismatch: snapshot does not match registered reel hash")
    if snap.get("media_id") and reel.get("media_id") and snap["media_id"] != reel["media_id"]:
        raise ValueError("Media ID mismatch")

    obs = int(snap["observed_at"])
    pub = reel.get("published_at")
    if pub is not None and obs < int(pub):
        raise ValueError("Observation timestamp precedes publication timestamp")
    if now_ts - obs > MAX_STALE_SECONDS and not snap.get("allow_historical"):
        raise ValueError(f"Stale analytics snapshot rejected (age {(now_ts - obs)/86400:.1f}d > 30d)")

    # Validate non-negative counts
    for field in ("reach", "views", "shares", "saves", "comments", "follows"):
        v = snap.get(field)
        if v is not None:
            if isinstance(v, bool) or not isinstance(v, int) or v < 0:
                raise ValueError(f"Invalid count for {field}: {v!r}")

    # Validate units & denominators
    frac = snap.get("avg_watch_fraction")
    if frac is not None and (frac < 0.0 or frac > 10.0):
        raise ValueError(f"Invalid avg_watch_fraction unit ({frac}; expected ratio 0..10, not percentage > 1000%)")
    comp = snap.get("completion_rate")
    if comp is not None and (comp < 0.0 or comp > 1.0):
        raise ValueError(f"Invalid completion_rate unit ({comp}; expected 0.0..1.0 ratio)")
    skip = snap.get("early_skip_rate")
    if skip is not None and (skip < 0.0 or skip > 1.0):
        raise ValueError(f"Invalid early_skip_rate unit ({skip}; expected 0.0..1.0 ratio)")


def ingest_snapshot(store: RetentionStore, snap: dict[str, Any], now_ts: int | None = None) -> str:
    reel = store.get_reel(snap["reel_id"])
    if not reel:
        raise ValueError(f"Unknown reel_id: {snap['reel_id']}")
    validate_snapshot_payload(snap, reel, now_ts=now_ts)

    snap_id = snap.get("snapshot_id") or f"snap:{snap['reel_id']}:{snap['age_cohort']}:{snap['observed_at']}"
    existing = store.query("SELECT snapshot_id FROM retention_snapshots WHERE snapshot_id = ?", (snap_id,))
    if existing:
        raise ValueError(f"Duplicate snapshot rejected: {snap_id}")

    store.execute(
        """INSERT INTO retention_snapshots
        (snapshot_id, reel_id, platform, account_handle, age_cohort, observed_at, reach, views,
         avg_watch_seconds, total_watch_seconds, avg_watch_fraction, early_skip_rate, completion_rate,
         shares, saves, comments, follows, source_api, source_sha256, is_provisional)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            snap_id, snap["reel_id"], snap["platform"], snap["account_handle"], snap["age_cohort"],
            int(snap["observed_at"]), snap.get("reach"), snap.get("views"),
            snap.get("avg_watch_seconds"), snap.get("total_watch_seconds"),
            snap.get("avg_watch_fraction"), snap.get("early_skip_rate"), snap.get("completion_rate"),
            snap.get("shares"), snap.get("saves"), snap.get("comments"), snap.get("follows"),
            snap["source_api"], snap.get("source_sha256"), int(bool(snap.get("is_provisional", False))),
        ),
    )
    return snap_id


def ingest_retention_curve(store: RetentionStore, snapshot_id: str, reel_id: str, points: list[dict[str, Any]], source_api: str) -> int:
    if not points:
        return 0
    for pt in points:
        sec = float(pt["second_offset"])
        pct = float(pt["retention_pct"])
        if sec < 0 or not (0.0 <= pct <= 200.0):
            raise ValueError(f"Invalid retention curve point: {pt}")
        cid = f"curve:{snapshot_id}:{sec:.3f}"
        store.execute(
            """INSERT OR IGNORE INTO retention_curves
            (curve_id, snapshot_id, reel_id, second_offset, retention_pct, replay_index, source_api)
            VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (cid, snapshot_id, reel_id, sec, pct, pt.get("replay_index"), source_api),
        )
    return len(points)
