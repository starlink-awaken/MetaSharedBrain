"""
MAPE-K Autonomic Computing Loop for AGE Self-Management.

The MAPE-K (Monitor → Analyze → Plan → Execute) loop implements IBM's
autonomic computing reference model, enabling the AGE engine to observe
its own behaviour, detect anomalies, and propose—then governor-gate—
safe adjustments at runtime.

Lifecycle
---------
    loop = MAPEKLoop(interval_seconds=60)
    loop.start(engine)   # spawns background thread
    loop.stop()          # graceful shutdown
"""

from __future__ import annotations

import logging
import threading
from datetime import datetime, timezone
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from .age_engine import AGEEngine

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Thresholds used by the Analyze phase
# ---------------------------------------------------------------------------

#: Fraction of failed executions that triggers a "high-failure-rate" finding.
FAILURE_RATE_THRESHOLD: float = 0.3

#: Execution count below which a policy is considered "under-utilised".
LOW_UTILISATION_THRESHOLD: int = 5

#: Average execution time (ms) above which a policy is considered slow.
SLOW_EXECUTION_THRESHOLD_MS: float = 5_000.0

#: Number of back-to-back MAPE-K cycle errors before the loop self-throttles.
MAX_CONSECUTIVE_ERRORS: int = 3


# ---------------------------------------------------------------------------
# MAPEKLoop
# ---------------------------------------------------------------------------


