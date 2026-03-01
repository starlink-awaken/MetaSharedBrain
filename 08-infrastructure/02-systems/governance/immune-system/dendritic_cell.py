import time
from typing import Any

from event_log import EventLogManager


class DendriticCell:
    """
    Sensing Agent: Detects 'Danger Signals' from health metrics
    and injects them into the Event Log for T-Helper triage.
    """

    def __init__(self):
        self.event_log = EventLogManager()
        self.thresholds = {"disk_pressure": 0.9, "event_backlog": 0.5, "governance_violation": 1.0}

    def process_health_report(self, report: dict[str, Any]):
        """Analyzes health metrics and generates danger signals."""
        metrics = report.get("metrics", {})
        danger_signals = []

        # Disk Pressure
        if metrics.get("db_size_ratio", 0) > self.thresholds["disk_pressure"]:
            danger_signals.append(
                {
                    "type": "disk_pressure",
                    "level": "CRITICAL",
                    "value": metrics["db_size_ratio"],
                    "source": "L4_Infrastructure",
                }
            )

        # Event Backlog
        if metrics.get("pending_ratio", 0) > self.thresholds["event_backlog"]:
            danger_signals.append(
                {
                    "type": "event_backlog",
                    "level": "WARNING",
                    "value": metrics["pending_ratio"],
                    "source": "L4_Memory",
                }
            )

        for signal in danger_signals:
            self._emit_signal(signal)

    def _emit_signal(self, signal: dict[str, Any]):
        """Injects danger signal into Event Log with high priority."""
        self.event_log.append_event(
            event_type="danger_signal",
            payload=signal,
            intent_id="system_immunity",
            causality_id=f"DC_SIG_{int(time.time())}",
        )
