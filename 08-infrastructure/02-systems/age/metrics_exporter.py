"""Prometheus-compatible metrics exporter for AGE.

Outputs metrics in Prometheus text exposition format (v0.0.4) without
requiring the prometheus_client library — uses only the standard library.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any

# ── Module-level start time ────────────────────────────────────────────────
_MODULE_START: float = time.monotonic()


# ── Data model ─────────────────────────────────────────────────────────────

@dataclass
class MetricDefinition:
    """Describes a single metric: name, help text, type, and value."""

    name: str
    help_text: str
    metric_type: str  # counter | gauge | histogram | summary
    value: float = 0.0
    labels: dict[str, str] = field(default_factory=dict)


# ── Prometheus text formatter ──────────────────────────────────────────────

class PrometheusFormatter:
    """Formats AGE metrics as Prometheus text exposition format."""

    def format(self, metrics: dict[str, Any]) -> str:
        """Return a Prometheus text format string from a metrics dict.

        Args:
            metrics: Mapping of metric name → value (numeric) or
                     MetricDefinition instances.

        Returns:
            Multi-line string in Prometheus exposition format.
        """
        lines: list[str] = []
        for name, value in metrics.items():
            if isinstance(value, MetricDefinition):
                defn = value
            else:
                # Plain numeric value — infer reasonable metadata
                defn = _infer_definition(name, value)

            lines.extend(_render_metric(defn))

        # Trailing newline is required by the Prometheus spec
        return "\n".join(lines) + "\n"

    def format_from_engine_status(self, status: dict[str, Any], uptime_seconds: float) -> str:
        """Build a full Prometheus payload from an AGEEngine.get_status() dict."""
        scheduler = status.get("scheduler", {})
        metrics: dict[str, MetricDefinition] = {
            "age_policies_total": MetricDefinition(
                name="age_policies_total",
                help_text="Total number of policies loaded",
                metric_type="gauge",
                value=float(status.get("policies_loaded", 0)),
            ),
            "age_violations_found_total": MetricDefinition(
                name="age_violations_found_total",
                help_text="Total violations found across all policy executions",
                metric_type="counter",
                value=float(scheduler.get("violations_found", 0)),
            ),
            "age_engine_uptime_seconds": MetricDefinition(
                name="age_engine_uptime_seconds",
                help_text="Seconds since the AGE API server process started",
                metric_type="gauge",
                value=uptime_seconds,
            ),
            "age_learning_cycles_total": MetricDefinition(
                name="age_learning_cycles_total",
                help_text="Total adaptive learning cycles completed",
                metric_type="counter",
                value=float(scheduler.get("learning_cycles", 0)),
            ),
            "age_capabilities_loaded": MetricDefinition(
                name="age_capabilities_loaded",
                help_text="Number of capabilities currently loaded",
                metric_type="gauge",
                value=float(status.get("capabilities_registered", 0)),
            ),
            "age_last_execution_duration_ms": MetricDefinition(
                name="age_last_execution_duration_ms",
                help_text="Duration of the last policy execution in milliseconds",
                metric_type="gauge",
                value=float(scheduler.get("last_execution_ms", 0)),
            ),
            "age_queue_size": MetricDefinition(
                name="age_queue_size",
                help_text="Current number of executions waiting in the scheduler queue",
                metric_type="gauge",
                value=float(scheduler.get("queue_size", 0)),
            ),
            "age_engine_running": MetricDefinition(
                name="age_engine_running",
                help_text="1 if the AGE engine is running, 0 otherwise",
                metric_type="gauge",
                value=1.0 if status.get("running", False) else 0.0,
            ),
        }
        return self.format(metrics)  # type: ignore[arg-type]


# ── Internal helpers ────────────────────────────────────────────────────────

_COUNTER_SUFFIXES = ("_total", "_count", "_sum")
_GAUGE_PATTERNS = ("uptime", "loaded", "running", "size", "_ms", "_seconds")


def _infer_definition(name: str, value: Any) -> MetricDefinition:
    """Guess a MetricDefinition from the metric name alone."""
    if any(name.endswith(s) for s in _COUNTER_SUFFIXES):
        metric_type = "counter"
    elif any(p in name for p in _GAUGE_PATTERNS):
        metric_type = "gauge"
    else:
        metric_type = "gauge"

    help_text = name.replace("_", " ").capitalize()
    try:
        float_val = float(value)
    except (TypeError, ValueError):
        float_val = 0.0

    return MetricDefinition(
        name=name,
        help_text=help_text,
        metric_type=metric_type,
        value=float_val,
    )


def _render_metric(defn: MetricDefinition) -> list[str]:
    """Render a single MetricDefinition to Prometheus text lines."""
    lines = [
        f"# HELP {defn.name} {defn.help_text}",
        f"# TYPE {defn.name} {defn.metric_type}",
    ]
    if defn.labels:
        label_str = ",".join(f'{k}="{v}"' for k, v in defn.labels.items())
        lines.append(f"{defn.name}{{{label_str}}} {_fmt_value(defn.value)}")
    else:
        lines.append(f"{defn.name} {_fmt_value(defn.value)}")
    return lines


def _fmt_value(v: float) -> str:
    """Format a numeric value without unnecessary decimals."""
    if v == int(v):
        return str(int(v))
    return f"{v:.6g}"


# ── Convenience accessor ───────────────────────────────────────────────────

def get_uptime() -> float:
    """Return seconds since this module was first imported."""
    return time.monotonic() - _MODULE_START
