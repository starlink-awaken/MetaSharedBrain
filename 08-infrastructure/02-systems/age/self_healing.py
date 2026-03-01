"""
AGE Self-Healing Manager
Detects failure signatures in the AGE engine and applies automated
recovery actions, escalating to a persistent database when auto-heal fails.
"""

from __future__ import annotations

import logging
import sqlite3
import threading
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from .age_engine import AGEEngine

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Data models
# ---------------------------------------------------------------------------


class Severity(str, Enum):
    """Health issue severity levels."""

    WARN = "WARN"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


class IssueType(str, Enum):
    """Known failure signatures."""

    STALLED_SCHEDULER = "stalled_scheduler"
    REPEATED_POLICY_FAILURES = "repeated_policy_failures"
    CAPABILITY_IMPORT_ERROR = "capability_import_error"
    GOVERNOR_OVERLOAD = "governor_overload"
    NO_CAPABILITIES = "no_capabilities"
    ENGINE_NOT_RUNNING = "engine_not_running"


class ActionType(str, Enum):
    """Healing action types."""

    RESTART_CAPABILITY = "restart_capability"
    CLEAR_POLICY_QUEUE = "clear_policy_queue"
    RELOAD_GOVERNOR = "reload_governor"
    REDUCE_CONCURRENCY = "reduce_concurrency"
    ESCALATE_TO_HUMAN = "escalate_to_human"
    NO_OP = "no_op"


@dataclass
class HealthIssue:
    """A diagnosed health problem in an AGE subsystem."""

    issue_type: IssueType
    severity: Severity
    component: str
    description: str
    detected_at: datetime = field(
        default_factory=lambda: datetime.now(tz=timezone.utc)
    )
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class HealingAction:
    """Record of a healing action applied in response to a HealthIssue."""

    action_type: ActionType
    target: str
    success: bool
    message: str
    executed_at: datetime = field(
        default_factory=lambda: datetime.now(tz=timezone.utc)
    )
    issue_type: IssueType | None = None


# ---------------------------------------------------------------------------
# Thresholds (override in tests via SelfHealingManager constructor)
# ---------------------------------------------------------------------------

DEFAULT_DB_PATH = Path("age_escalations.db")
SCHEDULER_QUEUE_STALL_THRESHOLD = 50   # queue depth that triggers stall warning
FAILURE_RATE_THRESHOLD = 0.5            # >50 % failure rate → REPEATED_POLICY_FAILURES
GOVERNOR_BACKLOG_THRESHOLD = 100        # pending governor decisions
CONCURRENCY_REDUCTION_FACTOR = 0.5     # halve concurrency on overload


# ---------------------------------------------------------------------------
# SelfHealingManager
# ---------------------------------------------------------------------------


