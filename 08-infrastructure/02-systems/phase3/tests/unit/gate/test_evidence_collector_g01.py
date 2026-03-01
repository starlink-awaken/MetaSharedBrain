from __future__ import annotations

import threading
import time
from dataclasses import FrozenInstanceError
from datetime import datetime, timedelta
from types import MappingProxyType
from unittest.mock import patch

import pytest
from event_bus.core.constants import GateLevel
from event_bus.core.evidence_contract import Evidence, EvidenceContract
from event_bus.gate import evidence_collector as collector_module
from event_bus.gate.evidence_collector import (
    CollectionResult,
    EvidenceBundle,
    EvidenceCollector,
    get_evidence_collector,
)


def _make_raw_evidence(
    source: str = "auto",
    owner: str = "system",
    ttl_seconds: int = 3600,
    quality_threshold: float = 0.80,
    collection_method: str = "automated",
    refresh_policy: str = "on_demand",
    collected_at_iso: str | None = None,
    value: float = 0.85,
    evidence_type: str | None = None,
) -> dict[str, object]:
    payload: dict[str, object] = {
        "source": source,
        "owner": owner,
        "ttl_seconds": ttl_seconds,
        "quality_threshold": quality_threshold,
        "collection_method": collection_method,
        "refresh_policy": refresh_policy,
        "collected_at_iso": collected_at_iso or datetime.now().isoformat(),
        "value": value,
    }
    if evidence_type is not None:
        payload["evidence_type"] = evidence_type
    return payload


def _validated(payload: dict[str, object]) -> Evidence:
    normalized = dict(payload)
    if "collected_at" not in normalized and "collected_at_iso" in normalized:
        normalized["collected_at"] = datetime.fromisoformat(str(normalized["collected_at_iso"]))
    result = EvidenceContract.validate(normalized)
    assert result.valid is True
    assert result.evidence is not None
    return result.evidence


def test_evidence_bundle_creation_and_frozen_validation() -> None:
    bundle = EvidenceBundle(
        gate_id="G0-runtime-001",
        gate_level=GateLevel.G0,
        intent_id="INT-20260220-001",
        evidence_items=(_validated(_make_raw_evidence(evidence_type="constitutional_alignment")),),
        collected_at=time.time(),
        collector="auto",
        metadata={"origin": "unit"},
    )
    assert isinstance(bundle.metadata, MappingProxyType)
    with pytest.raises(FrozenInstanceError):
        bundle.collector = "manual"  # type: ignore[misc]


def test_collection_result_creation_success_and_failure_cases() -> None:
    bundle = EvidenceBundle(
        gate_id="G0-runtime-002",
        gate_level=GateLevel.G0,
        intent_id="INT-20260220-002",
        evidence_items=(_validated(_make_raw_evidence(evidence_type="constitutional_alignment")),),
        collected_at=time.time(),
        collector="auto",
        metadata={},
    )
    success = CollectionResult(
        bundle=bundle,
        success=True,
        errors=(),
        missing_types=frozenset(),
        collection_duration_seconds=0.01,
    )
    failure = CollectionResult(
        bundle=None,
        success=False,
        errors=("failed",),
        missing_types=frozenset({"constitutional_alignment"}),
        collection_duration_seconds=0.02,
    )
    assert success.success is True
    assert failure.success is False


def test_collect_g0_with_valid_constitutional_alignment_succeeds() -> None:
    collector = EvidenceCollector()
    result = collector.collect_g0(
        gate_id="G0-runtime-010",
        intent_id="INT-20260220-010",
        raw_evidence=[_make_raw_evidence(evidence_type="constitutional_alignment")],
    )
    assert result.success is True
    assert result.bundle is not None
    assert result.bundle.gate_level == GateLevel.G0


def test_collect_g0_missing_constitutional_alignment_fails_with_missing_types() -> None:
    collector = EvidenceCollector()
    result = collector.collect_g0(
        gate_id="G0-runtime-011",
        intent_id="INT-20260220-011",
        raw_evidence=[
            _make_raw_evidence(
                ttl_seconds=1800,
                quality_threshold=1.0,
                value=1.0,
                evidence_type="schema_validation",
            )
        ],
    )
    assert result.success is False
    assert "constitutional_alignment" in result.missing_types


def test_collect_g0_with_stale_evidence_fails() -> None:
    collector = EvidenceCollector()
    stale_at = (datetime.now() - timedelta(seconds=3601)).isoformat()
    result = collector.collect_g0(
        gate_id="G0-runtime-012",
        intent_id="INT-20260220-012",
        raw_evidence=[
            _make_raw_evidence(
                collected_at_iso=stale_at,
                evidence_type="constitutional_alignment",
            )
        ],
    )
    assert result.success is False
    assert any("stale" in err for err in result.errors)


