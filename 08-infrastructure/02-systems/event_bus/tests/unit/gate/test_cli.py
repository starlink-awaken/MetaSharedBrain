from __future__ import annotations

import threading
from dataclasses import FrozenInstanceError
from datetime import datetime, timezone
from typing import cast

import pytest
from event_bus.core.constants import GateLevel
from event_bus.core.raci_enforcer import AuthorizationResult, RaciEnforcer
from event_bus.gate import cli
from event_bus.gate.cli import (
    CLI_ERROR_CODES,
    CLIResult,
    gate_evaluate,
    gate_self_test,
    gate_status,
    gate_waive,
)
from event_bus.gate.engine import GateEngine
from event_bus.gate.models import GateRegistry
from event_bus.gate.waiver import GateWaiverManager


class FakeEnforcer:
    def __init__(
        self,
        *,
        deny_evaluate: bool = False,
        deny_approve_waiver: bool = False,
    ) -> None:
        self._deny_evaluate = deny_evaluate
        self._deny_approve_waiver = deny_approve_waiver
        self.calls: list[dict[str, object]] = []

    def authorize(self, **kwargs: object) -> AuthorizationResult:
        self.calls.append(dict(kwargs))
        role = str(kwargs.get("role", ""))
        action = str(kwargs.get("action", ""))

        if role == "board" and action == "approve_waiver":
            denied = self._deny_approve_waiver
            return AuthorizationResult(
                authorized=not denied,
                role=role,
                action=action,
                reason="denied" if denied else "authorized",
            )

        if action == "evaluate":
            if self._deny_evaluate:
                return AuthorizationResult(
                    authorized=False,
                    role=role,
                    action=action,
                    reason="denied",
                )
            return AuthorizationResult(
                authorized=False,
                role=role,
                action=action,
                reason="unknown action",
            )

        fallback_by_role = {
            "prime": "approve_constitutional",
            "governor": "validate_constitutional",
            "board": "approve_rfc",
            "architect": "approve_technical",
            "squad_lead": "report_status",
            "worker": "submit_evidence",
        }
        expected = fallback_by_role.get(role)
        if expected is None:
            return AuthorizationResult(False, role, action, "unknown role")
        if action == expected:
            return AuthorizationResult(True, role, action, "authorized")
        return AuthorizationResult(False, role, action, "action not permitted for role")


@pytest.fixture
def isolated_gate_cli(monkeypatch: pytest.MonkeyPatch) -> tuple[GateRegistry, FakeEnforcer]:
    registry = GateRegistry()
    enforcer = FakeEnforcer()
    typed_enforcer = cast(RaciEnforcer, enforcer)
    engine = GateEngine(registry=registry, enforcer=typed_enforcer)
    waiver = GateWaiverManager(registry=registry, enforcer=typed_enforcer)
    monkeypatch.setattr(cli, "_singleton_handles", lambda: (engine, waiver, registry, enforcer))
    return registry, enforcer


def _evidence(
    *,
    evidence_type: str | None = None,
    value: float = 1.0,
    ttl_seconds: int = 3600,
    quality_threshold: float = 0.8,
) -> dict[str, object]:
    payload: dict[str, object] = {
        "source": "auto",
        "owner": "system",
        "ttl_seconds": ttl_seconds,
        "quality_threshold": quality_threshold,
        "collection_method": "automated",
        "refresh_policy": "on_demand",
        "collected_at": datetime.now(tz=timezone.utc).isoformat(),
        "value": value,
    }
    if evidence_type is not None:
        payload["evidence_type"] = evidence_type
    return payload


def _g0_evidence() -> tuple[dict[str, object], ...]:
    return (_evidence(value=0.95),)


def _g1_evidence() -> tuple[dict[str, object], ...]:
    return (
        _evidence(
            evidence_type="schema_validation", value=1.0, ttl_seconds=1800, quality_threshold=1.0
        ),
        _evidence(
            evidence_type="cross_ref_check", value=1.0, ttl_seconds=1800, quality_threshold=1.0
        ),
    )


def _g2_evidence() -> tuple[dict[str, object], ...]:
    return (
        _evidence(
            evidence_type="test_coverage", value=0.98, ttl_seconds=3600, quality_threshold=0.8
        ),
        _evidence(
            evidence_type="dependency_check", value=0.99, ttl_seconds=3600, quality_threshold=0.95
        ),
    )


