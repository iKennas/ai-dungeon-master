"""SQLite-backed world state for a text RPG session."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any


class WorldStore:
    """Persists party location, inventory, and turn log per session."""

    def __init__(self, path: str | Path = ":memory:") -> None:
        self.path = str(path)
        self._conn = sqlite3.connect(self.path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._init_schema()

    def _init_schema(self) -> None:
        self._conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS sessions (
                id TEXT PRIMARY KEY,
                player_name TEXT NOT NULL,
                location TEXT NOT NULL DEFAULT 'tavern',
                hp INTEGER NOT NULL DEFAULT 20,
                inventory TEXT NOT NULL DEFAULT '[]',
                created_at REAL NOT NULL DEFAULT (strftime('%s','now'))
            );
            CREATE TABLE IF NOT EXISTS turns (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                player_input TEXT NOT NULL,
                dm_response TEXT NOT NULL,
                created_at REAL NOT NULL DEFAULT (strftime('%s','now')),
                FOREIGN KEY(session_id) REFERENCES sessions(id)
            );
            """
        )
        self._conn.commit()

    def create_session(self, session_id: str, player_name: str) -> dict[str, Any]:
        self._conn.execute(
            "INSERT INTO sessions (id, player_name) VALUES (?, ?)",
            (session_id, player_name),
        )
        self._conn.commit()
        return self.get_session(session_id)

    def get_session(self, session_id: str) -> dict[str, Any]:
        row = self._conn.execute(
            "SELECT * FROM sessions WHERE id = ?", (session_id,)
        ).fetchone()
        if row is None:
            raise KeyError(f"unknown session {session_id!r}")
        data = dict(row)
        data["inventory"] = json.loads(data["inventory"])
        return data

    def update_session(
        self,
        session_id: str,
        *,
        location: str | None = None,
        hp: int | None = None,
        inventory: list[str] | None = None,
    ) -> dict[str, Any]:
        session = self.get_session(session_id)
        if location is not None:
            session["location"] = location
        if hp is not None:
            session["hp"] = hp
        if inventory is not None:
            session["inventory"] = inventory
        self._conn.execute(
            """
            UPDATE sessions
            SET location = ?, hp = ?, inventory = ?
            WHERE id = ?
            """,
            (
                session["location"],
                session["hp"],
                json.dumps(session["inventory"]),
                session_id,
            ),
        )
        self._conn.commit()
        return session

    def log_turn(self, session_id: str, player_input: str, dm_response: str) -> None:
        self._conn.execute(
            "INSERT INTO turns (session_id, player_input, dm_response) VALUES (?, ?, ?)",
            (session_id, player_input, dm_response),
        )
        self._conn.commit()

    def history(self, session_id: str) -> list[dict[str, Any]]:
        rows = self._conn.execute(
            "SELECT player_input, dm_response FROM turns WHERE session_id = ? ORDER BY id",
            (session_id,),
        ).fetchall()
        return [dict(r) for r in rows]

    def close(self) -> None:
        self._conn.close()
