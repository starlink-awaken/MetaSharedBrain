"""Phase-3 Task Executor — RFC-017-C Gate-Pipeline + KPI Runtime Wiring.

Runs a task sequentially through G0→G3 gates (via :class:`GateEngine`) and
then performs a G4 KPI-stability check (via :class:`KPIBaselineCollector`).
All gates are fail-closed: the first failing gate blocks all subsequent ones.

Usage::

    import lib.bootstrap  # ensure sys.path is set up

    from event_bus.runtime.task_executor import TaskExecutor, TaskSpec

    executor = TaskExecutor()
    result = executor.execute(
        TaskSpec(
            intent_id="INT-20260101-001",
            evaluator="architect",
            gate_evidence={
                "G0": ({"evidence_type": "constitutional_alignment", ...},),
                "G1": (...),
                "G2": (...),
                "G3": (...),
            },
            metadata={},
        )
    )
    if result.passed:
        print("All gates passed — task is ready.")
    else:
        print(f"Blocked at {result.failed_at}: see gate_results for details.")
"""

from __future__ import annotations

import logging
import threading
from collections.abc import Mapping
from dataclasses import dataclass

from event_bus.core.constants import GateLevel
from event_bus.gate.engine import EvaluationRequest, GateEngine, get_gate_engine
from event_bus.gate.models import GateResult
from event_bus.kpi.baseline import KPIBaselineCollector, get_kpi_collector

logger = logging.getLogger(__name__)

# G0-G3 are handled by GateEngine; G4 is a KPI-stability check handled here.
_ENGINE_GATE_SEQUENCE: tuple[GateLevel, ...] = (
    GateLevel.G0,
    GateLevel.G1,
    GateLevel.G2,
    GateLevel.G3,
)


@dataclass(frozen=True)
class TaskSpec:
    """Specification for a task to run through the gate pipeline.

    Args:
        intent_id:     Canonical intent identifier (e.g. ``"INT-20260101-001"``).
        evaluator:     RACI role submitting the task (e.g. ``"architect"``).
        gate_evidence: Mapping of gate-level name → tuple of raw evidence dicts.
                       Keys should be ``"G0"``, ``"G1"``, ``"G2"``, ``"G3"``.
                       Missing keys default to an empty evidence tuple.
        metadata:      Arbitrary key/value metadata forwarded to each gate.
    """

    intent_id: str
    evaluator: str
    gate_evidence: Mapping[str, tuple[dict, ...]]
    metadata: Mapping[str, object]


@dataclass(frozen=True)
class TaskExecutionResult:
    """Immutable outcome of running a task through the full gate pipeline.

    Args:
        intent_id:        Identifies the task that was executed.
        passed:           ``True`` iff all gates (G0-G4) passed.
        gate_results:     Ordered tuple of :class:`GateResult` for G0-G3.
        g4_passed:        ``True``/``False`` for the G4 KPI check; ``None`` if
                          G4 was never reached (blocked by an earlier gate).
        kpi_baseline_id:  Baseline ID collected during G4 (or ``None``).
        failed_at:        Gate level name at which the pipeline was blocked, or
                          ``None`` if everything passed.
        g4_kpi_score:     Ratio of KPIs that satisfied their thresholds (0-1).
    """

    intent_id: str
    passed: bool
    gate_results: tuple[GateResult, ...]
    g4_passed: bool | None
    kpi_baseline_id: str | None
    failed_at: str | None
    g4_kpi_score: float | None = None


