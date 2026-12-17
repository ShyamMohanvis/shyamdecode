"""
Authoritative D1-compatible SQLite store for Shyam Decode Retention-First Production System.
Executes decode-kits/migrations/0012_retention_learning.sql cleanly and idempotently.
"""

import hashlib
import json
import sqlite3
import time
from pathlib import Path
from typing import Any

import os
ROOT = Path(os.environ.get("SHYAM_DECODE_ROOT", Path(__file__).resolve().parent.parent))
MIGRATION_0012 = Path(__file__).resolve().parent / "migrations" / "0012_retention_learning.sql"
if not MIGRATION_0012.exists():
    MIGRATION_0012 = ROOT / "decode-kits" / "migrations" / "0012_retention_learning.sql"
DEFAULT_DB = ROOT / "retention_studio" / "retention_local.db"


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class RetentionStore:
    def __init__(self, db_path: Path | str = DEFAULT_DB):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _conn(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def _init_schema(self) -> None:
        sql = MIGRATION_0012.read_text(encoding="utf-8")
        conn = self._conn()
        try:
            with conn:
                conn.executescript(sql)
        finally:
            conn.close()

    def register_reel(
        self,
        reel_id: str,
        episode_id: str,
        variant_id: str,
        account_handle: str,
        platform: str,
        fmt: str,
        video_sha256: str,
        duration_seconds: float,
        publish_state: str = "DRAFT",
        media_id: str | None = None,
        hook_type: str | None = None,
        cta_keyword: str | None = None,
        published_at: int | None = None,
    ) -> None:
        if len(video_sha256) != 64:
            raise ValueError("video_sha256 must be 64 hex chars")
        if duration_seconds <= 0:
            raise ValueError("duration_seconds must be positive")
        ts = int(time.time())
        conn = self._conn()
        try:
            with conn:
                conn.execute(
                    """INSERT INTO reel_registry
                    (reel_id, episode_id, variant_id, account_handle, platform, format, media_id, publish_state, video_sha256, duration_seconds, hook_type, cta_keyword, published_at, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(reel_id) DO UPDATE SET
                      media_id=COALESCE(excluded.media_id, reel_registry.media_id),
                      publish_state=excluded.publish_state,
                      video_sha256=excluded.video_sha256,
                      published_at=COALESCE(excluded.published_at, reel_registry.published_at)""",
                    (reel_id, episode_id, variant_id, account_handle, platform, fmt, media_id, publish_state, video_sha256, duration_seconds, hook_type, cta_keyword, published_at, ts),
                )
        finally:
            conn.close()

    def get_reel(self, reel_id: str) -> dict[str, Any] | None:
        conn = self._conn()
        try:
            row = conn.execute("SELECT * FROM reel_registry WHERE reel_id = ?", (reel_id,)).fetchone()
            return dict(row) if row else None
        finally:
            conn.close()

    def query(self, sql: str, params: tuple = ()) -> list[dict[str, Any]]:
        conn = self._conn()
        try:
            rows = conn.execute(sql, params).fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()

    def execute(self, sql: str, params: tuple = ()) -> None:
        conn = self._conn()
        try:
            with conn:
                conn.execute(sql, params)
        finally:
            conn.close()

    def export_tabs(self) -> dict[str, list[dict[str, Any]]]:
        """Export all 14 retention/learning tables in Decode Analytics Sheets-compatible format."""
        tables = {
            "Reel_Registry": "SELECT * FROM reel_registry ORDER BY created_at DESC LIMIT 500",
            "Retention_Snapshots": "SELECT * FROM retention_snapshots ORDER BY observed_at DESC LIMIT 1000",
            "Retention_Curves": "SELECT * FROM retention_curves ORDER BY snapshot_id, second_offset LIMIT 2000",
            "Scene_Analysis": "SELECT * FROM scene_analysis ORDER BY created_at DESC LIMIT 1000",
            "Hook_Intelligence": "SELECT * FROM hook_intelligence ORDER BY created_at DESC LIMIT 500",
            "Learning_Memory": "SELECT * FROM learning_memory ORDER BY updated_at DESC LIMIT 500",
            "Pre_Script_Briefs": "SELECT brief_id, episode_id, topic, format, data_status, comparable_episodes, repeat_rules, avoid_defects, test_hypothesis, created_at FROM pre_script_briefs ORDER BY created_at DESC LIMIT 200",
            "Script_Benchmarks": "SELECT * FROM script_benchmarks ORDER BY created_at DESC LIMIT 500",
            "Attention_Principles": "SELECT * FROM attention_principles ORDER BY principle_id ASC",
            "Reel_Benchmarks": "SELECT * FROM reel_benchmarks ORDER BY created_at DESC LIMIT 500",
            "Defect_Tracker": "SELECT * FROM defect_tracker ORDER BY updated_at DESC LIMIT 500",
            "Release_Gates": "SELECT * FROM release_gates ORDER BY created_at DESC LIMIT 500",
            "Experiments": "SELECT * FROM experiments ORDER BY created_at DESC LIMIT 200",
            "Report_Archive": "SELECT * FROM report_archive ORDER BY created_at DESC LIMIT 500",
        }
        return {tab: self.query(sql) for tab, sql in tables.items()}
