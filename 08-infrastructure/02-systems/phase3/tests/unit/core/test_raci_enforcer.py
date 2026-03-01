from __future__ import annotations

import pytest
from event_bus.core.constants import ESCALATION_MATRIX
from event_bus.core.raci_enforcer import RaciEnforcer, WaiverRequest


@pytest.fixture
def enforcer() -> RaciEnforcer:
    return RaciEnforcer()


@pytest.mark.parametrize(
    ("role", "action"),
    [
        ("prime", "override_any"),
        ("prime", "approve_constitutional"),
        ("governor", "enforce_laws"),
        ("governor", "validate_constitutional"),
        ("board", "approve_rfc"),
        ("board", "approve_waiver"),
        ("board", "vote_escalation"),
        ("architect", "design_system"),
        ("architect", "approve_technical"),
        ("squad_lead", "coordinate_squad"),
        ("squad_lead", "assign_task"),
        ("squad_lead", "report_status"),
        ("worker", "execute_task"),
        ("worker", "submit_evidence"),
        ("worker", "request_help"),
    ],
)
def test_authorize_all_role_permissions_allow(
    enforcer: RaciEnforcer, role: str, action: str
) -> None:
    result = enforcer.authorize(role=role, action=action)
    assert result.authorized is True
    assert result.reason == "authorized"


def test_authorize_cross_role_permission_is_denied(enforcer: RaciEnforcer) -> None:
    result = enforcer.authorize(role="worker", action="approve_waiver")
    assert result.authorized is False
    assert result.reason == "action not permitted for role"


def test_authorize_unknown_role_is_denied(enforcer: RaciEnforcer) -> None:
    result = enforcer.authorize(role="outsider", action="approve_rfc")
    assert result.authorized is False
    assert result.reason == "unknown role"


def test_authorize_unknown_action_is_denied(enforcer: RaciEnforcer) -> None:
    result = enforcer.authorize(role="worker", action="drop_database")
    assert result.authorized is False
    assert result.reason == "unknown action"


@pytest.mark.parametrize(
    ("role", "raci_type"),
    [
        ("prime", "I"),
        ("governor", "C"),
        ("board", "A"),
        ("architect", "A"),
        ("squad_lead", "R"),
        ("worker", "R"),
    ],
)
def test_get_raci_type_returns_expected(enforcer: RaciEnforcer, role: str, raci_type: str) -> None:
    assert enforcer.get_raci_type(role) == raci_type


def test_get_raci_type_unknown_role_raises(enforcer: RaciEnforcer) -> None:
    with pytest.raises(ValueError, match="Unknown role"):
        enforcer.get_raci_type("invalid")


@pytest.mark.parametrize(
    ("role", "layer"),
    [
        ("prime", "L-2"),
        ("governor", "L0"),
        ("board", "L2"),
        ("architect", "L2"),
        ("squad_lead", "L3"),
        ("worker", "L3"),
    ],
)
def test_get_layer_returns_expected(enforcer: RaciEnforcer, role: str, layer: str) -> None:
    assert enforcer.get_layer(role) == layer


def test_get_layer_unknown_role_raises(enforcer: RaciEnforcer) -> None:
    with pytest.raises(ValueError, match="Unknown role"):
        enforcer.get_layer("invalid")


@pytest.mark.parametrize("role", ["worker", "squad_lead"])
def test_escalate_from_responsible_goes_to_accountable(enforcer: RaciEnforcer, role: str) -> None:
    result = enforcer.escalate(current_role=role, reason="gate conflict")
    assert result.step == ESCALATION_MATRIX[1]
    assert result.escalated_to == "architect"


@pytest.mark.parametrize("role", ["board", "architect"])
def test_escalate_from_accountable_goes_to_board_vote(enforcer: RaciEnforcer, role: str) -> None:
    result = enforcer.escalate(current_role=role, reason="deadlock")
    assert result.step == ESCALATION_MATRIX[2]
    assert result.escalated_to == "board"


