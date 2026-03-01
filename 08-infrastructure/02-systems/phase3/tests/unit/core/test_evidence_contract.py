from __future__ import annotations

from datetime import datetime, timedelta

import pytest
from event_bus.core.constants import EVIDENCE_TYPES
from event_bus.core.evidence_contract import Evidence, EvidenceContract


def _evidence_payload(
    evidence_type: str = "test_coverage",
    *,
    collected_at: datetime | None = None,
    value: float | None = None,
) -> dict:
    definition = EVIDENCE_TYPES[evidence_type]
    now = datetime.now().replace(microsecond=0)
    return {
        "source": "auto",
        "owner": "worker",
        "ttl_seconds": definition.ttl_seconds,
        "quality_threshold": definition.quality_threshold,
        "collection_method": "ci_test_report_parser",
        "refresh_policy": "event_triggered",
        "collected_at": collected_at or now,
        "value": definition.quality_threshold if value is None else value,
    }


@pytest.mark.parametrize(
    "evidence_type",
    [
        "constitutional_alignment",
        "schema_validation",
        "cross_ref_check",
        "test_coverage",
        "dependency_check",
        "layer_matrix_coverage",
        "integration_check",
        "kpi_baseline",
        "trend_stability",
    ],
)
def test_validate_accepts_all_known_evidence_type_contracts(evidence_type: str) -> None:
    result = EvidenceContract.validate(_evidence_payload(evidence_type=evidence_type))
    assert result.valid is True
    assert result.errors == ()
    assert result.evidence is not None


@pytest.mark.parametrize(
    "missing_field",
    [
        "source",
        "owner",
        "ttl_seconds",
        "quality_threshold",
        "collection_method",
        "refresh_policy",
    ],
)
def test_validate_rejects_each_missing_required_field(missing_field: str) -> None:
    payload = _evidence_payload()
    payload.pop(missing_field)

    result = EvidenceContract.validate(payload)

    assert result.valid is False
    assert result.evidence is None
    assert f"Missing required field '{missing_field}'." in result.errors


def test_validate_rejects_missing_runtime_fields() -> None:
    payload = _evidence_payload()
    payload.pop("collected_at")
    payload.pop("value")

    result = EvidenceContract.validate(payload)

    assert result.valid is False
    assert "Missing required runtime field 'collected_at'." in result.errors
    assert "Missing required runtime field 'value'." in result.errors


@pytest.mark.parametrize("invalid_source", ["bot", "", 123])
def test_validate_rejects_invalid_source(invalid_source: object) -> None:
    payload = _evidence_payload()
    payload["source"] = invalid_source

    result = EvidenceContract.validate(payload)

    assert result.valid is False
    assert any("Invalid source" in err for err in result.errors)


@pytest.mark.parametrize("invalid_refresh_policy", ["hourly", "", 1])
def test_validate_rejects_invalid_refresh_policy(invalid_refresh_policy: object) -> None:
    payload = _evidence_payload()
    payload["refresh_policy"] = invalid_refresh_policy

    result = EvidenceContract.validate(payload)

    assert result.valid is False
    assert any("Invalid refresh_policy" in err for err in result.errors)


def test_validate_rejects_unknown_ttl_threshold_contract() -> None:
    payload = _evidence_payload()
    payload["ttl_seconds"] = 999
    payload["quality_threshold"] = 0.42

    result = EvidenceContract.validate(payload)

    assert result.valid is False
    assert any("does not match any known EVIDENCE_TYPES" in err for err in result.errors)


def test_validate_accumulates_multiple_errors() -> None:
    payload = _evidence_payload()
    payload["source"] = "invalid"
    payload["owner"] = ""
    payload["value"] = 2.0

    result = EvidenceContract.validate(payload)

    assert result.valid is False
    assert len(result.errors) >= 3
    assert any("Invalid source" in err for err in result.errors)
    assert any("Invalid owner" in err for err in result.errors)
    assert any("Invalid value" in err for err in result.errors)


def test_is_stale_returns_true_when_ttl_expired() -> None:
    base_time = datetime(2026, 2, 20, 12, 0, 0)
    result = EvidenceContract.validate(
        _evidence_payload(collected_at=base_time - timedelta(seconds=3601), value=0.80)
    )
    assert result.valid is True

    assert EvidenceContract.is_stale(result.evidence, now=base_time) is True


def test_is_stale_returns_false_at_exact_ttl_boundary() -> None:
    base_time = datetime(2026, 2, 20, 12, 0, 0)
    result = EvidenceContract.validate(
        _evidence_payload(collected_at=base_time - timedelta(seconds=3600), value=0.80)
    )
    assert result.valid is True

    assert EvidenceContract.is_stale(result.evidence, now=base_time) is False


def test_meets_threshold_returns_true_at_exact_threshold() -> None:
    threshold = EVIDENCE_TYPES["test_coverage"].quality_threshold
    result = EvidenceContract.validate(_evidence_payload(value=threshold))
    assert result.valid is True

    assert EvidenceContract.meets_threshold(result.evidence) is True


