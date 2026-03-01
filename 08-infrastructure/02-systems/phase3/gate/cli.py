from __future__ import annotations

import threading
import time
from dataclasses import dataclass
from datetime import UTC, datetime
from types import MappingProxyType
from typing import Any

from event_bus.core.constants import GateLevel
from event_bus.core.id_validator import IdValidator
from event_bus.core.raci_enforcer import AuthorizationResult, RaciEnforcer
from event_bus.gate.engine import EvaluationRequest, GateEngine, get_gate_engine
from event_bus.gate.models import GateInstance, GateRegistry, GateResult, get_gate_registry
from event_bus.gate.waiver import (
    GateWaiverManager,
    WaiverRecord,
    WaiverRequest,
    get_gate_waiver_manager,
)

__all__ = (
    "CLIResult",
    "CLI_ERROR_CODES",
    "gate_evaluate",
    "gate_waive",
    "gate_status",
    "gate_self_test",
)


CLI_ERROR_CODES: dict[int, str] = {
    4201: "unauthorized_role",
    4202: "invalid_input",
    4203: "invalid_intent_id",
    4204: "unknown_gate_id",
    4205: "invalid_state_transition",
    4206: "evaluation_failed",
    4299: "unexpected_error",
}

_EVALUATE_FALLBACK_ACTION_BY_ROLE = MappingProxyType(
    {
        "prime": "approve_constitutional",
        "governor": "validate_constitutional",
        "board": "approve_rfc",
        "architect": "approve_technical",
        "squad_lead": "report_status",
        "worker": "submit_evidence",
    }
)

_COMMAND_LOCK = threading.Lock()


@dataclass(frozen=True, slots=True)
class CLIResult:
    success: bool
    message: str
    data: dict[str, Any]
    error_code: int | None


def _now_ts() -> float:
    return time.time()


def _now_iso() -> str:
    return datetime.now(UTC).isoformat()


def _error(action: str, code: int, message: str, **extra: Any) -> CLIResult:
    payload: dict[str, Any] = {
        "action": action,
        "status": "error",
        "error_name": CLI_ERROR_CODES.get(code, "unknown_error"),
        "timestamp": _now_iso(),
    }
    payload.update(extra)
    return CLIResult(success=False, message=message, data=payload, error_code=code)


def _ok(action: str, message: str, **extra: Any) -> CLIResult:
    payload: dict[str, Any] = {
        "action": action,
        "status": "ok",
        "timestamp": _now_iso(),
    }
    payload.update(extra)
    return CLIResult(success=True, message=message, data=payload, error_code=None)


def _require_non_empty(value: str, field_name: str) -> str:
    if not isinstance(value, str) or value.strip() == "":
        raise ValueError(f"{field_name} must be a non-empty string.")
    return value.strip()


def _require_evidence_tuple(
    raw_evidence: tuple[dict[str, object], ...] | list[dict[str, object]],
) -> tuple[dict[str, object], ...]:
    if isinstance(raw_evidence, list):
        converted = tuple(raw_evidence)
    elif isinstance(raw_evidence, tuple):
        converted = raw_evidence
    else:
        raise ValueError("raw_evidence must be tuple[dict, ...] or list[dict].")

    if any(not isinstance(item, dict) for item in converted):
        raise ValueError("raw_evidence must contain only dict items.")
    return tuple(dict(item) for item in converted)


def _resolve_level(raw_level: GateLevel | str, field_name: str = "level") -> GateLevel:
    if isinstance(raw_level, GateLevel):
        level = raw_level
    else:
        text = _require_non_empty(raw_level, field_name).upper()
        if text in GateLevel.__members__:
            level = GateLevel[text]
        else:
            raise ValueError(f"Unknown {field_name} '{raw_level}'.")

    if level not in (GateLevel.G0, GateLevel.G1, GateLevel.G2, GateLevel.G3):
        raise ValueError(f"Unsupported {field_name} '{level.value}'. Only G0-G3 are supported.")
    return level


def _singleton_handles() -> tuple[GateEngine, GateWaiverManager, GateRegistry, RaciEnforcer]:
    return get_gate_engine(), get_gate_waiver_manager(), get_gate_registry(), RaciEnforcer()