def test_collect_g0_with_below_threshold_evidence_fails() -> None:
    collector = EvidenceCollector()
    result = collector.collect_g0(
        gate_id="G0-runtime-013",
        intent_id="INT-20260220-013",
        raw_evidence=[
            _make_raw_evidence(
                value=0.79,
                evidence_type="constitutional_alignment",
            )
        ],
    )
    assert result.success is False
    assert any("below quality threshold" in err for err in result.errors)


def test_collect_g1_with_valid_schema_and_cross_ref_succeeds() -> None:
    collector = EvidenceCollector()
    result = collector.collect_g1(
        gate_id="G1-runtime-020",
        intent_id="INT-20260220-020",
        raw_evidence=[
            _make_raw_evidence(
                owner="schema-worker",
                ttl_seconds=1800,
                quality_threshold=1.0,
                value=1.0,
                evidence_type="schema_validation",
            ),
            _make_raw_evidence(
                owner="cross-worker",
                ttl_seconds=1800,
                quality_threshold=1.0,
                value=1.0,
                evidence_type="cross_ref_check",
            ),
        ],
    )
    assert result.success is True
    assert result.missing_types == frozenset()


def test_collect_g1_missing_cross_ref_check_fails() -> None:
    collector = EvidenceCollector()
    result = collector.collect_g1(
        gate_id="G1-runtime-021",
        intent_id="INT-20260220-021",
        raw_evidence=[
            _make_raw_evidence(
                ttl_seconds=1800,
                quality_threshold=1.0,
                value=1.0,
                evidence_type="schema_validation",
            )
        ],
    )
    assert result.success is False
    assert "cross_ref_check" in result.missing_types


def test_collect_g1_with_stale_cross_ref_check_fails() -> None:
    collector = EvidenceCollector()
    stale_at = (datetime.now() - timedelta(seconds=1801)).isoformat()
    result = collector.collect_g1(
        gate_id="G1-runtime-022",
        intent_id="INT-20260220-022",
        raw_evidence=[
            _make_raw_evidence(
                owner="schema-worker",
                ttl_seconds=1800,
                quality_threshold=1.0,
                value=1.0,
                evidence_type="schema_validation",
            ),
            _make_raw_evidence(
                owner="cross-worker",
                ttl_seconds=1800,
                quality_threshold=1.0,
                value=1.0,
                collected_at_iso=stale_at,
                evidence_type="cross_ref_check",
            ),
        ],
    )
    assert result.success is False
    assert any("stale" in err for err in result.errors)


def test_collect_for_gate_with_invalid_gate_id_fails() -> None:
    collector = EvidenceCollector()
    result = collector.collect_for_gate(
        gate_id="BAD",
        gate_level=GateLevel.G0,
        intent_id="INT-20260220-030",
        raw_evidence=[_make_raw_evidence(evidence_type="constitutional_alignment")],
    )
    assert result.success is False
    assert any("gate_id" in err for err in result.errors)


def test_collect_for_gate_with_invalid_intent_id_fails() -> None:
    collector = EvidenceCollector()
    result = collector.collect_for_gate(
        gate_id="G0-runtime-031",
        gate_level=GateLevel.G0,
        intent_id="BAD",
        raw_evidence=[_make_raw_evidence(evidence_type="constitutional_alignment")],
    )
    assert result.success is False
    assert any("intent_id" in err for err in result.errors)


def test_collect_for_gate_with_empty_raw_evidence_fails() -> None:
    collector = EvidenceCollector()
    result = collector.collect_for_gate(
        gate_id="G0-runtime-032",
        gate_level=GateLevel.G0,
        intent_id="INT-20260220-032",
        raw_evidence=[],
    )
    assert result.success is False
    assert any("raw_evidence" in err for err in result.errors)


def test_collect_for_gate_with_invalid_raw_evidence_dict_fails() -> None:
    collector = EvidenceCollector()
    result = collector.collect_for_gate(
        gate_id="G0-runtime-033",
        gate_level=GateLevel.G0,
        intent_id="INT-20260220-033",
        raw_evidence=[
            _make_raw_evidence(
                owner="",
                evidence_type="constitutional_alignment",
            )
        ],
    )
    assert result.success is False
    assert any("Invalid owner" in err for err in result.errors)


def test_validate_bundle_on_valid_bundle_returns_true() -> None:
    collector = EvidenceCollector()
    collected = collector.collect_g1(
        gate_id="G1-runtime-040",
        intent_id="INT-20260220-040",
        raw_evidence=[
            _make_raw_evidence(
                owner="schema-worker",
                ttl_seconds=1800,
                quality_threshold=1.0,
                value=1.0,
                evidence_type="schema_validation",
            ),
            _make_raw_evidence(
                owner="cross-worker",
                ttl_seconds=1800,
                quality_threshold=1.0,
                value=1.0,
                evidence_type="cross_ref_check",
            ),
        ],
    )
    assert collected.success is True
    ok, errors = collector.validate_bundle(collected.bundle)
    assert ok is True
    assert errors == []


