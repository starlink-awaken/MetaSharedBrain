from __future__ import annotations

import threading
import time
from dataclasses import FrozenInstanceError
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

import pytest
from event_bus.core.constants import GateLevel
from event_bus.core.evidence_contract import Evidence, EvidenceContract
from event_bus.gate import quality_guard as quality_guard_module
from event_bus.gate.evidence_collector import EvidenceBundle
from event_bus.gate.models import load_gate_definitions
from event_bus.gate.quality_guard import (
    QualityCheckResult,
    QualityGuard,
    QualityReport,
    get_quality_guard,
)


def _make_evidence(
    ttl_seconds: int,
    quality_threshold: float,
    value: float,
    age_seconds: float = 100.0,
) -> Evidence:
    collected_at = datetime.now(tz=timezone.utc) - timedelta(seconds=age_seconds)
    return Evidence(
        source="auto",
        owner="system",
        ttl_seconds=ttl_seconds,
        quality_threshold=quality_threshold,
        collection_method="automated",
        refresh_policy="on_demand",
        collected_at=collected_at,
        value=value,
    )


def _make_bundle(
    gate_id: str,
    gate_level: GateLevel,
    intent_id: str,
    evidence_items: tuple[Evidence, ...],
) -> EvidenceBundle:
    return EvidenceBundle(
        gate_id=gate_id,
        gate_level=gate_level,
        intent_id=intent_id,
        evidence_items=evidence_items,
        collected_at=time.time(),
        collector="test",
        metadata={},
    )


def _make_empty_bundle(gate_level: GateLevel) -> EvidenceBundle:
    bundle = object.__new__(EvidenceBundle)
    object.__setattr__(bundle, "gate_id", f"{gate_level.value}-runtime-901")
    object.__setattr__(bundle, "gate_level", gate_level)
    object.__setattr__(bundle, "intent_id", "INT-20260220-901")
    object.__setattr__(bundle, "evidence_items", ())
    object.__setattr__(bundle, "collected_at", time.time())
    object.__setattr__(bundle, "collector", "test")
    object.__setattr__(bundle, "metadata", {})
    return bundle


def test_quality_check_result_creation_and_frozen() -> None:
    check = QualityCheckResult(
        evidence_type="constitutional_alignment",
        passed=True,
        reason="OK",
        value=0.85,
        threshold=0.80,
        is_stale=False,
        ttl_remaining_seconds=1200.0,
    )
    assert check.passed is True
    with pytest.raises(FrozenInstanceError):
        check.passed = False  # type: ignore[misc]


def test_quality_report_creation_passed_true() -> None:
    check = QualityCheckResult(
        evidence_type="constitutional_alignment",
        passed=True,
        reason="OK",
        value=0.85,
        threshold=0.80,
        is_stale=False,
        ttl_remaining_seconds=1200.0,
    )
    report = QualityReport(
        gate_id="G0-runtime-100",
        gate_level=GateLevel.G0,
        passed=True,
        checks=(check,),
        failed_checks=(),
        missing_types=frozenset(),
        total_evidence=1,
        checked_at=time.time(),
        summary="G0 quality check PASSED",
    )
    assert report.passed is True


def test_quality_report_creation_passed_false() -> None:
    check = QualityCheckResult(
        evidence_type="schema_validation",
        passed=False,
        reason="Value 0.990 < threshold 1.000",
        value=0.99,
        threshold=1.0,
        is_stale=False,
        ttl_remaining_seconds=900.0,
    )
    report = QualityReport(
        gate_id="G1-runtime-101",
        gate_level=GateLevel.G1,
        passed=False,
        checks=(check,),
        failed_checks=(check,),
        missing_types=frozenset({"cross_ref_check"}),
        total_evidence=1,
        checked_at=time.time(),
        summary="G1 quality check FAILED",
    )
    assert report.passed is False


def test_check_bundle_g0_fresh_good_evidence_passed_true() -> None:
    guard = QualityGuard()
    evidence = _make_evidence(ttl_seconds=3600, quality_threshold=0.80, value=0.90, age_seconds=30)
    bundle = _make_bundle("G0-runtime-110", GateLevel.G0, "INT-20260220-110", (evidence,))
    report = guard.check_bundle(bundle)
    assert report.passed is True