@pytest.mark.parametrize("role", ["governor", "prime"])
def test_escalate_from_consulted_or_informed_has_no_path(enforcer: RaciEnforcer, role: str) -> None:
    result = enforcer.escalate(current_role=role, reason="status")
    assert result.step == ESCALATION_MATRIX[0]
    assert result.reason == "no escalation path"


def test_escalate_unknown_role_fails_closed(enforcer: RaciEnforcer) -> None:
    result = enforcer.escalate(current_role="ghost", reason="bad state")
    assert result.step == ESCALATION_MATRIX[0]
    assert "failed closed" in result.reason


def test_escalation_never_targets_prime(enforcer: RaciEnforcer) -> None:
    for role in ("worker", "squad_lead", "board", "architect", "governor", "prime"):
        result = enforcer.escalate(current_role=role, reason="check")
        assert result.escalated_to != "prime"


def test_evaluate_waiver_valid_request_is_approved(enforcer: RaciEnforcer) -> None:
    waiver = WaiverRequest(
        requester="worker",
        gate_id="G2-runtime-001",
        justification="Board approved exception with mitigation plan.",
        evidence_ids=("EVT-20260220-001",),
    )
    result = enforcer.evaluate_waiver(waiver)
    assert result.approved is True
    assert result.errors == ()


def test_evaluate_waiver_missing_justification_is_rejected(enforcer: RaciEnforcer) -> None:
    waiver = WaiverRequest(
        requester="worker",
        gate_id="G2-runtime-001",
        justification="",
        evidence_ids=("EVT-20260220-001",),
    )
    result = enforcer.evaluate_waiver(waiver)
    assert result.approved is False
    assert any("justification" in err.lower() for err in result.errors)


def test_evaluate_waiver_missing_evidence_ids_is_rejected(enforcer: RaciEnforcer) -> None:
    waiver = WaiverRequest(
        requester="architect",
        gate_id="G3-runtime-001",
        justification="Emergency fix approved by board.",
        evidence_ids=(),
    )
    result = enforcer.evaluate_waiver(waiver)
    assert result.approved is False
    assert any("evidence_ids" in err for err in result.errors)


def test_evaluate_waiver_invalid_gate_id_is_rejected(enforcer: RaciEnforcer) -> None:
    waiver = WaiverRequest(
        requester="architect",
        gate_id="INVALID-GATE",
        justification="Emergency fix approved by board.",
        evidence_ids=("EVT-20260220-001",),
    )
    result = enforcer.evaluate_waiver(waiver)
    assert result.approved is False
    assert any("Invalid gate_id" in err for err in result.errors)


def test_evaluate_waiver_handles_runtime_exception_fail_closed(
    enforcer: RaciEnforcer, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(enforcer, "_waiver_policy", None)
    waiver = WaiverRequest(
        requester="worker",
        gate_id="G2-runtime-001",
        justification="approved",
        evidence_ids=("EVT-20260220-001",),
    )
    result = enforcer.evaluate_waiver(waiver)
    assert result.approved is False
    assert any("failed closed" in err for err in result.errors)


@pytest.mark.parametrize(
    ("role", "expected_permissions"),
    [
        ("prime", ("override_any", "approve_constitutional")),
        ("governor", ("enforce_laws", "validate_constitutional")),
        ("board", ("approve_rfc", "approve_waiver", "vote_escalation")),
        ("architect", ("design_system", "approve_technical")),
        ("squad_lead", ("coordinate_squad", "assign_task", "report_status")),
        ("worker", ("execute_task", "submit_evidence", "request_help")),
    ],
)
def test_get_permissions_returns_expected(
    enforcer: RaciEnforcer, role: str, expected_permissions: tuple[str, ...]
) -> None:
    assert enforcer.get_permissions(role) == expected_permissions


def test_get_permissions_unknown_role_raises(enforcer: RaciEnforcer) -> None:
    with pytest.raises(ValueError, match="Unknown role"):
        enforcer.get_permissions("invalid")


def test_authorize_handles_runtime_exception_fail_closed(
    enforcer: RaciEnforcer, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(enforcer, "_roles", None)
    result = enforcer.authorize(role="worker", action="execute_task")
    assert result.authorized is False
    assert "failed closed" in result.reason