class _WaiveProxyEnforcer:
    def __init__(self, base: RaciEnforcer) -> None:
        self._base = base

    def authorize(self, **kwargs: object) -> AuthorizationResult:
        role = str(kwargs.get("role", ""))
        action = str(kwargs.get("action", ""))
        resource = kwargs.get("resource")

        if action != "waive":
            try:
                return self._base.authorize(role=role, action=action, resource=resource)  # type: ignore[call-arg]
            except TypeError:
                return self._base.authorize(role=role, action=action)

        try:
            result = self._base.authorize(
                role=role,
                action="approve_waiver",
                resource=resource,  # type: ignore[call-arg]
            )
        except TypeError:
            result = self._base.authorize(role=role, action="approve_waiver")

        return AuthorizationResult(
            authorized=result.authorized,
            role=role,
            action="waive",
            reason=result.reason,
        )


def _authorize_evaluate(enforcer: RaciEnforcer, *, role: str, level: GateLevel) -> tuple[bool, str]:
    resource = f"gate:{level.name}"
    try:
        result = enforcer.authorize(role=role, action="evaluate", resource=resource)  # type: ignore[call-arg]
    except TypeError:
        result = enforcer.authorize(role=role, action="evaluate")

    if result.authorized:
        return True, "authorized"
    if result.reason != "unknown action":
        return False, result.reason

    fallback_action = _EVALUATE_FALLBACK_ACTION_BY_ROLE.get(role)
    if fallback_action is None:
        return False, result.reason

    try:
        fallback = enforcer.authorize(
            role=role,
            action=fallback_action,
            resource=resource,  # type: ignore[call-arg]
        )
    except TypeError:
        fallback = enforcer.authorize(role=role, action=fallback_action)

    return fallback.authorized, fallback.reason


def _authorize_waive(enforcer: RaciEnforcer) -> tuple[bool, str]:
    try:
        result = enforcer.authorize(role="board", action="approve_waiver", resource="gate")  # type: ignore[call-arg]
    except TypeError:
        result = enforcer.authorize(role="board", action="approve_waiver")
    return result.authorized, result.reason


def _serialize_result(result: GateResult) -> dict[str, Any]:
    metadata = dict(result.threshold_metadata) if result.threshold_metadata is not None else None
    return {
        "gate_id": result.gate_id,
        "level": result.level.value,
        "passed": result.passed,
        "score": result.score,
        "threshold": result.threshold,
        "threshold_metadata": metadata,
        "evidence_count": result.evidence_count,
        "evaluator": result.evaluator,
        "evaluated_at": result.evaluated_at,
        "reason": result.reason,
    }


def _serialize_instance(instance: GateInstance) -> dict[str, Any]:
    return {
        "gate_id": instance.gate_id,
        "level": instance.definition.level.value,
        "state": instance.state_machine.current_state,
        "intent_id": instance.intent_id,
        "score": instance.score,
        "evaluator": instance.evaluator,
        "evidence_refs": list(instance.evidence_refs),
        "created_at": instance.created_at,
        "evaluated_at": instance.evaluated_at,
        "metadata": dict(instance.metadata),
    }


def _serialize_waiver(record: WaiverRecord) -> dict[str, Any]:
    return {
        "gate_id": record.gate_id,
        "intent_id": record.intent_id,
        "waived_by": record.waived_by,
        "board_vote": record.board_vote,
        "override_justification": record.override_justification,
        "audit_event_id": record.audit_event_id,
        "previous_state": record.previous_state,
        "new_state": record.new_state,
        "waived_at": record.waived_at,
    }