def _g3_evidence() -> tuple[dict[str, object], ...]:
    return (
        _evidence(
            evidence_type="layer_matrix_coverage",
            value=1.0,
            ttl_seconds=3600,
            quality_threshold=1.0,
        ),
        _evidence(
            evidence_type="integration_check",
            value=0.98,
            ttl_seconds=3600,
            quality_threshold=0.95,
        ),
    )


def _seed_failed_gate(registry: GateRegistry, gate_id: str = "G2-runtime-001") -> None:
    created = registry.create_instance(
        level=GateLevel.G2,
        intent_id="INT-20260220-901",
        gate_id=gate_id,
        metadata={"seeded": True},
    )
    evaluating = created.state_machine.transition("evaluating")
    failed = evaluating.transition("failed")
    registry.update_instance(gate_id, state_machine=failed)


def test_gate_evaluate_success_g0(isolated_gate_cli: tuple[GateRegistry, FakeEnforcer]) -> None:
    _ = isolated_gate_cli
    result = gate_evaluate("INT-20260220-001", "G0", "worker", _g0_evidence())
    assert result.success is True
    assert result.error_code is None
    assert result.data["gate_result"]["passed"] is True
    assert result.data["gate_result"]["level"] == "G0"


def test_gate_evaluate_accepts_gatelevel_enum(
    isolated_gate_cli: tuple[GateRegistry, FakeEnforcer],
) -> None:
    _ = isolated_gate_cli
    result = gate_evaluate("INT-20260220-002", GateLevel.G0, "worker", _g0_evidence())
    assert result.success is True
    assert result.data["gate_result"]["level"] == "G0"


def test_gate_evaluate_invalid_intent_id_returns_4203(
    isolated_gate_cli: tuple[GateRegistry, FakeEnforcer],
) -> None:
    _ = isolated_gate_cli
    result = gate_evaluate("BAD", "G0", "worker", _g0_evidence())
    assert result.success is False
    assert result.error_code == 4203
    assert result.data["error_name"] == "invalid_intent_id"


def test_gate_evaluate_unknown_role_returns_4201(
    isolated_gate_cli: tuple[GateRegistry, FakeEnforcer],
) -> None:
    _ = isolated_gate_cli
    result = gate_evaluate("INT-20260220-003", "G0", "external", _g0_evidence())
    assert result.success is False
    assert result.error_code == 4201


def test_gate_evaluate_rejects_unsupported_g4(
    isolated_gate_cli: tuple[GateRegistry, FakeEnforcer],
) -> None:
    _ = isolated_gate_cli
    result = gate_evaluate("INT-20260220-004", "G4", "worker", _g0_evidence())
    assert result.success is False
    assert result.error_code == 4202


def test_gate_evaluate_rejects_non_mapping_raw_evidence(
    isolated_gate_cli: tuple[GateRegistry, FakeEnforcer],
) -> None:
    _ = isolated_gate_cli
    result = gate_evaluate("INT-20260220-005", "G0", "worker", ["bad"])  # type: ignore[list-item]
    assert result.success is False
    assert result.error_code == 4202


def test_gate_evaluate_returns_ok_with_failed_gate_result_when_evidence_invalid(
    isolated_gate_cli: tuple[GateRegistry, FakeEnforcer],
) -> None:
    _ = isolated_gate_cli
    result = gate_evaluate("INT-20260220-006", "G0", "worker", ())
    assert result.success is True
    assert result.data["gate_result"]["passed"] is False
    assert "failed" in result.message


def test_gate_evaluate_g1_success(
    isolated_gate_cli: tuple[GateRegistry, FakeEnforcer],
) -> None:
    _ = isolated_gate_cli
    _ = gate_evaluate("INT-20260220-007", "G0", "worker", _g0_evidence())
    result = gate_evaluate("INT-20260220-007", "G1", "worker", _g1_evidence())
    assert result.success is True
    assert result.data["gate_result"]["passed"] is True
    assert result.data["gate_result"]["level"] == "G1"


