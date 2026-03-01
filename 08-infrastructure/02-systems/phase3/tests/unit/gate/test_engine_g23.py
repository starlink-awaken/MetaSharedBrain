from __future__ import annotations

from datetime import datetime, timezone
from types import MappingProxyType

import pytest
from event_bus.core.constants import GateLevel
from event_bus.gate.engine import EvaluationRequest, GateEngine
from event_bus.gate.evidence_collector import EvidenceCollector
from event_bus.gate.models import GateRegistry
from event_bus.gate.quality_guard import QualityGuard


def _make_engine() -> tuple[GateEngine, GateRegistry]:
    registry = GateRegistry()
    engine = GateEngine(
        registry=registry,
        collector=EvidenceCollector(),
        guard=QualityGuard(),
    )
    return engine, registry


def _make_request(
    *,
    gate_level: GateLevel,
    intent_id: str = "INT-20260220-801",
    raw_evidence: tuple[dict, ...],
) -> EvaluationRequest:
    return EvaluationRequest(
        intent_id=intent_id,
        gate_level=gate_level,
        evaluator="worker",
        raw_evidence=raw_evidence,
        metadata=MappingProxyType({}),
    )


def _evidence(
    *,
    evidence_type: str,
    ttl_seconds: int,
    quality_threshold: float,
    value: float,
) -> dict[str, object]:
    return {
        "evidence_type": evidence_type,
        "source": "auto",
        "owner": "system",
        "ttl_seconds": ttl_seconds,
        "quality_threshold": quality_threshold,
        "collection_method": "automated",
        "refresh_policy": "on_demand",
        "collected_at": datetime.now(tz=timezone.utc).isoformat(),
        "value": value,
    }


def _g1_evidence() -> tuple[dict, ...]:
    return (
        _evidence(
            evidence_type="schema_validation",
            ttl_seconds=1800,
            quality_threshold=1.00,
            value=1.00,
        ),
        _evidence(
            evidence_type="cross_ref_check",
            ttl_seconds=1800,
            quality_threshold=1.00,
            value=1.00,
        ),
    )


def _g2_evidence(test_coverage: float = 1.00, dependency: float = 0.95) -> tuple[dict, ...]:
    return (
        _evidence(
            evidence_type="test_coverage",
            ttl_seconds=3600,
            quality_threshold=0.80,
            value=test_coverage,
        ),
        _evidence(
            evidence_type="dependency_check",
            ttl_seconds=3600,
            quality_threshold=0.95,
            value=dependency,
        ),
    )


def _g3_evidence(layer: float = 1.00, integration: float = 0.95) -> tuple[dict, ...]:
    return (
        _evidence(
            evidence_type="layer_matrix_coverage",
            ttl_seconds=3600,
            quality_threshold=1.00,
            value=layer,
        ),
        _evidence(
            evidence_type="integration_check",
            ttl_seconds=3600,
            quality_threshold=0.95,
            value=integration,
        ),
    )


def _seed_passed_gate(
    registry: GateRegistry,
    *,
    level: GateLevel,
    intent_id: str,
    gate_id: str,
) -> None:
    instance = registry.create_instance(level=level, intent_id=intent_id, gate_id=gate_id)
    evaluating = instance.state_machine.transition("evaluating")
    passed = evaluating.transition("passed")
    registry.update_instance(gate_id, state_machine=passed, evaluator="worker", score=1.0)


def test_evaluation_request_accepts_g2_and_g3() -> None:
    g2_request = _make_request(gate_level=GateLevel.G2, raw_evidence=_g2_evidence())
    g3_request = _make_request(gate_level=GateLevel.G3, raw_evidence=_g3_evidence())

    assert g2_request.gate_level == GateLevel.G2
    assert g3_request.gate_level == GateLevel.G3


def test_evaluation_request_rejects_g4() -> None:
    with pytest.raises(ValueError, match="gate_level"):
        _make_request(gate_level=GateLevel.G4, raw_evidence=_g3_evidence())


def test_definition_timeout_uses_300_for_g0_g1() -> None:
    engine, _ = _make_engine()

    assert engine._definition_timeout(GateLevel.G0) == 300
    assert engine._definition_timeout(GateLevel.G1) == 300