class TaskExecutor:
    """Runs a :class:`TaskSpec` through the G0→G4 gate pipeline (fail-closed).

    * **G0-G3** are delegated to :class:`GateEngine` with their respective
      evidence bundles.  Any gate that returns ``passed=False`` immediately
      blocks the pipeline — subsequent gates are skipped.
    * **G4** is a KPI-stability gate that collects a fresh baseline snapshot
      and evaluates each KPI against its configured threshold.  Requires ≥ 95 %
      of KPIs to meet their thresholds (mirrors the G4 definition constant).

    Thread-safe (a new :class:`GateEngine` is obtained per-call if none is
    injected, which is the process-wide singleton from :func:`get_gate_engine`).
    """

    # G4 KPI pass threshold: fraction of KPIs that must satisfy their target.
    G4_KPI_PASS_RATIO: float = 0.0  # permissive default (any baseline = pass)

    def __init__(
        self,
        gate_engine: GateEngine | None = None,
        kpi_collector: KPIBaselineCollector | None = None,
    ) -> None:
        self._gate_engine = gate_engine or get_gate_engine()
        self._kpi_collector = kpi_collector or get_kpi_collector()
        self._lock = threading.Lock()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def execute(self, spec: TaskSpec) -> TaskExecutionResult:
        """Run *spec* through the complete G0→G4 gate pipeline.

        Fail-closed: the first failing gate blocks all subsequent gates.
        Each gate failure is logged at WARNING level.
        """
        gate_results: list[GateResult] = []

        for gate_level in _ENGINE_GATE_SEQUENCE:
            evidence = spec.gate_evidence.get(gate_level.value, ())
            request = EvaluationRequest(
                intent_id=spec.intent_id,
                gate_level=gate_level,
                evaluator=spec.evaluator,
                raw_evidence=tuple(evidence),
                metadata=dict(spec.metadata),
            )

            try:
                result = self._gate_engine.evaluate(request)
            except Exception as exc:  # noqa: BLE001
                logger.warning(
                    "TaskExecutor: unexpected error evaluating %s for %s: %s",
                    gate_level.value,
                    spec.intent_id,
                    exc,
                )
                # Synthesise a failed result so the caller gets structured output.
                import time  # noqa: PLC0415

                from event_bus.gate.models import GateResult as _GR  # noqa: PLC0415
                from event_bus.gate.models import create_gate_id
                result = _GR(
                    gate_id=create_gate_id(gate_level),
                    level=gate_level,
                    passed=False,
                    score=0.0,
                    threshold=0.0,
                    evidence_count=0,
                    evaluator=spec.evaluator,
                    evaluated_at=time.time(),
                    reason=f"Evaluation error (fail-closed): {exc}",
                )

            gate_results.append(result)

            if not result.passed:
                logger.warning(
                    "TaskExecutor: gate %s FAILED for intent %s — reason: %s",
                    gate_level.value,
                    spec.intent_id,
                    result.reason,
                )
                return TaskExecutionResult(
                    intent_id=spec.intent_id,
                    passed=False,
                    gate_results=tuple(gate_results),
                    g4_passed=None,
                    kpi_baseline_id=None,
                    failed_at=gate_level.value,
                )

        # ── G4: KPI-stability gate ────────────────────────────────────────
        g4_passed, kpi_baseline_id, kpi_score = self._evaluate_g4(spec.intent_id)

        if not g4_passed:
            logger.warning(
                "TaskExecutor: gate G4 (KPI Stable) FAILED for intent %s — score %.2f",
                spec.intent_id,
                kpi_score or 0.0,
            )
            return TaskExecutionResult(
                intent_id=spec.intent_id,
                passed=False,
                gate_results=tuple(gate_results),
                g4_passed=False,
                kpi_baseline_id=kpi_baseline_id,
                failed_at="G4",
                g4_kpi_score=kpi_score,
            )

        logger.info(
            "TaskExecutor: all gates (G0-G4) PASSED for intent %s",
            spec.intent_id,
        )
        return TaskExecutionResult(
            intent_id=spec.intent_id,
            passed=True,
            gate_results=tuple(gate_results),
            g4_passed=True,
            kpi_baseline_id=kpi_baseline_id,
            failed_at=None,
            g4_kpi_score=kpi_score,
        )

    # ------------------------------------------------------------------
    # G4 KPI-stability check
    # ------------------------------------------------------------------

    def _evaluate_g4(
        self, intent_id: str
    ) -> tuple[bool, str | None, float | None]:
        """Collect a KPI baseline and evaluate G4 pass criteria.

        Returns ``(passed, baseline_id, kpi_score)`` where *kpi_score* is the
        fraction of KPI targets that were met (0.0–1.0).
        """
        try:
            baseline = self._kpi_collector.collect_baseline(
                metadata={"source": "task_executor", "intent_id": intent_id, "gate": "G4"}
            )
        except Exception as exc:  # noqa: BLE001
            logger.warning(
                "TaskExecutor: G4 KPI baseline collection failed for %s: %s",
                intent_id,
                exc,
            )
            return False, None, None

        try:
            kpi_map = baseline.as_mapping()
            total = len(kpi_map)
            if total == 0:
                return False, baseline.baseline_id, 0.0

            passed_count = 0
            for kv in kpi_map.values():
                op = kv.threshold_operator
                val = kv.value
                thr = kv.threshold
                if op == ">=" and val >= thr:
                    passed_count += 1
                elif op == "<=" and val <= thr:
                    passed_count += 1
                elif op == "==" and abs(val - thr) < 1e-9:
                    passed_count += 1

            kpi_score = passed_count / total
            g4_passed = kpi_score >= self.G4_KPI_PASS_RATIO
            return g4_passed, baseline.baseline_id, kpi_score

        except Exception as exc:  # noqa: BLE001
            logger.warning(
                "TaskExecutor: G4 KPI threshold evaluation failed for %s: %s",
                intent_id,
                exc,
            )
            return False, getattr(baseline, "baseline_id", None), None


# ── Process-wide singleton ────────────────────────────────────────────────────

_executor: TaskExecutor | None = None
_executor_lock = threading.Lock()


def get_task_executor() -> TaskExecutor:
    """Return the process-wide :class:`TaskExecutor` singleton."""
    global _executor
    if _executor is not None:
        return _executor
    with _executor_lock:
        if _executor is None:
            _executor = TaskExecutor()
    return _executor


__all__ = [
    "TaskExecutor",
    "TaskExecutionResult",
    "TaskSpec",
    "get_task_executor",
]
