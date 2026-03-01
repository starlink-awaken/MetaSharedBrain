from __future__ import annotations

import threading
import time
from dataclasses import FrozenInstanceError
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from event_bus.core.constants import GateLevel
from event_bus.gate import engine as engine_module
from event_bus.gate.engine import EvaluationContext, EvaluationRequest, GateEngine, get_gate_engine
from event_bus.gate.evidence_collector import CollectionResult, EvidenceBundle, EvidenceCollector
from event_bus.gate.models import GateRegistry
from event_bus.gate.quality_guard import QualityCheckResult, QualityGuard, QualityReport


def _make_request(
    intent_id: str = "INT-20260220-001",
    gate_level: GateLevel = GateLevel.G0,
    evaluator: str = "worker",
    raw_evidence: tuple[dict, ...] = (),
    metadata: dict | None = None,
) -> EvaluationRequest:
    return EvaluationRequest(
        intent_id=intent_id,
        gate_level=gate_level,
        evaluator=evaluator,
        raw_evidence=raw_evidence,
        metadata=metadata or {},
    )


def _make_g0_evidence() -> tuple[dict, ...]:
    return (
        {
            "source": "auto",
            "owner": "system",
            "ttl_seconds": 3600,
            "quality_threshold": 0.80,
            "collection_method": "automated",
            "refresh_policy": "on_demand",
            "collected_at": datetime.now(tz=timezone.utc).isoformat(),
            "value": 0.90,
        },
    )


def _make_g1_evidence() -> tuple[dict, ...]:
    now = datetime.now(tz=timezone.utc).isoformat()
    return (
        {
            "source": "auto",
            "owner": "system",
            "ttl_seconds": 1800,
            "quality_threshold": 1.00,
            "collection_method": "automated",
            "refresh_policy": "on_demand",
            "collected_at": now,
            "value": 1.00,
        },
        {
            "source": "auto",
            "owner": "system",
            "ttl_seconds": 1800,
            "quality_threshold": 1.00,
            "collection_method": "automated",
            "refresh_policy": "on_demand",
            "collected_at": now,
            "value": 1.00,
        },
    )


def _make_engine() -> GateEngine:
    return GateEngine(
        registry=GateRegistry(),
        collector=EvidenceCollector(),
        guard=QualityGuard(),
    )


def _run_g0_pass(engine: GateEngine) -> object:
    request = _make_request(raw_evidence=_make_g0_evidence())
    return engine.evaluate(request)


def _make_context() -> EvaluationContext:
    request = _make_request(raw_evidence=_make_g0_evidence())
    return EvaluationContext(
        gate_id="G0-20260220-001",
        request=request,
        started_at=time.time(),
        collection_result=None,
        quality_report=None,
        result=None,
        error=None,
    )


def _quality_report(checks: tuple[QualityCheckResult, ...]) -> QualityReport:
    failed = tuple(check for check in checks if not check.passed)
    return QualityReport(
        gate_id="G0-20260220-900",
        gate_level=GateLevel.G0,
        passed=len(failed) == 0,
        checks=checks,
        failed_checks=failed,
        missing_types=frozenset(),
        total_evidence=len(checks),
        checked_at=time.time(),
        summary="test",
    )


def test_evaluation_request_creation_and_frozen_validation() -> None:
    request = _make_request(raw_evidence=_make_g0_evidence(), metadata={"k": "v"})
    assert request.evaluator == "worker"
    assert request.metadata["k"] == "v"
    with pytest.raises(FrozenInstanceError):
        request.evaluator = "architect"  # type: ignore[misc]


def test_evaluation_request_with_invalid_intent_id_raises_value_error() -> None:
    with pytest.raises(ValueError, match="Invalid intent_id"):
        _make_request(intent_id="BAD", raw_evidence=_make_g0_evidence())


def test_evaluation_request_with_empty_evaluator_raises_value_error() -> None:
    with pytest.raises(ValueError, match="evaluator"):
        _make_request(evaluator="", raw_evidence=_make_g0_evidence())


