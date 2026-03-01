"""
Tests for the MAPE-K autonomic loop and monitoring/feedback infrastructure.

Coverage
--------
* :class:`~age.mapek.MAPEKLoop` — monitor, analyze, plan, execute, run_cycle
* :class:`~age.monitoring.AGEMonitor` — collect_metrics
* :class:`~age.monitoring.FeedbackCollector` — record_feedback, query, summary
"""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any
from unittest.mock import patch

import pytest
import yaml
from age.age_engine import AGEEngine
from age.capability import Capability
from age.mapek import (
    FAILURE_RATE_THRESHOLD,
    LOW_UTILISATION_THRESHOLD,
    SLOW_EXECUTION_THRESHOLD_MS,
    MAPEKLoop,
)
from age.models import (
    CapabilityMetadata,
    ExecutionContext,
    ExecutionResult,
)
from age.monitoring import AGEMonitor, FeedbackCollector

# ---------------------------------------------------------------------------
# Shared fixtures
# ---------------------------------------------------------------------------


class _NullCapability(Capability):
    """No-op capability used to keep engine construction lightweight."""

    def execute(self, context: ExecutionContext) -> ExecutionResult:
        return ExecutionResult(success=True, data={})

    def validate(self, config: dict) -> bool:
        return True

    def get_metadata(self) -> CapabilityMetadata:
        return CapabilityMetadata(
            name="null_capability",
            version="1.0.0",
            description="No-op capability for testing",
        )


@pytest.fixture()
def tmp_root(tmp_path: Path) -> Path:
    """Minimal SharedBrain root directory with a single policy."""
    gov_dir = tmp_path / "04-governance" / "04-policies"
    gov_dir.mkdir(parents=True)

    policy_config = {
        "version": "1.0",
        "policies": [
            {
                "name": "test-policy",
                "description": "Test policy",
                "layer": "L4",
                "capability": "null_capability",
                "triggers": [{"type": "manual", "command": "test"}],
                "constraints": {
                    "max_duration": 30,
                    "priority": "medium",
                    "conflict_resolution": "skip",
                    "resource_limits": {"cpu_percent": 1, "memory_mb": 50},
                },
            }
        ],
    }
    (gov_dir / "age-policies.yaml").write_text(yaml.dump(policy_config))
    return tmp_path


@pytest.fixture()
def engine(tmp_root: Path) -> AGEEngine:
    """Configured, started AGEEngine (MAPE-K disabled to keep tests fast)."""
    eng = AGEEngine(root_dir=tmp_root)
    # register() uses capability.get_metadata().name as the key
    eng.capability_manager.register(_NullCapability())
    eng.start(config={"mape_k_enabled": False})
    yield eng
    eng.stop()


@pytest.fixture()
def loop() -> MAPEKLoop:
    """Fresh MAPEKLoop with a short interval (not auto-started)."""
    return MAPEKLoop(interval_seconds=1.0)


# ---------------------------------------------------------------------------
# Monitor phase
# ---------------------------------------------------------------------------


class TestMAPEKMonitor:
    """Tests for MAPEKLoop.monitor()."""

    def test_returns_dict_with_required_keys(self, loop: MAPEKLoop, engine: AGEEngine) -> None:
        """monitor() must return a dict containing all guaranteed metric keys."""
        metrics = loop.monitor(engine)

        required_keys = {
            "timestamp",
            "engine_running",
            "policies_loaded",
            "queue_depth",
            "running_executions",
            "policy_stats",
            "capability_health",
        }
        assert required_keys.issubset(metrics.keys()), (
            f"Missing keys: {required_keys - metrics.keys()}"
        )

    def test_policies_loaded_count_is_accurate(
        self, loop: MAPEKLoop, engine: AGEEngine
    ) -> None:
        """policies_loaded must match the number of configured policies."""
        metrics = loop.monitor(engine)
        expected = len(engine.policy_engine.get_all_policies())
        assert metrics["policies_loaded"] == expected

    def test_engine_running_reflects_engine_state(
        self, loop: MAPEKLoop, engine: AGEEngine
    ) -> None:
        metrics = loop.monitor(engine)
        assert metrics["engine_running"] is True

    def test_policy_stats_contains_loaded_policies(
        self, loop: MAPEKLoop, engine: AGEEngine
    ) -> None:
        metrics = loop.monitor(engine)
        policy_names = {p.name for p in engine.policy_engine.get_all_policies()}
        assert policy_names.issubset(metrics["policy_stats"].keys())

    def test_policy_stats_structure(self, loop: MAPEKLoop, engine: AGEEngine) -> None:
        """Each entry in policy_stats must have the expected sub-keys."""
        metrics = loop.monitor(engine)
        for _name, stats in metrics["policy_stats"].items():
            assert "total_executions" in stats
            assert "successful_executions" in stats
            assert "failed_executions" in stats
            assert "avg_duration_ms" in stats

    def test_queue_depth_is_non_negative(self, loop: MAPEKLoop, engine: AGEEngine) -> None:
        metrics = loop.monitor(engine)
        assert metrics["queue_depth"] >= 0

    def test_timestamp_is_iso_string(self, loop: MAPEKLoop, engine: AGEEngine) -> None:
        metrics = loop.monitor(engine)
        # Should not raise
        from datetime import datetime
        dt = datetime.fromisoformat(metrics["timestamp"])
        assert dt.tzinfo is not None