def test_gate_waive_success(
    isolated_gate_cli: tuple[GateRegistry, FakeEnforcer],
) -> None:
    registry, _ = isolated_gate_cli
    _seed_failed_gate(registry, gate_id="G2-runtime-101")
    result = gate_waive(
        gate_id="G2-runtime-101",
        board_vote="BOARD-20260220-PASS",
        justification="Override approved for continuity.",
        audit_event_id="EVT-20260220-101",
    )
    assert result.success is True
    assert result.data["waiver"]["new_state"] == "waived"
    assert result.data["waiver"]["gate_id"] == "G2-runtime-101"


def test_gate_waive_unknown_gate_returns_4204(
    isolated_gate_cli: tuple[GateRegistry, FakeEnforcer],
) -> None:
    _ = isolated_gate_cli
    result = gate_waive(
        gate_id="G2-runtime-404",
        board_vote="BOARD-20260220-PASS",
        justification="Override approved.",
        audit_event_id="EVT-20260220-404",
    )
    assert result.success is False
    assert result.error_code == 4204


def test_gate_waive_requires_failed_state_returns_4205(
    isolated_gate_cli: tuple[GateRegistry, FakeEnforcer],
) -> None:
    registry, _ = isolated_gate_cli
    registry.create_instance(
        level=GateLevel.G2,
        intent_id="INT-20260220-102",
        gate_id="G2-runtime-102",
    )
    result = gate_waive(
        gate_id="G2-runtime-102",
        board_vote="BOARD-20260220-PASS",
        justification="Override approved.",
        audit_event_id="EVT-20260220-102",
    )
    assert result.success is False
    assert result.error_code == 4205


def test_gate_waive_invalid_audit_event_id_returns_4202(
    isolated_gate_cli: tuple[GateRegistry, FakeEnforcer],
) -> None:
    registry, _ = isolated_gate_cli
    _seed_failed_gate(registry, gate_id="G2-runtime-103")
    result = gate_waive(
        gate_id="G2-runtime-103",
        board_vote="BOARD-20260220-PASS",
        justification="Override approved.",
        audit_event_id="BAD",
    )
    assert result.success is False
    assert result.error_code == 4202


