"""
AGE Monitoring and Feedback Collection.

Provides two complementary facilities:

1. :class:`AGEMonitor` — non-invasive metrics collection from a live
   :class:`~age.age_engine.AGEEngine` instance.

2. :class:`FeedbackCollector` — SQLite-backed store for operator/user
   feedback on individual policy executions.
"""

from __future__ import annotations

import logging
import sqlite3
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from .age_engine import AGEEngine

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# AGEMonitor
# ---------------------------------------------------------------------------


class AGEMonitor:
    """Non-invasive runtime metrics collector for a live AGEEngine.

    All collection is read-only; the monitor never mutates engine state.

    Parameters
    ----------
    engine:
        Optional engine to bind at construction time.  If *None* the
        engine must be passed explicitly to :meth:`collect_metrics`.
    """

    def __init__(self, engine: AGEEngine | None = None) -> None:
        self._engine = engine
        self._start_time: float = time.monotonic()
        self._collection_count: int = 0

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def collect_metrics(
        self,
        engine: AGEEngine | None = None,
    ) -> dict[str, Any]:
        """Gather a comprehensive snapshot of engine health and activity.

        Parameters
        ----------
        engine:
            Engine to inspect.  Falls back to the instance-level engine
            if not supplied.

        Returns
        -------
        dict
            Flat metrics dictionary with the following guaranteed keys:

            * ``uptime_seconds`` — seconds since this monitor was created
            * ``total_policies_run`` — cumulative completed executions seen
            * ``violations_found`` — cumulative rejected/blocked governor decisions
            * ``learning_cycles`` — MAPE-K cycles completed (if loop attached)
            * ``avg_execution_time_ms`` — rolling average across all completed runs
            * ``policies_loaded`` — count of loaded policies
            * ``capabilities_registered`` — count of registered capabilities
            * ``queue_depth`` — current scheduler queue depth
            * ``running_executions`` — currently active executions
            * ``engine_running`` — bool: is the engine alive
            * ``collected_at`` — ISO-8601 UTC timestamp

        Raises
        ------
        ValueError
            If no engine is available (neither bound nor passed).
        """
        target = engine or self._engine
        if target is None:
            raise ValueError(
                "No engine provided.  Pass one to collect_metrics() or bind "
                "at AGEMonitor construction time."
            )

        self._collection_count += 1
        now = datetime.now(tz=timezone.utc)
        uptime = time.monotonic() - self._start_time

        # Scheduler status
        scheduler_status = target.scheduler.get_status()
        queue_depth: int = scheduler_status.get("queue_size", 0)
        running_count: int = scheduler_status.get("running_count", 0)

        # Completed executions from scheduler history
        completed: list[Any] = getattr(target.scheduler, "completed", [])
        total_run = len(completed)

        # Violations: executions that resulted in failure
        violations = sum(
            1
            for ex in completed
            if ex.result is not None and not ex.result.success
        )

        # Average execution time
        durations_ms: list[float] = []
        for ex in completed:
            if ex.started_at and ex.completed_at:
                ms = (ex.completed_at - ex.started_at).total_seconds() * 1_000
                durations_ms.append(ms)
        avg_ms = (sum(durations_ms) / len(durations_ms)) if durations_ms else 0.0

        # MAPE-K cycles — available when the loop is wired in
        mapek_loop = getattr(target, "_mapek_loop", None)
        learning_cycles: int = (
            mapek_loop._cycle_count if mapek_loop is not None else 0
        )

        policies_loaded = len(target.policy_engine.get_all_policies())
        caps_registered = len(target.capability_manager.capabilities)

        metrics: dict[str, Any] = {
            "uptime_seconds": round(uptime, 2),
            "total_policies_run": total_run,
            "violations_found": violations,
            "learning_cycles": learning_cycles,
            "avg_execution_time_ms": round(avg_ms, 2),
            "policies_loaded": policies_loaded,
            "capabilities_registered": caps_registered,
            "queue_depth": queue_depth,
            "running_executions": running_count,
            "engine_running": target._running,
            "collected_at": now.isoformat(),
        }

        logger.debug(
            "AGEMonitor collected metrics (collection #%d): %r",
            self._collection_count,
            metrics,
        )
        return metrics

    def reset_timer(self) -> None:
        """Reset the uptime clock (e.g. after a controlled engine restart)."""
        self._start_time = time.monotonic()

    @property
    def collection_count(self) -> int:
        """Number of times :meth:`collect_metrics` has been called."""
        return self._collection_count


# ---------------------------------------------------------------------------
# FeedbackCollector
# ---------------------------------------------------------------------------

#: Default path for the feedback SQLite database.
DEFAULT_DB_PATH: str = "age_feedback.db"

#: Valid rating range (inclusive).
RATING_MIN: int = 1
RATING_MAX: int = 5