# ---------------------------------------------------------------------------
# Analyze phase
# ---------------------------------------------------------------------------


class TestMAPEKAnalyze:
    """Tests for MAPEKLoop.analyze()."""

    def _make_metrics(
        self,
        policy_name: str = "p",
        total: int = 10,
        failed: int = 0,
        avg_ms: float = 100.0,
    ) -> dict[str, Any]:
        return {
            "timestamp": "2025-01-01T00:00:00+00:00",
            "engine_running": True,
            "policies_loaded": 1,
            "queue_depth": 0,
            "running_executions": 0,
            "capability_health": {},
            "policy_stats": {
                policy_name: {
                    "layer": "L4",
                    "capability": "null_capability",
                    "total_executions": total,
                    "successful_executions": total - failed,
                    "failed_executions": failed,
                    "avg_duration_ms": avg_ms,
                }
            },
        }

    def test_no_anomaly_on_healthy_metrics(self, loop: MAPEKLoop) -> None:
        metrics = self._make_metrics(total=20, failed=0, avg_ms=50.0)
        findings = loop.analyze(metrics)
        assert any("NO_ANOMALIES" in f for f in findings)

    def test_detects_high_failure_rate(self, loop: MAPEKLoop) -> None:
        """Failure rate ≥ threshold should trigger a HIGH_FAILURE_RATE finding."""
        failed = int(10 * FAILURE_RATE_THRESHOLD) + 1
        metrics = self._make_metrics(total=10, failed=failed)
        findings = loop.analyze(metrics)
        assert any("HIGH_FAILURE_RATE" in f for f in findings)

    def test_detects_low_utilisation(self, loop: MAPEKLoop) -> None:
        """Policies below the utilisation threshold should be flagged."""
        metrics = self._make_metrics(total=LOW_UTILISATION_THRESHOLD - 1)
        findings = loop.analyze(metrics)
        assert any("LOW_UTILISATION" in f for f in findings)

    def test_detects_slow_execution(self, loop: MAPEKLoop) -> None:
        """avg_duration_ms above threshold should trigger SLOW_EXECUTION."""
        metrics = self._make_metrics(
            total=10, avg_ms=SLOW_EXECUTION_THRESHOLD_MS + 1_000
        )
        findings = loop.analyze(metrics)
        assert any("SLOW_EXECUTION" in f for f in findings)

    def test_detects_degraded_capability(self, loop: MAPEKLoop) -> None:
        metrics = self._make_metrics(total=10)
        metrics["capability_health"] = {
            "my_cap": {"status": "degraded"}
        }
        findings = loop.analyze(metrics)
        assert any("CAPABILITY_DEGRADED" in f for f in findings)

    def test_detects_queue_backlog(self, loop: MAPEKLoop) -> None:
        metrics = self._make_metrics()
        metrics["queue_depth"] = 100
        findings = loop.analyze(metrics)
        assert any("QUEUE_BACKLOG" in f for f in findings)

    def test_returns_list_of_strings(self, loop: MAPEKLoop) -> None:
        findings = loop.analyze(self._make_metrics())
        assert isinstance(findings, list)
        assert all(isinstance(f, str) for f in findings)

    def test_multiple_findings_for_multiple_anomalies(self, loop: MAPEKLoop) -> None:
        metrics = self._make_metrics(total=10, failed=8, avg_ms=99_999.0)
        findings = loop.analyze(metrics)
        # Should contain both HIGH_FAILURE_RATE and SLOW_EXECUTION
        finding_types = {f.split(":")[0] for f in findings}
        assert "HIGH_FAILURE_RATE" in finding_types
        assert "SLOW_EXECUTION" in finding_types