def test_evaluation_context_creation() -> None:
    context = _make_context()
    assert context.gate_id == "G0-20260220-001"
    assert context.result is None


def test_evaluate_g0_with_valid_evidence_returns_passed_true() -> None:
    engine = _make_engine()
    result = engine.evaluate(_make_request(raw_evidence=_make_g0_evidence()))
    assert result.passed is True


def test_evaluate_g0_with_no_evidence_returns_passed_false() -> None:
    engine = _make_engine()
    result = engine.evaluate(_make_request(raw_evidence=()))
    assert result.passed is False
    assert "Evidence collection failed" in result.reason


def test_evaluate_g0_with_below_threshold_evidence_returns_passed_false() -> None:
    engine = _make_engine()
    bad = dict(_make_g0_evidence()[0])
    bad["value"] = 0.50
    result = engine.evaluate(_make_request(raw_evidence=(bad,)))
    assert result.passed is False
    assert "Evidence collection failed" in result.reason


def test_evaluate_g1_with_valid_evidence_returns_passed_true() -> None:
    engine = _make_engine()
    result = engine.evaluate(
        _make_request(gate_level=GateLevel.G1, raw_evidence=_make_g1_evidence())
    )
    assert result.passed is True


def test_evaluate_g1_with_missing_cross_ref_check_returns_passed_false() -> None:
    engine = _make_engine()
    single = (_make_g1_evidence()[0],)
    result = engine.evaluate(_make_request(gate_level=GateLevel.G1, raw_evidence=single))
    assert result.passed is False
    assert "missing" in result.reason.lower() or "collection failed" in result.reason.lower()


def test_evaluate_g1_with_one_below_threshold_returns_passed_false() -> None:
    engine = _make_engine()
    first, second = _make_g1_evidence()
    bad_second = dict(second)
    bad_second["value"] = 0.20
    result = engine.evaluate(
        _make_request(gate_level=GateLevel.G1, raw_evidence=(first, bad_second))
    )
    assert result.passed is False


def test_gate_result_has_correct_fields_after_evaluation() -> None:
    engine = _make_engine()
    result = engine.evaluate(_make_request(raw_evidence=_make_g0_evidence()))
    assert result.gate_id.startswith("G0-")
    assert result.level == GateLevel.G0
    assert result.evaluator == "worker"
    assert result.evaluated_at > 0


def test_gate_result_reason_is_non_empty_string() -> None:
    engine = _make_engine()
    result = _run_g0_pass(engine)
    assert isinstance(result.reason, str)
    assert result.reason != ""


def test_gate_result_score_in_zero_to_one_range() -> None:
    engine = _make_engine()
    result = _run_g0_pass(engine)
    assert 0.0 <= result.score <= 1.0


def test_get_context_returns_evaluation_context_after_evaluate() -> None:
    engine = _make_engine()
    result = _run_g0_pass(engine)
    context = engine.get_context(result.gate_id)
    assert context is not None
    assert context.result is not None
    assert context.result.gate_id == result.gate_id


def test_get_context_returns_none_for_unknown_gate_id() -> None:
    engine = _make_engine()
    assert engine.get_context("G0-unknown-999") is None


def test_compute_score_with_all_passed_returns_one() -> None:
    engine = _make_engine()
    checks = (
        QualityCheckResult("constitutional_alignment", True, "OK", 1.0, 0.8, False, 10.0),
        QualityCheckResult("schema_validation", True, "OK", 1.0, 1.0, False, 10.0),
    )
    score = engine._compute_score(_quality_report(checks))
    assert score == 1.0


def test_compute_score_with_none_passed_returns_zero() -> None:
    engine = _make_engine()
    checks = (
        QualityCheckResult("constitutional_alignment", False, "bad", 0.5, 0.8, False, 10.0),
        QualityCheckResult("schema_validation", False, "bad", 0.5, 1.0, False, 10.0),
    )
    score = engine._compute_score(_quality_report(checks))
    assert score == 0.0


