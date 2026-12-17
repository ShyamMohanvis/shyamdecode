"""Consolidated Competitor Intelligence & Opportunity Scoring Workflow.

Provides a persistent, deduplicated SQLite research database (no paid APIs
required; supports Muse browser-assisted research and sanitized retention exports).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sqlite3
import sys
import time
from pathlib import Path
from typing import Any

REPO_ROOT = Path(os.environ.get("SHYAM_DECODE_ROOT", Path(__file__).resolve().parent.parent))
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.skill_router import route_task
DEFAULT_RESEARCH_DB = REPO_ROOT / "research" / "competitor_intel.sqlite"


class CompetitorIntelDB:
    def __init__(self, db_path: Path = DEFAULT_RESEARCH_DB):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.con = sqlite3.connect(self.db_path)
        self.con.row_factory = sqlite3.Row
        self._init_schema()

    def _init_schema(self) -> None:
        self.con.executescript(
            """
            CREATE TABLE IF NOT EXISTS competitors (
                handle TEXT PRIMARY KEY,
                platform TEXT NOT NULL DEFAULT 'instagram',
                niche TEXT NOT NULL DEFAULT 'ai_tech',
                median_views INTEGER NOT NULL DEFAULT 10000,
                notes TEXT DEFAULT '',
                added_at REAL NOT NULL
            );
            CREATE TABLE IF NOT EXISTS competitor_reels (
                reel_hash TEXT PRIMARY KEY,
                handle TEXT NOT NULL,
                url TEXT UNIQUE NOT NULL,
                topic TEXT NOT NULL,
                hook_line TEXT NOT NULL,
                hook_archetype TEXT DEFAULT 'unknown',
                storytelling_pattern TEXT DEFAULT 'unknown',
                motion_technique TEXT DEFAULT 'unknown',
                views INTEGER NOT NULL DEFAULT 0,
                outlier_score REAL NOT NULL DEFAULT 0.0,
                claim_verified INTEGER NOT NULL DEFAULT 0,
                primary_source_url TEXT DEFAULT '',
                opportunity_score REAL NOT NULL DEFAULT 0.0,
                recommended_skills_json TEXT DEFAULT '[]',
                captured_at REAL NOT NULL
            );
            CREATE TABLE IF NOT EXISTS retention_learnings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                episode_tag TEXT NOT NULL,
                category TEXT NOT NULL,
                finding TEXT NOT NULL,
                evidence_metric TEXT DEFAULT '',
                created_at REAL NOT NULL
            );
            """
        )
        self.con.commit()

    def add_competitor(self, handle: str, platform: str = "instagram", niche: str = "ai_tech", median_views: int = 10000, notes: str = "") -> dict[str, Any]:
        h = handle.strip().lstrip("@").lower()
        self.con.execute(
            """
            INSERT INTO competitors (handle, platform, niche, median_views, notes, added_at)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(handle) DO UPDATE SET
              platform=excluded.platform, niche=excluded.niche,
              median_views=excluded.median_views, notes=excluded.notes
            """,
            (h, platform, niche, max(1, int(median_views)), notes, time.time()),
        )
        self.con.commit()
        return {"handle": h, "platform": platform, "niche": niche, "median_views": max(1, int(median_views))}

    def log_reel(
        self,
        *,
        handle: str,
        url: str,
        topic: str,
        hook_line: str,
        views: int,
        hook_archetype: str = "pattern_interrupt",
        storytelling_pattern: str = "6_phase_suspense",
        motion_technique: str = "kinetic_typography",
        primary_source_url: str = "",
        claim_verified: bool = False,
    ) -> dict[str, Any]:
        h = handle.strip().lstrip("@").lower()
        row = self.con.execute("SELECT median_views FROM competitors WHERE handle = ?", (h,)).fetchone()
        median = int(row["median_views"]) if row else 10000
        outlier = round(float(views) / max(1, median), 2)

        # Route relevant skills for this motion/storytelling opportunity
        routed = route_task(f"{motion_technique} {hook_archetype} {topic}", limit=4)
        skill_ids = [s["id"] for s in routed.get("skills", [])]

        # Opportunity score (0-100): outlier multiplier + claim verification + concrete hook
        opp = min(60.0, outlier * 12.0) + (25.0 if claim_verified and primary_source_url else 0.0) + (15.0 if len(hook_line.split()) <= 14 else 5.0)
        opp = round(min(100.0, opp), 1)
        rhash = hashlib.sha256(url.strip().encode("utf-8")).hexdigest()[:24]

        self.con.execute(
            """
            INSERT INTO competitor_reels (
                reel_hash, handle, url, topic, hook_line, hook_archetype,
                storytelling_pattern, motion_technique, views, outlier_score,
                claim_verified, primary_source_url, opportunity_score,
                recommended_skills_json, captured_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(url) DO UPDATE SET
                views=excluded.views, outlier_score=excluded.outlier_score,
                claim_verified=excluded.claim_verified, primary_source_url=excluded.primary_source_url,
                opportunity_score=excluded.opportunity_score,
                recommended_skills_json=excluded.recommended_skills_json
            """,
            (
                rhash, h, url.strip(), topic, hook_line, hook_archetype,
                storytelling_pattern, motion_technique, int(views), outlier,
                1 if claim_verified else 0, primary_source_url, opp,
                json.dumps(skill_ids), time.time(),
            ),
        )
        self.con.commit()
        return {
            "reel_hash": rhash,
            "handle": h,
            "outlier_score": outlier,
            "opportunity_score": opp,
            "claim_verified": bool(claim_verified),
            "recommended_skills": skill_ids,
        }

    def list_opportunities(self, min_score: float = 0.0, verified_only: bool = False, limit: int = 10) -> list[dict[str, Any]]:
        sql = "SELECT * FROM competitor_reels WHERE opportunity_score >= ?"
        params: list[Any] = [min_score]
        if verified_only:
            sql += " AND claim_verified = 1"
        sql += " ORDER BY opportunity_score DESC, outlier_score DESC LIMIT ?"
        params.append(limit)
        rows = self.con.execute(sql, params).fetchall()
        out = []
        for r in rows:
            d = dict(r)
            d["recommended_skills"] = json.loads(d.pop("recommended_skills_json", "[]"))
            out.append(d)
        return out

    def record_learning(self, episode_tag: str, category: str, finding: str, evidence_metric: str = "") -> None:
        self.con.execute(
            "INSERT INTO retention_learnings (episode_tag, category, finding, evidence_metric, created_at) VALUES (?, ?, ?, ?, ?)",
            (episode_tag, category, finding, evidence_metric, time.time()),
        )
        self.con.commit()

    def export_sanitized(self, out_path: Path) -> Path:
        """Export anonymized opportunities and retention learnings (zero PII/tokens)."""
        payload = {
            "exported_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "top_opportunities": self.list_opportunities(limit=20),
            "retention_learnings": [
                dict(r) for r in self.con.execute(
                    "SELECT episode_tag, category, finding, evidence_metric, created_at FROM retention_learnings ORDER BY created_at DESC LIMIT 50"
                ).fetchall()
            ],
        }
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        return out_path


def main() -> None:
    ap = argparse.ArgumentParser(description="Shyam Decode Competitor Intelligence Workflow")
    ap.add_argument("--db", default=str(DEFAULT_RESEARCH_DB))
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_add = sub.add_parser("add-competitor")
    p_add.add_argument("--handle", required=True)
    p_add.add_argument("--median-views", type=int, default=10000)
    p_add.add_argument("--niche", default="ai_tech")
    p_add.add_argument("--notes", default="")

    p_log = sub.add_parser("log-reel")
    p_log.add_argument("--handle", required=True)
    p_log.add_argument("--url", required=True)
    p_log.add_argument("--topic", required=True)
    p_log.add_argument("--hook", required=True)
    p_log.add_argument("--views", type=int, required=True)
    p_log.add_argument("--archetype", default="pattern_interrupt")
    p_log.add_argument("--motion", default="kinetic_typography")
    p_log.add_argument("--source-url", default="")
    p_log.add_argument("--verified", action="store_true")

    p_opp = sub.add_parser("opportunities")
    p_opp.add_argument("--min-score", type=float, default=0.0)
    p_opp.add_argument("--verified-only", action="store_true")
    p_opp.add_argument("--limit", type=int, default=10)

    p_exp = sub.add_parser("export-sanitized")
    p_exp.add_argument("--out", default=str(REPO_ROOT / "research" / "sanitized_intel_export.json"))

    args = ap.parse_args()
    db = CompetitorIntelDB(Path(args.db))
    if args.cmd == "add-competitor":
        print(json.dumps(db.add_competitor(args.handle, median_views=args.median_views, niche=args.niche, notes=args.notes), indent=2))
    elif args.cmd == "log-reel":
        print(json.dumps(db.log_reel(
            handle=args.handle, url=args.url, topic=args.topic, hook_line=args.hook,
            views=args.views, hook_archetype=args.archetype, motion_technique=args.motion,
            primary_source_url=args.source_url, claim_verified=args.verified,
        ), indent=2))
    elif args.cmd == "opportunities":
        print(json.dumps(db.list_opportunities(min_score=args.min_score, verified_only=args.verified_only, limit=args.limit), indent=2))
    elif args.cmd == "export-sanitized":
        p = db.export_sanitized(Path(args.out))
        print(json.dumps({"exported": str(p)}, indent=2))


if __name__ == "__main__":
    main()
