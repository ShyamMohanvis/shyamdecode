"""
Database engine for Instagram Automation state management and idempotency.
Uses SQLite with Write-Ahead Logging (WAL) for concurrent read/write safety.
"""

import sqlite3
import os
import threading
from datetime import datetime, timezone
import logging

logger = logging.getLogger("automation.database")

_local = threading.local()


def get_utc_now() -> str:
    """Return ISO formatted UTC timestamp."""
    return datetime.now(timezone.utc).isoformat()


class AutomationDatabase:
    def __init__(self, db_path: str = "automation_store.db"):
        self.db_path = db_path
        self._init_db()

    def _get_connection(self) -> sqlite3.Connection:
        """Get thread-local SQLite connection with row_factory and WAL mode."""
        if not hasattr(_local, "connection") or _local.connection is None:
            conn = sqlite3.connect(self.db_path, timeout=20.0, check_same_thread=False)
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA journal_mode=WAL;")
            conn.execute("PRAGMA synchronous=NORMAL;")
            _local.connection = conn
        return _local.connection

    def _init_db(self):
        """Initialize database tables and indexes."""
        os.makedirs(os.path.dirname(os.path.abspath(self.db_path)), exist_ok=True)
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # 1. Idempotency table for webhooks
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS processed_events (
                event_id TEXT PRIMARY KEY,
                event_type TEXT NOT NULL,
                processed_at TEXT NOT NULL
            );
        """)

        # 2. Comment & DM requests table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS requests (
                comment_id TEXT PRIMARY KEY,
                media_id TEXT,
                username TEXT,
                keyword TEXT NOT NULL,
                resource_id TEXT NOT NULL,
                igsid TEXT,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );
        """)

        # 3. User relationship and follow state table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                igsid TEXT PRIMARY KEY,
                username TEXT,
                is_follower INTEGER,
                last_checked_at TEXT,
                active_resource_id TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );
        """)

        # 4. Gated deliveries table (Audit log of verified unlocked deliveries)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS deliveries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                igsid TEXT NOT NULL,
                resource_id TEXT NOT NULL,
                delivered_at TEXT NOT NULL,
                message_id TEXT
            );
        """)

        cursor.execute("CREATE INDEX IF NOT EXISTS idx_requests_igsid ON requests(igsid);")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_requests_username ON requests(username);")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_deliveries_igsid_resource ON deliveries(igsid, resource_id);")

        conn.commit()
        conn.close()
        logger.info(f"Database initialized at: {self.db_path}")

    # --- Idempotency Methods ---

    def is_event_processed(self, event_id: str) -> bool:
        """Check if an event ID has already been recorded."""
        if not event_id:
            return False
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT 1 FROM processed_events WHERE event_id = ?;", (event_id,))
        return cursor.fetchone() is not None

    def mark_event_processed(self, event_id: str, event_type: str) -> bool:
        """Record an event as processed. Returns True if inserted, False if already exists."""
        if not event_id:
            return False
        conn = self._get_connection()
        try:
            with conn:
                conn.execute(
                    "INSERT INTO processed_events (event_id, event_type, processed_at) VALUES (?, ?, ?);",
                    (event_id, event_type, get_utc_now())
                )
            return True
        except sqlite3.IntegrityError:
            return False

    # --- Request Management ---

    def create_or_update_request(self, comment_id: str, media_id: str | None, username: str | None,
                                keyword: str, resource_id: str, status: str = "PENDING_INTERACTION") -> dict:
        """Record a new comment request or update existing."""
        conn = self._get_connection()
        now = get_utc_now()
        with conn:
            conn.execute("""
                INSERT INTO requests (comment_id, media_id, username, keyword, resource_id, status, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(comment_id) DO UPDATE SET
                    status=excluded.status,
                    updated_at=excluded.updated_at;
            """, (comment_id, media_id, username, keyword, resource_id, status, now, now))

        return self.get_request(comment_id)

    def get_request(self, comment_id: str) -> dict | None:
        """Retrieve request by comment_id."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM requests WHERE comment_id = ?;", (comment_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

    def update_request_status(self, comment_id: str, status: str, igsid: str | None = None) -> bool:
        """Update request status and optionally link igsid."""
        conn = self._get_connection()
        now = get_utc_now()
        with conn:
            if igsid:
                conn.execute(
                    "UPDATE requests SET status = ?, igsid = ?, updated_at = ? WHERE comment_id = ?;",
                    (status, igsid, now, comment_id)
                )
            else:
                conn.execute(
                    "UPDATE requests SET status = ?, updated_at = ? WHERE comment_id = ?;",
                    (status, now, comment_id)
                )
        return True

    def get_pending_request_for_user(self, username: str | None = None, igsid: str | None = None) -> dict | None:
        """Find the latest active pending request by username or IGSID."""
        conn = self._get_connection()
        cursor = conn.cursor()
        if igsid:
            cursor.execute("""
                SELECT * FROM requests 
                WHERE igsid = ? 
                ORDER BY updated_at DESC LIMIT 1;
            """, (igsid,))
            row = cursor.fetchone()
            if row:
                return dict(row)

        if username:
            cursor.execute("""
                SELECT * FROM requests 
                WHERE LOWER(username) = LOWER(?) 
                ORDER BY updated_at DESC LIMIT 1;
            """, (username,))
            row = cursor.fetchone()
            if row:
                return dict(row)

        return None

    # --- User Management ---

    def upsert_user(self, igsid: str, username: str | None = None,
                    is_follower: bool | None = None, active_resource_id: str | None = None) -> dict:
        """Insert or update user profile details and follow state."""
        conn = self._get_connection()
        now = get_utc_now()
        int_follow = 1 if is_follower is True else (0 if is_follower is False else None)

        with conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE igsid = ?;", (igsid,))
            existing = cursor.fetchone()

            if existing:
                up_username = username if username else existing["username"]
                up_follow = int_follow if int_follow is not None else existing["is_follower"]
                up_resource = active_resource_id if active_resource_id else existing["active_resource_id"]
                conn.execute("""
                    UPDATE users 
                    SET username = ?, is_follower = ?, active_resource_id = ?, last_checked_at = ?, updated_at = ?
                    WHERE igsid = ?;
                """, (up_username, up_follow, up_resource, now, now, igsid))
            else:
                conn.execute("""
                    INSERT INTO users (igsid, username, is_follower, active_resource_id, last_checked_at, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?);
                """, (igsid, username, int_follow, active_resource_id, now, now, now))

        return self.get_user(igsid)

    def get_user(self, igsid: str) -> dict | None:
        """Fetch user by IGSID."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE igsid = ?;", (igsid,))
        row = cursor.fetchone()
        return dict(row) if row else None

    # --- Delivery Management ---

    def record_delivery(self, igsid: str, resource_id: str, message_id: str | None = None) -> bool:
        """Record an official unlocked delivery."""
        conn = self._get_connection()
        now = get_utc_now()
        with conn:
            conn.execute("""
                INSERT INTO deliveries (igsid, resource_id, delivered_at, message_id)
                VALUES (?, ?, ?, ?);
            """, (igsid, resource_id, now, message_id))
        return True

    def is_resource_delivered(self, igsid: str, resource_id: str) -> bool:
        """Check if a specific resource was already delivered to an IGSID."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT 1 FROM deliveries 
            WHERE igsid = ? AND resource_id = ?;
        """, (igsid, resource_id))
        return cursor.fetchone() is not None
