"""G0-G3 gate evaluation engine.

Orchestrates: collect -> quality check -> evaluate -> record.
Fail-closed, deterministic GateResult output.
"""

from __future__ import annotations

__all__ = (
    "EvaluationRequest",
    "EvaluationContext",
    "GateEngine",
    "get_gate_engine",
)

import threading
import time
from collections.abc import Mapping
from dataclasses import dataclass, replace
from types import MappingProxyType

from event_bus.core.constants import GateLevel
from event_bus.core.id_validator import InvalidIdError
from event_bus.core.raci_enforcer import RaciEnforcer
from event_bus.gate.evidence_collector import (
    CollectionResult,
    EvidenceCollector,
    get_evidence_collector,
)
from event_bus.gate.models import (
    GateDefinition,
    GateRegistry,
    GateResult,
    create_gate_id,
    get_gate_registry,
)
from event_bus.gate.quality_guard import QualityGuard, QualityReport, get_quality_guard

_RACI_FALLBACK_ACTION_BY_ROLE: Mapping[str, str] = MappingProxyType(
    {
        "prime": "approve_constitutional",
        "governor": "validate_constitutional",
        "board": "approve_rfc",
        "architect": "approve_technical",
        "squad_lead": "report_status",
        "worker": "submit_evidence",
    }
)


@dataclass(frozen=True, slots=True)
class EvaluationRequest:
    """Input to a gate evaluation."""

    intent_id: str
    gate_level: GateLevel
    evaluator: str
    raw_evidence: tuple[dict, ...]
    metadata: Mapping[str, object]

    def __post_init__(self) -> None:
        from event_bus.core.id_validator import IdValidator

        try:
            IdValidator.validate_strict(self.intent_id, "intent_id")
        except InvalidIdError as exc:
            raise ValueError(str(exc)) from exc

        if self.gate_level not in (GateLevel.G0, GateLevel.G1, GateLevel.G2, GateLevel.G3):
            raise ValueError(
                "gate_level must be GateLevel.G0, GateLevel.G1, GateLevel.G2, or GateLevel.G3."
            )
        if not isinstance(self.evaluator, str) or self.evaluator.strip() == "":
            raise ValueError("evaluator must be non-empty")
        if not isinstance(self.raw_evidence, tuple):
            raise ValueError("raw_evidence must be a tuple[dict, ...].")
        if any(not isinstance(item, dict) for item in self.raw_evidence):
            raise ValueError("raw_evidence must contain only dict items.")
        if not isinstance(self.metadata, Mapping):
            raise ValueError("metadata must be a mapping.")

        object.__setattr__(self, "metadata", MappingProxyType(dict(self.metadata)))


@dataclass(frozen=True, slots=True)
class EvaluationContext:
    """Internal context tracking an in-progress evaluation."""

    gate_id: str
    request: EvaluationRequest
    started_at: float
    collection_result: CollectionResult | None
    quality_report: QualityReport | None
    result: GateResult | None
    error: str | None


