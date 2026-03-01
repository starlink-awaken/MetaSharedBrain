from __future__ import annotations

import os
import time
from collections.abc import Mapping
from dataclasses import dataclass
from threading import Event, Lock
from types import MappingProxyType

from event_bus.bus.ack_manager import AckManager, _ack_manager
from event_bus.bus.models import VALID_PRIORITIES, DeliveryReceipt, MessageEnvelope, create_envelope
from event_bus.bus.telemetry import get_bus_telemetry
from event_bus.core.constants import CANONICAL_MESSAGE_TYPES
from event_bus.core.id_validator import IdValidator, InvalidIdError
from event_bus.kpi.baseline import get_kpi_collector
from event_bus.kpi.trend import TrendDirection, get_trend_analyzer
from event_bus.runtime.bootstrap import bootstrap_event_bus

DEFAULT_SPEND_MILLI_ECU = 1000
DEFAULT_EARN_MILLI_ECU = 500


def _canonical_message_type_values() -> frozenset[str]:
    return frozenset(
        item.value if hasattr(item, "value") else str(item) for item in CANONICAL_MESSAGE_TYPES
    )


def _is_non_empty_string(value: object) -> bool:
    return isinstance(value, str) and value.strip() != ""


@dataclass(frozen=True, slots=True)
class _AckWaitSnapshot:
    required: bool
    waited: bool
    completed: bool
    timed_out: bool
    acked_subscribers: tuple[str, ...]
    pending_subscribers: tuple[str, ...]
    wait_timeout_seconds: float

    def as_dict(self) -> dict[str, object]:
        return {
            "required": self.required,
            "waited": self.waited,
            "completed": self.completed,
            "timed_out": self.timed_out,
            "acked_subscribers": list(self.acked_subscribers),
            "pending_subscribers": list(self.pending_subscribers),
            "wait_timeout_seconds": self.wait_timeout_seconds,
        }


@dataclass(frozen=True, slots=True)
class _SubmissionSnapshot:
    ok: bool
    intent_id: str
    event_id: str | None
    message_type: str
    target: str
    priority: str
    delivery_receipts: tuple[dict[str, object], ...]
    ack: _AckWaitSnapshot

    def as_dict(self) -> dict[str, object]:
        return {
            "ok": self.ok,
            "intent_id": self.intent_id,
            "event_id": self.event_id,
            "message_type": self.message_type,
            "target": self.target,
            "priority": self.priority,
            "delivery_receipts": list(self.delivery_receipts),
            "ack": self.ack.as_dict(),
        }


@dataclass(frozen=True, slots=True)
class _ValidatedSubmission:
    intent_id: str
    message_type: str
    target: str
    payload: Mapping[str, object]
    priority: str
    wait_for_ack: bool
    ack_wait_seconds: float


