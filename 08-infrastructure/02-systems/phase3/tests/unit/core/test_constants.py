from __future__ import annotations

import re

from event_bus.core.constants import (
    ESCALATION_MATRIX,
    EVIDENCE_TYPES,
    GATE_DEFINITIONS,
    ID_PATTERNS,
    REVIEW_REQUEST,
    GateLevel,
    MessageType,
)


def test_id_patterns_are_compiled_and_match_valid_examples() -> None:
    expected_valid = {
        "intent_id": "INT-20260220-001",
        "task_id": "TASK-20260220-017",
        "squad_id": "SQD-a1b2c3d4-002",
        "gate_id": "G2-runtime-001",
        "event_id": "EVT-20260220-101",
        "capability_id": "CAP-L3-orchestration-012",
        "kpi_id": "KPI-primary-prime_satisfaction",
    }

    for pattern_name, sample in expected_valid.items():
        pattern = ID_PATTERNS[pattern_name]
        assert isinstance(pattern, re.Pattern)
        assert pattern.fullmatch(sample) is not None


def test_id_patterns_reject_invalid_examples() -> None:
    expected_invalid = {
        "intent_id": "INT-2026-001",
        "task_id": "TASK-20260220-01",
        "squad_id": "SQD-XYZ123-002",
        "gate_id": "G5-runtime-001",
        "event_id": "EVT-20260220-1",
        "capability_id": "CAP-L5-orchestration-012",
        "kpi_id": "KPI-prime-prime_satisfaction",
    }

    for pattern_name, sample in expected_invalid.items():
        pattern = ID_PATTERNS[pattern_name]
        assert pattern.fullmatch(sample) is None


def test_message_types_are_complete_and_alias_is_present() -> None:
    expected_message_types = {
        "TASK_COMPLETED",
        "TASK_ASSIGNED",
        "TASK_BLOCKED",
        "RFC_SUBMITTED",
        "RFC_REVIEW_REQUEST",
        "RFC_STATUS",
        "STANDARD_PUBLISHED",
        "STATUS_UPDATE",
        "HELP_NEEDED",
        "CHANGE_PROPAGATION",
        "SYSTEM_RELOAD",
        "SESSION_END",
        "RETRO_COMPLETE",
        "SESSION_START",
        "INTERRUPT",
    }
    actual_message_types = {member.value for member in MessageType}

    assert actual_message_types == expected_message_types
    assert len(actual_message_types) == 15
    assert REVIEW_REQUEST is MessageType.RFC_REVIEW_REQUEST


def test_gate_thresholds_and_timeouts_match_ssot() -> None:
    g0 = GATE_DEFINITIONS[GateLevel.G0]
    assert g0.timeout_seconds == 300
    assert g0.fail_mode == "closed"
    assert g0.checks[0].evidence_type == "constitutional_alignment"
    assert g0.checks[0].operator == ">="
    assert g0.checks[0].threshold == 0.80

    g1 = GATE_DEFINITIONS[GateLevel.G1]
    assert g1.timeout_seconds == 300
    assert {(check.evidence_type, check.operator, check.threshold) for check in g1.checks} == {
        ("schema_validation", "==", 1.00),
        ("cross_ref_check", "==", 1.00),
    }

    g2 = GATE_DEFINITIONS[GateLevel.G2]
    assert g2.timeout_seconds == 600
    assert {(check.evidence_type, check.operator, check.threshold) for check in g2.checks} == {
        ("test_coverage", ">=", 0.80),
        ("dependency_check", ">=", 0.95),
    }

    g3 = GATE_DEFINITIONS[GateLevel.G3]
    assert g3.timeout_seconds == 600
    assert {(check.evidence_type, check.operator, check.threshold) for check in g3.checks} == {
        ("layer_matrix_coverage", "==", 1.00),
        ("integration_check", ">=", 0.95),
    }

    g4 = GATE_DEFINITIONS[GateLevel.G4]
    assert g4.timeout_seconds == 600
    assert {(check.evidence_type, check.operator, check.threshold) for check in g4.checks} == {
        ("kpi_baseline", ">=", 0.95),
        ("trend_stability", ">=", 0.90),
    }


def test_escalation_chain_ordering_and_role_exclusion() -> None:
    assert [step.value for step in ESCALATION_MATRIX] == [
        "responsible_role_resolution",
        "accountable_role_decision",
        "board_vote",
    ]
    assert all("prime" not in step.value for step in ESCALATION_MATRIX)


def test_evidence_threshold_boundaries_are_exact() -> None:
    assert EVIDENCE_TYPES["constitutional_alignment"].quality_threshold == 0.80
    assert EVIDENCE_TYPES["schema_validation"].quality_threshold == 1.00
    assert EVIDENCE_TYPES["cross_ref_check"].quality_threshold == 1.00
    assert EVIDENCE_TYPES["test_coverage"].quality_threshold == 0.80
    assert EVIDENCE_TYPES["dependency_check"].quality_threshold == 0.95
    assert EVIDENCE_TYPES["layer_matrix_coverage"].quality_threshold == 1.00
    assert EVIDENCE_TYPES["integration_check"].quality_threshold == 0.95
    assert EVIDENCE_TYPES["kpi_baseline"].quality_threshold == 0.95
    assert EVIDENCE_TYPES["trend_stability"].quality_threshold == 0.90
