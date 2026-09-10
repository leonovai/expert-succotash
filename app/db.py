"""SQLite persistence layer (stdlib sqlite3, sync)."""
from __future__ import annotations

import json
import sqlite3
from collections.abc import Iterator
from pathlib import Path

from fastapi import Request

LOCAL_USER_ID = 1
DEFAULT_DB_PATH = Path(__file__).resolve().parent.parent / "data" / "results.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT NOT NULL UNIQUE,
    email         TEXT UNIQUE,
    password_hash TEXT NOT NULL DEFAULT '',
    created_at    DATETIME DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS sessions (
    id         TEXT PRIMARY KEY,
    user_id    INTEGER NOT NULL REFERENCES users(id),
    expires_at DATETIME NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS results (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id    INTEGER NOT NULL REFERENCES users(id),
    test       TEXT NOT NULL,
    score      REAL NOT NULL,
    details    TEXT NOT NULL DEFAULT '{}',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_results_user_test ON results(user_id, test);
CREATE INDEX IF NOT EXISTS idx_sessions_user     ON sessions(user_id);
"""

SEED_USER_SQL = "INSERT OR IGNORE INTO users (id, username, password_hash) VALUES (?, ?, '')"


def connect(db_path: str | Path) -> sqlite3.Connection:
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA)
    conn.execute(SEED_USER_SQL, (LOCAL_USER_ID, "local"))
    conn.commit()


def save_result(
    conn: sqlite3.Connection,
    test: str,
    score: float,
    details: dict | None = None,
    user_id: int = LOCAL_USER_ID,
) -> int:
    cur = conn.execute(
        "INSERT INTO results (user_id, test, score, details) VALUES (?, ?, ?, ?)",
        (user_id, test, score, json.dumps(details or {})),
    )
    conn.commit()
    return int(cur.lastrowid)


def get_results(
    conn: sqlite3.Connection,
    test: str | None = None,
    user_id: int = LOCAL_USER_ID,
    limit: int = 100,
) -> list[dict]:
    query = "SELECT id, test, score, details, created_at FROM results WHERE user_id = ?"
    params: list = [user_id]
    if test is not None:
        query += " AND test = ?"
        params.append(test)
    query += " ORDER BY created_at DESC, id DESC LIMIT ?"
    params.append(limit)
    rows = conn.execute(query, params).fetchall()
    return [
        {
            "id": r["id"],
            "test": r["test"],
            "score": r["score"],
            "details": json.loads(r["details"] or "{}"),
            "created_at": r["created_at"],
        }
        for r in rows
    ]


def get_db(request: Request) -> Iterator[sqlite3.Connection]:
    conn = connect(request.app.state.db_path)
    try:
        yield conn
    finally:
        conn.close()