class Phase3Orchestrator:
    ACK_WAIT_CAP_SECONDS = 5.0
    ACK_POLL_SECONDS = 0.05

    def __init__(
        self,
        *,
        bootstrap_fn=bootstrap_event_bus,
        ack_manager: AckManager | None = None,
    ) -> None:
        self._bootstrap_fn = bootstrap_fn
        self._ack_manager = ack_manager or _ack_manager
        self._runtime_state = self._bootstrap_fn()
        self._source = "phase3_orchestrator"
        self._canonical_message_types = _canonical_message_type_values()
        self._lock = Lock()

    def submit_intent(
        self,
        intent_id: str,
        message_type: str,
        target: str,
        payload: Mapping[str, object],
    ) -> dict[str, object]:
        stage = "bootstrap"
        event_id: str | None = None
        resolved_priority = "normal"

        try:
            self._runtime_state = self._bootstrap_fn()
            self._log_milestone(
                intent_id=intent_id,
                event_id=None,
                stage=stage,
                status="ok",
                details={"target": target},
            )

            stage = "validate_inputs"
            validated = self._validate_inputs(
                intent_id=intent_id,
                message_type=message_type,
                target=target,
                payload=payload,
            )
            resolved_priority = validated.priority
            self._log_milestone(
                intent_id=intent_id,
                event_id=None,
                stage=stage,
                status="ok",
                details={
                    "message_type": validated.message_type,
                    "priority": resolved_priority,
                },
            )

            stage = "build_envelope"
            envelope = create_envelope(
                message_type=validated.message_type,
                source=self._source,
                target=validated.target,
                payload=dict(validated.payload),
                intent_id=validated.intent_id,
                priority=resolved_priority,
            )
            event_id = envelope.event_id
            self._log_milestone(
                intent_id=intent_id,
                event_id=event_id,
                stage=stage,
                status="ok",
                details={"timestamp": envelope.timestamp},
            )

            telemetry = get_bus_telemetry()
            telemetry.record_publish(
                event_id=envelope.event_id,
                channel=self._message_type_to_topic(envelope.message_type),
                message_type=envelope.message_type,
                subscriber_count=len(self._runtime_state.bus_router.list_subscriptions()),
            )

            sprint_id = os.environ.get("SHAREDBRAIN_SPRINT_ID", "sprint-0")
            agent_id = envelope.source or "unknown-agent"
            task_id = envelope.intent_id

            # --- ECU SPEND GATE (fail-closed) ---
            try:
                self._runtime_state.event_log_manager.record_spend(
                    sprint_id=sprint_id,
                    agent_id=agent_id,
                    task_id=task_id,
                    amount_milli_ecu=DEFAULT_SPEND_MILLI_ECU,
                )
            except Exception as exc:
                self._log_milestone(
                    intent_id=intent_id,
                    event_id=event_id,
                    stage="ecu_spend",
                    status="error",
                    details={"error_type": type(exc).__name__, "error": str(exc)},
                )
                return {
                    "ok": False,
                    "intent_id": validated.intent_id,
                    "event_id": event_id,
                    "message_type": validated.message_type,
                    "target": validated.target,
                    "priority": resolved_priority,
                    "delivery_receipts": [],
                    "error": "ECU spend deduction failed",
                }

            stage = "publish_route"
            delivery_receipts = self._runtime_state.bus_router.route(envelope)
            for receipt in delivery_receipts:
                telemetry.record_delivery(receipt.event_id)
            self._log_milestone(
                intent_id=intent_id,
                event_id=event_id,
                stage=stage,
                status="ok",
                details={"delivered_count": len(delivery_receipts)},
            )

            ack_wait = self._track_and_optionally_wait_for_ack(
                envelope=envelope,
                receipts=delivery_receipts,
                wait_for_ack=validated.wait_for_ack,
                timeout_seconds=validated.ack_wait_seconds,
            )
            if ack_wait.completed:
                telemetry.record_ack(envelope.event_id)

                # --- ECU EARN (best-effort) ---
                try:
                    self._runtime_state.event_log_manager.record_earn(
                        sprint_id=sprint_id,
                        agent_id=agent_id,
                        task_id=task_id,
                        amount_milli_ecu=DEFAULT_EARN_MILLI_ECU,
                    )
                except Exception as exc:
                    self._log_milestone(
                        intent_id=intent_id,
                        event_id=event_id,
                        stage="ecu_earn",
                        status="warning",
                        details={"error_type": type(exc).__name__, "error": str(exc)},
                    )

            snapshot = _SubmissionSnapshot(
                ok=True,
                intent_id=validated.intent_id,
                event_id=event_id,
                message_type=validated.message_type,
                target=validated.target,
                priority=resolved_priority,
                delivery_receipts=tuple(self._receipt_to_dict(item) for item in delivery_receipts),
                ack=ack_wait,
            )
            self._log_milestone(
                intent_id=intent_id,
                event_id=event_id,
                stage="submit_complete",
                status="ok",
                details={
                    "ack_completed": ack_wait.completed,
                    "ack_timed_out": ack_wait.timed_out,
                },
            )
            return snapshot.as_dict()
        except Exception as exc:
            self._log_milestone(
                intent_id=intent_id,
                event_id=event_id,
                stage=stage,
                status="error",
                details={"error_type": type(exc).__name__, "error": str(exc)},
            )
            return {
                "ok": False,
                "intent_id": intent_id,
                "event_id": event_id,
                "message_type": message_type,
                "target": target,
                "priority": resolved_priority,
                "delivery_receipts": [],
                "error": {
                    "type": type(exc).__name__,
                    "stage": stage,
                    "message": str(exc),
                },
            }

    def inspect_system_health(self) -> dict[str, object]:
        stage = "health_inspect"
        try:
            self._runtime_state = self._bootstrap_fn()
            self._log_milestone(
                intent_id="INT-20260221-999",
                event_id=None,
                stage=stage,
                status="start",
                details={},
            )

            gate_summary = self._collect_gate_health()
            kpi_summary = self._collect_kpi_health()
            bus_summary = get_bus_telemetry().get_summary()
            ack_summary = self._ack_manager.get_stats()

            self._log_milestone(
                intent_id="INT-20260221-999",
                event_id=None,
                stage=stage,
                status="ok",
                details={"gate_instances": gate_summary["total_instances"]},
            )
            return {
                "ok": True,
                "gate": gate_summary,
                "kpi": kpi_summary,
                "bus": bus_summary,
                "ack": ack_summary,
            }
        except Exception as exc:
            self._log_milestone(
                intent_id="INT-20260221-999",
                event_id=None,
                stage=stage,
                status="error",
                details={"error": str(exc), "error_type": type(exc).__name__},
            )
            return {
                "ok": False,
                "error": {
                    "type": type(exc).__name__,
                    "stage": stage,
                    "message": str(exc),
                },
            }

    def _validate_inputs(
        self,
        *,
        intent_id: str,
        message_type: str,
        target: str,
        payload: Mapping[str, object],
    ) -> _ValidatedSubmission:
        try:
            IdValidator.validate_strict(intent_id, "intent_id")
        except InvalidIdError as exc:
            raise ValueError(str(exc)) from exc

        if not isinstance(message_type, str) or message_type.strip() == "":
            raise ValueError("message_type must be a non-empty string.")
        resolved_message_type = IdValidator.resolve_alias(message_type.strip())
        if resolved_message_type not in self._canonical_message_types:
            raise ValueError(f"Unknown message_type '{message_type}'.")

        if not _is_non_empty_string(target):
            raise ValueError("target must be a non-empty string.")
        if not isinstance(payload, Mapping):
            raise ValueError("payload must be a mapping object.")

        payload_copy = MappingProxyType(dict(payload))
        raw_priority = payload_copy.get("priority", "normal")
        if not isinstance(raw_priority, str):
            raise ValueError("payload.priority must be a string when provided.")
        priority = raw_priority.lower().strip()
        if priority not in VALID_PRIORITIES:
            raise ValueError(f"priority '{priority}' must be one of: {sorted(VALID_PRIORITIES)}.")

        wait_for_ack = bool(payload_copy.get("wait_for_ack", False))
        if priority == "critical":
            wait_for_ack = True

        raw_wait_seconds = payload_copy.get("ack_wait_seconds", self.ACK_WAIT_CAP_SECONDS)
        if not isinstance(raw_wait_seconds, (int, float, str)):
            raise ValueError("payload.ack_wait_seconds must be a number when provided.")
        try:
            wait_seconds = float(raw_wait_seconds)
        except (TypeError, ValueError) as exc:
            raise ValueError("payload.ack_wait_seconds must be a number when provided.") from exc

        if wait_seconds < 0:
            raise ValueError("payload.ack_wait_seconds must be >= 0.")
        wait_seconds = min(wait_seconds, self.ACK_WAIT_CAP_SECONDS)

        return _ValidatedSubmission(
            intent_id=intent_id,
            message_type=resolved_message_type,
            target=target,
            payload=payload_copy,
            priority=priority,
            wait_for_ack=wait_for_ack,
            ack_wait_seconds=wait_seconds,
        )

    def _track_and_optionally_wait_for_ack(
        self,
        *,
        envelope: MessageEnvelope,
        receipts: list[DeliveryReceipt],
        wait_for_ack: bool,
        timeout_seconds: float,
    ) -> _AckWaitSnapshot:
        ack_required_receipts = [item for item in receipts if item.ack_required]
        for receipt in ack_required_receipts:
            self._ack_manager.track(
                receipt, timeout_seconds=timeout_seconds or self.ACK_WAIT_CAP_SECONDS
            )

        if not ack_required_receipts:
            return _AckWaitSnapshot(
                required=False,
                waited=False,
                completed=True,
                timed_out=False,
                acked_subscribers=(),
                pending_subscribers=(),
                wait_timeout_seconds=timeout_seconds,
            )

        if not wait_for_ack:
            acked, pending = self._collect_ack_status(envelope.event_id, ack_required_receipts)
            return _AckWaitSnapshot(
                required=True,
                waited=False,
                completed=not pending,
                timed_out=False,
                acked_subscribers=acked,
                pending_subscribers=pending,
                wait_timeout_seconds=timeout_seconds,
            )

        self._log_milestone(
            intent_id=envelope.intent_id,
            event_id=envelope.event_id,
            stage="ack_wait",
            status="start",
            details={"timeout_seconds": timeout_seconds},
        )
        completion_event = Event()
        deadline = time.monotonic() + timeout_seconds
        acked: tuple[str, ...] = ()
        pending: tuple[str, ...] = tuple(item.subscriber_id for item in ack_required_receipts)

        while True:
            self._ack_manager.check_timeouts()
            acked, pending = self._collect_ack_status(envelope.event_id, ack_required_receipts)
            if not pending:
                completion_event.set()
                break

            remaining = deadline - time.monotonic()
            if remaining <= 0:
                break
            completion_event.wait(min(self.ACK_POLL_SECONDS, remaining))

        timed_out = not completion_event.is_set()
        self._log_milestone(
            intent_id=envelope.intent_id,
            event_id=envelope.event_id,
            stage="ack_wait",
            status="timeout" if timed_out else "ok",
            details={"pending_count": len(pending), "acked_count": len(acked)},
        )
        return _AckWaitSnapshot(
            required=True,
            waited=True,
            completed=completion_event.is_set(),
            timed_out=timed_out,
            acked_subscribers=acked,
            pending_subscribers=pending,
            wait_timeout_seconds=timeout_seconds,
        )

    def _collect_ack_status(
        self,
        event_id: str,
        receipts: list[DeliveryReceipt],
    ) -> tuple[tuple[str, ...], tuple[str, ...]]:
        tracker_map = getattr(self._ack_manager, "_trackers", {})
        acked: list[str] = []
        pending: list[str] = []

        for receipt in receipts:
            tracker = tracker_map.get((event_id, receipt.subscriber_id))
            status = getattr(tracker, "status", "pending")
            if status == "acked":
                acked.append(receipt.subscriber_id)
            else:
                pending.append(receipt.subscriber_id)

        return tuple(sorted(acked)), tuple(sorted(pending))

    def _collect_gate_health(self) -> dict[str, object]:
        registry = getattr(self._runtime_state.gate_engine, "_registry", None)
        if registry is None or not hasattr(registry, "list_instances"):
            return {"total_instances": 0, "levels": {}, "states": {}}

        instances = registry.list_instances()
        by_level: dict[str, int] = {}
        by_state: dict[str, int] = {}
        for item in instances:
            level_name = item.definition.level.value
            state_name = item.state_machine.current_state
            by_level[level_name] = by_level.get(level_name, 0) + 1
            by_state[state_name] = by_state.get(state_name, 0) + 1

        return {
            "total_instances": len(instances),
            "levels": dict(sorted(by_level.items())),
            "states": dict(sorted(by_state.items())),
        }

    def _collect_kpi_health(self) -> dict[str, object]:
        collector = get_kpi_collector()
        snapshots = collector.get_snapshots()
        latest_baseline_id = snapshots[-1].baseline_id if snapshots else None

        trends_summary: dict[str, object] = {
            "available": False,
            "stability_score": 0.0,
            "degrading_kpis": [],
        }

        if len(snapshots) >= 2:
            analyzer = get_trend_analyzer()
            trends = analyzer.analyze_trend(current=snapshots[-1], previous=snapshots[-2])
            stability_score = float(analyzer.get_stability_score(trends))
            degrading = sorted(
                item.kpi_name for item in trends if item.direction is TrendDirection.DEGRADING
            )
            trends_summary = {
                "available": True,
                "stability_score": stability_score,
                "degrading_kpis": degrading,
            }

        active_alerts_fn = getattr(self._runtime_state.kpi_manager, "active_alerts", None)
        active_alert_count = 0
        if callable(active_alerts_fn):
            try:
                active_alerts = active_alerts_fn()
                if isinstance(active_alerts, (Mapping, tuple, list, set, frozenset)):
                    active_alert_count = int(len(active_alerts))
            except Exception:
                active_alert_count = 0

        return {
            "snapshot_count": len(snapshots),
            "latest_baseline_id": latest_baseline_id,
            "trend": trends_summary,
            "active_alert_count": active_alert_count,
        }

    @staticmethod
    def _receipt_to_dict(receipt: DeliveryReceipt) -> dict[str, object]:
        return {
            "event_id": receipt.event_id,
            "subscriber_id": receipt.subscriber_id,
            "delivered_at": receipt.delivered_at,
            "ack_required": receipt.ack_required,
            "acked": receipt.acked,
        }

    @staticmethod
    def _message_type_to_topic(message_type: str) -> str:
        prefix, _, suffix = message_type.lower().partition("_")
        prefix_map = {
            "task": "task.*",
            "rfc": "rfc.*",
            "squad": "squad.*",
            "gate": "gate.*",
            "kpi": "kpi.*",
        }
        mapped = prefix_map.get(prefix)
        if mapped is not None:
            stem = mapped[:-1] if mapped.endswith("*") else mapped
            return f"{stem}{suffix}" if suffix else stem.rstrip(".")
        return message_type.lower().replace("_", ".")

    def _log_milestone(
        self,
        *,
        intent_id: str,
        event_id: str | None,
        stage: str,
        status: str,
        details: Mapping[str, object],
    ) -> None:
        manager = getattr(self._runtime_state, "event_log_manager", None)
        if manager is None:
            return

        if not _is_non_empty_string(intent_id):
            intent_id = "INT-20260221-999"

        payload = {
            "stage": stage,
            "status": status,
            "source": self._source,
            "event_id": event_id,
            "details": dict(details),
        }

        causality_id = (
            event_id if _is_non_empty_string(event_id) else f"orchestrator:{stage}:{status}"
        )
        try:
            manager.append_event(
                event_type="PHASE3_ORCHESTRATOR",
                payload=payload,
                intent_id=intent_id,
                causality_id=causality_id,
            )
        except Exception:
            return


_orchestrator: Phase3Orchestrator | None = None
_orchestrator_lock = Lock()


def get_orchestrator() -> Phase3Orchestrator:
    global _orchestrator
    if _orchestrator is not None:
        return _orchestrator
    with _orchestrator_lock:
        if _orchestrator is None:
            _orchestrator = Phase3Orchestrator()
    return _orchestrator


__all__ = ["Phase3Orchestrator", "get_orchestrator"]
