"""
Notification Capability for AGE

This capability manages event notifications and alerting including:
- Recording alerts to age_alerts.db SQLite table
- Querying recent alert history
- Checking metrics against configurable thresholds
"""

import logging
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path

from ..capability import Capability
from ..models import CapabilityMetadata, ExecutionContext, ExecutionResult

logger = logging.getLogger(__name__)

_VALID_LEVELS = {"INFO", "WARNING", "ERROR", "CRITICAL"}

# Default threshold rules: if metric_key >= threshold_value, fire alert
_DEFAULT_THRESHOLDS: list[dict] = [
    {
        "metric": "cpu_load_percent",
        "operator": ">=",
        "value": 90,
        "level": "CRITICAL",
        "title": "High CPU Load",
        "message_template": "CPU load is {value}% (threshold: {threshold}%)",
    },
    {
        "metric": "cpu_load_percent",
        "operator": ">=",
        "value": 70,
        "level": "WARNING",
        "title": "Elevated CPU Load",
        "message_template": "CPU load is {value}% (threshold: {threshold}%)",
    },
    {
        "metric": "error_count",
        "operator": ">=",
        "value": 1,
        "level": "ERROR",
        "title": "Errors Detected",
        "message_template": "{value} error(s) detected in last cycle",
    },
]


