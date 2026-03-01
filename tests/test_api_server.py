"""Tests for AGE API server and metrics exporter.

Uses FastAPI's TestClient (backed by httpx/starlette) — no running server needed.
All AGEEngine interactions are mocked so tests run without a full engine stack.
"""
from __future__ import annotations

import sys
from pathlib import Path
from unittest.mock import MagicMock

import pytest

# ── Path bootstrap ────────────────────────────────────────────────────────
_ROOT = Path(__file__).resolve().parent.parent.parent.parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

try:
    import lib.bootstrap  # noqa: F401
except ImportError:
    pass

from age.api_server import app, set_engine  # noqa: E402
from age.metrics_exporter import PrometheusFormatter, get_uptime  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

# ── Shared fixtures ───────────────────────────────────────────────────────

@pytest.fixture()
def client():
    """TestClient with no engine registered (degraded mode)."""
    set_engine(None)
    with TestClient(app, raise_server_exceptions=False) as c:
        yield c


@pytest.fixture()
def mock_engine():
    """A lightweight MagicMock that satisfies AGEEngine's public contract."""
    eng = MagicMock()
    eng.get_status.return_value = {
        "running": True,
        "policies_loaded": 7,
        "capabilities_registered": 3,
        "scheduler": {
            "queue_size": 2,
            "violations_found": 5,
            "learning_cycles": 12,
            "last_execution_ms": 143,
        },
        "capability_health": {},
    }
    eng.trigger_manual.return_value = "exec-abc-123"
    return eng


@pytest.fixture()
def engine_client(mock_engine):
    """TestClient with a mock engine registered."""
    set_engine(mock_engine)
    with TestClient(app, raise_server_exceptions=False) as c:
        yield c
    set_engine(None)  # clean up after each test


# ── /health ───────────────────────────────────────────────────────────────

class TestHealth:
    def test_returns_200(self, client):
        r = client.get("/health")
        assert r.status_code == 200

    def test_response_shape(self, client):
        data = client.get("/health").json()
        assert "status" in data
        assert "version" in data
        assert "engine" in data

    def test_status_ok(self, client):
        assert client.get("/health").json()["status"] == "ok"

    def test_version_present(self, client):
        assert client.get("/health").json()["version"] == "1.0"

    def test_engine_stopped_when_no_engine(self, client):
        assert client.get("/health").json()["engine"] == "stopped"

    def test_engine_running_with_engine(self, engine_client):
        assert engine_client.get("/health").json()["engine"] == "running"


# ── /status ───────────────────────────────────────────────────────────────

class TestStatus:
    def test_returns_200(self, client):
        assert client.get("/status").status_code == 200

    def test_returns_dict(self, client):
        data = client.get("/status").json()
        assert isinstance(data, dict)

    def test_degraded_without_engine(self, client):
        data = client.get("/status").json()
        assert data.get("degraded") is True

    def test_running_field_with_engine(self, engine_client):
        data = engine_client.get("/status").json()
        assert data["running"] is True

    def test_policies_loaded_field(self, engine_client):
        data = engine_client.get("/status").json()
        assert data["policies_loaded"] == 7

    def test_capabilities_registered_field(self, engine_client):
        data = engine_client.get("/status").json()
        assert data["capabilities_registered"] == 3


# ── /policies ─────────────────────────────────────────────────────────────

class TestPolicies:
    def test_returns_200(self, client):
        assert client.get("/policies").status_code == 200

    def test_returns_list(self, client):
        data = client.get("/policies").json()
        assert isinstance(data, list)

    def test_policies_have_name(self, client):
        data = client.get("/policies").json()
        for p in data:
            assert "name" in p

    def test_policies_have_capability(self, client):
        data = client.get("/policies").json()
        for p in data:
            assert "capability" in p


# ── /policies/{name}/trigger ───────────────────────────────────────────────

class TestTrigger:
    def test_503_without_engine(self, client):
        r = client.post("/policies/example-policy/trigger")
        assert r.status_code == 503

    def test_returns_execution_id(self, engine_client):
        r = engine_client.post("/policies/example-policy/trigger")
        assert r.status_code == 200
        data = r.json()
        assert data["execution_id"] == "exec-abc-123"
        assert data["status"] == "scheduled"

    def test_404_for_missing_policy(self, engine_client, mock_engine):
        mock_engine.trigger_manual.return_value = None
        r = engine_client.post("/policies/ghost-policy/trigger")
        assert r.status_code == 404

    def test_trigger_calls_engine(self, engine_client, mock_engine):
        engine_client.post("/policies/example-policy/trigger")
        mock_engine.trigger_manual.assert_called_once_with("example-policy")


# ── /metrics ──────────────────────────────────────────────────────────────

