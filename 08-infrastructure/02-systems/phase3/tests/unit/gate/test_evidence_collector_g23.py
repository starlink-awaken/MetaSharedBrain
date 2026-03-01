from __future__ import annotations

from datetime import datetime, timedelta

from event_bus.core.constants import GateLevel
from event_bus.gate.evidence_collector import EvidenceCollector


def _make_raw_evidence(
    *,
    ttl_seconds: int,
    quality_threshold: float,
    value: float,
    evidence_type: str | None = None,
    collected_at_iso: str | None = None,
) -> dict[str, object]:
    payload: dict[str, object] = {
        "source": "auto",
        "owner": "system",
        "ttl_seconds": ttl_seconds,
        "quality_threshold": quality_threshold,
        "collection_method": "automated",
        "refresh_policy": "on_demand",
        "collected_at_iso": collected_at_iso or datetime.now().isoformat(),
        "value": value,
    }
    if evidence_type is not None:
        payload["evidence_type"] = evidence_type
    return payload


def _g2_test_coverage(
    *,
    value: float = 0.85,
    evidence_type: str | None = "test_coverage",
    collected_at_iso: str | None = None,
) -> dict[str, object]:
    return _make_raw_evidence(
        ttl_seconds=3600,
        quality_threshold=0.80,
        value=value,
        evidence_type=evidence_type,
        collected_at_iso=collected_at_iso,
    )


def _g2_dependency_check(
    *,
    value: float = 0.96,
    evidence_type: str | None = "dependency_check",
    collected_at_iso: str | None = None,
) -> dict[str, object]:
    return _make_raw_evidence(
        ttl_seconds=3600,
        quality_threshold=0.95,
        value=value,
        evidence_type=evidence_type,
        collected_at_iso=collected_at_iso,
    )


def _g3_layer_matrix_coverage(
    *,
    value: float = 1.00,
    evidence_type: str | None = "layer_matrix_coverage",
    collected_at_iso: str | None = None,
) -> dict[str, object]:
    return _make_raw_evidence(
        ttl_seconds=3600,
        quality_threshold=1.00,
        value=value,
        evidence_type=evidence_type,
        collected_at_iso=collected_at_iso,
    )


def _g3_integration_check(
    *,
    value: float = 0.97,
    evidence_type: str | None = "integration_check",
    collected_at_iso: str | None = None,
) -> dict[str, object]:
    return _make_raw_evidence(
        ttl_seconds=3600,
        quality_threshold=0.95,
        value=value,
        evidence_type=evidence_type,
        collected_at_iso=collected_at_iso,
    )


def test_collect_g2_with_valid_evidence_succeeds() -> None:
    collector = EvidenceCollector()
    result = collector.collect_g2(
        gate_id="G2-runtime-100",
        intent_id="INT-20260220-100",
        raw_evidence=[_g2_test_coverage(), _g2_dependency_check()],
    )
    assert result.success is True
    assert result.bundle is not None
    assert result.bundle.gate_level == GateLevel.G2


def test_collect_g2_missing_dependency_check_fails() -> None:
    collector = EvidenceCollector()
    result = collector.collect_g2(
        gate_id="G2-runtime-101",
        intent_id="INT-20260220-101",
        raw_evidence=[_g2_test_coverage()],
    )
    assert result.success is False
    assert "dependency_check" in result.missing_types


def test_collect_g2_with_below_threshold_dependency_check_fails() -> None:
    collector = EvidenceCollector()
    result = collector.collect_g2(
        gate_id="G2-runtime-102",
        intent_id="INT-20260220-102",
        raw_evidence=[_g2_test_coverage(), _g2_dependency_check(value=0.94)],
    )
    assert result.success is False
    assert any("below quality threshold" in err for err in result.errors)