def gate_evaluate(
    intent_id: str,
    level: GateLevel | str,
    evaluator: str,
    raw_evidence: tuple[dict[str, object], ...] | list[dict[str, object]],
) -> CLIResult:
    try:
        resolved_intent = _require_non_empty(intent_id, "intent_id")
        if not IdValidator.validate(resolved_intent, "intent_id"):
            return _error(
                "evaluate",
                4203,
                f"Invalid intent_id '{resolved_intent}'.",
                intent_id=resolved_intent,
            )

        resolved_level = _resolve_level(level)
        resolved_evaluator = _require_non_empty(evaluator, "evaluator")
        resolved_evidence = _require_evidence_tuple(raw_evidence)

        with _COMMAND_LOCK:
            engine, _, _, enforcer = _singleton_handles()
            authorized, reason = _authorize_evaluate(
                enforcer,
                role=resolved_evaluator,
                level=resolved_level,
            )
            if not authorized:
                return _error(
                    "evaluate",
                    4201,
                    (
                        f"RACI violation: role '{resolved_evaluator}' cannot run 'evaluate' "
                        f"for level '{resolved_level.value}' ({reason})."
                    ),
                    intent_id=resolved_intent,
                    level=resolved_level.value,
                    evaluator=resolved_evaluator,
                )

            request = EvaluationRequest(
                intent_id=resolved_intent,
                gate_level=resolved_level,
                evaluator=resolved_evaluator,
                raw_evidence=resolved_evidence,
                metadata=MappingProxyType(
                    {
                        "cli_action": "evaluate",
                        "cli_received_at": _now_ts(),
                    }
                ),
            )
            result = engine.evaluate(request)

        return _ok(
            "evaluate",
            f"Gate '{result.gate_id}' evaluated: {'passed' if result.passed else 'failed'}.",
            gate_result=_serialize_result(result),
            audit={
                "intent_id": resolved_intent,
                "level": resolved_level.value,
                "evaluator": resolved_evaluator,
                "evidence_items": len(resolved_evidence),
            },
        )
    except ValueError as exc:
        return _error("evaluate", 4202, str(exc), intent_id=intent_id, level=str(level))
    except Exception as exc:
        return _error("evaluate", 4299, f"Unexpected evaluate error: {exc}")


def gate_waive(
    gate_id: str,
    board_vote: str,
    justification: str,
    audit_event_id: str,
) -> CLIResult:
    try:
        resolved_gate_id = _require_non_empty(gate_id, "gate_id")
        resolved_board_vote = _require_non_empty(board_vote, "board_vote")
        resolved_justification = _require_non_empty(justification, "justification")
        resolved_audit_event_id = _require_non_empty(audit_event_id, "audit_event_id")

        with _COMMAND_LOCK:
            _, _, registry, enforcer = _singleton_handles()
            authorized, reason = _authorize_waive(enforcer)
            if not authorized:
                return _error(
                    "waive",
                    4201,
                    (f"RACI violation: role 'board' cannot run 'waive' ({reason})."),
                    gate_id=resolved_gate_id,
                )

            waiver_manager = GateWaiverManager(
                registry=registry,
                enforcer=_WaiveProxyEnforcer(enforcer),
            )
            record = waiver_manager.waive_gate(
                WaiverRequest(
                    gate_id=resolved_gate_id,
                    requested_by="board",
                    board_vote=resolved_board_vote,
                    override_justification=resolved_justification,
                    audit_event_id=resolved_audit_event_id,
                )
            )

        return _ok(
            "waive",
            f"Gate '{resolved_gate_id}' waived by board vote.",
            waiver=_serialize_waiver(record),
            audit={
                "gate_id": resolved_gate_id,
                "requested_by": "board",
                "audit_event_id": resolved_audit_event_id,
            },
        )
    except ValueError as exc:
        message = str(exc)
        if "requires failed state" in message:
            return _error("waive", 4205, message, gate_id=gate_id)
        return _error("waive", 4202, message, gate_id=gate_id)
    except PermissionError as exc:
        return _error("waive", 4201, str(exc), gate_id=gate_id)
    except KeyError as exc:
        return _error("waive", 4204, str(exc), gate_id=gate_id)
    except Exception as exc:
        return _error("waive", 4299, f"Unexpected waive error: {exc}", gate_id=gate_id)