class TestMetrics:
    def test_returns_200(self, client):
        assert client.get("/metrics").status_code == 200

    def test_content_type_is_text(self, client):
        r = client.get("/metrics")
        assert "text/plain" in r.headers.get("content-type", "")

    def test_contains_prometheus_help_lines(self, client):
        text = client.get("/metrics").text
        assert "# HELP" in text

    def test_contains_type_lines(self, client):
        text = client.get("/metrics").text
        assert "# TYPE" in text

    def test_contains_uptime_metric(self, client):
        text = client.get("/metrics").text
        assert "age_engine_uptime_seconds" in text

    def test_contains_policies_metric(self, client):
        text = client.get("/metrics").text
        assert "age_policies_total" in text

    def test_contains_violations_metric(self, client):
        text = client.get("/metrics").text
        assert "age_violations_found_total" in text

    def test_uptime_is_numeric(self, client):
        text = client.get("/metrics").text
        for line in text.splitlines():
            if line.startswith("age_engine_uptime_seconds "):
                value = line.split()[-1]
                float(value)  # should not raise
                break

    def test_metrics_reflect_engine_status(self, engine_client):
        text = engine_client.get("/metrics").text
        # policies_loaded = 7
        assert "age_policies_total 7" in text

    def test_ends_with_newline(self, client):
        text = client.get("/metrics").text
        assert text.endswith("\n")


# ── /alerts ───────────────────────────────────────────────────────────────

class TestAlerts:
    def test_returns_200(self, client):
        assert client.get("/alerts").status_code == 200

    def test_returns_dict_with_alerts_key(self, client):
        data = client.get("/alerts").json()
        assert "alerts" in data

    def test_alerts_is_list(self, client):
        data = client.get("/alerts").json()
        assert isinstance(data["alerts"], list)


# ── / dashboard ───────────────────────────────────────────────────────────

class TestDashboard:
    def test_returns_200(self, client):
        assert client.get("/").status_code == 200

    def test_content_type_html(self, client):
        r = client.get("/")
        assert "text/html" in r.headers.get("content-type", "")

    def test_contains_age_title(self, client):
        assert "AGE" in client.get("/").text

    def test_contains_health_fetch(self, client):
        assert "/health" in client.get("/").text

    def test_contains_policies_fetch(self, client):
        assert "/policies" in client.get("/").text


# ── PrometheusFormatter unit tests ─────────────────────────────────────────

class TestPrometheusFormatter:
    def test_format_plain_dict(self):
        fmt = PrometheusFormatter()
        result = fmt.format({"my_metric_total": 42})
        assert "# HELP my_metric_total" in result
        assert "# TYPE my_metric_total" in result
        assert "my_metric_total 42" in result

    def test_format_ends_with_newline(self):
        result = PrometheusFormatter().format({"x": 1})
        assert result.endswith("\n")

    def test_format_from_engine_status_includes_all_metrics(self):
        status = {
            "running": True,
            "policies_loaded": 5,
            "capabilities_registered": 2,
            "scheduler": {
                "queue_size": 1,
                "violations_found": 3,
                "learning_cycles": 7,
                "last_execution_ms": 88,
            },
        }
        text = PrometheusFormatter().format_from_engine_status(status, uptime_seconds=120.0)
        assert "age_policies_total 5" in text
        assert "age_violations_found_total 3" in text
        assert "age_engine_uptime_seconds 120" in text
        assert "age_learning_cycles_total 7" in text
        assert "age_capabilities_loaded 2" in text
        assert "age_last_execution_duration_ms 88" in text

    def test_format_counter_type(self):
        text = PrometheusFormatter().format({"events_total": 10})
        assert "# TYPE events_total counter" in text

    def test_format_gauge_type(self):
        text = PrometheusFormatter().format({"age_engine_uptime_seconds": 60})
        assert "# TYPE age_engine_uptime_seconds gauge" in text

    def test_metric_definition_with_labels(self):
        from age.metrics_exporter import MetricDefinition

        fmt = PrometheusFormatter()
        result = fmt.format({
            "policy_exec": MetricDefinition(
                name="policy_exec",
                help_text="Policy executions",
                metric_type="counter",
                value=3.0,
                labels={"policy": "test", "layer": "L4"},
            )
        })
        assert 'policy="test"' in result
        assert 'layer="L4"' in result

    def test_get_uptime_is_positive(self):
        assert get_uptime() >= 0.0

    def test_format_zero_value(self):
        text = PrometheusFormatter().format({"some_total": 0})
        assert "some_total 0" in text

    def test_format_float_value(self):
        text = PrometheusFormatter().format({"latency_seconds": 1.5})
        assert "latency_seconds 1.5" in text