def test_check_bundle_g0_stale_evidence_failed_false() -> None:
    guard = QualityGuard()
    evidence = _make_evidence(
        ttl_seconds=3600, quality_threshold=0.80, value=0.90, age_seconds=3601
    )
    bundle = _make_bundle("G0-runtime-111", GateLevel.G0, "INT-20260220-111", (evidence,))
    report = guard.check_bundle(bundle)
    assert report.passed is False
    assert any(item.is_stale for item in report.failed_checks)


def test_check_bundle_g0_below_threshold_failed_false() -> None:
    guard = QualityGuard()
    evidence = _make_evidence(ttl_seconds=3600, quality_threshold=0.80, value=0.79, age_seconds=10)
    bundle = _make_bundle("G0-runtime-112", GateLevel.G0, "INT-20260220-112", (evidence,))
    report = guard.check_bundle(bundle)
    assert report.passed is False
    assert all(not item.is_stale for item in report.failed_checks)


def test_check_bundle_g1_all_valid_passes() -> None:
    guard = QualityGuard()
    schema = _make_evidence(ttl_seconds=1800, quality_threshold=1.0, value=1.0, age_seconds=20)
    cross = _make_evidence(ttl_seconds=1800, quality_threshold=1.0, value=1.0, age_seconds=30)
    bundle = _make_bundle("G1-runtime-120", GateLevel.G1, "INT-20260220-120", (schema, cross))
    report = guard.check_bundle(bundle)
    assert report.passed is True
    assert report.missing_types == frozenset()


def test_check_bundle_g1_one_stale_failed_false() -> None:
    guard = QualityGuard()
    schema = _make_evidence(ttl_seconds=1800, quality_threshold=1.0, value=1.0, age_seconds=10)
    cross = _make_evidence(ttl_seconds=1800, quality_threshold=1.0, value=1.0, age_seconds=1801)
    bundle = _make_bundle("G1-runtime-121", GateLevel.G1, "INT-20260220-121", (schema, cross))
    report = guard.check_bundle(bundle)
    assert report.passed is False
    assert any(item.is_stale for item in report.failed_checks)


def test_check_bundle_g1_one_below_threshold_failed_false() -> None:
    guard = QualityGuard()
    schema = _make_evidence(ttl_seconds=1800, quality_threshold=1.0, value=1.0, age_seconds=10)
    cross = _make_evidence(ttl_seconds=1800, quality_threshold=1.0, value=0.5, age_seconds=10)
    bundle = _make_bundle("G1-runtime-122", GateLevel.G1, "INT-20260220-122", (schema, cross))
    report = guard.check_bundle(bundle)
    assert report.passed is False
    assert any("below threshold" in item.reason for item in report.failed_checks)


def test_check_bundle_g1_missing_cross_ref_check_failed_false() -> None:
    guard = QualityGuard()
    only_one = _make_evidence(ttl_seconds=1800, quality_threshold=1.0, value=1.0, age_seconds=10)
    bundle = _make_bundle("G1-runtime-123", GateLevel.G1, "INT-20260220-123", (only_one,))
    report = guard.check_bundle(bundle)
    assert report.passed is False
    assert report.missing_types == frozenset({"cross_ref_check"})


def test_check_bundle_empty_evidence_items_failed_false() -> None:
    guard = QualityGuard()
    bundle = _make_empty_bundle(GateLevel.G0)
    report = guard.check_bundle(bundle)
    assert report.passed is False
    assert report.missing_types == frozenset({"constitutional_alignment"})


def test_check_bundle_unsupported_gate_level_failed_false() -> None:
    guard = QualityGuard()
    evidence = _make_evidence(ttl_seconds=3600, quality_threshold=0.80, value=0.90, age_seconds=10)
    bundle = _make_bundle("G4-runtime-124", GateLevel.G4, "INT-20260220-124", (evidence,))
    report = guard.check_bundle(bundle)
    assert report.passed is False
    assert "Unsupported gate level" in report.summary


def test_check_freshness_fresh_evidence_passed_true() -> None:
    guard = QualityGuard()
    evidence = _make_evidence(ttl_seconds=3600, quality_threshold=0.80, value=0.85, age_seconds=100)
    result = guard.check_freshness(evidence=evidence, now=evidence.collected_at.timestamp() + 10)
    assert result.passed is True
    assert result.ttl_remaining_seconds > 0