def test_collect_g2_with_stale_test_coverage_fails() -> None:
    collector = EvidenceCollector()
    stale_at = (datetime.now() - timedelta(seconds=3601)).isoformat()
    result = collector.collect_g2(
        gate_id="G2-runtime-103",
        intent_id="INT-20260220-103",
        raw_evidence=[_g2_test_coverage(collected_at_iso=stale_at), _g2_dependency_check()],
    )
    assert result.success is False
    assert any("stale" in err for err in result.errors)


def test_collect_g3_with_valid_evidence_succeeds() -> None:
    collector = EvidenceCollector()
    result = collector.collect_g3(
        gate_id="G3-runtime-110",
        intent_id="INT-20260220-110",
        raw_evidence=[_g3_layer_matrix_coverage(), _g3_integration_check()],
    )
    assert result.success is True
    assert result.bundle is not None
    assert result.bundle.gate_level == GateLevel.G3


def test_collect_g3_missing_layer_matrix_coverage_fails() -> None:
    collector = EvidenceCollector()
    result = collector.collect_g3(
        gate_id="G3-runtime-111",
        intent_id="INT-20260220-111",
        raw_evidence=[_g3_integration_check()],
    )
    assert result.success is False
    assert "layer_matrix_coverage" in result.missing_types


def test_collect_g3_with_below_threshold_layer_matrix_coverage_fails() -> None:
    collector = EvidenceCollector()
    result = collector.collect_g3(
        gate_id="G3-runtime-112",
        intent_id="INT-20260220-112",
        raw_evidence=[_g3_layer_matrix_coverage(value=0.99), _g3_integration_check()],
    )
    assert result.success is False
    assert any("below quality threshold" in err for err in result.errors)


def test_collect_g3_with_stale_integration_check_fails() -> None:
    collector = EvidenceCollector()
    stale_at = (datetime.now() - timedelta(seconds=3601)).isoformat()
    result = collector.collect_g3(
        gate_id="G3-runtime-113",
        intent_id="INT-20260220-113",
        raw_evidence=[
            _g3_layer_matrix_coverage(),
            _g3_integration_check(collected_at_iso=stale_at),
        ],
    )
    assert result.success is False
    assert any("stale" in err for err in result.errors)


def test_collect_for_gate_g2_without_evidence_type_resolves_contract() -> None:
    collector = EvidenceCollector()
    result = collector.collect_for_gate(
        gate_id="G2-runtime-120",
        gate_level=GateLevel.G2,
        intent_id="INT-20260220-120",
        raw_evidence=[
            _g2_test_coverage(evidence_type=None),
            _g2_dependency_check(evidence_type=None),
        ],
    )
    assert result.success is True


def test_collect_for_gate_g3_without_evidence_type_resolves_contract() -> None:
    collector = EvidenceCollector()
    result = collector.collect_for_gate(
        gate_id="G3-runtime-121",
        gate_level=GateLevel.G3,
        intent_id="INT-20260220-121",
        raw_evidence=[
            _g3_layer_matrix_coverage(evidence_type=None),
            _g3_integration_check(evidence_type=None),
        ],
    )
    assert result.success is True


def test_collect_for_gate_rejects_unknown_evidence_type() -> None:
    collector = EvidenceCollector()
    result = collector.collect_g2(
        gate_id="G2-runtime-122",
        intent_id="INT-20260220-122",
        raw_evidence=[
            _g2_test_coverage(evidence_type="unknown_type"),
            _g2_dependency_check(),
        ],
    )
    assert result.success is False
    assert any("Unknown evidence_type" in err for err in result.errors)


def test_collect_for_gate_rejects_mismatched_evidence_type_contract() -> None:
    collector = EvidenceCollector()
    result = collector.collect_g2(
        gate_id="G2-runtime-123",
        intent_id="INT-20260220-123",
        raw_evidence=[
            _g2_test_coverage(evidence_type="dependency_check"),
            _g2_dependency_check(),
        ],
    )
    assert result.success is False
    assert any("does not match evidence_type" in err for err in result.errors)