# ---------------------------------------------------------------------------
# Plan phase
# ---------------------------------------------------------------------------


class TestMAPEKPlan:
    """Tests for MAPEKLoop.plan()."""

    def test_empty_findings_yields_no_proposals(self, loop: MAPEKLoop) -> None:
        proposals = loop.plan(["NO_ANOMALIES:all good"])
        assert proposals == []

    def test_high_failure_rate_produces_proposals(self, loop: MAPEKLoop) -> None:
        findings = ["HIGH_FAILURE_RATE:my-policy:50% failures (5/10)"]
        proposals = loop.plan(findings)
        types = {p["type"] for p in proposals}
        assert "reduce_frequency" in types or "alert" in types

    def test_low_utilisation_produces_review_proposal(self, loop: MAPEKLoop) -> None:
        findings = ["LOW_UTILISATION:my-policy:only 3 executions recorded"]
        proposals = loop.plan(findings)
        types = {p["type"] for p in proposals}
        assert "review" in types

    def test_slow_execution_produces_optimise_proposal(self, loop: MAPEKLoop) -> None:
        findings = ["SLOW_EXECUTION:my-policy:avg 9000 ms exceeds threshold 5000 ms"]
        proposals = loop.plan(findings)
        types = {p["type"] for p in proposals}
        assert "optimise" in types

    def test_capability_degraded_produces_restart_proposal(self, loop: MAPEKLoop) -> None:
        findings = ["CAPABILITY_DEGRADED:my_cap:status=degraded"]
        proposals = loop.plan(findings)
        types = {p["type"] for p in proposals}
        assert "capability_restart" in types

    def test_queue_backlog_produces_throttle_proposal(self, loop: MAPEKLoop) -> None:
        findings = ["QUEUE_BACKLOG:scheduler:depth=100 exceeds safe limit (50)"]
        proposals = loop.plan(findings)
        types = {p["type"] for p in proposals}
        assert "throttle" in types

    def test_proposals_have_required_keys(self, loop: MAPEKLoop) -> None:
        findings = ["HIGH_FAILURE_RATE:my-policy:50%"]
        proposals = loop.plan(findings)
        for prop in proposals:
            assert "type" in prop
            assert "target" in prop
            assert "action" in prop
            assert "reason" in prop

    def test_returns_list_of_dicts(self, loop: MAPEKLoop) -> None:
        proposals = loop.plan(["HIGH_FAILURE_RATE:p:detail"])
        assert isinstance(proposals, list)
        assert all(isinstance(p, dict) for p in proposals)


# ---------------------------------------------------------------------------
# Execute phase
# ---------------------------------------------------------------------------


class TestMAPEKExecute:
    """Tests for MAPEKLoop.execute()."""

    def test_alert_proposal_is_applied_without_governor_check(
        self, loop: MAPEKLoop, engine: AGEEngine
    ) -> None:
        adjustments = [
            {"type": "alert", "target": "p", "action": "notify_operator", "reason": "test"}
        ]
        result = loop.execute(adjustments, engine)
        assert result["applied"] >= 1
        assert result["skipped"] == 0

    def test_review_proposal_is_applied_without_governor_check(
        self, loop: MAPEKLoop, engine: AGEEngine
    ) -> None:
        adjustments = [
            {"type": "review", "target": "p", "action": "flag_for_review", "reason": "test"}
        ]
        result = loop.execute(adjustments, engine)
        assert result["applied"] >= 1

    def test_governor_allowed_policy_adjustment_is_applied(
        self, loop: MAPEKLoop, engine: AGEEngine
    ) -> None:
        # "test-policy" is an L4 policy — the governor should ALLOW it.
        adjustments = [
            {
                "type": "reduce_frequency",
                "target": "test-policy",
                "action": "increase_trigger_interval",
                "factor": 2.0,
                "reason": "high failure rate",
            }
        ]
        result = loop.execute(adjustments, engine)
        assert result["applied"] >= 1

    def test_returns_summary_dict(self, loop: MAPEKLoop, engine: AGEEngine) -> None:
        result = loop.execute([], engine)
        assert "applied" in result
        assert "skipped" in result
        assert "details" in result

    def test_empty_adjustments_returns_zero_applied(
        self, loop: MAPEKLoop, engine: AGEEngine
    ) -> None:
        result = loop.execute([], engine)
        assert result["applied"] == 0
        assert result["skipped"] == 0


# ---------------------------------------------------------------------------
# Full MAPE-K cycle
# ---------------------------------------------------------------------------


