"""
Tests for SelfHealingManager — diagnose, heal, escalate paths.
"""

from __future__ import annotations

import sqlite3
from datetime import datetime
from unittest.mock import MagicMock

from age.self_healing import (
    ActionType,
    HealingAction,
    HealthIssue,
    IssueType,
    SelfHealingManager,
    Severity,
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_manager(db_path: str = ":memory:") -> SelfHealingManager:
    """Create a SelfHealingManager backed by an in-memory SQLite database."""
    return SelfHealingManager(
        db_path=db_path,
        failure_rate_threshold=0.5,
        scheduler_queue_threshold=50,
    )


def _make_mock_engine(
    running: bool = True,
    queue_size: int = 0,
    cap_health: dict | None = None,
    caps_registered: int = 2,
    max_concurrent: int = 4,
) -> MagicMock:
    """Create a minimal mock AGEEngine."""
    engine = MagicMock()
    engine.get_status.return_value = {
        "running": running,
        "scheduler": {"queue_size": queue_size},
        "capability_health": cap_health if cap_health is not None else {"cap_a": True},
        "capabilities_registered": caps_registered,
    }
    engine.execution_engine.max_concurrent = max_concurrent
    return engine


def _healthy_status() -> dict:
    return {
        "running": True,
        "scheduler": {"queue_size": 0},
        "capability_health": {"cap_a": True, "cap_b": True},
        "capabilities_registered": 2,
    }


# ---------------------------------------------------------------------------
# Tests: HealthIssue / HealingAction dataclasses
# ---------------------------------------------------------------------------


class TestDataclasses:
    def test_health_issue_defaults(self):
        issue = HealthIssue(
            issue_type=IssueType.STALLED_SCHEDULER,
            severity=Severity.ERROR,
            component="scheduler",
            description="Queue is full.",
        )
        assert issue.issue_type == IssueType.STALLED_SCHEDULER
        assert issue.severity == Severity.ERROR
        assert isinstance(issue.detected_at, datetime)

    def test_healing_action_defaults(self):
        action = HealingAction(
            action_type=ActionType.CLEAR_POLICY_QUEUE,
            target="scheduler",
            success=True,
            message="Cleared 10 items.",
        )
        assert action.success is True
        assert isinstance(action.executed_at, datetime)


# ---------------------------------------------------------------------------
# Tests: diagnose
# ---------------------------------------------------------------------------


class TestDiagnose:
    def test_healthy_engine_returns_no_issues(self):
        mgr = _make_manager()
        issues = mgr.diagnose(_healthy_status())
        assert issues == []

    def test_engine_not_running_is_critical(self):
        mgr = _make_manager()
        status = _healthy_status()
        status["running"] = False
        issues = mgr.diagnose(status)
        types = [i.issue_type for i in issues]
        assert IssueType.ENGINE_NOT_RUNNING in types
        critical = [i for i in issues if i.issue_type == IssueType.ENGINE_NOT_RUNNING]
        assert critical[0].severity == Severity.CRITICAL

    def test_stalled_scheduler_triggers_error(self):
        mgr = _make_manager(db_path=":memory:")
        status = _healthy_status()
        status["scheduler"]["queue_size"] = 999
        issues = mgr.diagnose(status)
        types = [i.issue_type for i in issues]
        assert IssueType.STALLED_SCHEDULER in types

    def test_repeated_failures_above_threshold(self):
        mgr = _make_manager()
        status = _healthy_status()
        # 3/4 capabilities failed → 75% failure rate > 50% threshold
        status["capability_health"] = {
            "a": False, "b": False, "c": False, "d": True,
        }
        issues = mgr.diagnose(status)
        types = [i.issue_type for i in issues]
        assert IssueType.REPEATED_POLICY_FAILURES in types

    def test_failure_rate_below_threshold_not_flagged(self):
        mgr = _make_manager()
        status = _healthy_status()
        # Only 1/4 failed → 25% < 50% threshold
        status["capability_health"] = {
            "a": False, "b": True, "c": True, "d": True,
        }
        issues = mgr.diagnose(status)
        types = [i.issue_type for i in issues]
        assert IssueType.REPEATED_POLICY_FAILURES not in types

    def test_no_capabilities_registered_is_warn(self):
        mgr = _make_manager()
        status = _healthy_status()
        status["capabilities_registered"] = 0
        issues = mgr.diagnose(status)
        types = [i.issue_type for i in issues]
        assert IssueType.NO_CAPABILITIES in types
        warn = [i for i in issues if i.issue_type == IssueType.NO_CAPABILITIES]
        assert warn[0].severity == Severity.WARN

    def test_capability_import_error_in_status(self):
        mgr = _make_manager()
        status = _healthy_status()
        status["capability_import_errors"] = ["ImportError: module 'x' not found"]
        issues = mgr.diagnose(status)
        types = [i.issue_type for i in issues]
        assert IssueType.CAPABILITY_IMPORT_ERROR in types

    def test_issues_sorted_critical_first(self):
        """CRITICAL issues must appear before ERROR and WARN."""
        mgr = _make_manager()
        status = {
            "running": False,          # CRITICAL
            "scheduler": {"queue_size": 999},  # ERROR
            "capability_health": {},
            "capabilities_registered": 0,      # WARN
        }
        issues = mgr.diagnose(status)
        severities = [i.severity for i in issues]
        order = {"CRITICAL": 0, "ERROR": 1, "WARN": 2}
        assert severities == sorted(severities, key=lambda s: order[s.value])


# ---------------------------------------------------------------------------
# Tests: heal
# ---------------------------------------------------------------------------


class TestHeal:
    def test_stalled_scheduler_triggers_clear_queue_action(self):
        mgr = _make_manager()
        engine = _make_mock_engine()
        issue = HealthIssue(
            issue_type=IssueType.STALLED_SCHEDULER,
            severity=Severity.ERROR,
            component="scheduler",
            description="Queue is full.",
        )
        action = mgr.heal(issue, engine)
        assert action.action_type == ActionType.CLEAR_POLICY_QUEUE

    def test_repeated_failures_triggers_restart_capability(self):
        mgr = _make_manager()
        engine = _make_mock_engine()
        issue = HealthIssue(
            issue_type=IssueType.REPEATED_POLICY_FAILURES,
            severity=Severity.ERROR,
            component="execution_engine",
            description="High failure rate.",
            metadata={"failed_capabilities": ["cap_a"], "failure_rate": 0.8},
        )
        action = mgr.heal(issue, engine)
        assert action.action_type == ActionType.RESTART_CAPABILITY

    def test_governor_overload_triggers_reduce_concurrency(self):
        mgr = _make_manager()
        engine = _make_mock_engine()
        issue = HealthIssue(
            issue_type=IssueType.GOVERNOR_OVERLOAD,
            severity=Severity.WARN,
            component="governor",
            description="Backlog is high.",
        )
        action = mgr.heal(issue, engine)
        assert action.action_type == ActionType.REDUCE_CONCURRENCY

    def test_engine_not_running_escalates(self):
        mgr = _make_manager()
        engine = _make_mock_engine()
        issue = HealthIssue(
            issue_type=IssueType.ENGINE_NOT_RUNNING,
            severity=Severity.CRITICAL,
            component="age_engine",
            description="Engine down.",
        )
        action = mgr.heal(issue, engine)
        assert action.action_type == ActionType.ESCALATE_TO_HUMAN

    def test_heal_records_in_history(self):
        mgr = _make_manager()
        engine = _make_mock_engine()
        issue = HealthIssue(
            issue_type=IssueType.STALLED_SCHEDULER,
            severity=Severity.ERROR,
            component="scheduler",
            description="Full.",
        )
        mgr.heal(issue, engine)
        history = mgr.get_healing_history(hours=1)
        assert len(history) == 1
        assert history[0]["action_type"] == ActionType.CLEAR_POLICY_QUEUE.value

    def test_reduce_concurrency_halves_max_concurrent(self):
        mgr = _make_manager()
        engine = _make_mock_engine(max_concurrent=8)
        issue = HealthIssue(
            issue_type=IssueType.GOVERNOR_OVERLOAD,
            severity=Severity.WARN,
            component="governor",
            description="Backlog.",
        )
        mgr.heal(issue, engine)
        # max_concurrent should have been halved
        assert engine.execution_engine.max_concurrent == 4


# ---------------------------------------------------------------------------
# Tests: escalate
# ---------------------------------------------------------------------------


class TestEscalate:
    def test_escalate_writes_to_db(self, tmp_path):
        db_file = str(tmp_path / "escalations.db")
        mgr = SelfHealingManager(db_path=db_file)
        issue = HealthIssue(
            issue_type=IssueType.ENGINE_NOT_RUNNING,
            severity=Severity.CRITICAL,
            component="age_engine",
            description="Engine not started.",
        )
        mgr.escalate(issue)

        # Verify the record was persisted
        with sqlite3.connect(db_file) as conn:
            rows = conn.execute("SELECT * FROM escalations").fetchall()
        assert len(rows) == 1
        row = rows[0]
        assert row[1] == IssueType.ENGINE_NOT_RUNNING.value
        assert row[2] == Severity.CRITICAL.value

    def test_escalate_multiple_records(self, tmp_path):
        db_file = str(tmp_path / "escalations.db")
        mgr = SelfHealingManager(db_path=db_file)
        for i in range(3):
            issue = HealthIssue(
                issue_type=IssueType.ENGINE_NOT_RUNNING,
                severity=Severity.ERROR,
                component=f"component_{i}",
                description=f"Issue {i}",
            )
            mgr.escalate(issue)

        with sqlite3.connect(db_file) as conn:
            count = conn.execute("SELECT COUNT(*) FROM escalations").fetchone()[0]
        assert count == 3


# ---------------------------------------------------------------------------
# Tests: get_healing_history
# ---------------------------------------------------------------------------


class TestGetHealingHistory:
    def test_empty_history_returns_empty_list(self):
        mgr = _make_manager()
        assert mgr.get_healing_history() == []

    def test_history_contains_expected_keys(self):
        mgr = _make_manager()
        engine = _make_mock_engine()
        issue = HealthIssue(
            issue_type=IssueType.STALLED_SCHEDULER,
            severity=Severity.ERROR,
            component="scheduler",
            description="Stalled.",
        )
        mgr.heal(issue, engine)
        history = mgr.get_healing_history(hours=24)
        assert len(history) == 1
        entry = history[0]
        assert "action_type" in entry
        assert "target" in entry
        assert "success" in entry
        assert "message" in entry
        assert "executed_at" in entry
