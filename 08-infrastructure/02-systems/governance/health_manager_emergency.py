"""Emergency compact protocol methods for SystemHealthManager.

Extracted to keep health_manager.py under the 800-line limit.
Import this mixin into SystemHealthManager via multiple inheritance.
"""

import gzip
import json
import os
import sqlite3
from datetime import datetime


class EmergencyMixin:
    """Emergency compact protocol and context injection helpers."""

    def should_inject_context(self, current_load: float, relevance_score: float) -> bool:
        level = self.get_degradation_level(current_load)

        if level == 0:
            return relevance_score > 0.5
        elif level == 1:
            return relevance_score > 0.8
        elif level == 2:
            return relevance_score > 0.95
        else:
            return False

    def handle_emergency(self) -> bool:
        """Execute emergency compact protocol when memory exceeds context limit."""
        try:
            timestamp = datetime.now().isoformat()

            if not self._freeze_event_queue():
                return False

            if not self._compress_context():
                return False

            if not self._archive_old_memory():
                return False

            if not self._persist_state(timestamp):
                return False

            self._notify_admin(timestamp)
            return True
        except Exception as e:
            print(f"[HealthManager] Emergency protocol failed: {e}")
            return False

    def _freeze_event_queue(self) -> bool:
        """Freeze pending events to prevent new ingestion."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute(
                    "UPDATE events SET status = 'frozen' WHERE status = 'pending' "
                    "AND git_status = 'pending' AND vector_status = 'pending'"
                )
                conn.commit()
            return True
        except Exception as e:
            print(f"[HealthManager] Failed to freeze queue: {e}")
            return False

    def _compress_context(self) -> bool:
        """Compress context by removing low-relevance entries."""
        try:
            knowledge_base = "07-memory/05-knowledge/events"
            if not os.path.exists(knowledge_base):
                return True

            files = sorted(os.listdir(knowledge_base), reverse=True)
            files_to_remove = files[100:]

            for fname in files_to_remove:
                fpath = os.path.join(knowledge_base, fname)
                if os.path.isfile(fpath):
                    os.remove(fpath)

            return True
        except Exception as e:
            print(f"[HealthManager] Failed to compress context: {e}")
            return False

    def _archive_old_memory(self) -> bool:
        """Archive events older than 30 days."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.execute(
                    "SELECT id, timestamp, type, payload FROM events "
                    "WHERE timestamp < (? - 2592000) AND status = 'synced'",
                    (datetime.now().timestamp(),),
                )
                old_events = cursor.fetchall()

                if not old_events:
                    return True

                archive_file = os.path.join(
                    self.archive_dir,
                    f"archive_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json.gz",
                )

                archive_data = []
                for event_id, ts, event_type, payload_json in old_events:
                    archive_data.append(
                        {
                            "id": event_id,
                            "timestamp": ts,
                            "type": event_type,
                            "payload": json.loads(payload_json),
                        }
                    )

                with gzip.open(archive_file, "wt", encoding="utf-8") as f:
                    json.dump(archive_data, f)

                archived_ids = [ev[0] for ev in old_events]
                placeholders = ",".join("?" * len(archived_ids))
                conn.execute(f"DELETE FROM events WHERE id IN ({placeholders})", archived_ids)
                conn.commit()

            return True
        except Exception as e:
            print(f"[HealthManager] Failed to archive old memory: {e}")
            return False

    def _persist_state(self, timestamp: str) -> bool:
        """Persist system state checkpoint."""
        try:
            checkpoint = {
                "timestamp": timestamp,
                "action": "emergency_compact",
                "status": "completed",
            }

            checkpoint_dir = "07-memory/02-state/checkpoints"
            os.makedirs(checkpoint_dir, exist_ok=True)

            checkpoint_file = os.path.join(
                checkpoint_dir,
                f"checkpoint_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            )

            with open(checkpoint_file, "w", encoding="utf-8") as f:
                json.dump(checkpoint, f, indent=2)

            return True
        except Exception as e:
            print(f"[HealthManager] Failed to persist state: {e}")
            return False

    def _notify_admin(self, timestamp: str) -> None:
        """Log notification for administrator review."""
        try:
            log_entry = {
                "level": "CRITICAL",
                "timestamp": timestamp,
                "message": "Emergency compact protocol executed",
                "actions_taken": [
                    "Froze event queue",
                    "Compressed context",
                    "Archived old memory",
                    "Persisted state checkpoint",
                ],
            }

            admin_log = "07-memory/02-state/admin_log.json"
            logs = []
            if os.path.exists(admin_log):
                with open(admin_log, encoding="utf-8") as f:
                    logs = json.load(f)

            logs.append(log_entry)

            with open(admin_log, "w", encoding="utf-8") as f:
                json.dump(logs, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"[HealthManager] Failed to notify admin: {e}")
