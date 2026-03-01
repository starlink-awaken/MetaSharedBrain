import json
import os
import sqlite3
import time
from typing import Any


class MemoryFreezer:
    """
    RFC-007 Implementation: Memory Tiering (L4).
    Offloads and compresses historical events to maintain SQLite performance.
    """

    def __init__(self, db_path: str = "07-memory/02-state/event_log.db"):
        self.db_path = db_path
        self.cold_storage_dir = "07-memory/02-state/cold_storage/"
        os.makedirs(self.cold_storage_dir, exist_ok=True)

    def freeze_inactive_events(self, threshold_days: int = 7) -> int:
        """
        Moves events older than threshold to compressed JSON archives.
        """
        cutoff = time.time() - (threshold_days * 86400)

        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            # Select events to freeze
            cursor.execute("SELECT * FROM events WHERE timestamp < ?", (cutoff,))
            rows = cursor.fetchall()

            if not rows:
                return 0

            # Archive to file
            archive_id = f"archive_{int(time.time())}.json"
            archive_path = os.path.join(self.cold_storage_dir, archive_id)

            with open(archive_path, "w") as f:
                json.dump(rows, f)

            # Delete from hot storage
            cursor.execute("DELETE FROM events WHERE timestamp < ?", (cutoff,))
            conn.commit()

            print(f"❄️ [Freezer] Froze {len(rows)} events to {archive_id}")
            return len(rows)

    def get_stats(self) -> dict[str, Any]:
        """Returns storage metrics."""
        with sqlite3.connect(self.db_path) as conn:
            count = conn.execute("SELECT count(*) FROM events").fetchone()[0]
        return {"hot_events": count, "cold_archives": len(os.listdir(self.cold_storage_dir))}
