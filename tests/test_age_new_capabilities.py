"""
Tests for the 4 new AGE capabilities:
  - SecurityCapability
  - PerformanceCapability
  - ComplianceCapability
  - NotificationCapability
"""

import sqlite3
from datetime import datetime

import pytest
from age.capabilities.compliance_capability import ComplianceCapability
from age.capabilities.notification_capability import NotificationCapability
from age.capabilities.performance_capability import PerformanceCapability
from age.capabilities.security_capability import SecurityCapability
from age.models import (
    Constraints,
    ExecutionContext,
    Layer,
    Policy,
    Trigger,
    TriggerType,
)

# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------

def _make_context(cap_name: str, params: dict | None = None) -> ExecutionContext:
    """Build a minimal ExecutionContext for testing."""
    policy = Policy(
        name=f"test-{cap_name}-policy",
        description="Test policy",
        layer=Layer.L4,
        capability=cap_name,
        triggers=[Trigger(type=TriggerType.MANUAL)],
        constraints=Constraints(),
    )
    return ExecutionContext(
        policy=policy,
        trigger=Trigger(type=TriggerType.MANUAL),
        timestamp=datetime.now(),
        parameters=params or {},
    )


# ===========================================================================
# SecurityCapability
# ===========================================================================


class TestSecurityCapability:
    # ------------------------------------------------------------------
    # Fixtures
    # ------------------------------------------------------------------

    @pytest.fixture
    def cap(self, tmp_path):
        return SecurityCapability(tmp_path)

    @pytest.fixture
    def ctx(self, tmp_path):
        return _make_context("security_auditor", {"root_dir": str(tmp_path)})

    # ------------------------------------------------------------------
    # Metadata / lifecycle
    # ------------------------------------------------------------------

    def test_metadata(self, cap):
        meta = cap.get_metadata()
        assert meta.name == "security_auditor"
        assert meta.version == "1.0.0"
        assert "secret" in meta.description.lower()

    def test_validate_requires_root_dir(self, cap):
        assert cap.validate({"root_dir": "/tmp"}) is True
        assert cap.validate({}) is False

    def test_health_check_existing_dir(self, cap, tmp_path):
        assert cap.health_check() is True

    def test_lifecycle_hooks_no_exception(self, cap):
        cap.on_load()
        cap.on_unload()

    # ------------------------------------------------------------------
    # _scan_for_secrets
    # ------------------------------------------------------------------

    def test_scan_for_secrets_finds_api_key(self, cap, tmp_path):
        (tmp_path / "config.py").write_text('API_KEY = "supersecretkey123"')
        findings = cap._scan_for_secrets(tmp_path)
        assert any(f["pattern_name"] == "api_key" for f in findings)

    def test_scan_for_secrets_finds_password(self, cap, tmp_path):
        (tmp_path / "settings.yaml").write_text('password = "p@ssw0rd123"')
        findings = cap._scan_for_secrets(tmp_path)
        assert any(f["pattern_name"] == "password" for f in findings)

    def test_scan_for_secrets_skips_test_files(self, cap, tmp_path):
        (tmp_path / "test_config.py").write_text('API_KEY = "supersecretkey123"')
        findings = cap._scan_for_secrets(tmp_path)
        assert findings == []

    def test_scan_for_secrets_clean_file(self, cap, tmp_path):
        (tmp_path / "module.py").write_text("def greet(): return 'hello'")
        findings = cap._scan_for_secrets(tmp_path)
        assert findings == []

    # ------------------------------------------------------------------
    # _check_file_permissions
    # ------------------------------------------------------------------

    def test_check_file_permissions_detects_world_writable(self, cap, tmp_path):
        f = tmp_path / "script.py"
        f.write_text("# ok")
        f.chmod(0o666)  # world-writable
        findings = cap._check_file_permissions(tmp_path)
        assert any(f_["mode"].endswith("6") or "666" in f_["mode"] for f_ in findings)

    def test_check_file_permissions_normal_file_clean(self, cap, tmp_path):
        f = tmp_path / "safe.py"
        f.write_text("# safe")
        f.chmod(0o644)  # owner rw, group r, world r — NOT world-writable
        findings = cap._check_file_permissions(tmp_path)
        # File with 0o644 should NOT appear in world-writable findings
        assert not any("safe.py" in fi["file"] for fi in findings)

    # ------------------------------------------------------------------
    # _audit_l0_access
    # ------------------------------------------------------------------

    def test_audit_l0_access_flags_write_to_philosophy(self, cap, tmp_path):
        py = tmp_path / "actor.py"
        py.write_text('with open("01-philosophy/SOUL.md", "w") as f: f.write("x")')
        findings = cap._audit_l0_access(tmp_path)
        assert any("01-philosophy" in fi["l0_dir"] for fi in findings)

    def test_audit_l0_access_ignores_governance_scripts(self, cap, tmp_path):
        gov_dir = tmp_path / "04-governance"
        gov_dir.mkdir()
        py = gov_dir / "gov_tool.py"
        py.write_text('with open("01-philosophy/SOUL.md", "w") as f: f.write("x")')
        findings = cap._audit_l0_access(tmp_path)
        assert findings == []

    def test_audit_l0_access_clean_code(self, cap, tmp_path):
        py = tmp_path / "reader.py"
        # Just a reference to the path string — no write operation at all
        py.write_text('pillar = "01-philosophy"  # string reference only')
        # No write-like operations → nothing flagged
        findings = cap._audit_l0_access(tmp_path)
        assert findings == []

    # ------------------------------------------------------------------
    # execute
    # ------------------------------------------------------------------

    def test_execute_full_returns_security_findings(self, cap, ctx):
        result = cap.execute(ctx)
        assert result.success is not None
        assert "security_findings" in result.data
        assert "total_issues" in result.data

    def test_execute_secrets_scan_only(self, cap, tmp_path):
        ctx = _make_context(
            "security_auditor",
            {"scan_type": "secrets", "root_dir": str(tmp_path)},
        )
        result = cap.execute(ctx)
        assert "secrets" in result.data["security_findings"]
        assert "permissions" not in result.data["security_findings"]

    def test_execute_no_exception_on_bad_path(self, tmp_path):
        cap = SecurityCapability(tmp_path / "nonexistent")
        ctx = _make_context(
            "security_auditor",
            {"scan_type": "full", "root_dir": str(tmp_path / "nonexistent")},
        )
        # Should not raise — graceful error handling
        result = cap.execute(ctx)
        assert result is not None