def test_check_freshness_stale_evidence_passed_false() -> None:
    guard = QualityGuard()
    evidence = _make_evidence(ttl_seconds=3600, quality_threshold=0.80, value=0.85, age_seconds=100)
    result = guard.check_freshness(evidence=evidence, now=evidence.collected_at.timestamp() + 3601)
    assert result.passed is False
    assert result.ttl_remaining_seconds < 0


def test_check_threshold_good_evidence_passed_true() -> None:
    guard = QualityGuard()
    evidence = _make_evidence(ttl_seconds=3600, quality_threshold=0.80, value=0.81, age_seconds=10)
    result = guard.check_threshold(evidence)
    assert result.passed is True


def test_check_threshold_bad_evidence_passed_false() -> None:
    guard = QualityGuard()
    evidence = _make_evidence(ttl_seconds=3600, quality_threshold=0.80, value=0.79, age_seconds=10)
    result = guard.check_threshold(evidence)
    assert result.passed is False


def test_check_completeness_all_types_covered() -> None:
    guard = QualityGuard()
    definitions = load_gate_definitions()
    definition = definitions[GateLevel.G1]
    schema = _make_evidence(ttl_seconds=1800, quality_threshold=1.0, value=1.0, age_seconds=10)
    cross = _make_evidence(ttl_seconds=1800, quality_threshold=1.0, value=1.0, age_seconds=20)
    bundle = _make_bundle("G1-runtime-130", GateLevel.G1, "INT-20260220-130", (schema, cross))
    complete, missing = guard.check_completeness(bundle=bundle, definition=definition)
    assert complete is True
    assert missing == frozenset()


def test_check_completeness_missing_type() -> None:
    guard = QualityGuard()
    definitions = load_gate_definitions()
    definition = definitions[GateLevel.G1]
    single = _make_evidence(ttl_seconds=1800, quality_threshold=1.0, value=1.0, age_seconds=10)
    bundle = _make_bundle("G1-runtime-131", GateLevel.G1, "INT-20260220-131", (single,))
    complete, missing = guard.check_completeness(bundle=bundle, definition=definition)
    assert complete is False
    assert missing == frozenset({"cross_ref_check"})


def test_quality_report_summary_is_non_empty_string() -> None:
    guard = QualityGuard()
    stale = _make_evidence(ttl_seconds=3600, quality_threshold=0.80, value=0.90, age_seconds=3601)
    bundle = _make_bundle("G0-runtime-140", GateLevel.G0, "INT-20260220-140", (stale,))
    report = guard.check_bundle(bundle)
    assert isinstance(report.summary, str) and report.summary != ""


def test_get_quality_guard_singleton_returns_same_instance() -> None:
    with patch.object(quality_guard_module, "_guard", None):
        first = get_quality_guard()
        second = get_quality_guard()
    assert first is second


def test_thread_safety_with_concurrent_check_bundle_calls() -> None:
    guard = QualityGuard()
    results: list[bool] = []
    lock = threading.Lock()

    def _worker(index: int) -> None:
        evidence = _make_evidence(
            ttl_seconds=3600, quality_threshold=0.80, value=0.90, age_seconds=30
        )
        bundle = _make_bundle(
            f"G0-runtime_{index:02d}-200",
            GateLevel.G0,
            f"INT-20260220-{index + 200:03d}",
            (evidence,),
        )
        report = guard.check_bundle(bundle)
        with lock:
            results.append(report.passed)

    threads = [threading.Thread(target=_worker, args=(index,)) for index in range(20)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    assert len(results) == 20
    assert all(results)


def test_check_bundle_injectable_now_parameter_for_deterministic_testing() -> None:
    guard = QualityGuard()
    evidence = _make_evidence(ttl_seconds=3600, quality_threshold=0.80, value=0.90, age_seconds=0)
    bundle = _make_bundle("G0-runtime-150", GateLevel.G0, "INT-20260220-150", (evidence,))
    report = guard.check_bundle(bundle, now=evidence.collected_at.timestamp() + 3700)
    assert report.passed is False
    assert any(item.is_stale for item in report.failed_checks)


def test_contract_validate_output_is_compatible_with_helper_contract() -> None:
    payload = {
        "source": "auto",
        "owner": "system",
        "ttl_seconds": 3600,
        "quality_threshold": 0.80,
        "collection_method": "automated",
        "refresh_policy": "on_demand",
        "collected_at": datetime.now(tz=timezone.utc),
        "value": 0.90,
    }
    validated = EvidenceContract.validate(payload)
    assert validated.valid is True