class TestMAPEKFullCycle:
    """Integration-level tests for MAPEKLoop.run_cycle()."""

    def test_full_cycle_runs_without_error(
        self, loop: MAPEKLoop, engine: AGEEngine
    ) -> None:
        report = loop.run_cycle(engine)
        assert report["status"] == "ok"

    def test_cycle_report_has_required_keys(
        self, loop: MAPEKLoop, engine: AGEEngine
    ) -> None:
        report = loop.run_cycle(engine)
        required = {
            "cycle",
            "status",
            "timestamp",
            "duration_ms",
            "findings",
            "proposals_count",
            "execution",
        }
        assert required.issubset(report.keys())

    def test_cycle_increments_counter(
        self, loop: MAPEKLoop, engine: AGEEngine
    ) -> None:
        assert loop._cycle_count == 0
        loop.run_cycle(engine)
        assert loop._cycle_count == 1
        loop.run_cycle(engine)
        assert loop._cycle_count == 2

    def test_cycle_duration_is_positive(
        self, loop: MAPEKLoop, engine: AGEEngine
    ) -> None:
        report = loop.run_cycle(engine)
        assert report["duration_ms"] >= 0

    def test_cycle_findings_is_list(
        self, loop: MAPEKLoop, engine: AGEEngine
    ) -> None:
        report = loop.run_cycle(engine)
        assert isinstance(report["findings"], list)

    def test_get_status_after_cycle(
        self, loop: MAPEKLoop, engine: AGEEngine
    ) -> None:
        loop.run_cycle(engine)
        status = loop.get_status()
        assert status["cycle_count"] == 1
        assert status["running"] is False  # loop not started as thread
        assert status["last_cycle_at"] is not None

    def test_cycle_error_sets_error_status(
        self, loop: MAPEKLoop, engine: AGEEngine
    ) -> None:
        """If monitor() raises, the cycle report status should be 'error'."""
        with patch.object(loop, "monitor", side_effect=RuntimeError("boom")):
            report = loop.run_cycle(engine)
        assert report["status"] == "error"
        assert "boom" in report["error"]
        assert loop._consecutive_errors == 1


# ---------------------------------------------------------------------------
# Background thread start/stop
# ---------------------------------------------------------------------------


class TestMAPEKThreadLifecycle:
    """Tests for the background threading API."""

    def test_start_and_stop(self, engine: AGEEngine) -> None:
        loop = MAPEKLoop(interval_seconds=60)
        loop.start(engine)
        assert loop._running is True
        assert loop._thread is not None and loop._thread.is_alive()
        loop.stop()
        assert loop._running is False

    def test_double_start_is_idempotent(self, engine: AGEEngine) -> None:
        loop = MAPEKLoop(interval_seconds=60)
        loop.start(engine)
        thread_1 = loop._thread
        loop.start(engine)  # second call is a no-op
        assert loop._thread is thread_1
        loop.stop()

    def test_stop_without_start_is_safe(self) -> None:
        loop = MAPEKLoop(interval_seconds=60)
        loop.stop()  # should not raise


# ---------------------------------------------------------------------------
# AGEMonitor
# ---------------------------------------------------------------------------


class TestAGEMonitor:
    """Tests for AGEMonitor.collect_metrics()."""

    def test_collect_returns_dict(self, engine: AGEEngine) -> None:
        monitor = AGEMonitor(engine)
        metrics = monitor.collect_metrics()
        assert isinstance(metrics, dict)

    def test_required_keys_present(self, engine: AGEEngine) -> None:
        monitor = AGEMonitor(engine)
        metrics = monitor.collect_metrics()
        required = {
            "uptime_seconds",
            "total_policies_run",
            "violations_found",
            "learning_cycles",
            "avg_execution_time_ms",
            "policies_loaded",
            "capabilities_registered",
            "queue_depth",
            "running_executions",
            "engine_running",
            "collected_at",
        }
        assert required.issubset(metrics.keys())

    def test_uptime_is_non_negative(self, engine: AGEEngine) -> None:
        monitor = AGEMonitor(engine)
        metrics = monitor.collect_metrics()
        assert metrics["uptime_seconds"] >= 0

    def test_engine_running_is_true(self, engine: AGEEngine) -> None:
        monitor = AGEMonitor(engine)
        metrics = monitor.collect_metrics()
        assert metrics["engine_running"] is True

    def test_policies_loaded_matches_engine(self, engine: AGEEngine) -> None:
        monitor = AGEMonitor(engine)
        metrics = monitor.collect_metrics()
        assert metrics["policies_loaded"] == len(engine.policy_engine.get_all_policies())

    def test_collection_count_increments(self, engine: AGEEngine) -> None:
        monitor = AGEMonitor(engine)
        monitor.collect_metrics()
        monitor.collect_metrics()
        assert monitor.collection_count == 2

    def test_engine_passed_at_call_time(self, engine: AGEEngine) -> None:
        """Engine can be passed to collect_metrics() instead of constructor."""
        monitor = AGEMonitor()
        metrics = monitor.collect_metrics(engine)
        assert "engine_running" in metrics

    def test_raises_without_engine(self) -> None:
        monitor = AGEMonitor()
        with pytest.raises(ValueError, match="No engine"):
            monitor.collect_metrics()

    def test_learning_cycles_zero_without_mapek(self, engine: AGEEngine) -> None:
        monitor = AGEMonitor(engine)
        metrics = monitor.collect_metrics()
        assert metrics["learning_cycles"] == 0