class SelfHealingManager:
    """Detect and auto-recover from AGE subsystem failures.

    Parameters
    ----------
    db_path:
        Path to the SQLite escalation database.  Defaults to
        ``age_escalations.db`` in the current working directory.
        Pass ``:memory:`` for in-process testing.
    failure_rate_threshold:
        Minimum policy failure-rate (0–1) that triggers
        ``REPEATED_POLICY_FAILURES`` diagnosis.
    scheduler_queue_threshold:
        Queue depth at which the scheduler is considered stalled.
    """

    def __init__(
        self,
        db_path: Path | str = DEFAULT_DB_PATH,
        failure_rate_threshold: float = FAILURE_RATE_THRESHOLD,
        scheduler_queue_threshold: int = SCHEDULER_QUEUE_STALL_THRESHOLD,
    ) -> None:
        self.db_path = Path(db_path) if db_path != ":memory:" else Path(":memory:")
        self._db_path_str = str(db_path)
        self.failure_rate_threshold = failure_rate_threshold
        self.scheduler_queue_threshold = scheduler_queue_threshold
        self._lock = threading.Lock()
        self._healing_history: list[HealingAction] = []
        # For :memory: databases we keep one connection alive so the schema
        # is not discarded between calls.  File-based DBs create a new
        # connection per operation (safe for concurrent access).
        self._conn: sqlite3.Connection | None = (
            sqlite3.connect(self._db_path_str, check_same_thread=False)
            if self._db_path_str == ":memory:"
            else None
        )
        self._ensure_db()

    # ------------------------------------------------------------------
    # Core public API
    # ------------------------------------------------------------------

    def diagnose(self, engine_status: dict[str, Any]) -> list[HealthIssue]:
        """Scan *engine_status* for known failure signatures.

        Parameters
        ----------
        engine_status:
            The dict returned by ``AGEEngine.get_status()``.

        Returns
        -------
        list[HealthIssue]
            Zero or more diagnosed issues, ordered by severity (CRITICAL first).
        """
        issues: list[HealthIssue] = []

        # 1. Engine not running
        if not engine_status.get("running", True):
            issues.append(
                HealthIssue(
                    issue_type=IssueType.ENGINE_NOT_RUNNING,
                    severity=Severity.CRITICAL,
                    component="age_engine",
                    description="AGE Engine is not running.",
                )
            )

        # 2. Stalled scheduler
        scheduler = engine_status.get("scheduler", {})
        queue_size = scheduler.get("queue_size", 0)
        if queue_size >= self.scheduler_queue_threshold:
            issues.append(
                HealthIssue(
                    issue_type=IssueType.STALLED_SCHEDULER,
                    severity=Severity.ERROR,
                    component="scheduler",
                    description=(
                        f"Scheduler queue depth {queue_size} exceeds "
                        f"threshold {self.scheduler_queue_threshold}."
                    ),
                    metadata={"queue_size": queue_size},
                )
            )

        # 3. Repeated policy failures
        cap_health = engine_status.get("capability_health", {})
        if cap_health:
            failed = [k for k, v in cap_health.items() if v is False]
            rate = len(failed) / len(cap_health)
            if rate >= self.failure_rate_threshold:
                issues.append(
                    HealthIssue(
                        issue_type=IssueType.REPEATED_POLICY_FAILURES,
                        severity=Severity.ERROR,
                        component="execution_engine",
                        description=(
                            f"Capability failure rate {rate:.0%} exceeds "
                            f"threshold {self.failure_rate_threshold:.0%}. "
                            f"Failed: {failed}"
                        ),
                        metadata={"failed_capabilities": failed, "failure_rate": rate},
                    )
                )

        # 4. No capabilities registered
        caps_registered = engine_status.get("capabilities_registered", -1)
        if caps_registered == 0:
            issues.append(
                HealthIssue(
                    issue_type=IssueType.NO_CAPABILITIES,
                    severity=Severity.WARN,
                    component="capability_manager",
                    description="No capabilities are registered with the engine.",
                )
            )

        # 5. Governor overload (custom status key)
        gov_backlog = engine_status.get("governor_backlog", 0)
        if gov_backlog >= GOVERNOR_BACKLOG_THRESHOLD:
            issues.append(
                HealthIssue(
                    issue_type=IssueType.GOVERNOR_OVERLOAD,
                    severity=Severity.WARN,
                    component="governor",
                    description=(
                        f"Governor evaluation backlog {gov_backlog} is high."
                    ),
                    metadata={"backlog": gov_backlog},
                )
            )

        # 6. Capability import errors (errors key in capability_health)
        import_errors = engine_status.get("capability_import_errors", [])
        for err in import_errors:
            issues.append(
                HealthIssue(
                    issue_type=IssueType.CAPABILITY_IMPORT_ERROR,
                    severity=Severity.ERROR,
                    component="capability_manager",
                    description=f"Capability import error: {err}",
                    metadata={"error": err},
                )
            )

        # Sort: CRITICAL → ERROR → WARN
        _order = {Severity.CRITICAL: 0, Severity.ERROR: 1, Severity.WARN: 2}
        issues.sort(key=lambda i: _order[i.severity])

        return issues

    def heal(self, issue: HealthIssue, engine: AGEEngine) -> HealingAction:
        """Apply the most appropriate healing action for *issue*.

        The healing strategy mapping is:

        * ``ENGINE_NOT_RUNNING`` → escalate to human (can't self-restart).
        * ``STALLED_SCHEDULER`` → clear policy queue.
        * ``REPEATED_POLICY_FAILURES`` → restart affected capabilities.
        * ``NO_CAPABILITIES`` → escalate to human.
        * ``GOVERNOR_OVERLOAD`` → reduce concurrency.
        * ``CAPABILITY_IMPORT_ERROR`` → escalate to human.

        The resulting :class:`HealingAction` is recorded in the in-memory
        history and returned to the caller.
        """
        action = self._apply_healing(issue, engine)
        with self._lock:
            self._healing_history.append(action)
        logger.info(
            "Healing action %s for %s: success=%s — %s",
            action.action_type.value,
            issue.issue_type.value,
            action.success,
            action.message,
        )
        return action

    def escalate(self, issue: HealthIssue) -> None:
        """Write an escalation record to the SQLite escalation database.

        Called automatically when ``heal()`` determines that human
        intervention is required, but can also be called directly.
        """
        self._db_execute(
            """
            INSERT INTO escalations
                (issue_type, severity, component, description, detected_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                issue.issue_type.value,
                issue.severity.value,
                issue.component,
                issue.description,
                issue.detected_at.isoformat(),
            ),
        )
        logger.warning(
            "Escalation recorded for %s (%s): %s",
            issue.issue_type.value,
            issue.severity.value,
            issue.description,
        )

    def get_healing_history(self, hours: int = 24) -> list[dict[str, Any]]:
        """Return healing actions executed in the last *hours* hours.

        Parameters
        ----------
        hours:
            Look-back window in hours.  Defaults to 24.

        Returns
        -------
        list[dict]
            Each dict represents one :class:`HealingAction`.
        """
        cutoff = datetime.now(tz=timezone.utc).timestamp() - hours * 3600
        with self._lock:
            recent = [
                a
                for a in self._healing_history
                if a.executed_at.timestamp() >= cutoff
            ]
        return [
            {
                "action_type": a.action_type.value,
                "target": a.target,
                "success": a.success,
                "message": a.message,
                "executed_at": a.executed_at.isoformat(),
                "issue_type": a.issue_type.value if a.issue_type else None,
            }
            for a in recent
        ]

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _apply_healing(
        self, issue: HealthIssue, engine: AGEEngine
    ) -> HealingAction:
        """Dispatch to the correct healing strategy."""
        itype = issue.issue_type

        if itype == IssueType.STALLED_SCHEDULER:
            return self._clear_policy_queue(issue, engine)

        if itype == IssueType.REPEATED_POLICY_FAILURES:
            return self._restart_failed_capabilities(issue, engine)

        if itype == IssueType.GOVERNOR_OVERLOAD:
            return self._reduce_concurrency(issue, engine)

        # All other issues (ENGINE_NOT_RUNNING, NO_CAPABILITIES,
        # CAPABILITY_IMPORT_ERROR) require human intervention.
        self.escalate(issue)
        return HealingAction(
            action_type=ActionType.ESCALATE_TO_HUMAN,
            target=issue.component,
            success=True,
            message=(
                f"Issue {itype.value} cannot be auto-healed; "
                "escalation record written."
            ),
            issue_type=itype,
        )

    def _clear_policy_queue(
        self, issue: HealthIssue, engine: AGEEngine
    ) -> HealingAction:
        """Drain the scheduler queue to unblock execution."""
        try:
            scheduler = getattr(engine, "scheduler", None)
            if scheduler and hasattr(scheduler, "_queue"):
                with getattr(scheduler, "_lock", threading.Lock()):
                    cleared = len(getattr(scheduler._queue, "_queue", []))
                    # Clear the underlying priority queue list
                    if hasattr(scheduler._queue, "_queue"):
                        scheduler._queue._queue.clear()
                    elif hasattr(scheduler, "_queue"):
                        # Scheduler directly has _queue list
                        try:
                            scheduler._queue.clear()
                        except AttributeError:
                            pass
            else:
                cleared = 0

            return HealingAction(
                action_type=ActionType.CLEAR_POLICY_QUEUE,
                target="scheduler",
                success=True,
                message=f"Scheduler queue cleared ({cleared} items removed).",
                issue_type=issue.issue_type,
            )
        except Exception as exc:  # noqa: BLE001
            self.escalate(issue)
            return HealingAction(
                action_type=ActionType.CLEAR_POLICY_QUEUE,
                target="scheduler",
                success=False,
                message=f"Failed to clear scheduler queue: {exc}",
                issue_type=issue.issue_type,
            )

    def _restart_failed_capabilities(
        self, issue: HealthIssue, engine: AGEEngine
    ) -> HealingAction:
        """Attempt to reload capabilities that reported failures."""
        failed: list[str] = issue.metadata.get("failed_capabilities", [])
        restarted: list[str] = []
        cap_manager = getattr(engine, "capability_manager", None)

        for cap_name in failed:
            try:
                if cap_manager and hasattr(cap_manager, "reload"):
                    cap_manager.reload(cap_name)
                    restarted.append(cap_name)
            except Exception as exc:  # noqa: BLE001
                logger.warning("Could not restart capability %r: %s", cap_name, exc)

        success = len(restarted) == len(failed) or not failed
        msg = (
            f"Restarted {len(restarted)}/{len(failed)} capabilities: {restarted}"
        )
        return HealingAction(
            action_type=ActionType.RESTART_CAPABILITY,
            target=",".join(failed) if failed else "none",
            success=success,
            message=msg,
            issue_type=issue.issue_type,
        )

    def _reduce_concurrency(
        self, issue: HealthIssue, engine: AGEEngine
    ) -> HealingAction:
        """Halve the maximum concurrency in the execution engine."""
        exec_engine = getattr(engine, "execution_engine", None)
        if exec_engine and hasattr(exec_engine, "max_concurrent"):
            old = exec_engine.max_concurrent
            new_val = max(1, int(old * CONCURRENCY_REDUCTION_FACTOR))
            exec_engine.max_concurrent = new_val
            return HealingAction(
                action_type=ActionType.REDUCE_CONCURRENCY,
                target="execution_engine",
                success=True,
                message=(
                    f"Reduced max_concurrent from {old} to {new_val}."
                ),
                issue_type=issue.issue_type,
            )

        return HealingAction(
            action_type=ActionType.REDUCE_CONCURRENCY,
            target="execution_engine",
            success=False,
            message="execution_engine does not expose max_concurrent attribute.",
            issue_type=issue.issue_type,
        )

    def _ensure_db(self) -> None:
        """Create the escalation table if it does not exist."""
        self._db_execute(
            """
            CREATE TABLE IF NOT EXISTS escalations (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                issue_type  TEXT NOT NULL,
                severity    TEXT NOT NULL,
                component   TEXT NOT NULL,
                description TEXT NOT NULL,
                detected_at TEXT NOT NULL
            )
            """
        )

    def _db_execute(self, sql: str, params: tuple = ()) -> None:
        """Execute *sql* using the persistent connection (in-memory) or a
        fresh connection (file-based)."""
        if self._conn is not None:
            # In-memory: reuse the single persistent connection
            self._conn.execute(sql, params)
            self._conn.commit()
        else:
            with sqlite3.connect(self._db_path_str) as conn:
                conn.execute(sql, params)
                conn.commit()
