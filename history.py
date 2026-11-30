"""Durable, source-scoped captures of raw evidence (not publisher history).

Only bytes actually fetched or imported are stored.  The database is local to
the user, and neither the database clock nor its hash authenticates USGS.
"""

from __future__ import annotations

from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import sqlite3

from rivraq.science import Snapshot, parse_event, report_for


BASE = Path(__file__).resolve().parent


def database_path() -> Path:
    selected = os.environ.get("RIVRAQ_DATA_DIR")
    root = Path(selected).resolve() if selected else BASE.parent / ".rivraq-private"
    return root / "captures.sqlite3"


def _connect() -> sqlite3.Connection:
    path = database_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path, timeout=15)
    db.execute("PRAGMA busy_timeout=15000")
    db.execute("""CREATE TABLE IF NOT EXISTS captures (
       capture_id INTEGER PRIMARY KEY AUTOINCREMENT,
       event_id TEXT NOT NULL,
       provenance TEXT NOT NULL,
       source_url TEXT NOT NULL,
       sha256 TEXT NOT NULL,
       raw BLOB NOT NULL,
       captured_at TEXT NOT NULL,
       response_headers TEXT NOT NULL,
       UNIQUE(event_id, provenance, source_url, sha256)
    )""")
    db.execute("CREATE INDEX IF NOT EXISTS captures_lookup ON captures(event_id, provenance, source_url, capture_id)")
    return db


def store_snapshot(snapshot: Snapshot, response_headers: dict[str, str] | None = None) -> tuple[dict, bool]:
    """Store once, then compute a bounded UI report from the latest 8 views.

    A different event ID or different acquisition provenance cannot silently
    form the previous/next pair for a revision claim.
    """
    parsed = parse_event(snapshot)
    if snapshot.provenance not in {"official-api", "user-provided"}:
        raise ValueError("Only on-demand captures may enter the durable store")
    safe_headers = {
        key: str(value)[:512] for key, value in (response_headers or {}).items()
        if key in {"Date", "ETag", "Last-Modified", "Content-Type", "HTTP-Status", "Retrieval-Method"}
    }
    with closing(_connect()) as db, db:
        before = db.total_changes
        db.execute("""INSERT OR IGNORE INTO captures
            (event_id, provenance, source_url, sha256, raw, captured_at, response_headers)
            VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (parsed["id"], snapshot.provenance, snapshot.source_url,
             hashlib.sha256(snapshot.raw).hexdigest(), snapshot.raw,
             snapshot.captured_at, json.dumps(safe_headers, sort_keys=True)))
        inserted = db.total_changes > before
        rows = db.execute("""SELECT raw,source_url,captured_at,provenance,response_headers
            FROM captures WHERE event_id=? AND provenance=? AND source_url=?
            ORDER BY capture_id DESC LIMIT 8""",
            (parsed["id"], snapshot.provenance, snapshot.source_url)).fetchall()
        total = db.execute("""SELECT COUNT(*) FROM captures
            WHERE event_id=? AND provenance=? AND source_url=?""",
            (parsed["id"], snapshot.provenance, snapshot.source_url)).fetchone()[0]
    snapshots = [Snapshot(raw=bytes(row[0]), source_url=row[1], captured_at=row[2],
                          provenance=row[3]) for row in reversed(rows)]
    report = report_for(snapshots)
    report["durable_history"] = {
        "stored_unique_captures": total,
        "shown_captures": len(snapshots),
        "retained_after_restart": True,
        "complete_publisher_history": False,
        "last_http_headers": json.loads(rows[0][4]),
    }
    return report, inserted


def load_snapshots(event_id: str, provenance: str, source_url: str | None = None) -> list[Snapshot]:
    with closing(_connect()) as db:
        if source_url is None:
            rows = db.execute("""SELECT raw,source_url,captured_at,provenance
                FROM captures WHERE event_id=? AND provenance=? ORDER BY capture_id DESC LIMIT 8""",
                (event_id, provenance)).fetchall()
        else:
            rows = db.execute("""SELECT raw,source_url,captured_at,provenance
                FROM captures WHERE event_id=? AND provenance=? AND source_url=?
                ORDER BY capture_id DESC LIMIT 8""",
                (event_id, provenance, source_url)).fetchall()
    return [Snapshot(bytes(raw), url, clock, kind) for raw, url, clock, kind in reversed(rows)]


def available_events(limit: int = 50) -> list[dict]:
    """Local index only. No background fetching or fabricated revisions."""
    with closing(_connect()) as db:
        rows = db.execute("""SELECT event_id, provenance, source_url, COUNT(*), MAX(captured_at)
            FROM captures GROUP BY event_id, provenance, source_url
            ORDER BY MAX(capture_id) DESC LIMIT ?""", (limit,)).fetchall()
    return [dict(event_id=e, provenance=p, source_url=u,
                 captured_unique_views=n, latest_capture_utc=t) for e, p, u, n, t in rows]


def history_info(event_id: str, provenance: str, source_url: str) -> dict:
    with closing(_connect()) as db:
        selector = (event_id, provenance, source_url)
        count = db.execute("""SELECT COUNT(*) FROM captures
            WHERE event_id=? AND provenance=? AND source_url=?""", selector).fetchone()[0]
        latest = db.execute("""SELECT response_headers FROM captures
            WHERE event_id=? AND provenance=? AND source_url=?
            ORDER BY capture_id DESC LIMIT 1""", selector).fetchone()
    return {"stored_unique_captures": count,
            "last_http_headers": json.loads(latest[0]) if latest and latest[0] else {},
            "retained_after_restart": True,
            "complete_publisher_history": False}