# ===========================================================================
# PerformanceCapability
# ===========================================================================


class TestPerformanceCapability:
    @pytest.fixture
    def cap(self, tmp_path):
        return PerformanceCapability(tmp_path)

    @pytest.fixture
    def ctx(self, tmp_path):
        return _make_context("performance_analyzer", {"root_dir": str(tmp_path)})

    # ------------------------------------------------------------------
    # Metadata / lifecycle
    # ------------------------------------------------------------------

    def test_metadata(self, cap):
        meta = cap.get_metadata()
        assert meta.name == "performance_analyzer"
        assert meta.version == "1.0.0"
        assert "performance" in meta.description.lower()

    def test_validate_requires_root_dir(self, cap):
        assert cap.validate({"root_dir": "/tmp"}) is True
        assert cap.validate({}) is False

    def test_health_check_always_true(self, cap):
        assert cap.health_check() is True

    def test_lifecycle_hooks_no_exception(self, cap):
        cap.on_load()
        cap.on_unload()

    # ------------------------------------------------------------------
    # _analyze_db_sizes
    # ------------------------------------------------------------------

    def test_analyze_db_sizes_no_large_dbs(self, cap, tmp_path):
        small_db = tmp_path / "tiny.db"
        small_db.write_bytes(b"x" * 100)
        findings = cap._analyze_db_sizes(tmp_path)
        assert findings == []

    def test_analyze_db_sizes_large_db_flagged(self, cap, tmp_path):
        big_db = tmp_path / "huge.db"
        big_db.write_bytes(b"x" * (11 * 1024 * 1024))  # 11 MB
        findings = cap._analyze_db_sizes(tmp_path)
        assert len(findings) == 1
        assert findings[0]["size_mb"] > 10

    # ------------------------------------------------------------------
    # _check_execution_history
    # ------------------------------------------------------------------

    def test_check_execution_history_missing_db(self, cap, tmp_path):
        result = cap._check_execution_history(tmp_path / "nonexistent.db")
        assert result["status"] == "missing"

    def test_check_execution_history_with_data(self, tmp_path):
        db = tmp_path / "age_metrics.db"
        conn = sqlite3.connect(str(db))
        conn.execute(
            "CREATE TABLE policy_executions "
            "(policy_id TEXT, duration_ms REAL, executed_at TEXT)"
        )
        for i, ms in enumerate([100, 200, 300, 400, 500]):
            conn.execute(
                "INSERT INTO policy_executions VALUES (?,?,?)",
                (f"pol-{i}", ms, "2024-01-01T00:00:00"),
            )
        conn.commit()
        conn.close()

        cap = PerformanceCapability(tmp_path)
        result = cap._check_execution_history(db)
        assert result["status"] == "ok"
        assert result["sample_count"] == 5
        assert result["avg_ms"] == pytest.approx(300.0)
        assert result["max_ms"] == pytest.approx(500.0)

    def test_check_execution_history_empty_table(self, tmp_path):
        db = tmp_path / "age_metrics.db"
        conn = sqlite3.connect(str(db))
        conn.execute(
            "CREATE TABLE policy_executions "
            "(policy_id TEXT, duration_ms REAL, executed_at TEXT)"
        )
        conn.commit()
        conn.close()

        cap = PerformanceCapability(tmp_path)
        result = cap._check_execution_history(db)
        assert result["status"] == "empty"

    # ------------------------------------------------------------------
    # _detect_slow_policies
    # ------------------------------------------------------------------

    def test_detect_slow_policies_none_when_no_db(self, cap):
        assert cap._detect_slow_policies() == []

    def test_detect_slow_policies_identifies_slow_policy(self, tmp_path):
        db = tmp_path / "age_metrics.db"
        conn = sqlite3.connect(str(db))
        conn.execute(
            "CREATE TABLE policy_executions "
            "(policy_id TEXT, duration_ms REAL, executed_at TEXT)"
        )
        # fast policy
        for _ in range(3):
            conn.execute(
                "INSERT INTO policy_executions VALUES (?,?,?)",
                ("fast-pol", 100, "2024-01-01T00:00:00"),
            )
        # slow policy
        for _ in range(3):
            conn.execute(
                "INSERT INTO policy_executions VALUES (?,?,?)",
                ("slow-pol", 8000, "2024-01-01T00:00:00"),
            )
        conn.commit()
        conn.close()

        cap = PerformanceCapability(tmp_path)
        slow = cap._detect_slow_policies(threshold_ms=5000)
        assert "slow-pol" in slow
        assert "fast-pol" not in slow

    # ------------------------------------------------------------------
    # execute
    # ------------------------------------------------------------------

    def test_execute_full_returns_performance_report(self, cap, ctx):
        result = cap.execute(ctx)
        assert "performance_report" in result.data

    def test_execute_db_sizes_only(self, cap, tmp_path):
        ctx = _make_context(
            "performance_analyzer",
            {"analysis_type": "db_sizes", "root_dir": str(tmp_path)},
        )
        result = cap.execute(ctx)
        assert "large_databases" in result.data["performance_report"]
        assert "execution_history" not in result.data["performance_report"]

    def test_execute_never_raises(self, tmp_path):
        cap = PerformanceCapability(tmp_path)
        ctx = _make_context("performance_analyzer", {"root_dir": str(tmp_path)})
        result = cap.execute(ctx)
        assert result is not None


