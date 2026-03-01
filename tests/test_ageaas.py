"""
Tests for AGEaaService — multi-tenant AGE governance service.
"""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest
from age.ageaas import AGEaaService, TenantSession

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_mock_engine() -> MagicMock:
    """Create a mock AGEEngine that behaves like the real one."""
    engine = MagicMock()
    engine.trigger_manual.return_value = "exec-abc123"
    return engine


def _make_service(max_tenants: int = 5) -> AGEaaService:
    """Create a service whose engine_factory returns a fresh mock per tenant."""
    def _factory(config: dict) -> MagicMock:
        return _make_mock_engine()

    return AGEaaService(max_tenants=max_tenants, engine_factory=_factory)


# ---------------------------------------------------------------------------
# Tests: TenantSession dataclass
# ---------------------------------------------------------------------------


class TestTenantSession:
    def test_defaults(self):
        session = TenantSession(tenant_id="t1")
        assert session.status == "active"
        assert session.policies_run == 0
        assert session.violations_found == 0
        assert session.quota_limit == 1_000

    def test_quota_used_fraction(self):
        session = TenantSession(tenant_id="t1", quota_limit=100)
        session.policies_run = 25
        assert session.quota_used == pytest.approx(0.25)

    def test_quota_exceeded(self):
        session = TenantSession(tenant_id="t1", quota_limit=10)
        session.policies_run = 10
        assert session.quota_exceeded is True

    def test_session_uptime_is_non_negative(self):
        session = TenantSession(tenant_id="t1")
        assert session.session_uptime >= 0.0


# ---------------------------------------------------------------------------
# Tests: create_session / get_session / destroy_session
# ---------------------------------------------------------------------------


class TestSessionLifecycle:
    def test_create_session_returns_session(self):
        svc = _make_service()
        session = svc.create_session("t1", {})
        assert isinstance(session, TenantSession)
        assert session.tenant_id == "t1"
        assert session.status == "active"

    def test_duplicate_tenant_raises(self):
        svc = _make_service()
        svc.create_session("t1", {})
        with pytest.raises(ValueError, match="already has an active session"):
            svc.create_session("t1", {})

    def test_capacity_exceeded_raises(self):
        svc = _make_service(max_tenants=2)
        svc.create_session("t1", {})
        svc.create_session("t2", {})
        with pytest.raises(ValueError, match="at capacity"):
            svc.create_session("t3", {})

    def test_get_session_returns_correct_session(self):
        svc = _make_service()
        svc.create_session("t1", {})
        session = svc.get_session("t1")
        assert session is not None
        assert session.tenant_id == "t1"

    def test_get_session_unknown_returns_none(self):
        svc = _make_service()
        assert svc.get_session("nobody") is None

    def test_destroy_session_returns_true(self):
        svc = _make_service()
        svc.create_session("t1", {})
        result = svc.destroy_session("t1")
        assert result is True

    def test_destroy_session_removes_from_tenants(self):
        svc = _make_service()
        svc.create_session("t1", {})
        svc.destroy_session("t1")
        assert svc.get_session("t1") is None

    def test_destroy_unknown_session_returns_false(self):
        svc = _make_service()
        assert svc.destroy_session("nobody") is False

    def test_list_sessions_reflects_current_tenants(self):
        svc = _make_service()
        svc.create_session("t1", {})
        svc.create_session("t2", {})
        sessions = svc.list_sessions()
        ids = {s["tenant_id"] for s in sessions}
        assert ids == {"t1", "t2"}

    def test_after_destroy_capacity_freed(self):
        svc = _make_service(max_tenants=1)
        svc.create_session("t1", {})
        svc.destroy_session("t1")
        # Should not raise
        svc.create_session("t2", {})

    def test_quota_limit_from_config(self):
        svc = _make_service()
        session = svc.create_session("t1", {"quota_limit": 42})
        assert session.quota_limit == 42


# ---------------------------------------------------------------------------
# Tests: run_policy
# ---------------------------------------------------------------------------


class TestRunPolicy:
    def test_run_policy_success(self):
        svc = _make_service()
        svc.create_session("t1", {})
        result = svc.run_policy("t1", "audit-policy")
        assert result["status"] == "ok"
        assert "execution_id" in result
        assert result["policies_run"] == 1

    def test_run_policy_unknown_tenant(self):
        svc = _make_service()
        result = svc.run_policy("ghost", "policy")
        assert result["status"] == "error"
        assert "No session" in result["reason"]

    def test_run_policy_governor_rejection(self):
        """When trigger_manual returns None the policy was rejected."""
        def _factory(config: dict) -> MagicMock:
            eng = MagicMock()
            eng.trigger_manual.return_value = None   # governor rejected
            return eng

        svc = AGEaaService(max_tenants=5, engine_factory=_factory)
        svc.create_session("t1", {})
        result = svc.run_policy("t1", "blocked-policy")
        assert result["status"] == "rejected"
        # Violation counter incremented
        session = svc.get_session("t1")
        assert session is not None
        assert session.violations_found == 1

    def test_run_policy_quota_exceeded(self):
        svc = _make_service()
        svc.create_session("t1", {"quota_limit": 2})
        svc.run_policy("t1", "p1")
        svc.run_policy("t1", "p2")
        result = svc.run_policy("t1", "p3")   # quota exhausted
        assert result["status"] == "error"
        assert "Quota exceeded" in result["reason"]

    def test_run_policy_increments_policies_run(self):
        svc = _make_service()
        svc.create_session("t1", {})
        for _ in range(5):
            svc.run_policy("t1", "p")
        session = svc.get_session("t1")
        assert session is not None
        assert session.policies_run == 5


# ---------------------------------------------------------------------------
# Tests: get_usage_stats
# ---------------------------------------------------------------------------


class TestGetUsageStats:
    def test_stats_have_expected_keys(self):
        svc = _make_service()
        svc.create_session("t1", {})
        stats = svc.get_usage_stats("t1")
        for key in (
            "tenant_id",
            "policies_run",
            "violations_found",
            "session_uptime",
            "quota_used",
            "quota_limit",
            "status",
        ):
            assert key in stats, f"Missing key: {key}"

    def test_stats_unknown_tenant_returns_error(self):
        svc = _make_service()
        stats = svc.get_usage_stats("nobody")
        assert "error" in stats

    def test_quota_used_reflects_run_count(self):
        svc = _make_service()
        svc.create_session("t1", {"quota_limit": 10})
        svc.run_policy("t1", "p")
        svc.run_policy("t1", "p")
        stats = svc.get_usage_stats("t1")
        assert stats["policies_run"] == 2
        assert stats["quota_used"] == pytest.approx(0.2)
