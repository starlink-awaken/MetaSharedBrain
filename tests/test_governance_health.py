"""
Tests for GovernanceHealthMonitor and _StubHealthManager / _StubInterruptManager
(P3-A — Phase 3 governance health infrastructure).
"""

from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

import pytest

# ---------------------------------------------------------------------------
# Path setup — mirror conftest.py approach
# ---------------------------------------------------------------------------
ROOT_DIR = Path(__file__).parent.parent
GOVERNANCE_PATH = ROOT_DIR / "08-infrastructure" / "02-systems" / "governance"
sys.path.insert(0, str(GOVERNANCE_PATH))
sys.path.insert(0, str(ROOT_DIR / "08-infrastructure" / "02-systems" / "memory"))


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def tmp_root(tmp_path: Path) -> Path:
    """Minimal SharedBrain-like directory tree."""
    (tmp_path / "07-memory" / "04-sqlite").mkdir(parents=True)
    (tmp_path / "07-memory" / "02-state").mkdir(parents=True)
    (tmp_path / "04-governance" / "02-standards" / "rules").mkdir(parents=True)
    return tmp_path


@pytest.fixture()
def tmp_event_db(tmp_path: Path) -> Path:
    """A minimal events SQLite DB."""
    db_path = tmp_path / "events.db"
    with sqlite3.connect(str(db_path)) as conn:
        conn.execute(
            """CREATE TABLE events (
                id TEXT PRIMARY KEY,
                timestamp REAL,
                type TEXT,
                payload TEXT,
                status TEXT
            )"""
        )
        conn.commit()
    return db_path


# ---------------------------------------------------------------------------
# Tests: _StubHealthManager
# ---------------------------------------------------------------------------


class TestStubHealthManager:
    def _make_stub(self, db_path: Path | None = None, root_dir: Path | None = None):
        from in_situ_governor import _StubHealthManager  # type: ignore[import]

        mgr = _StubHealthManager()
        if db_path:
            mgr.db_path = str(db_path)
        if root_dir:
            mgr.root_dir = str(root_dir)
        return mgr

    # 1. Unknown status when db_path is None
    def test_health_unknown_when_no_db(self) -> None:
        mgr = self._make_stub()
        result = mgr.evaluate_system_health()
        assert result["status"] == "unknown"
        assert 0.0 <= result["load"] <= 1.0

    # 2. Healthy DB returns structured dict
    def test_health_returns_structured_dict(self, tmp_event_db: Path) -> None:
        mgr = self._make_stub(db_path=tmp_event_db)
        result = mgr.evaluate_system_health()
        assert "status" in result
        assert "load" in result
        assert "checks" in result
        assert result["fallback"] is True

    # 3. Status is one of the valid values
    def test_health_status_valid(self, tmp_event_db: Path) -> None:
        mgr = self._make_stub(db_path=tmp_event_db)
        result = mgr.evaluate_system_health()
        assert result["status"] in ("healthy", "warning", "degraded", "critical", "unknown", "error")

    # 4. Stale WAL check fires WARNING when large WAL present
    def test_health_warning_on_large_wal(self, tmp_root: Path, tmp_event_db: Path) -> None:
        # Write a fake 11 MB WAL file
        wal_path = tmp_root / "07-memory" / "04-sqlite" / "big.db-wal"
        wal_path.write_bytes(b"x" * (11 * 1024 * 1024))

        mgr = self._make_stub(db_path=tmp_event_db, root_dir=tmp_root)
        result = mgr.evaluate_system_health()
        wal_check = result["checks"].get("stale_wal", {})
        assert wal_check.get("ok") is False
        assert len(wal_check.get("large_wals", [])) >= 1

    # 5. get_degradation_level thresholds
    def test_degradation_levels(self, tmp_event_db: Path) -> None:
        mgr = self._make_stub(db_path=tmp_event_db)
        assert mgr.get_degradation_level(0.10) == 0
        assert mgr.get_degradation_level(0.70) == 1
        assert mgr.get_degradation_level(0.88) == 2
        assert mgr.get_degradation_level(0.99) == 3

    # 6. checks dict contains expected keys
    def test_health_checks_keys(self, tmp_event_db: Path) -> None:
        mgr = self._make_stub(db_path=tmp_event_db)
        result = mgr.evaluate_system_health()
        for key in ("db_size", "pending_ratio", "stale_wal", "system_resources"):
            assert key in result["checks"], f"Missing check key: {key}"