def gate_status(
    gate_id: str | None = None,
    level: GateLevel | str | None = None,
    intent_id: str | None = None,
) -> CLIResult:
    try:
        resolved_intent: str | None = None
        resolved_level: GateLevel | None = None

        if intent_id is not None:
            resolved_intent = _require_non_empty(intent_id, "intent_id")
        if level is not None:
            resolved_level = _resolve_level(level)

        with _COMMAND_LOCK:
            _, _, registry, _ = _singleton_handles()
            if gate_id is not None:
                resolved_gate_id = _require_non_empty(gate_id, "gate_id")
                instance = registry.get_instance(resolved_gate_id)
                if instance is None:
                    return _error("status", 4204, f"Unknown gate_id '{resolved_gate_id}'.")
                if resolved_level is not None and instance.definition.level != resolved_level:
                    return _error(
                        "status",
                        4202,
                        "Filter mismatch: gate_id does not match requested level.",
                        gate_id=resolved_gate_id,
                        level=resolved_level.value,
                    )
                if resolved_intent is not None and instance.intent_id != resolved_intent:
                    return _error(
                        "status",
                        4202,
                        "Filter mismatch: gate_id does not match requested intent_id.",
                        gate_id=resolved_gate_id,
                        intent_id=resolved_intent,
                    )
                return _ok(
                    "status",
                    f"Found gate '{resolved_gate_id}'.",
                    gate=_serialize_instance(instance),
                )

            items = registry.list_instances(level=resolved_level)

        if resolved_intent is not None:
            items = [item for item in items if item.intent_id == resolved_intent]

        serialized = [_serialize_instance(item) for item in items]
        return _ok(
            "status",
            "Gate status listed.",
            total=len(serialized),
            filters={
                "level": resolved_level.value if resolved_level is not None else None,
                "intent_id": resolved_intent,
            },
            gates=serialized,
        )
    except ValueError as exc:
        return _error(
            "status", 4202, str(exc), gate_id=gate_id, level=str(level), intent_id=intent_id
        )
    except Exception as exc:
        return _error("status", 4299, f"Unexpected status error: {exc}")


def gate_self_test() -> CLIResult:
    try:
        with _COMMAND_LOCK:
            registry = GateRegistry()
            engine = GateEngine(registry=registry)
            enforcer = RaciEnforcer()

            evaluate_allowed, evaluate_reason = _authorize_evaluate(
                enforcer,
                role="worker",
                level=GateLevel.G0,
            )

            g0_evidence = (
                {
                    "source": "self_test",
                    "owner": "system",
                    "ttl_seconds": 3600,
                    "quality_threshold": 0.80,
                    "collection_method": "automated",
                    "refresh_policy": "on_demand",
                    "collected_at": _now_iso(),
                    "value": 0.95,
                },
            )
            evaluate_result = engine.evaluate(
                EvaluationRequest(
                    intent_id="INT-20260220-700",
                    gate_level=GateLevel.G0,
                    evaluator="worker",
                    raw_evidence=g0_evidence,
                    metadata=MappingProxyType({"self_test": True}),
                )
            )

            waive_allowed, waive_reason = _authorize_waive(enforcer)
            if not waive_allowed:
                raise PermissionError(f"board waive authorization denied ({waive_reason})")

            waiver = GateWaiverManager(
                registry=registry,
                enforcer=_WaiveProxyEnforcer(enforcer),
            )

            failed_gate = registry.create_instance(
                level=GateLevel.G2,
                intent_id="INT-20260220-701",
                gate_id="G2-runtime-701",
            )
            evaluating = failed_gate.state_machine.transition("evaluating")
            failed = evaluating.transition("failed")
            registry.update_instance("G2-runtime-701", state_machine=failed)

            waive_record = waiver.waive_gate(
                WaiverRequest(
                    gate_id="G2-runtime-701",
                    requested_by="board",
                    board_vote="BOARD-SELFTEST-PASS",
                    override_justification="Self-test waiver path",
                    audit_event_id="EVT-20260220-701",
                )
            )

            status_items = registry.list_instances()

        checks = {
            "evaluate_authorization": evaluate_allowed,
            "evaluate_authorization_reason": evaluate_reason,
            "waive_authorization": waive_allowed,
            "waive_authorization_reason": waive_reason,
            "evaluate_operation": evaluate_result.passed,
            "waive_operation": waive_record.new_state == "waived",
            "status_operation": len(status_items) >= 2,
        }
        passed = all(
            bool(checks[item])
            for item in ("evaluate_authorization", "waive_operation", "status_operation")
        )
        return _ok(
            "self_test",
            "Gate CLI self-test completed.",
            self_test={
                "passed": passed,
                "checks": checks,
                "evaluate": _serialize_result(evaluate_result),
                "waive": _serialize_waiver(waive_record),
                "status_total": len(status_items),
            },
        )
    except Exception as exc:
        return _error("self_test", 4299, f"Self-test failed: {exc}")