def test_evaluate_returns_fail_gate_for_stale_evidence() -> None:
    now = datetime(2026, 2, 20, 12, 0, 0)
    validated = EvidenceContract.validate(_evidence_payload(collected_at=now - timedelta(hours=2)))
    assert validated.valid is True

    result = EvidenceContract.evaluate(validated.evidence, now=now)

    assert result.valid is False
    assert any("stale (fail_gate)" in err for err in result.errors)


def test_evaluate_returns_fail_gate_for_below_threshold() -> None:
    validated = EvidenceContract.validate(_evidence_payload(value=0.79))
    assert validated.valid is True

    result = EvidenceContract.evaluate(validated.evidence)

    assert result.valid is False
    assert any("below threshold (fail_gate)" in err for err in result.errors)


def test_evaluate_passes_exact_threshold_and_fresh_evidence() -> None:
    now = datetime(2026, 2, 20, 12, 0, 0)
    threshold = EVIDENCE_TYPES["test_coverage"].quality_threshold
    validated = EvidenceContract.validate(
        _evidence_payload(value=threshold, collected_at=now - timedelta(seconds=120))
    )
    assert validated.valid is True

    result = EvidenceContract.evaluate(validated.evidence, now=now)

    assert result.valid is True
    assert result.errors == ()


def test_evaluate_accumulates_stale_and_below_threshold_errors() -> None:
    now = datetime(2026, 2, 20, 12, 0, 0)
    validated = EvidenceContract.validate(
        _evidence_payload(collected_at=now - timedelta(hours=2), value=0.2)
    )
    assert validated.valid is True

    result = EvidenceContract.evaluate(validated.evidence, now=now)

    assert result.valid is False
    assert len(result.errors) == 2


def test_evaluate_handles_exceptions_fail_closed() -> None:
    bad_evidence = Evidence(
        source="auto",
        owner="worker",
        ttl_seconds=3600,
        quality_threshold=0.80,
        collection_method="ci_test_report_parser",
        refresh_policy="event_triggered",
        collected_at="not-a-datetime",  # type: ignore[arg-type]
        value=0.80,
    )

    result = EvidenceContract.evaluate(bad_evidence)

    assert result.valid is False
    assert any("failed closed" in err for err in result.errors)


def test_validate_for_gate_passes_when_all_required_evidences_are_valid() -> None:
    now = datetime.now().replace(microsecond=0)
    tc = EvidenceContract.validate(
        _evidence_payload("test_coverage", collected_at=now - timedelta(minutes=5), value=0.85)
    )
    dc = EvidenceContract.validate(
        _evidence_payload("dependency_check", collected_at=now - timedelta(minutes=4), value=0.97)
    )
    assert tc.valid and dc.valid

    passed, errors = EvidenceContract.validate_for_gate([tc.evidence, dc.evidence], "G2")

    assert passed is True
    assert errors == []


def test_validate_for_gate_fails_when_evidence_is_stale() -> None:
    now = datetime(2026, 2, 20, 12, 0, 0)
    stale = EvidenceContract.validate(
        _evidence_payload("test_coverage", collected_at=now - timedelta(hours=2), value=0.9)
    )
    valid = EvidenceContract.validate(
        _evidence_payload("dependency_check", collected_at=now - timedelta(minutes=5), value=0.97)
    )
    assert stale.valid and valid.valid

    passed, errors = EvidenceContract.validate_for_gate([stale.evidence, valid.evidence], "G2")

    assert passed is False
    assert any("fail_gate" in err for err in errors)


def test_validate_for_gate_fails_when_evidence_below_threshold() -> None:
    tc = EvidenceContract.validate(_evidence_payload("test_coverage", value=0.79))
    dc = EvidenceContract.validate(_evidence_payload("dependency_check", value=0.97))
    assert tc.valid and dc.valid

    passed, errors = EvidenceContract.validate_for_gate([tc.evidence, dc.evidence], "G2")

    assert passed is False
    assert any("below threshold" in err for err in errors)


def test_validate_for_gate_fails_on_empty_evidence_list() -> None:
    passed, errors = EvidenceContract.validate_for_gate([], "G1")

    assert passed is False
    assert errors == ["No evidences provided for gate G1 (fail_gate)."]


def test_validate_for_gate_fails_on_invalid_gate_level() -> None:
    valid = EvidenceContract.validate(_evidence_payload("schema_validation", value=1.0))
    assert valid.valid

    passed, errors = EvidenceContract.validate_for_gate([valid.evidence], "G9")

    assert passed is False
    assert any("failed closed" in err for err in errors)


def test_validate_for_gate_fails_on_mismatched_required_contracts() -> None:
    schema = EvidenceContract.validate(_evidence_payload("schema_validation", value=1.0))
    schema_2 = EvidenceContract.validate(_evidence_payload("schema_validation", value=1.0))
    assert schema.valid and schema_2.valid

    passed, errors = EvidenceContract.validate_for_gate([schema.evidence, schema_2.evidence], "G1")

    assert passed is False
    assert any("Duplicate evidence contract detected" in err for err in errors)


def test_validate_for_gate_handles_unexpected_exception_fail_closed() -> None:
    valid = EvidenceContract.validate(_evidence_payload("schema_validation", value=1.0))
    assert valid.valid

    passed, errors = EvidenceContract.validate_for_gate([object(), valid.evidence], "G1")

    assert passed is False
    assert any("failed closed" in err for err in errors)