def test_gate_waive_board_authorization_denied_returns_4201(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    registry = GateRegistry()
    enforcer = FakeEnforcer(deny_approve_waiver=True)
    typed_enforcer = cast(RaciEnforcer, enforcer)
    engine = GateEngine(registry=registry, enforcer=typed_enforcer)
    waiver = GateWaiverManager(registry=registry, enforcer=typed_enforcer)
    monkeypatch.setattr(cli, "_singleton_handles", lambda: (engine, waiver, registry, enforcer))
    _seed_failed_gate(registry, gate_id="G2-runtime-104")
    result = gate_waive(
        gate_id="G2-runtime-104",
        board_vote="BOARD-20260220-PASS",
        justification="Override approved.",
        audit_event_id="EVT-20260220-104",
    )
    assert result.success is False
    assert result.error_code == 4201


def test_gate_status_by_gate_id(
    isolated_gate_cli: tuple[GateRegistry, FakeEnforcer],
) -> None:
    _ = isolated_gate_cli
    evaluated = gate_evaluate("INT-20260220-201", "G0", "worker", _g0_evidence())
    gate_id = evaluated.data["gate_result"]["gate_id"]
    status = gate_status(gate_id=gate_id)
    assert status.success is True
    assert status.data["gate"]["gate_id"] == gate_id


def test_gate_status_unknown_gate_id_returns_4204(
    isolated_gate_cli: tuple[GateRegistry, FakeEnforcer],
) -> None:
    _ = isolated_gate_cli
    result = gate_status(gate_id="G0-runtime-999")
    assert result.success is False
    assert result.error_code == 4204


def test_gate_status_list_all(
    isolated_gate_cli: tuple[GateRegistry, FakeEnforcer],
) -> None:
    _ = isolated_gate_cli
    _ = gate_evaluate("INT-20260220-202", "G0", "worker", _g0_evidence())
    _ = gate_evaluate("INT-20260220-203", "G0", "worker", _g0_evidence())
    status = gate_status()
    assert status.success is True
    assert status.data["total"] == 2
    assert len(status.data["gates"]) == 2


def test_gate_status_filter_by_level(
    isolated_gate_cli: tuple[GateRegistry, FakeEnforcer],
) -> None:
    _ = isolated_gate_cli
    _ = gate_evaluate("INT-20260220-204", "G0", "worker", _g0_evidence())
    _ = gate_evaluate("INT-20260220-205", "G0", "worker", _g0_evidence())
    status = gate_status(level="G0")
    assert status.success is True
    assert status.data["total"] == 2


def test_gate_status_filter_by_intent_id(
    isolated_gate_cli: tuple[GateRegistry, FakeEnforcer],
) -> None:
    _ = isolated_gate_cli
    _ = gate_evaluate("INT-20260220-206", "G0", "worker", _g0_evidence())
    _ = gate_evaluate("INT-20260220-207", "G0", "worker", _g0_evidence())
    status = gate_status(intent_id="INT-20260220-206")
    assert status.success is True
    assert status.data["total"] == 1
    assert status.data["gates"][0]["intent_id"] == "INT-20260220-206"


def test_gate_status_gate_id_and_filter_mismatch_returns_4202(
    isolated_gate_cli: tuple[GateRegistry, FakeEnforcer],
) -> None:
    _ = isolated_gate_cli
    evaluated = gate_evaluate("INT-20260220-208", "G0", "worker", _g0_evidence())
    gate_id = evaluated.data["gate_result"]["gate_id"]
    result = gate_status(gate_id=gate_id, level="G1")
    assert result.success is False
    assert result.error_code == 4202


def test_gate_self_test_returns_ok_payload() -> None:
    result = gate_self_test()
    assert result.success is True
    assert result.data["self_test"]["passed"] is True
    assert result.data["self_test"]["waive"]["new_state"] == "waived"


def test_cliresult_is_frozen() -> None:
    result = CLIResult(success=True, message="ok", data={}, error_code=None)
    with pytest.raises(FrozenInstanceError):
        result.message = "changed"  # type: ignore[misc]


def test_error_codes_are_stable() -> None:
    assert CLI_ERROR_CODES == {
        4201: "unauthorized_role",
        4202: "invalid_input",
        4203: "invalid_intent_id",
        4204: "unknown_gate_id",
        4205: "invalid_state_transition",
        4206: "evaluation_failed",
        4299: "unexpected_error",
    }


def test_error_codes_are_used_for_failures(
    isolated_gate_cli: tuple[GateRegistry, FakeEnforcer],
) -> None:
    _ = isolated_gate_cli
    failures = [
        gate_evaluate("BAD", "G0", "worker", _g0_evidence()),
        gate_evaluate("INT-20260220-300", "G4", "worker", _g0_evidence()),
        gate_waive("G2-runtime-404", "BOARD", "reason", "EVT-20260220-300"),
        gate_status(gate_id="G0-runtime-404"),
    ]
    for item in failures:
        assert item.success is False
        assert item.error_code in CLI_ERROR_CODES


def test_thread_safety_concurrent_gate_evaluate(
    isolated_gate_cli: tuple[GateRegistry, FakeEnforcer],
) -> None:
    _ = isolated_gate_cli
    results: list[CLIResult] = []
    errors: list[Exception] = []
    lock = threading.Lock()

    def _worker(index: int) -> None:
        try:
            result = gate_evaluate(
                intent_id=f"INT-20260220-{index + 500:03d}",
                level="G0",
                evaluator="worker",
                raw_evidence=_g0_evidence(),
            )
            with lock:
                results.append(result)
        except Exception as exc:
            with lock:
                errors.append(exc)

    threads = [threading.Thread(target=_worker, args=(idx,)) for idx in range(24)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    assert errors == []
    assert len(results) == 24
    assert all(item.success for item in results)
    gate_ids = [item.data["gate_result"]["gate_id"] for item in results]
    assert len(set(gate_ids)) == 24


def test_gate_pipeline_g0_to_g3_success(
    isolated_gate_cli: tuple[GateRegistry, FakeEnforcer],
) -> None:
    _ = isolated_gate_cli
    intent_id = "INT-20260220-600"
    g0 = gate_evaluate(intent_id, "G0", "worker", _g0_evidence())
    g1 = gate_evaluate(intent_id, "G1", "worker", _g1_evidence())
    g2 = gate_evaluate(intent_id, "G2", "worker", _g2_evidence())
    g3 = gate_evaluate(intent_id, "G3", "worker", _g3_evidence())
    assert g0.data["gate_result"]["passed"] is True
    assert g1.data["gate_result"]["passed"] is True
    assert g2.data["gate_result"]["passed"] is True
    assert g3.data["gate_result"]["passed"] is True