# ---------------------------------------------------------------------------
# Tests: _StubInterruptManager
# ---------------------------------------------------------------------------


class TestStubInterruptManager:
    def _make_stub(self, queue_path: Path | None = None):
        from in_situ_governor import _StubInterruptManager  # type: ignore[import]

        return _StubInterruptManager(queue_path=str(queue_path) if queue_path else None)

    def _write_queue(self, path: Path, entries: list[dict]) -> None:
        path.write_text(json.dumps(entries), encoding="utf-8")

    # 7. Returns None when queue is empty
    def test_no_preemption_empty_queue(self, tmp_path: Path) -> None:
        q = tmp_path / "queue.json"
        self._write_queue(q, [])
        mgr = self._make_stub(q)
        assert mgr.check_for_preemption(5) is None

    # 8. Returns interrupt when pending entry has lower level
    def test_preemption_returns_higher_priority_entry(self, tmp_path: Path) -> None:
        q = tmp_path / "queue.json"
        entry = {"id": "irq-1", "level": 1, "status": "pending"}
        self._write_queue(q, [entry])
        mgr = self._make_stub(q)
        result = mgr.check_for_preemption(5)
        assert result is not None
        assert result["id"] == "irq-1"

    # 9. SHAREDBRAIN_PREEMPT_LEVEL env var forces preemption
    def test_env_var_forces_preemption(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("SHAREDBRAIN_PREEMPT_LEVEL", "1")
        mgr = self._make_stub()  # no queue file
        result = mgr.check_for_preemption(5)
        assert result is not None
        assert result["source"] == "env"
        assert result["level"] == 1

    # 10. Env var does NOT trigger when level is not outranked
    def test_env_var_no_preemption_when_equal(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("SHAREDBRAIN_PREEMPT_LEVEL", "5")
        mgr = self._make_stub()
        result = mgr.check_for_preemption(5)
        assert result is None


# ---------------------------------------------------------------------------
# Tests: GovernanceHealthMonitor
# ---------------------------------------------------------------------------


class TestGovernanceHealthMonitor:
    def _make_monitor(self, root: Path):
        from health_monitor import GovernanceHealthMonitor  # type: ignore[import]

        return GovernanceHealthMonitor(root_dir=root)

    # 11. run_full_check returns required keys
    def test_run_full_check_keys(self, tmp_root: Path) -> None:
        monitor = self._make_monitor(tmp_root)
        result = monitor.run_full_check()
        for key in ("score", "status", "checks", "checked_at"):
            assert key in result, f"Missing key: {key}"

    # 12. health_score is 0–1
    def test_health_score_range(self, tmp_root: Path) -> None:
        monitor = self._make_monitor(tmp_root)
        score = monitor.health_score()
        assert 0.0 <= score <= 1.0

    # 13. Persists to governance_health.db
    def test_persists_to_db(self, tmp_root: Path) -> None:
        monitor = self._make_monitor(tmp_root)
        monitor.run_full_check()
        db_path = tmp_root / "07-memory" / "04-sqlite" / "governance_health.db"
        assert db_path.exists()
        with sqlite3.connect(str(db_path)) as conn:
            count = conn.execute("SELECT COUNT(*) FROM governance_health").fetchone()[0]
        assert count >= 1

    # 14. latest_from_db returns the persisted row
    def test_latest_from_db(self, tmp_root: Path) -> None:
        monitor = self._make_monitor(tmp_root)
        monitor.run_full_check()
        row = monitor.latest_from_db()
        assert row is not None
        assert "score" in row
        assert "status" in row

    # 15. run_full_check result.status is a known value
    def test_status_values(self, tmp_root: Path) -> None:
        monitor = self._make_monitor(tmp_root)
        result = monitor.run_full_check()
        assert result["status"] in ("excellent", "healthy", "warning", "degraded", "critical")

    # 16. Policy count check increments with YAML files
    def test_policy_count_reflects_yaml_files(self, tmp_root: Path) -> None:
        rules_dir = tmp_root / "04-governance" / "02-standards" / "rules"
        for i in range(5):
            (rules_dir / f"rule-{i}.yaml").write_text("- rule: test", encoding="utf-8")
        monitor = self._make_monitor(tmp_root)
        result = monitor.run_full_check()
        policy_check = next(c for c in result["checks"] if c["name"] == "active_policy_count")
        assert policy_check["value"] == 5