# ===========================================================================
# ComplianceCapability
# ===========================================================================


class TestComplianceCapability:
    @pytest.fixture
    def cap(self, tmp_path):
        return ComplianceCapability(tmp_path)

    @pytest.fixture
    def ctx(self, tmp_path):
        return _make_context("compliance_verifier", {"root_dir": str(tmp_path)})

    # ------------------------------------------------------------------
    # Metadata / lifecycle
    # ------------------------------------------------------------------

    def test_metadata(self, cap):
        meta = cap.get_metadata()
        assert meta.name == "compliance_verifier"
        assert meta.version == "1.0.0"
        assert "compliance" in meta.description.lower()

    def test_validate_requires_root_dir(self, cap):
        assert cap.validate({"root_dir": "/tmp"}) is True
        assert cap.validate({}) is False

    def test_health_check_existing_dir(self, cap):
        assert cap.health_check() is True

    def test_lifecycle_hooks_no_exception(self, cap):
        cap.on_load()
        cap.on_unload()

    # ------------------------------------------------------------------
    # _run_governance_check
    # ------------------------------------------------------------------

    def test_governance_check_skipped_when_no_script(self, cap, tmp_path):
        result = cap._run_governance_check(tmp_path)
        assert result["status"] == "skipped"
        assert result["passed"] is True

    def test_governance_check_parses_json_output(self, cap, tmp_path):
        script_dir = tmp_path / "10-support" / "02-tools"
        script_dir.mkdir(parents=True)
        script = script_dir / "governance_check.py"
        # Script emits clean JSON with no violations
        script.write_text(
            'import json, sys\nprint(json.dumps({"violations": []}))\nsys.exit(0)\n'
        )
        result = cap._run_governance_check(tmp_path)
        assert result["passed"] is True
        assert result["violations"] == []

    def test_governance_check_handles_violations(self, cap, tmp_path):
        script_dir = tmp_path / "10-support" / "02-tools"
        script_dir.mkdir(parents=True)
        script = script_dir / "governance_check.py"
        script.write_text(
            'import json, sys\n'
            'print(json.dumps({"violations": [{"message": "bad frontmatter"}]}))\n'
            'sys.exit(1)\n'
        )
        result = cap._run_governance_check(tmp_path)
        assert result["passed"] is False
        assert len(result["violations"]) == 1

    # ------------------------------------------------------------------
    # _check_rfc_coverage
    # ------------------------------------------------------------------

    def test_rfc_coverage_no_rfcs(self, cap, tmp_path):
        pillar = tmp_path / "04-governance"
        pillar.mkdir()
        result = cap._check_rfc_coverage(tmp_path)
        assert "04-governance" in result["pillars_with_zero_rfcs"]
        assert result["total_rfcs"] == 0

    def test_rfc_coverage_counts_rfcs(self, cap, tmp_path):
        pillar = tmp_path / "04-governance"
        pillar.mkdir()
        (pillar / "RFC-001-test.md").write_text("# RFC-001")
        (pillar / "RFC-002-test.md").write_text("# RFC-002")
        result = cap._check_rfc_coverage(tmp_path)
        assert result["rfc_counts"]["04-governance"] == 2
        assert result["total_rfcs"] == 2
        assert "04-governance" not in result["pillars_with_zero_rfcs"]

    def test_rfc_coverage_ignores_non_rfc_files(self, cap, tmp_path):
        pillar = tmp_path / "04-governance"
        pillar.mkdir()
        (pillar / "README.md").write_text("# readme")
        result = cap._check_rfc_coverage(tmp_path)
        assert result["total_rfcs"] == 0

    # ------------------------------------------------------------------
    # _verify_index_files
    # ------------------------------------------------------------------

    def test_verify_index_files_missing_index(self, cap, tmp_path):
        (tmp_path / "04-governance").mkdir()
        missing = cap._verify_index_files(tmp_path)
        assert "04-governance" in missing

    def test_verify_index_files_present(self, cap, tmp_path):
        pillar = tmp_path / "04-governance"
        pillar.mkdir()
        (pillar / "INDEX.md").write_text("# index")
        missing = cap._verify_index_files(tmp_path)
        assert "04-governance" not in missing

    def test_verify_index_files_nonexistent_pillar_ignored(self, cap, tmp_path):
        # No pillar directories exist — nothing should be reported
        missing = cap._verify_index_files(tmp_path)
        assert missing == []

    # ------------------------------------------------------------------
    # execute
    # ------------------------------------------------------------------

    def test_execute_full_returns_compliance_report(self, cap, ctx):
        result = cap.execute(ctx)
        assert "compliance_report" in result.data

    def test_execute_rfc_coverage_only(self, cap, tmp_path):
        ctx = _make_context(
            "compliance_verifier",
            {"check_type": "rfc_coverage", "root_dir": str(tmp_path)},
        )
        result = cap.execute(ctx)
        assert "rfc_coverage" in result.data["compliance_report"]
        assert "governance" not in result.data["compliance_report"]

    def test_execute_never_raises(self, tmp_path):
        cap = ComplianceCapability(tmp_path)
        ctx = _make_context("compliance_verifier", {"root_dir": str(tmp_path)})
        result = cap.execute(ctx)
        assert result is not None


