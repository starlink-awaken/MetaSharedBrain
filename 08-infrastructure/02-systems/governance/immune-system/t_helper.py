import json
import sqlite3
from typing import Any

from event_log import EventLogManager


class THelper:
    """
    Cognitive Agent: Correlates Danger Signals with Event Lineage
    to identify the root cause (Intent/RFC).
    """

    def __init__(self, db_path: str = "07-memory/02-state/event_log.db"):
        self.db_path = db_path
        self.event_log = EventLogManager()

    def triage_danger_signal(self, signal_event_id: str) -> dict[str, Any]:
        """Traces the lineage of a danger signal to find the parent intent."""
        signal = self._get_event(signal_event_id)
        if not signal:
            return {"status": "error", "reason": "signal_not_found"}

        # Recursive lookup of causality
        root_cause = self._find_root_intent(signal.get("causality_id"))

        triage_report = {
            "signal_id": signal_event_id,
            "danger_type": signal["payload"].get("type"),
            "root_intent": root_cause,
            "timestamp": signal["timestamp"],
            "action_required": True if root_cause != "system_immunity" else False,
        }

        # Log Triage Result
        self.event_log.append_event(
            event_type="triage_report",
            payload=triage_report,
            intent_id="system_immunity",
            causality_id=signal_event_id,
        )

        return triage_report

    def _find_root_intent(self, causality_id: str) -> str:
        """Trace back lineage hash to find the first non-system intent."""
        # Simple implementation: find the event that triggered this causality
        # In a real DIS, this would be a graph traversal of the event log.
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                "SELECT intent_id FROM events WHERE causality_id = ? AND intent_id != 'system_immunity' LIMIT 1",
                (causality_id,),
            )
            row = cursor.fetchone()
            return row[0] if row else "unknown_intent"

    def _get_event(self, event_id: str) -> dict[str, Any] | None:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute("SELECT * FROM events WHERE id = ?", (event_id,))
            row = cursor.fetchone()
            if row:
                data = dict(row)
                data["payload"] = json.loads(data["payload"])
                return data
            return None