# ---------------------------------------------------------------------------
# FeedbackCollector
# ---------------------------------------------------------------------------


class TestFeedbackCollector:
    """Tests for FeedbackCollector."""

    @pytest.fixture()
    def fc(self, tmp_path: Path) -> FeedbackCollector:
        return FeedbackCollector(db_path=str(tmp_path / "test_feedback.db"))

    def test_record_feedback_returns_row_id(self, fc: FeedbackCollector) -> None:
        row_id = fc.record_feedback("policy-a", 4, "looks good")
        assert isinstance(row_id, int)
        assert row_id > 0

    def test_record_feedback_persists_to_db(self, fc: FeedbackCollector) -> None:
        fc.record_feedback("policy-b", 3, "neutral")
        rows = fc.get_feedback("policy-b")
        assert len(rows) == 1
        assert rows[0]["policy_id"] == "policy-b"
        assert rows[0]["rating"] == 3
        assert rows[0]["comment"] == "neutral"

    def test_multiple_feedback_rows(self, fc: FeedbackCollector) -> None:
        fc.record_feedback("pol", 5, "great")
        fc.record_feedback("pol", 2, "ok")
        rows = fc.get_feedback("pol")
        assert len(rows) == 2

    def test_rating_validation_lower_bound(self, fc: FeedbackCollector) -> None:
        with pytest.raises(ValueError, match="rating"):
            fc.record_feedback("p", 0)

    def test_rating_validation_upper_bound(self, fc: FeedbackCollector) -> None:
        with pytest.raises(ValueError, match="rating"):
            fc.record_feedback("p", 6)

    def test_empty_policy_id_raises(self, fc: FeedbackCollector) -> None:
        with pytest.raises(ValueError, match="policy_id"):
            fc.record_feedback("", 3)

    def test_whitespace_policy_id_raises(self, fc: FeedbackCollector) -> None:
        with pytest.raises(ValueError, match="policy_id"):
            fc.record_feedback("   ", 3)

    def test_get_average_rating(self, fc: FeedbackCollector) -> None:
        fc.record_feedback("px", 4)
        fc.record_feedback("px", 2)
        avg = fc.get_average_rating("px")
        assert avg == pytest.approx(3.0)

    def test_get_average_rating_no_records(self, fc: FeedbackCollector) -> None:
        avg = fc.get_average_rating("nonexistent")
        assert avg is None

    def test_summary_reflects_inserted_rows(self, fc: FeedbackCollector) -> None:
        fc.record_feedback("p1", 5)
        fc.record_feedback("p2", 3)
        fc.record_feedback("p1", 4)
        s = fc.summary()
        assert s["total_records"] == 3
        assert s["unique_policies"] == 2
        assert s["overall_avg_rating"] == pytest.approx((5 + 3 + 4) / 3, rel=1e-2)

    def test_delete_feedback(self, fc: FeedbackCollector) -> None:
        fc.record_feedback("pd", 5)
        fc.record_feedback("pd", 3)
        deleted = fc.delete_feedback("pd")
        assert deleted == 2
        assert fc.get_feedback("pd") == []

    def test_db_schema_created_on_init(self, tmp_path: Path) -> None:
        db_path = str(tmp_path / "schema_test.db")
        FeedbackCollector(db_path=db_path)
        with sqlite3.connect(db_path) as conn:
            tables = {
                row[0]
                for row in conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'"
                ).fetchall()
            }
        assert "feedback" in tables

    def test_comment_defaults_to_empty_string(self, fc: FeedbackCollector) -> None:
        fc.record_feedback("p_no_comment", 4)
        rows = fc.get_feedback("p_no_comment")
        assert rows[0]["comment"] == ""
