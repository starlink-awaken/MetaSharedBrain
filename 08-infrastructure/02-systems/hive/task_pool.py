import sqlite3
import time
from pathlib import Path
from typing import Any


class TaskPool:
    def __init__(self, root_dir: Path):
        self.root_dir = root_dir
        self.db_path = self.root_dir / "07-memory/04-sqlite/task_pool.db"
        self._ensure_table()

    def _ensure_table(self):
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(str(self.db_path)) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY,
                    title TEXT,
                    target TEXT,
                    status TEXT,
                    priority TEXT,
                    created_at REAL,
                    updated_at REAL
                )
            """)
            conn.commit()

    def create_task(self, title: str, target: str, priority: str = "P1") -> int:
        self._ensure_table()
        now = time.time()
        with sqlite3.connect(str(self.db_path)) as conn:
            cursor = conn.execute(
                "INSERT INTO tasks (title, target, status, priority, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)",
                (title, target, "PENDING", priority, now, now)
            )
            task_id = cursor.lastrowid
            conn.commit()
        return task_id

    def update_status(self, task_id: int, status: str):
        self._ensure_table()
        with sqlite3.connect(str(self.db_path)) as conn:
            conn.execute(
                "UPDATE tasks SET status=?, updated_at=? WHERE id=?",
                (status, time.time(), task_id)
            )
            conn.commit()

    def get_active_tasks(self) -> list[dict[str, Any]]:
        self._ensure_table()
        with sqlite3.connect(str(self.db_path)) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute("SELECT * FROM tasks WHERE status != 'COMPLETED'").fetchall()
            return [dict(r) for r in rows]
