"""Content-addressed durable archive for official ComCat includesuperseded views.

ComCat product revisions are stored separately from full event-response
captures, because a product history must not be compared as a full event
historical snapshot. Only exact raw bytes actually retrieved are stored.
"""

from __future__ import annotations

from contextlib import closing
import hashlib
import json
import sqlite3

from rivraq.comcat_revisions import parse_comcat_archive
from rivraq.history import database_path


def _connection() -> sqlite3.Connection:
    path = database_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path, timeout=15)
    db.execute("PRAGMA busy_timeout=15000")
    db.execute("""CREATE TABLE IF NOT EXISTS comcat_product_captures (
        capture_id INTEGER PRIMARY KEY AUTOINCREMENT,
        event_id TEXT NOT NULL,
        source_url TEXT NOT NULL,
        sha256 TEXT NOT NULL,
        raw BLOB NOT NULL,
        captured_at TEXT NOT NULL,
        headers TEXT NOT NULL,
        UNIQUE(event_id, source_url, sha256)
    )""")
    db.execute("CREATE INDEX IF NOT EXISTS comcat_by_event ON comcat_product_captures(event_id,capture_id)")
    return db


def store_comcat(raw: bytes, source_url: str, captured_at: str,
                 headers: dict[str, str] | None = None) -> tuple[dict, bool]:
    report = parse_comcat_archive(raw, source_url, captured_at)
    safe_headers = {key: str(value)[:512] for key, value in (headers or {}).items()
                    if key in {"Date", "ETag", "Last-Modified", "Content-Type", "HTTP-Status", "Retrieval-Method"}}
    with closing(_connection()) as db, db:
        before = db.total_changes
        db.execute("""INSERT OR IGNORE INTO comcat_product_captures
           (event_id,source_url,sha256,raw,captured_at,headers)
           VALUES (?,?,?,?,?,?)""", (
               report["event_id"], source_url, hashlib.sha256(raw).hexdigest(),
               raw, captured_at, json.dumps(safe_headers, sort_keys=True)))
        inserted = db.total_changes > before
        stored = db.execute("""SELECT COUNT(*) FROM comcat_product_captures
           WHERE event_id=?""", (report["event_id"],)).fetchone()[0]
    report["durable_history"] = {"unique_source_responses_saved": stored,
                                 "new_raw_response": inserted,
                                 "complete_historical_event_responses": False,
                                 "http_headers": safe_headers}
    return report, inserted


def load_latest_comcat(event_id: str) -> tuple[bytes, str, str, dict] | None:
    with closing(_connection()) as db:
        row = db.execute("""SELECT raw,source_url,captured_at,headers FROM comcat_product_captures
            WHERE event_id=? ORDER BY capture_id DESC LIMIT 1""", (event_id,)).fetchone()
    if not row:
        return None
    return bytes(row[0]), row[1], row[2], json.loads(row[3])


def index_comcat(limit: int = 40) -> list[dict]:
    with closing(_connection()) as db:
        rows = db.execute("""SELECT event_id,COUNT(*),MAX(captured_at),MAX(capture_id)
          FROM comcat_product_captures GROUP BY event_id ORDER BY MAX(capture_id) DESC LIMIT ?""",
          (max(1,min(limit,100)),)).fetchall()
    return [{"event_id": row[0], "unique_raw_responses": row[1],
             "last_captured_at": row[2]} for row in rows]