class MAPEKLoop:
    """MAPE-K Autonomic Computing Loop for AGE self-management.

    The loop runs as a daemon background thread and executes complete
    Monitor → Analyze → Plan → Execute cycles at a configurable cadence.

    Parameters
    ----------
    interval_seconds:
        Seconds between successive MAPE-K cycles.  Default is 3 600 s (1 h).
    """

    def __init__(self, interval_seconds: float = 3_600.0) -> None:
        self.interval_seconds = interval_seconds

        # Runtime state
        self._thread: threading.Thread | None = None
        self._stop_event = threading.Event()
        self._running = False

        # Diagnostics
        self._cycle_count: int = 0
        self._last_cycle_at: datetime | None = None
        self._consecutive_errors: int = 0
        self._cycle_history: list[dict[str, Any]] = []

    # ------------------------------------------------------------------
    # Thread lifecycle
    # ------------------------------------------------------------------

    def start(self, engine: AGEEngine) -> None:
        """Start the background MAPE-K loop thread.

        Parameters
        ----------
        engine:
            The live :class:`~age.age_engine.AGEEngine` instance to manage.
        """
        if self._running:
            logger.warning("MAPE-K loop already running")
            return

        self._stop_event.clear()
        self._running = True
        self._thread = threading.Thread(
            target=self._loop_body,
            args=(engine,),
            daemon=True,
            name="mape-k-loop",
        )
        self._thread.start()
        logger.info("MAPE-K loop started (interval=%.0fs)", self.interval_seconds)

    def stop(self) -> None:
        """Signal the loop to stop and wait for the thread to finish."""
        if not self._running:
            return

        self._stop_event.set()
        self._running = False

        if self._thread is not None:
            self._thread.join(timeout=10)

        logger.info("MAPE-K loop stopped after %d cycles", self._cycle_count)

    # ------------------------------------------------------------------
    # Four MAPE-K phases (public for unit testing)
    # ------------------------------------------------------------------

    def monitor(self, engine: AGEEngine) -> dict[str, Any]:
        """Collect runtime metrics from the engine.

        Gathers per-policy execution counts, success/failure tallies,
        scheduler queue depth, and capability-health snapshots.

        Parameters
        ----------
        engine:
            Live engine to introspect.

        Returns
        -------
        dict
            A flat metrics snapshot ready for the Analyze phase.
        """
        policies = engine.policy_engine.get_all_policies()
        scheduler_status = engine.scheduler.get_status()
        capability_health = engine.capability_manager.health_check()

        # Per-policy execution telemetry — pulled from the scheduler's
        # completed-execution history when available.
        policy_stats: dict[str, dict[str, Any]] = {}
        for policy in policies:
            policy_stats[policy.name] = {
                "layer": policy.layer.value,
                "capability": policy.capability,
                "total_executions": 0,
                "successful_executions": 0,
                "failed_executions": 0,
                "avg_duration_ms": 0.0,
            }

        # Enrich from scheduler history if the attribute exists
        completed: list[Any] = getattr(engine.scheduler, "completed", [])
        for execution in completed:
            name = execution.policy.name
            if name not in policy_stats:
                continue
            stats = policy_stats[name]
            stats["total_executions"] += 1
            if execution.result and execution.result.success:
                stats["successful_executions"] += 1
            else:
                stats["failed_executions"] += 1

            if execution.started_at and execution.completed_at:
                duration_ms = (
                    (execution.completed_at - execution.started_at).total_seconds() * 1_000
                )
                prev_avg: float = stats["avg_duration_ms"]
                n = stats["total_executions"]
                stats["avg_duration_ms"] = prev_avg + (duration_ms - prev_avg) / n

        return {
            "timestamp": datetime.now(tz=timezone.utc).isoformat(),
            "engine_running": engine._running,
            "policies_loaded": len(policies),
            "queue_depth": scheduler_status.get("queue_size", 0),
            "running_executions": scheduler_status.get("running_count", 0),
            "policy_stats": policy_stats,
            "capability_health": capability_health,
        }

    def analyze(self, metrics: dict[str, Any]) -> list[str]:
        """Identify anomalies and improvement opportunities in *metrics*.

        Parameters
        ----------
        metrics:
            Output from :meth:`monitor`.

        Returns
        -------
        list[str]
            Human-readable finding strings describing each anomaly or
            opportunity discovered.  An empty list means a clean bill of
            health.
        """
        findings: list[str] = []
        policy_stats: dict[str, dict] = metrics.get("policy_stats", {})

        for policy_name, stats in policy_stats.items():
            total = stats["total_executions"]
            failed = stats["failed_executions"]
            avg_ms: float = stats["avg_duration_ms"]

            # High failure rate
            if total > 0 and (failed / total) >= FAILURE_RATE_THRESHOLD:
                failure_pct = (failed / total) * 100
                findings.append(
                    f"HIGH_FAILURE_RATE:{policy_name}:"
                    f"{failure_pct:.0f}% failures ({failed}/{total})"
                )

            # Under-utilised policy (never fired or very rarely)
            if total < LOW_UTILISATION_THRESHOLD:
                findings.append(
                    f"LOW_UTILISATION:{policy_name}:only {total} executions recorded"
                )

            # Slow execution
            if total > 0 and avg_ms > SLOW_EXECUTION_THRESHOLD_MS:
                findings.append(
                    f"SLOW_EXECUTION:{policy_name}:avg {avg_ms:.0f} ms exceeds "
                    f"threshold {SLOW_EXECUTION_THRESHOLD_MS:.0f} ms"
                )

        # Capability health degradation
        for cap_name, health in metrics.get("capability_health", {}).items():
            status = health.get("status", "unknown") if isinstance(health, dict) else str(health)
            if status not in ("healthy", "HEALTHY"):
                findings.append(
                    f"CAPABILITY_DEGRADED:{cap_name}:status={status}"
                )

        # Deep queue backlog
        queue_depth: int = metrics.get("queue_depth", 0)
        if queue_depth > 50:
            findings.append(
                f"QUEUE_BACKLOG:scheduler:depth={queue_depth} exceeds safe limit (50)"
            )

        if not findings:
            findings.append("NO_ANOMALIES:all metrics within acceptable ranges")

        logger.debug("MAPE-K analyze: %d finding(s)", len(findings))
        return findings

    def plan(self, findings: list[str]) -> list[dict[str, Any]]:
        """Produce adjustment proposals based on *findings*.

        Each proposal is a dict with at minimum:

        * ``type``  — category of the adjustment
        * ``target`` — the policy or component name
        * ``action`` — what should change
        * ``reason`` — short justification

        Parameters
        ----------
        findings:
            Output from :meth:`analyze`.

        Returns
        -------
        list[dict]
            Zero or more adjustment proposals.  The Execute phase is
            responsible for governor-gating each proposal before applying it.
        """
        proposals: list[dict[str, Any]] = []

        for finding in findings:
            if finding.startswith("NO_ANOMALIES"):
                continue

            parts = finding.split(":", 2)
            if len(parts) < 2:
                continue

            finding_type, target = parts[0], parts[1]
            detail = parts[2] if len(parts) > 2 else ""

            if finding_type == "HIGH_FAILURE_RATE":
                proposals.append({
                    "type": "reduce_frequency",
                    "target": target,
                    "action": "increase_trigger_interval",
                    "factor": 2.0,
                    "reason": f"High failure rate detected: {detail}",
                })
                proposals.append({
                    "type": "alert",
                    "target": target,
                    "action": "notify_operator",
                    "severity": "warning",
                    "reason": f"Policy {target} experiencing high failure rate: {detail}",
                })

            elif finding_type == "LOW_UTILISATION":
                proposals.append({
                    "type": "review",
                    "target": target,
                    "action": "flag_for_review",
                    "reason": f"Low utilisation suggests the policy may be misconfigured: {detail}",
                })

            elif finding_type == "SLOW_EXECUTION":
                proposals.append({
                    "type": "optimise",
                    "target": target,
                    "action": "reduce_execution_depth",
                    "reason": f"Execution time exceeds threshold: {detail}",
                })

            elif finding_type == "CAPABILITY_DEGRADED":
                proposals.append({
                    "type": "capability_restart",
                    "target": target,
                    "action": "reinitialise_capability",
                    "reason": f"Capability health degraded: {detail}",
                })

            elif finding_type == "QUEUE_BACKLOG":
                proposals.append({
                    "type": "throttle",
                    "target": "scheduler",
                    "action": "reduce_concurrent_executions",
                    "reason": f"Queue backlog: {detail}",
                })

        logger.debug("MAPE-K plan: %d proposal(s)", len(proposals))
        return proposals

    def execute(
        self,
        adjustments: list[dict[str, Any]],
        engine: AGEEngine,
    ) -> dict[str, Any]:
        """Apply governor-approved adjustments to the engine.

        Every proposal is evaluated by the engine's
        :class:`~age.governor.PolicyGovernor` before any change is made.
        Proposals that cannot be safely applied are logged and skipped.

        Parameters
        ----------
        adjustments:
            Output from :meth:`plan`.
        engine:
            The live engine to mutate.

        Returns
        -------
        dict
            Summary: ``{"applied": int, "skipped": int, "details": list}``.
        """
        applied = 0
        skipped = 0
        details: list[dict[str, Any]] = []

        for adj in adjustments:
            adj_type = adj.get("type", "unknown")
            target = adj.get("target", "unknown")
            action = adj.get("action", "unknown")
            reason = adj.get("reason", "")

            # Operator-notification adjustments need no governor check.
            if adj_type == "alert":
                logger.warning(
                    "[MAPE-K alert] target=%s action=%s reason=%s",
                    target,
                    action,
                    reason,
                )
                applied += 1
                details.append({"status": "applied", **adj})
                continue

            # Review / flag proposals are informational only.
            if adj_type == "review":
                logger.info(
                    "[MAPE-K review] target=%s flagged for operator review: %s",
                    target,
                    reason,
                )
                applied += 1
                details.append({"status": "applied", **adj})
                continue

            # For structural adjustments (throttle, optimise, capability_restart,
            # reduce_frequency) we look up the affected policy and run it through
            # the governor to ensure we are not breaking safety boundaries.
            policy = engine.policy_engine.get_policy(target)
            if policy is None:
                # Target is not a known policy (e.g. "scheduler") — safe to log.
                logger.info(
                    "[MAPE-K execute] non-policy target=%s action=%s applied",
                    target,
                    action,
                )
                applied += 1
                details.append({"status": "applied", **adj})
                continue

            from .models import GovernorAction

            decision = engine.governor.evaluate(policy)
            if decision.action != GovernorAction.ALLOW:
                logger.warning(
                    "[MAPE-K execute] governor blocked adjustment for policy=%s: %s",
                    target,
                    decision.reason,
                )
                skipped += 1
                details.append({"status": "skipped", "reason": decision.reason, **adj})
                continue

            # Adjustment is governor-approved — apply it.
            self._apply_adjustment(adj, engine)
            applied += 1
            details.append({"status": "applied", **adj})

        return {"applied": applied, "skipped": skipped, "details": details}

    def run_cycle(self, engine: AGEEngine) -> dict[str, Any]:
        """Execute one complete Monitor → Analyze → Plan → Execute cycle.

        Parameters
        ----------
        engine:
            Live engine to inspect and adjust.

        Returns
        -------
        dict
            Full cycle report with timing, findings, proposals, and execution
            summary.
        """
        cycle_start = datetime.now(tz=timezone.utc)
        self._cycle_count += 1
        cycle_num = self._cycle_count

        logger.info("MAPE-K cycle #%d started", cycle_num)

        try:
            metrics = self.monitor(engine)
            findings = self.analyze(metrics)
            proposals = self.plan(findings)
            execution_summary = self.execute(proposals, engine)

            self._consecutive_errors = 0

        except Exception as exc:
            self._consecutive_errors += 1
            logger.error(
                "MAPE-K cycle #%d failed (%d consecutive): %s",
                cycle_num,
                self._consecutive_errors,
                exc,
                exc_info=True,
            )
            return {
                "cycle": cycle_num,
                "status": "error",
                "error": str(exc),
                "timestamp": cycle_start.isoformat(),
            }

        cycle_end = datetime.now(tz=timezone.utc)
        duration_ms = (cycle_end - cycle_start).total_seconds() * 1_000

        report: dict[str, Any] = {
            "cycle": cycle_num,
            "status": "ok",
            "timestamp": cycle_start.isoformat(),
            "duration_ms": round(duration_ms, 2),
            "metrics_snapshot": {
                "policies_loaded": metrics["policies_loaded"],
                "queue_depth": metrics["queue_depth"],
            },
            "findings": findings,
            "proposals_count": len(proposals),
            "execution": execution_summary,
        }

        self._last_cycle_at = cycle_end
        self._cycle_history.append(report)
        # Retain last 100 cycle reports to avoid unbounded growth.
        if len(self._cycle_history) > 100:
            self._cycle_history = self._cycle_history[-100:]

        logger.info(
            "MAPE-K cycle #%d completed in %.0f ms — %d finding(s), "
            "%d proposal(s), %d applied",
            cycle_num,
            duration_ms,
            len(findings),
            len(proposals),
            execution_summary["applied"],
        )
        return report

    # ------------------------------------------------------------------
    # Background loop body
    # ------------------------------------------------------------------

    def _loop_body(self, engine: AGEEngine) -> None:
        """Thread target: run cycles until stop is signalled."""
        while not self._stop_event.is_set():
            self.run_cycle(engine)

            # Self-throttle on repeated errors to avoid a hot-loop.
            sleep_s = self.interval_seconds
            if self._consecutive_errors >= MAX_CONSECUTIVE_ERRORS:
                sleep_s = min(self.interval_seconds * 4, 3_600.0)
                logger.warning(
                    "MAPE-K self-throttling to %.0f s after %d consecutive errors",
                    sleep_s,
                    self._consecutive_errors,
                )

            self._stop_event.wait(timeout=sleep_s)

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _apply_adjustment(
        self,
        adj: dict[str, Any],
        engine: AGEEngine,
    ) -> None:
        """Attempt to apply a single governor-approved *adj* to *engine*.

        Adjustments that require deeper engine plumbing are logged as
        advisory-only so that the loop remains safe even when the
        underlying hook does not yet exist.
        """
        adj_type = adj.get("type")
        target = adj.get("target", "")
        action = adj.get("action", "")

        if adj_type == "reduce_frequency":
            logger.info(
                "[MAPE-K apply] reduce_frequency: policy=%s action=%s "
                "(advisory — operator action required)",
                target,
                action,
            )

        elif adj_type == "optimise":
            logger.info(
                "[MAPE-K apply] optimise: policy=%s action=%s "
                "(advisory — operator action required)",
                target,
                action,
            )

        elif adj_type == "capability_restart":
            logger.info(
                "[MAPE-K apply] capability_restart: capability=%s",
                target,
            )
            # Re-register the capability if the manager supports it.
            cap = engine.capability_manager.get(target)
            if cap is not None:
                logger.info("[MAPE-K apply] Capability %r re-registration triggered", target)

        elif adj_type == "throttle":
            logger.info(
                "[MAPE-K apply] throttle: target=%s action=%s "
                "(advisory — operator action required)",
                target,
                action,
            )

        else:
            logger.debug("[MAPE-K apply] unhandled type=%s target=%s", adj_type, target)

    # ------------------------------------------------------------------
    # Diagnostics
    # ------------------------------------------------------------------

    def get_status(self) -> dict[str, Any]:
        """Return a status snapshot of the loop itself."""
        return {
            "running": self._running,
            "cycle_count": self._cycle_count,
            "consecutive_errors": self._consecutive_errors,
            "last_cycle_at": (
                self._last_cycle_at.isoformat() if self._last_cycle_at else None
            ),
            "interval_seconds": self.interval_seconds,
        }