class GateEngine:
    """Orchestrates G0-G3 gate evaluation.

    Thread-safe. Fail-closed: any error -> GateResult(passed=False).
    Timeout: definition-driven (300s for G0/G1, 600s for G2/G3).
    """

    TIMEOUT_SECONDS = 300

    _PREVIOUS_LEVEL_BY_LEVEL: Mapping[GateLevel, GateLevel] = MappingProxyType(
        {
            GateLevel.G2: GateLevel.G1,
            GateLevel.G3: GateLevel.G2,
        }
    )

    def __init__(
        self,
        registry: GateRegistry | None = None,
        collector: EvidenceCollector | None = None,
        guard: QualityGuard | None = None,
        enforcer: RaciEnforcer | None = None,
    ) -> None:
        self._registry = registry or get_gate_registry()
        self._collector = collector or get_evidence_collector()
        self._guard = guard or get_quality_guard()
        self._enforcer = enforcer or RaciEnforcer()
        self._lock = threading.Lock()
        self._contexts: dict[str, EvaluationContext] = {}

    def evaluate(self, request: EvaluationRequest) -> GateResult:
        """Run a complete gate evaluation with deterministic fail-closed behavior."""
        gate_id = create_gate_id(request.gate_level)
        started_at = time.time()
        context = EvaluationContext(
            gate_id=gate_id,
            request=request,
            started_at=started_at,
            collection_result=None,
            quality_report=None,
            result=None,
            error=None,
        )
        self._store_context(context)

        try:
            timeout_seconds = self._definition_timeout(request.gate_level)

            self._raise_if_timed_out(started_at, timeout_seconds)

            prerequisite_error = self._check_sequential_prerequisite(request)
            if prerequisite_error is not None:
                threshold, threshold_metadata = self._resolve_thresholds(request.gate_level)
                return self._finalize_result(
                    context=context,
                    passed=False,
                    score=0.0,
                    threshold=threshold,
                    threshold_metadata=threshold_metadata,
                    evidence_count=0,
                    reason=prerequisite_error,
                )

            auth_result = self._authorize_request(request)
            if not auth_result.authorized:
                reason = f"Authorization failed: {auth_result.reason}"
                threshold, threshold_metadata = self._resolve_thresholds(request.gate_level)
                return self._finalize_result(
                    context=context,
                    passed=False,
                    score=0.0,
                    threshold=threshold,
                    threshold_metadata=threshold_metadata,
                    evidence_count=0,
                    reason=reason,
                )

            instance = self._registry.create_instance(
                level=request.gate_level,
                intent_id=request.intent_id,
                gate_id=gate_id,
                metadata=dict(request.metadata),
            )
            evaluating_machine = instance.state_machine.transition("evaluating")
            self._registry.update_instance(gate_id, state_machine=evaluating_machine)

            self._raise_if_timed_out(started_at, timeout_seconds)
            collection_result = self._collector.collect_for_gate(
                gate_id=gate_id,
                gate_level=request.gate_level,
                intent_id=request.intent_id,
                raw_evidence=request.raw_evidence,
                collector=request.evaluator,
                metadata=dict(request.metadata),
            )
            context = self._update_context(context, collection_result=collection_result)

            self._raise_if_timed_out(started_at, timeout_seconds)
            if not collection_result.success or collection_result.bundle is None:
                reason = self._build_reason(
                    quality_report=None,
                    collection_result=collection_result,
                    passed=False,
                )
                threshold, threshold_metadata = self._resolve_thresholds(request.gate_level)
                return self._finalize_result(
                    context=context,
                    passed=False,
                    score=0.0,
                    threshold=threshold,
                    threshold_metadata=threshold_metadata,
                    evidence_count=0,
                    reason=reason,
                )

            quality_report = self._guard.check_bundle(collection_result.bundle)
            context = self._update_context(context, quality_report=quality_report)
            self._raise_if_timed_out(started_at, timeout_seconds)

            score = self._compute_score(quality_report)
            threshold = self._resolve_pass_threshold(instance.definition)
            threshold_metadata = self._build_threshold_metadata(instance.definition, threshold)
            passed = bool(quality_report.passed and score >= threshold)
            reason = self._build_reason(
                quality_report=quality_report,
                collection_result=collection_result,
                passed=passed,
            )

            return self._finalize_result(
                context=context,
                passed=passed,
                score=score,
                threshold=threshold,
                threshold_metadata=threshold_metadata,
                evidence_count=len(collection_result.bundle.evidence_items),
                reason=reason,
            )
        except TimeoutError:
            threshold, threshold_metadata = self._resolve_thresholds(request.gate_level)
            return self._finalize_result(
                context=context,
                passed=False,
                score=0.0,
                threshold=threshold,
                threshold_metadata=threshold_metadata,
                evidence_count=0,
                reason="Evaluation timeout",
                error="Evaluation timeout",
            )
        except Exception as exc:
            threshold, threshold_metadata = self._resolve_thresholds(request.gate_level)
            return self._finalize_result(
                context=context,
                passed=False,
                score=0.0,
                threshold=threshold,
                threshold_metadata=threshold_metadata,
                evidence_count=0,
                reason=f"Evaluation failed closed: {exc}",
                error=str(exc),
            )

    def _authorize_request(self, request: EvaluationRequest):
        role = request.evaluator
        resource = f"gate:{request.gate_level.name}"

        try:
            result = self._enforcer.authorize(role=role, action="evaluate", resource=resource)  # type: ignore[call-arg]
        except TypeError:
            result = self._enforcer.authorize(role=role, action="evaluate")

        if result.authorized:
            return result

        if result.reason != "unknown action":
            return result

        fallback_action = _RACI_FALLBACK_ACTION_BY_ROLE.get(role)
        if fallback_action is None:
            return result

        try:
            return self._enforcer.authorize(
                role=role,
                action=fallback_action,
                resource=resource,  # type: ignore[call-arg]
            )
        except TypeError:
            return self._enforcer.authorize(role=role, action=fallback_action)

    def _resolve_thresholds(self, gate_level: GateLevel) -> tuple[float, Mapping[str, float]]:
        definition = self._registry.get_definition(gate_level)
        threshold = self._resolve_pass_threshold(definition)
        return threshold, self._build_threshold_metadata(definition, threshold)

    @staticmethod
    def _resolve_pass_threshold(definition: GateDefinition) -> float:
        if definition.pass_score is not None:
            return definition.pass_score
        return definition.threshold

    @staticmethod
    def _build_threshold_metadata(
        definition: GateDefinition,
        applied_threshold: float,
    ) -> Mapping[str, float]:
        metadata: dict[str, float] = {
            "definition_threshold": float(definition.threshold),
            "applied_threshold": float(applied_threshold),
        }
        if definition.pass_score is not None:
            metadata["pass_score_threshold"] = float(definition.pass_score)
        return MappingProxyType(metadata)

    def _definition_timeout(self, gate_level: GateLevel) -> int:
        definition = self._registry.get_definition(gate_level)
        return int(definition.timeout_seconds)

    @classmethod
    def _raise_if_timed_out(cls, started_at: float, timeout_seconds: int) -> None:
        effective_timeout = timeout_seconds if timeout_seconds > 0 else cls.TIMEOUT_SECONDS
        if time.time() - started_at > effective_timeout:
            raise TimeoutError("Evaluation timeout")

    def _check_sequential_prerequisite(self, request: EvaluationRequest) -> str | None:
        previous_level = self._PREVIOUS_LEVEL_BY_LEVEL.get(request.gate_level)
        if previous_level is None:
            return None

        passed_instances = self._registry.list_instances(level=previous_level, state="passed")
        matched = [
            instance for instance in passed_instances if instance.intent_id == request.intent_id
        ]
        if matched:
            return None

        return (
            "Sequential gate order violated: "
            f"{request.gate_level.value} requires prior {previous_level.value} pass "
            f"for intent {request.intent_id}."
        )

    def _finalize_result(
        self,
        *,
        context: EvaluationContext,
        passed: bool,
        score: float,
        threshold: float,
        threshold_metadata: Mapping[str, float] | None,
        evidence_count: int,
        reason: str,
        error: str | None = None,
    ) -> GateResult:
        result = GateResult(
            gate_id=context.gate_id,
            level=context.request.gate_level,
            passed=passed,
            score=score,
            threshold=threshold,
            threshold_metadata=threshold_metadata,
            evidence_count=evidence_count,
            evaluator=context.request.evaluator,
            evaluated_at=time.time(),
            reason=reason,
        )

        state_name = "passed" if passed else "failed"
        instance = self._registry.get_instance(context.gate_id)
        if instance is not None and instance.state_machine.can_transition(state_name):
            refs = self._build_evidence_refs(context)
            updated_machine = instance.state_machine.transition(state_name)
            self._registry.update_instance(
                context.gate_id,
                state_machine=updated_machine,
                evaluator=context.request.evaluator,
                score=score,
                evaluated_at=result.evaluated_at,
                evidence_refs=refs,
            )

        updated_context = replace(context, result=result, error=error)
        self._store_context(updated_context)
        return result

    @staticmethod
    def _build_evidence_refs(context: EvaluationContext) -> tuple[str, ...]:
        bundle = context.collection_result.bundle if context.collection_result else None
        if bundle is None:
            return ()
        return tuple(f"EVID-{index + 1:03d}" for index, _ in enumerate(bundle.evidence_items))

    def _store_context(self, context: EvaluationContext) -> None:
        with self._lock:
            self._contexts[context.gate_id] = context

    def _update_context(self, context: EvaluationContext, **updates: object) -> EvaluationContext:
        updated = replace(context, **updates)
        self._store_context(updated)
        return updated

    def _compute_score(self, quality_report: QualityReport) -> float:
        """Compute gate score from quality report."""
        if not quality_report.checks:
            return 0.0
        if quality_report.gate_level in {GateLevel.G2, GateLevel.G3}:
            return quality_report.overall_pass_score
        passed = sum(1 for check in quality_report.checks if check.passed)
        return passed / len(quality_report.checks)

    @staticmethod
    def _build_reason(
        quality_report: QualityReport | None,
        collection_result: CollectionResult,
        passed: bool,
    ) -> str:
        """Build human-readable reason string for GateResult."""
        if not collection_result.success:
            joined_errors = "; ".join(collection_result.errors)
            return f"Evidence collection failed: {joined_errors}"

        if quality_report is None:
            return "Quality check failed: unknown"

        if not quality_report.passed or not passed:
            parts: list[str] = []
            if quality_report.missing_types:
                missing = ", ".join(sorted(quality_report.missing_types))
                parts.append(f"missing: {missing}")
            if quality_report.failed_checks:
                failed_types = ", ".join(
                    item.evidence_type for item in quality_report.failed_checks
                )
                parts.append(f"failed: {failed_types}")
            if not parts:
                parts.append("threshold not met")
            return f"Quality check failed: {'; '.join(parts)}"

        return "All quality checks passed"

    def get_context(self, gate_id: str) -> EvaluationContext | None:
        """Retrieve evaluation context for a gate (for inspection/debugging)."""
        with self._lock:
            return self._contexts.get(gate_id)


_engine: GateEngine | None = None
_engine_lock = threading.Lock()


def get_gate_engine() -> GateEngine:
    """Return process-wide GateEngine singleton."""
    global _engine
    if _engine is not None:
        return _engine
    with _engine_lock:
        if _engine is None:
            _engine = GateEngine()
    return _engine