def test_compute_score_with_empty_checks_returns_zero() -> None:
    engine = _make_engine()
    score = engine._compute_score(_quality_report(()))
    assert score == 0.0


def test_get_gate_engine_singleton_returns_same_instance() -> None:
    with patch.object(engine_module, "_engine", None):
        first = get_gate_engine()
        second = get_gate_engine()
    assert first is second


def test_thread_safety_with_concurrent_evaluate_calls() -> None:
    engine = _make_engine()
    results: list[bool] = []
    lock = threading.Lock()

    def _worker(index: int) -> None:
        request = _make_request(
            intent_id=f"INT-20260220-{index + 300:03d}",
            raw_evidence=_make_g0_evidence(),
        )
        result = engine.evaluate(request)
        with lock:
            results.append(result.passed)

    threads = [threading.Thread(target=_worker, args=(idx,)) for idx in range(20)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    assert len(results) == 20
    assert all(results)


def test_evaluate_with_di_mock_collector_failure_returns_passed_false() -> None:
    class FailingCollector:
        def collect_for_gate(self, **_: object) -> CollectionResult:
            return CollectionResult(
                bundle=None,
                success=False,
                errors=("collector down",),
                missing_types=frozenset({"constitutional_alignment"}),
                collection_duration_seconds=0.01,
            )

    engine = GateEngine(
        registry=GateRegistry(),
        collector=FailingCollector(),
        guard=QualityGuard(),
    )
    result = engine.evaluate(_make_request(raw_evidence=_make_g0_evidence()))
    assert result.passed is False
    assert "collector down" in result.reason


def test_evaluate_with_di_mock_quality_guard_failure_returns_passed_false() -> None:
    class AlwaysAuthorizeEnforcer:
        def authorize(self, **_: object) -> SimpleNamespace:
            return SimpleNamespace(authorized=True, reason="authorized")

    class FailingQualityGuard:
        def check_bundle(self, bundle: EvidenceBundle) -> QualityReport:
            check = QualityCheckResult(
                evidence_type="constitutional_alignment",
                passed=False,
                reason="forced failure",
                value=0.4,
                threshold=0.8,
                is_stale=False,
                ttl_remaining_seconds=100.0,
            )
            return QualityReport(
                gate_id=bundle.gate_id,
                gate_level=bundle.gate_level,
                passed=False,
                checks=(check,),
                failed_checks=(check,),
                missing_types=frozenset(),
                total_evidence=len(bundle.evidence_items),
                checked_at=time.time(),
                summary="forced quality fail",
            )

    engine = GateEngine(
        registry=GateRegistry(),
        collector=EvidenceCollector(),
        guard=FailingQualityGuard(),
        enforcer=AlwaysAuthorizeEnforcer(),
    )
    result = engine.evaluate(_make_request(raw_evidence=_make_g0_evidence()))
    assert result.passed is False
    assert "Quality check failed" in result.reason


def test_evaluate_timeout_fail_closed_returns_failed_result() -> None:
    engine = _make_engine()
    request = _make_request(raw_evidence=_make_g0_evidence())

    with patch.object(engine, "_raise_if_timed_out", side_effect=[None, TimeoutError()]):
        result = engine.evaluate(request)

    assert result.passed is False
    assert result.reason == "Evaluation timeout"


def test_evaluate_authorization_failure_returns_fail_closed() -> None:
    class DenyEnforcer:
        def authorize(self, **_: object) -> SimpleNamespace:
            return SimpleNamespace(authorized=False, reason="denied")

    engine = GateEngine(
        registry=GateRegistry(),
        collector=EvidenceCollector(),
        guard=QualityGuard(),
        enforcer=DenyEnforcer(),
    )
    result = engine.evaluate(_make_request(raw_evidence=_make_g0_evidence()))
    assert result.passed is False
    assert "Authorization failed" in result.reason