# ===========================================================================
# NotificationCapability
# ===========================================================================


class TestNotificationCapability:
    @pytest.fixture
    def cap(self, tmp_path):
        return NotificationCapability(tmp_path)

    @pytest.fixture
    def ctx(self, tmp_path):
        return _make_context("notification_manager")

    # ------------------------------------------------------------------
    # Metadata / lifecycle
    # ------------------------------------------------------------------

    def test_metadata(self, cap):
        meta = cap.get_metadata()
        assert meta.name == "notification_manager"
        assert meta.version == "1.0.0"
        assert "notification" in meta.description.lower()

    def test_validate_requires_root_dir(self, cap):
        assert cap.validate({"root_dir": "/tmp"}) is True
        assert cap.validate({}) is False

    def test_health_check_returns_true(self, cap):
        assert cap.health_check() is True

    def test_lifecycle_hooks_no_exception(self, cap):
        cap.on_load()
        cap.on_unload()

    # ------------------------------------------------------------------
    # _send_alert / _get_recent_alerts
    # ------------------------------------------------------------------

    def test_send_alert_returns_valid_id(self, cap):
        alert_id = cap._send_alert("WARNING", "Test Alert", "Something happened", "pol-1")
        assert alert_id > 0

    def test_get_recent_alerts_returns_sent_alerts(self, cap):
        cap._send_alert("INFO", "Hello", "World", "pol-x")
        alerts = cap._get_recent_alerts(hours=1)
        assert len(alerts) >= 1
        assert any(a["title"] == "Hello" for a in alerts)

    def test_get_recent_alerts_empty_initially(self, tmp_path):
        cap = NotificationCapability(tmp_path)
        # Fresh DB — no alerts yet
        alerts = cap._get_recent_alerts(hours=1)
        assert alerts == []

    def test_send_alert_normalises_unknown_level(self, cap):
        alert_id = cap._send_alert("BOGUS", "Title", "msg", "pol-1")
        assert alert_id > 0
        alerts = cap._get_recent_alerts(hours=1)
        assert any(a["level"] == "INFO" for a in alerts)

    # ------------------------------------------------------------------
    # _check_alert_thresholds
    # ------------------------------------------------------------------

    def test_check_alert_thresholds_critical_cpu(self, cap):
        fired = cap._check_alert_thresholds({"cpu_load_percent": 95})
        levels = {a["level"] for a in fired}
        assert "CRITICAL" in levels

    def test_check_alert_thresholds_warning_cpu(self, cap):
        fired = cap._check_alert_thresholds({"cpu_load_percent": 75})
        levels = {a["level"] for a in fired}
        assert "WARNING" in levels
        assert "CRITICAL" not in levels

    def test_check_alert_thresholds_no_breach(self, cap):
        fired = cap._check_alert_thresholds({"cpu_load_percent": 50})
        assert fired == []

    def test_check_alert_thresholds_error_count(self, cap):
        fired = cap._check_alert_thresholds({"error_count": 3})
        assert any(a["level"] == "ERROR" for a in fired)

    def test_check_alert_thresholds_unknown_metric_ignored(self, cap):
        fired = cap._check_alert_thresholds({"unknown_metric": 9999})
        assert fired == []

    # ------------------------------------------------------------------
    # execute
    # ------------------------------------------------------------------

    def test_execute_send_alert_action(self, cap, ctx):
        ctx.parameters = {
            "action": "send_alert",
            "level": "WARNING",
            "title": "Disk Low",
            "message": "Only 5% left",
        }
        result = cap.execute(ctx)
        assert result.success is True
        assert len(result.data["notifications_sent"]) == 1

    def test_execute_get_history_action(self, cap, ctx):
        cap._send_alert("INFO", "Startup", "System started", "sys")
        ctx.parameters = {"action": "get_history", "hours": 1}
        result = cap.execute(ctx)
        assert result.success is True
        assert "history" in result.data

    def test_execute_check_thresholds_action(self, cap, ctx):
        ctx.parameters = {
            "action": "check_thresholds",
            "metrics": {"cpu_load_percent": 95},
        }
        result = cap.execute(ctx)
        assert result.success is True
        assert len(result.data["notifications_sent"]) >= 1

    def test_execute_unknown_action_returns_failure(self, cap, ctx):
        ctx.parameters = {"action": "teleport"}
        result = cap.execute(ctx)
        assert result.success is False
        assert result.error is not None

    def test_execute_never_raises(self, tmp_path):
        cap = NotificationCapability(tmp_path)
        ctx = _make_context("notification_manager", {"action": "get_history"})
        result = cap.execute(ctx)
        assert result is not None


# ===========================================================================
# Smoke test: imports from capabilities package
# ===========================================================================


def test_new_capabilities_exported_from_package():
    from age.capabilities import (
        ComplianceCapability,
        NotificationCapability,
        PerformanceCapability,
        SecurityCapability,
    )

    assert ComplianceCapability is not None
    assert NotificationCapability is not None
    assert PerformanceCapability is not None
    assert SecurityCapability is not None