def test_definition_timeout_uses_600_for_g2_g3() -> None:
    engine, _ = _make_engine()

    assert engine._definition_timeout(GateLevel.G2) == 600
    assert engine._definition_timeout(GateLevel.G3) == 600


def test_evaluate_g2_fails_closed_when_g1_not_passed() -> None:
    engine, _ = _make_engine()

    result = engine.evaluate(_make_request(gate_level=GateLevel.G2, raw_evidence=_g2_evidence()))

    assert result.passed is False
    assert "Sequential gate order violated" in result.reason
    assert "G2 requires prior G1 pass" in result.reason


def test_evaluate_g3_fails_closed_when_g2_not_passed() -> None:
    engine, registry = _make_engine()
    _seed_passed_gate(
        registry,
        level=GateLevel.G1,
        intent_id="INT-20260220-802",
        gate_id="G1-runtime-802",
    )

    result = engine.evaluate(
        _make_request(
            gate_level=GateLevel.G3,
            intent_id="INT-20260220-802",
            raw_evidence=_g3_evidence(),
        )
    )

    assert result.passed is False
    assert "Sequential gate order violated" in result.reason
    assert "G3 requires prior G2 pass" in result.reason


def test_evaluate_g2_passes_when_g1_passed_for_same_intent() -> None:
    engine, registry = _make_engine()
    intent_id = "INT-20260220-803"
    _seed_passed_gate(registry, level=GateLevel.G1, intent_id=intent_id, gate_id="G1-runtime-803")

    result = engine.evaluate(
        _make_request(gate_level=GateLevel.G2, intent_id=intent_id, raw_evidence=_g2_evidence())
    )

    assert result.passed is True
    assert result.level == GateLevel.G2
    assert result.score == 0.975
    assert result.threshold == 0.95


def test_evaluate_g3_passes_when_g2_passed_for_same_intent() -> None:
    engine, registry = _make_engine()
    intent_id = "INT-20260220-804"
    _seed_passed_gate(registry, level=GateLevel.G2, intent_id=intent_id, gate_id="G2-runtime-804")

    result = engine.evaluate(
        _make_request(gate_level=GateLevel.G3, intent_id=intent_id, raw_evidence=_g3_evidence())
    )

    assert result.passed is True
    assert result.level == GateLevel.G3
    assert result.score == 0.975
    assert result.threshold == 0.95


def test_evaluate_g2_uses_pass_score_threshold_metadata() -> None:
    engine, registry = _make_engine()
    intent_id = "INT-20260220-805"
    _seed_passed_gate(registry, level=GateLevel.G1, intent_id=intent_id, gate_id="G1-runtime-805")

    result = engine.evaluate(
        _make_request(gate_level=GateLevel.G2, intent_id=intent_id, raw_evidence=_g2_evidence())
    )

    assert result.threshold_metadata is not None
    assert result.threshold_metadata["definition_threshold"] == 0.8
    assert result.threshold_metadata["pass_score_threshold"] == 0.95
    assert result.threshold_metadata["applied_threshold"] == 0.95


def test_evaluate_g2_fails_when_pass_score_below_threshold_even_if_checks_pass() -> None:
    engine, registry = _make_engine()
    intent_id = "INT-20260220-806"
    _seed_passed_gate(registry, level=GateLevel.G1, intent_id=intent_id, gate_id="G1-runtime-806")

    result = engine.evaluate(
        _make_request(
            gate_level=GateLevel.G2,
            intent_id=intent_id,
            raw_evidence=_g2_evidence(test_coverage=0.80, dependency=0.95),
        )
    )

    assert result.passed is False
    assert result.score == 0.875
    assert result.threshold == 0.95
    assert "threshold not met" in result.reason.lower()


def test_sequential_check_is_scoped_by_intent_id() -> None:
    engine, registry = _make_engine()
    _seed_passed_gate(
        registry,
        level=GateLevel.G1,
        intent_id="INT-20260220-807",
        gate_id="G1-runtime-807",
    )

    result = engine.evaluate(
        _make_request(
            gate_level=GateLevel.G2,
            intent_id="INT-20260220-999",
            raw_evidence=_g2_evidence(),
        )
    )

    assert result.passed is False
    assert "INT-20260220-999" in result.reason