def test_validate_bundle_on_stale_bundle_returns_false() -> None:
    collector = EvidenceCollector()
    stale_at = datetime.now() - timedelta(seconds=3601)
    stale_evidence = _validated(
        {
            "source": "auto",
            "owner": "system",
            "ttl_seconds": 3600,
            "quality_threshold": 0.80,
            "collection_method": "automated",
            "refresh_policy": "on_demand",
            "collected_at": stale_at,
            "value": 0.85,
        }
    )
    bundle = EvidenceBundle(
        gate_id="G0-runtime-041",
        gate_level=GateLevel.G0,
        intent_id="INT-20260220-041",
        evidence_items=(stale_evidence,),
        collected_at=time.time(),
        collector="auto",
        metadata={},
    )
    ok, errors = collector.validate_bundle(bundle)
    assert ok is False
    assert any("stale" in err for err in errors)


def test_get_evidence_collector_singleton_returns_same_instance() -> None:
    with patch.object(collector_module, "_collector", None):
        first = get_evidence_collector()
        second = get_evidence_collector()
    assert first is second


def test_thread_safety_concurrent_collect_calls() -> None:
    collector = EvidenceCollector()
    results: list[bool] = []
    lock = threading.Lock()

    def _worker(index: int) -> None:
        result = collector.collect_g0(
            gate_id=f"G0-runtime_{index:02d}-001",
            intent_id=f"INT-20260220-{index + 100:03d}",
            raw_evidence=[_make_raw_evidence(evidence_type="constitutional_alignment")],
        )
        with lock:
            results.append(result.success)

    threads = [threading.Thread(target=_worker, args=(idx,)) for idx in range(20)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    assert len(results) == 20
    assert all(results)


def test_collect_g0_with_extra_evidence_types_still_succeeds() -> None:
    collector = EvidenceCollector()
    result = collector.collect_g0(
        gate_id="G0-runtime-050",
        intent_id="INT-20260220-050",
        raw_evidence=[
            _make_raw_evidence(evidence_type="constitutional_alignment"),
            _make_raw_evidence(
                ttl_seconds=3600,
                quality_threshold=0.95,
                value=0.96,
                evidence_type="dependency_check",
            ),
        ],
    )
    assert result.success is True
    assert result.bundle is not None
    assert len(result.bundle.evidence_items) == 2


def test_metadata_immutability_mappingproxy() -> None:
    collector = EvidenceCollector()
    result = collector.collect_g0(
        gate_id="G0-runtime-051",
        intent_id="INT-20260220-051",
        raw_evidence=[_make_raw_evidence(evidence_type="constitutional_alignment")],
        metadata={"source": "unit"},
    )
    assert result.success is True
    assert result.bundle is not None
    assert isinstance(result.bundle.metadata, MappingProxyType)
    with pytest.raises(TypeError):
        result.bundle.metadata["source"] = "mutated"  # type: ignore[index]


def test_collection_duration_tracking_is_recorded() -> None:
    collector = EvidenceCollector()
    result = collector.collect_g0(
        gate_id="G0-runtime-052",
        intent_id="INT-20260220-052",
        raw_evidence=[_make_raw_evidence(evidence_type="constitutional_alignment")],
    )
    assert result.collection_duration_seconds >= 0.0


def test_collect_for_gate_accepts_collected_at_iso_string() -> None:
    collector = EvidenceCollector()
    result = collector.collect_g0(
        gate_id="G0-runtime-053",
        intent_id="INT-20260220-053",
        raw_evidence=[
            {
                "source": "auto",
                "owner": "system",
                "ttl_seconds": 3600,
                "quality_threshold": 0.80,
                "collection_method": "automated",
                "refresh_policy": "on_demand",
                "collected_at_iso": datetime.now().isoformat(),
                "value": 0.85,
                "evidence_type": "constitutional_alignment",
            }
        ],
    )
    assert result.success is True


def test_collect_for_gate_with_unsupported_level_fails_closed() -> None:
    collector = EvidenceCollector()
    result = collector.collect_for_gate(
        gate_id="G4-runtime-054",
        gate_level=GateLevel.G4,
        intent_id="INT-20260220-054",
        raw_evidence=[_make_raw_evidence(evidence_type="constitutional_alignment")],
    )
    assert result.success is False
    assert any("Unsupported gate level" in err for err in result.errors)