class FeedbackCollector:
    """SQLite-backed store for operator/user feedback on policy executions.

    Parameters
    ----------
    db_path:
        Filesystem path to the SQLite database.  Created on first use.
    """

    def __init__(self, db_path: str = DEFAULT_DB_PATH) -> None:
        self.db_path = db_path
        self._ensure_schema()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def record_feedback(
        self,
        policy_id: str,
        rating: int,
        comment: str = "",
    ) -> int:
        """Persist a single feedback record.

        Parameters
        ----------
        policy_id:
            Identifier of the policy being rated (must be non-empty).
        rating:
            Integer quality rating in the range [1, 5].
        comment:
            Optional free-text comment from the operator or user.

        Returns
        -------
        int
            The auto-assigned row ID of the newly inserted record.

        Raises
        ------
        ValueError
            If *policy_id* is empty or *rating* is outside [1, 5].
        """
        if not policy_id or not policy_id.strip():
            raise ValueError("policy_id must be a non-empty string")
        if not (RATING_MIN <= rating <= RATING_MAX):
            raise ValueError(
                f"rating must be in [{RATING_MIN}, {RATING_MAX}], got {rating}"
            )

        recorded_at = datetime.now(tz=timezone.utc).isoformat()

        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                """
                INSERT INTO feedback
                    (policy_id, rating, comment, recorded_at)
                VALUES
                    (?, ?, ?, ?)
                """,
                (policy_id.strip(), rating, comment, recorded_at),
            )
            conn.commit()
            row_id: int = cursor.lastrowid  # type: ignore[assignment]

        logger.info(
            "Feedback recorded: policy=%r rating=%d row_id=%d",
            policy_id,
            rating,
            row_id,
        )
        return row_id

    def get_feedback(self, policy_id: str) -> list[dict[str, Any]]:
        """Retrieve all feedback records for *policy_id*.

        Parameters
        ----------
        policy_id:
            Policy identifier to query.

        Returns
        -------
        list[dict]
            List of feedback records ordered by ``recorded_at`` ascending.
        """
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                "SELECT * FROM feedback WHERE policy_id = ? ORDER BY recorded_at ASC",
                (policy_id.strip(),),
            ).fetchall()

        return [dict(row) for row in rows]

    def get_average_rating(self, policy_id: str) -> float | None:
        """Return the average rating for *policy_id*, or *None* if no records."""
        with sqlite3.connect(self.db_path) as conn:
            row = conn.execute(
                "SELECT AVG(rating) FROM feedback WHERE policy_id = ?",
                (policy_id.strip(),),
            ).fetchone()

        avg = row[0] if row else None
        return round(avg, 2) if avg is not None else None

    def summary(self) -> dict[str, Any]:
        """Return an aggregate summary across all stored feedback.

        Returns
        -------
        dict
            Keys: ``total_records``, ``unique_policies``,
            ``overall_avg_rating``, ``rating_distribution``.
        """
        with sqlite3.connect(self.db_path) as conn:
            total: int = conn.execute("SELECT COUNT(*) FROM feedback").fetchone()[0]
            unique: int = conn.execute(
                "SELECT COUNT(DISTINCT policy_id) FROM feedback"
            ).fetchone()[0]
            avg_row = conn.execute("SELECT AVG(rating) FROM feedback").fetchone()
            avg_rating = round(avg_row[0], 2) if avg_row[0] is not None else None

            dist_rows = conn.execute(
                "SELECT rating, COUNT(*) FROM feedback GROUP BY rating ORDER BY rating"
            ).fetchall()

        return {
            "total_records": total,
            "unique_policies": unique,
            "overall_avg_rating": avg_rating,
            "rating_distribution": {str(r): c for r, c in dist_rows},
        }

    def delete_feedback(self, policy_id: str) -> int:
        """Delete all feedback records for *policy_id*.

        Returns
        -------
        int
            Number of rows deleted.
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                "DELETE FROM feedback WHERE policy_id = ?",
                (policy_id.strip(),),
            )
            conn.commit()
            return cursor.rowcount

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _ensure_schema(self) -> None:
        """Create the feedback table if it does not already exist."""
        # Ensure parent directory exists
        parent = Path(self.db_path).parent
        if str(parent) != ".":
            parent.mkdir(parents=True, exist_ok=True)

        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS feedback (
                    id          INTEGER PRIMARY KEY AUTOINCREMENT,
                    policy_id   TEXT    NOT NULL,
                    rating      INTEGER NOT NULL CHECK (rating BETWEEN 1 AND 5),
                    comment     TEXT    DEFAULT '',
                    recorded_at TEXT    NOT NULL
                )
                """
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_feedback_policy_id ON feedback(policy_id)"
            )
            conn.commit()
