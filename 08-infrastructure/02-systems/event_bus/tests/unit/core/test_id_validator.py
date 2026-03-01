from __future__ import annotations

from typing import cast

import pytest
from event_bus.core.constants import ID_PATTERNS, REVIEW_REQUEST
from event_bus.core.id_validator import IdValidator, InvalidIdError, ValidationResult


@pytest.mark.parametrize(
    ("id_type", "id_string"),
    [
        ("intent_id", "INT-20260220-001"),
        ("task_id", "TASK-20260220-017"),
        ("squad_id", "SQD-a1b2c3d4-002"),
        ("gate_id", "G2-runtime_qa-001"),
        ("event_id", "EVT-20260220-101"),
        ("capability_id", "CAP-L3-orchestration-012"),
        ("kpi_id", "KPI-primary-prime_satisfaction"),
    ],
)
def test_validate_accepts_valid_ids_for_all_supported_types(id_type: str, id_string: str) -> None:
    assert IdValidator.validate(id_string=id_string, id_type=id_type) is True
    assert IdValidator.validate_strict(id_string=id_string, id_type=id_type) == id_string


@pytest.mark.parametrize(
    ("id_type", "invalid_id"),
    [
        ("intent_id", "TASK-20260220-001"),
        ("intent_id", "INT-2026-001"),
        ("intent_id", "INT-20260220-01"),
        ("task_id", "INT-20260220-017"),
        ("task_id", "TASK-2026-017"),
        ("task_id", "TASK-20260220-01"),
        ("squad_id", "TASK-a1b2c3d4-002"),
        ("squad_id", "SQD-A1B2C3-002"),
        ("squad_id", "SQD-a1b2c3-01"),
        ("gate_id", "X2-runtime-001"),
        ("gate_id", "G5-runtime-001"),
        ("gate_id", "G2-r-01"),
        ("event_id", "INT-20260220-101"),
        ("event_id", "EVT-2026-101"),
        ("event_id", "EVT-20260220-1"),
        ("capability_id", "CAT-L3-orchestration-012"),
        ("capability_id", "CAP-L9-orchestration-012"),
        ("capability_id", "CAP-L3-orchestration-01"),
        ("kpi_id", "KPX-primary-prime_satisfaction"),
        ("kpi_id", "KPI-prime-prime_satisfaction"),
        ("kpi_id", "KPI-primary-"),
    ],
)
def test_validate_rejects_invalid_ids_for_all_supported_types(
    id_type: str, invalid_id: str
) -> None:
    assert IdValidator.validate(id_string=invalid_id, id_type=id_type) is False

    with pytest.raises(InvalidIdError) as exc_info:
        IdValidator.validate_strict(id_string=invalid_id, id_type=id_type)

    assert ID_PATTERNS[id_type].pattern in str(exc_info.value)


def test_validate_strict_raises_for_unknown_id_type() -> None:
    with pytest.raises(InvalidIdError) as exc_info:
        IdValidator.validate_strict(id_string="INT-20260220-001", id_type="unknown")

    assert "Unknown id_type 'unknown'" in str(exc_info.value)
    assert "intent_id" in str(exc_info.value)


@pytest.mark.parametrize(
    ("id_string", "expected"),
    [
        ("INT-20260220-001", "intent_id"),
        ("TASK-20260220-017", "task_id"),
        ("SQD-a1b2c3d4-002", "squad_id"),
        ("G2-runtime_qa-001", "gate_id"),
        ("EVT-20260220-101", "event_id"),
        ("CAP-L3-orchestration-012", "capability_id"),
        ("KPI-primary-prime_satisfaction", "kpi_id"),
        ("CAP-L9-orchestration-012", None),
        ("", None),
        ("中文-123", None),
    ],
)
def test_detect_type_returns_expected_match_or_none(id_string: str, expected: str | None) -> None:
    assert IdValidator.detect_type(id_string=id_string) == expected


def test_validate_batch_returns_mixed_validation_results() -> None:
    batch = [
        ("INT-20260220-001", "intent_id"),
        ("TASK-2026-001", "task_id"),
        ("EVT-20260220-101", "event_id"),
        ("KPI-prime-prime_satisfaction", "kpi_id"),
    ]

    results = IdValidator.validate_batch(ids=batch)

    assert results == [
        ValidationResult(
            id_string="INT-20260220-001",
            id_type="intent_id",
            is_valid=True,
            error_message=None,
        ),
        ValidationResult(
            id_string="TASK-2026-001",
            id_type="task_id",
            is_valid=False,
            error_message=(
                "Invalid task_id 'TASK-2026-001'. Expected pattern: "
                f"{ID_PATTERNS['task_id'].pattern}."
            ),
        ),
        ValidationResult(
            id_string="EVT-20260220-101",
            id_type="event_id",
            is_valid=True,
            error_message=None,
        ),
        ValidationResult(
            id_string="KPI-prime-prime_satisfaction",
            id_type="kpi_id",
            is_valid=False,
            error_message=(
                "Invalid kpi_id 'KPI-prime-prime_satisfaction'. Expected pattern: "
                f"{ID_PATTERNS['kpi_id'].pattern}."
            ),
        ),
    ]


def test_resolve_alias_maps_review_request_to_canonical_value() -> None:
    assert IdValidator.resolve_alias("REVIEW_REQUEST") == REVIEW_REQUEST.value
    assert IdValidator.resolve_alias(REVIEW_REQUEST.value) == REVIEW_REQUEST.value
    assert IdValidator.resolve_alias("TASK_ASSIGNED") == "TASK_ASSIGNED"


def test_invalid_id_error_message_contains_expected_pattern() -> None:
    with pytest.raises(InvalidIdError) as exc_info:
        IdValidator.validate_strict(id_string="INT-20260220-01", id_type="intent_id")

    error_message = str(exc_info.value)
    assert "Invalid intent_id 'INT-20260220-01'" in error_message
    assert ID_PATTERNS["intent_id"].pattern in error_message


@pytest.mark.parametrize("id_string", ["", "中文-123", None])
def test_edge_cases_for_empty_none_like_and_unicode_inputs(id_string: object) -> None:
    raw_id_string = cast(str, id_string)
    assert IdValidator.validate(id_string=raw_id_string, id_type="intent_id") is False

    with pytest.raises(InvalidIdError):
        IdValidator.validate_strict(id_string=raw_id_string, id_type="intent_id")
