import json
import os
import sqlite3
import time
import uuid
from typing import Any


class EventLogManager:
    def __init__(self, db_path: str = "07-memory/02-state/event_log.db"):
        self.db_path = db_path
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS events (
                    id TEXT PRIMARY KEY,
                    timestamp REAL,
                    type TEXT,
                    payload TEXT,
                    status TEXT,
                    git_status TEXT,
                    vector_status TEXT
                )
            """)
            conn.commit()

    def append_event(self, event_type: str, payload: dict[str, Any]) -> str:
        event_id = str(uuid.uuid4())
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT INTO events (id, timestamp, type, payload, status, git_status, vector_status) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (
                    event_id,
                    time.time(),
                    event_type,
                    json.dumps(payload, ensure_ascii=False),
                    "pending",
                    "pending",
                    "pending",
                ),
            )
            conn.commit()
        return event_id

    def update_event_status(self, event_id: str, backend: str, status: str):
        col = "git_status" if backend == "git" else "vector_status"
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(f"UPDATE events SET {col} = ? WHERE id = ?", (status, event_id))

            cursor = conn.execute(
                "SELECT git_status, vector_status FROM events WHERE id = ?", (event_id,)
            )
            row = cursor.fetchone()
            if row and row[0] == "synced" and row[1] == "synced":
                conn.execute("UPDATE events SET status = 'synced' WHERE id = ?", (event_id,))
            conn.commit()

    def get_pending_events(self, backend: str) -> list[dict[str, Any]]:
        col = "git_status" if backend == "git" else "vector_status"
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                f"SELECT id, timestamp, type, payload, git_status, vector_status FROM events WHERE {col} = 'pending'"
            )
            events = []
            for row in cursor:
                events.append(
                    {
                        "id": row[0],
                        "timestamp": row[1],
                        "type": row[2],
                        "payload": json.loads(row[3]),
                        "backends": {"git": row[4], "vector": row[5]},
                    }
                )
            return events

    def read_all_events(self) -> list[dict[str, Any]]:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                "SELECT id, timestamp, type, payload, status, git_status, vector_status FROM events"
            )
            events = []
            for row in cursor:
                events.append(
                    {
                        "id": row[0],
                        "timestamp": row[1],
                        "type": row[2],
                        "payload": json.loads(row[3]),
                        "status": row[4],
                        "backends": {"git": row[5], "vector": row[6]},
                    }
                )
            return events


if __name__ == "__main__":
    logger = EventLogManager()
    eid = logger.append_event("evolution_start", {"goal": "Reach maturity 90+"})
    print(f"Added SQLite event: {eid}")
    logger.update_event_status(eid, "git", "synced")
    logger.update_event_status(eid, "vector", "synced")
    print("Maturity event synced.")