class NotificationCapability(Capability):
    """
    Event notification and alerting capability.

    Handles:
    - Writing alerts to a persistent SQLite store (age_alerts.db)
    - Querying recent alert history
    - Threshold-based alert firing from a metrics dict
    """

    def __init__(self, root_dir: Path) -> None:
        self.root_dir = root_dir
        self.alerts_db = root_dir / "age_alerts.db"
        self._ensure_db()
        logger.info("🔔 NotificationCapability initialized")

    # ------------------------------------------------------------------
    # Capability interface
    # ------------------------------------------------------------------

    def execute(self, context: ExecutionContext) -> ExecutionResult:
        """
        Execute notification task.

        Context parameters:
        - action: 'send_alert' | 'get_history' | 'check_thresholds'
        - level:     alert level string (for send_alert)
        - title:     alert title        (for send_alert)
        - message:   alert message      (for send_alert)
        - policy_id: originating policy (for send_alert, default: context policy name)
        - hours:     history window     (for get_history, default: 24)
        - metrics:   dict               (for check_thresholds)
        """
        try:
            action = context.parameters.get("action", "get_history")
            logger.info(f"🔔 Notification action: {action}")

            if action == "send_alert":
                level = context.parameters.get("level", "INFO")
                title = context.parameters.get("title", "Alert")
                message = context.parameters.get("message", "")
                policy_id = context.parameters.get(
                    "policy_id", context.policy.name
                )
                alert_id = self._send_alert(level, title, message, policy_id)
                return ExecutionResult(
                    success=True,
                    data={
                        "notifications_sent": [
                            {
                                "id": alert_id,
                                "level": level,
                                "title": title,
                            }
                        ]
                    },
                    metrics={"alerts_sent": 1},
                )

            if action == "get_history":
                hours = int(context.parameters.get("hours", 24))
                alerts = self._get_recent_alerts(hours)
                return ExecutionResult(
                    success=True,
                    data={"notifications_sent": [], "history": alerts},
                    metrics={"alert_count": len(alerts)},
                )

            if action == "check_thresholds":
                metrics = context.parameters.get("metrics", {})
                fired = self._check_alert_thresholds(metrics)
                for alert in fired:
                    self._send_alert(
                        alert["level"],
                        alert["title"],
                        alert["message"],
                        context.policy.name,
                    )
                return ExecutionResult(
                    success=True,
                    data={"notifications_sent": fired},
                    metrics={"alerts_sent": len(fired)},
                )

            return ExecutionResult(
                success=False,
                error=f"Unknown action: {action}",
            )

        except Exception as exc:
            logger.error(f"🔔 Notification capability failed: {exc}")
            return ExecutionResult(success=False, error=str(exc))

    def validate(self, config: dict) -> bool:
        """Validate configuration — requires 'root_dir'."""
        return "root_dir" in config

    def get_metadata(self) -> CapabilityMetadata:
        return CapabilityMetadata(
            name="notification_manager",
            version="1.0.0",
            description=(
                "Event notification and alerting: persistent alert storage, "
                "recent history queries, and threshold-based alert firing"
            ),
            dependencies=[],
            author="@Prime",
        )

    def on_load(self) -> None:
        logger.info("🔔 NotificationCapability loaded")

    def on_unload(self) -> None:
        logger.info("🔔 NotificationCapability unloaded")

    def health_check(self) -> bool:
        """Healthy if we can open the alerts DB."""
        try:
            conn = sqlite3.connect(str(self.alerts_db))
            conn.close()
            return True
        except Exception:
            return False

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _ensure_db(self) -> None:
        """Create the alerts table if it doesn't already exist."""
        try:
            conn = sqlite3.connect(str(self.alerts_db))
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS age_alerts (
                    id          INTEGER PRIMARY KEY AUTOINCREMENT,
                    level       TEXT    NOT NULL,
                    title       TEXT    NOT NULL,
                    message     TEXT    NOT NULL DEFAULT '',
                    policy_id   TEXT    NOT NULL DEFAULT '',
                    created_at  TEXT    NOT NULL
                )
                """
            )
            conn.commit()
            conn.close()
        except Exception as exc:
            logger.warning(f"🔔 Could not initialise alerts DB: {exc}")

    def _send_alert(
        self,
        level: str,
        title: str,
        message: str,
        policy_id: str,
    ) -> int:
        """
        Write an alert record to age_alerts.db.

        Args:
            level:     Severity level (INFO / WARNING / ERROR / CRITICAL)
            title:     Short alert title
            message:   Detailed message
            policy_id: Originating policy identifier

        Returns:
            Row id of the newly inserted alert (or -1 on error)
        """
        level = level.upper()
        if level not in _VALID_LEVELS:
            level = "INFO"

        now = datetime.now(tz=timezone.utc).isoformat()

        try:
            conn = sqlite3.connect(str(self.alerts_db))
            cur = conn.execute(
                """
                INSERT INTO age_alerts (level, title, message, policy_id, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (level, title, message, policy_id, now),
            )
            conn.commit()
            row_id: int = cur.lastrowid or -1
            conn.close()
            logger.info(f"🔔 Alert [{level}] recorded: {title}")
            return row_id
        except Exception as exc:
            logger.error(f"🔔 Failed to write alert: {exc}")
            return -1

    def _get_recent_alerts(self, hours: int = 24) -> list[dict]:
        """
        Fetch alerts created in the last *hours* hours.

        Returns:
            List of dicts with keys: id, level, title, message, policy_id, created_at
        """
        cutoff = (
            datetime.now(tz=timezone.utc) - timedelta(hours=hours)
        ).isoformat()

        try:
            conn = sqlite3.connect(str(self.alerts_db))
            conn.row_factory = sqlite3.Row
            cur = conn.execute(
                "SELECT * FROM age_alerts WHERE created_at >= ? ORDER BY created_at DESC",
                (cutoff,),
            )
            rows = cur.fetchall()
            conn.close()
            return [dict(r) for r in rows]
        except Exception as exc:
            logger.error(f"🔔 Failed to read recent alerts: {exc}")
            return []

    def _check_alert_thresholds(self, metrics: dict) -> list[dict]:
        """
        Evaluate *metrics* dict against the built-in threshold rules.

        Args:
            metrics: A dict of metric_key → numeric_value

        Returns:
            List of alert dicts that should be fired (level, title, message)
        """
        fired: list[dict] = []

        for rule in _DEFAULT_THRESHOLDS:
            metric_key = rule["metric"]
            if metric_key not in metrics:
                continue

            actual_value = metrics[metric_key]
            threshold_value = rule["value"]
            operator = rule["operator"]

            triggered = False
            if operator == ">=" and actual_value >= threshold_value:
                triggered = True
            elif operator == ">" and actual_value > threshold_value:
                triggered = True
            elif operator == "<=" and actual_value <= threshold_value:
                triggered = True
            elif operator == "<" and actual_value < threshold_value:
                triggered = True

            if triggered:
                message = rule["message_template"].format(
                    value=actual_value,
                    threshold=threshold_value,
                )
                fired.append(
                    {
                        "level": rule["level"],
                        "title": rule["title"],
                        "message": message,
                        "metric": metric_key,
                        "actual_value": actual_value,
                        "threshold": threshold_value,
                    }
                )
                logger.warning(
                    f"🔔 Threshold breached [{rule['level']}]: {rule['title']}"
                )

        return fired
