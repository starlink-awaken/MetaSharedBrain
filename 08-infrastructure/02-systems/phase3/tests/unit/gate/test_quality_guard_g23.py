from __future__ import annotations

import time
from datetime import datetime, timedelta, timezone

from event_bus.core.constants import GateLevel
from event_bus.core.evidence_contract import Evidence
from event_bus.gate.evidence_collector import EvidenceBundle
from event_bus.gate.quality_guard import QualityGuard


def _make_evidence(
    ttl_seconds: int,
    quality_threshold: float,
    value: float,
    age_seconds: float = 60.0,
) -> Evidence:
    return Evidence(
        source="auto",
        owner="system",
        ttl_seconds=ttl_seconds,
        quality_threshold=quality_threshold,
        collection_method="automated",
        refresh_policy="on_demand",
        collected_at=datetime.now(tz=timezone.utc) - timedelta(seconds=age_seconds),
        value=value,
    )


def _make_bundle(
    gate_level: GateLevel,
    evidence_items: tuple[Evidence, ...],
    gate_id: str = "G2-runtime-001",
) -> EvidenceBundle:
    return EvidenceBundle(
        gate_id=gate_id,
        gate_level=gate_level,
        intent_id="INT-20260220-901",
        evidence_items=evidence_items,
        collected_at=time.time(),
        collector="test",
        metadata={},
    )


def test_g2_passes_when_checks_and_pass_score_pass() -> None:
    guard = QualityGuard()
    test_coverage = _make_evidence(ttl_seconds=3600, quality_threshold=0.80, value=1.0)
    dependency = _make_evidence(ttl_seconds=3600, quality_threshold=0.95, value=0.95)
    report = guard.check_bundle(_make_bundle(GateLevel.G2, (test_coverage, dependency)))

    assert report.passed is True
    assert report.pass_score_threshold == 0.95
    assert report.overall_pass_score == 0.975
    assert report.missing_types == frozenset()


def test_g2_fails_when_pass_score_below_gate_threshold() -> None:
    guard = QualityGuard()
    test_coverage = _make_evidence(ttl_seconds=3600, quality_threshold=0.80, value=0.80)
    dependency = _make_evidence(ttl_seconds=3600, quality_threshold=0.95, value=0.95)
    report = guard.check_bundle(_make_bundle(GateLevel.G2, (test_coverage, dependency)))

    assert all(check.passed for check in report.checks)
    assert report.overall_pass_score == 0.875
    assert report.passed is False


def test_g2_fails_when_dependency_check_below_threshold() -> None:
    guard = QualityGuard()
    test_coverage = _make_evidence(ttl_seconds=3600, quality_threshold=0.80, value=0.90)
    dependency = _make_evidence(ttl_seconds=3600, quality_threshold=0.95, value=0.90)
    report = guard.check_bundle(_make_bundle(GateLevel.G2, (test_coverage, dependency)))

    assert report.passed is False
    assert any(check.evidence_type == "dependency_check" for check in report.failed_checks)
    assert "dependency_check" in report.missing_types


def test_g2_fails_when_required_evidence_is_stale() -> None:
    guard = QualityGuard()
    stale_test_coverage = _make_evidence(
        ttl_seconds=3600,
        quality_threshold=0.80,
        value=1.0,
        age_seconds=3700,
    )
    dependency = _make_evidence(ttl_seconds=3600, quality_threshold=0.95, value=1.0)
    report = guard.check_bundle(_make_bundle(GateLevel.G2, (stale_test_coverage, dependency)))

    assert report.passed is False
    assert any(check.is_stale for check in report.failed_checks)


def test_g3_passes_with_strict_and_quality_constraints() -> None:
    guard = QualityGuard()
    layer = _make_evidence(ttl_seconds=3600, quality_threshold=1.00, value=1.00)
    integration = _make_evidence(ttl_seconds=3600, quality_threshold=0.95, value=0.95)
    report = guard.check_bundle(_make_bundle(GateLevel.G3, (layer, integration), "G3-runtime-001"))

    assert report.passed is True
    assert report.overall_pass_score == 0.975
    assert report.pass_score_threshold == 0.95


def test_g3_fails_when_layer_matrix_not_exact() -> None:
    guard = QualityGuard()
    layer = _make_evidence(ttl_seconds=3600, quality_threshold=1.00, value=0.99)
    integration = _make_evidence(ttl_seconds=3600, quality_threshold=0.95, value=1.00)
    report = guard.check_bundle(_make_bundle(GateLevel.G3, (layer, integration), "G3-runtime-002"))

    assert report.passed is False
    assert any(check.evidence_type == "layer_matrix_coverage" for check in report.failed_checks)


def test_g3_fails_when_quality_score_below_pass_score_threshold() -> None:
    guard = QualityGuard()
    layer = _make_evidence(ttl_seconds=3600, quality_threshold=1.00, value=1.00)
    integration = _make_evidence(ttl_seconds=3600, quality_threshold=0.95, value=0.95)
    bonus = _make_evidence(ttl_seconds=3600, quality_threshold=0.80, value=0.80)
    report = guard.check_bundle(
        _make_bundle(GateLevel.G3, (layer, integration, bonus), "G3-runtime-003")
    )

    assert all(check.passed for check in report.checks)
    assert report.overall_pass_score < 0.95
    assert report.passed is False


def test_g2_assigns_test_coverage_when_080_signature_is_ambiguous() -> None:
    guard = QualityGuard()
    ambiguous = _make_evidence(ttl_seconds=3600, quality_threshold=0.80, value=0.90)
    dependency = _make_evidence(ttl_seconds=3600, quality_threshold=0.95, value=0.95)
    report = guard.check_bundle(_make_bundle(GateLevel.G2, (ambiguous, dependency)))

    evidence_types = {check.evidence_type for check in report.checks}
    assert "test_coverage" in evidence_types
    assert "constitutional_alignment" not in evidence_types


def test_g3_assigns_integration_check_when_095_signature_is_ambiguous() -> None:
    guard = QualityGuard()
    layer = _make_evidence(ttl_seconds=3600, quality_threshold=1.00, value=1.00)
    ambiguous_095 = _make_evidence(ttl_seconds=3600, quality_threshold=0.95, value=0.97)
    report = guard.check_bundle(
        _make_bundle(GateLevel.G3, (layer, ambiguous_095), "G3-runtime-004")
    )

    evidence_types = {check.evidence_type for check in report.checks}
    assert "integration_check" in evidence_types
    assert "dependency_check" not in evidence_types


def test_g2_check_results_expose_float_pass_score() -> None:
    guard = QualityGuard()
    test_coverage = _make_evidence(ttl_seconds=3600, quality_threshold=0.80, value=0.84)
    dependency = _make_evidence(ttl_seconds=3600, quality_threshold=0.95, value=0.96)
    report = guard.check_bundle(_make_bundle(GateLevel.G2, (test_coverage, dependency)))

    assert all(isinstance(check.pass_score, float) for check in report.checks)
    assert report.checks[0].pass_score == 0.84
    assert report.checks[1].pass_score == 0.96


def test_check_threshold_uses_float_pass_score_for_g23_signatures() -> None:
    guard = QualityGuard()
    evidence = _make_evidence(ttl_seconds=3600, quality_threshold=0.95, value=0.97)
    result = guard.check_threshold(evidence)

    assert result.passed is True
    assert result.pass_score == 0.97
