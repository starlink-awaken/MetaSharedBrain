from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from threading import Lock
from typing import TypeVar

from event_bus.bus.reflex_bridge import ReflexBridge
from event_bus.bus.router import MessageRouter, _router
from event_bus.core.constants import MessageType
from event_bus.core.control_plane_loader import ControlPlaneConfig, get_control_plane
from event_bus.gate.engine import GateEngine, get_gate_engine
from event_bus.kpi.alerts import KPIAlertManager, get_kpi_alert_manager
from event_bus.squads.coordination import SquadCoordinationManager, get_squad_coordination_manager
from memory.event_log import EventLogManager


@dataclass(frozen=True, slots=True)
class Phase3RuntimeState:
    core_config: ControlPlaneConfig
    bus_router: MessageRouter
    gate_engine: GateEngine
    squad_manager: SquadCoordinationManager
    kpi_manager: KPIAlertManager
    reflex_bridge: ReflexBridge
    event_log_manager: EventLogManager


_bootstrap_lock = Lock()
_runtime_state: Phase3RuntimeState | None = None
_T = TypeVar("_T")


def _create_event_log_manager() -> EventLogManager:
    return EventLogManager()


def _log_step(manager: EventLogManager, step: str, status: str) -> None:
    try:
        manager.append_event(
            event_type="PHASE3_RUNTIME_BOOTSTRAP",
            payload={"step": step, "status": status},
            intent_id="INT-20260221-BOOTSTRAP",
            causality_id=f"bootstrap:{step}:{status}",
        )
    except Exception as exc:
        raise RuntimeError(
            f"Failed logging bootstrap step '{step}' with status '{status}'."
        ) from exc


def _ensure_initialized(value: _T | None, *, name: str) -> _T:
    if value is None:
        raise RuntimeError(f"Required singleton '{name}' is missing.")
    return value


def _activate_reflex_bridge(bus_router: MessageRouter) -> ReflexBridge:
    bridge = ReflexBridge()
    bridge.on_reflex_event(
        MessageType.STATUS_UPDATE.value, lambda envelope: bus_router.route(envelope)
    )
    return bridge


def _verify_runtime_links(state: Phase3RuntimeState) -> None:
    squad_router = getattr(state.squad_manager, "_router", None)
    if squad_router is not state.bus_router:
        raise RuntimeError("Squad manager is not linked to the Context Bus router singleton.")

    kpi_router = getattr(state.kpi_manager, "_router", None)
    if kpi_router is not state.bus_router:
        raise RuntimeError("KPI manager is not linked to the Context Bus router singleton.")

    if MessageType.STATUS_UPDATE.value not in state.reflex_bridge.registered_event_types:
        raise RuntimeError("Context Bus reflexive bridge is not active.")


def _init_with_logging(
    *,
    manager: EventLogManager,
    step_name: str,
    initializer: Callable[[], _T | None],
    singleton_name: str,
) -> _T:
    _log_step(manager, step_name, "starting")
    try:
        value = _ensure_initialized(initializer(), name=singleton_name)
    except Exception as exc:
        _log_step(manager, step_name, "failed")
        raise RuntimeError(f"Failed to initialize '{singleton_name}'.") from exc
    _log_step(manager, step_name, "ready")
    return value


def bootstrap_event_bus() -> Phase3RuntimeState:
    global _runtime_state
    if _runtime_state is not None:
        return _runtime_state

    with _bootstrap_lock:
        if _runtime_state is not None:
            return _runtime_state

        try:
            event_log_manager = _ensure_initialized(
                _create_event_log_manager(),
                name="event_log_manager",
            )
        except Exception as exc:
            raise RuntimeError("Failed to initialize 'event_log_manager'.") from exc
        _log_step(event_log_manager, "event_log_manager", "ready")

        core_config = _init_with_logging(
            manager=event_log_manager,
            step_name="core_config",
            initializer=get_control_plane,
            singleton_name="core_config",
        )
        bus_router = _init_with_logging(
            manager=event_log_manager,
            step_name="bus_router",
            initializer=lambda: _router,
            singleton_name="bus_router",
        )
        gate_engine = _init_with_logging(
            manager=event_log_manager,
            step_name="gate_engine",
            initializer=get_gate_engine,
            singleton_name="gate_engine",
        )
        squad_manager = _init_with_logging(
            manager=event_log_manager,
            step_name="squad_manager",
            initializer=get_squad_coordination_manager,
            singleton_name="squad_manager",
        )
        kpi_manager = _init_with_logging(
            manager=event_log_manager,
            step_name="kpi_manager",
            initializer=get_kpi_alert_manager,
            singleton_name="kpi_manager",
        )
        reflex_bridge = _init_with_logging(
            manager=event_log_manager,
            step_name="reflex_bridge",
            initializer=lambda: _activate_reflex_bridge(bus_router),
            singleton_name="reflex_bridge",
        )

        state = Phase3RuntimeState(
            core_config=core_config,
            bus_router=bus_router,
            gate_engine=gate_engine,
            squad_manager=squad_manager,
            kpi_manager=kpi_manager,
            reflex_bridge=reflex_bridge,
            event_log_manager=event_log_manager,
        )

        _log_step(event_log_manager, "runtime_link_verification", "starting")
        try:
            _verify_runtime_links(state)
        except Exception as exc:
            _log_step(event_log_manager, "runtime_link_verification", "failed")
            raise RuntimeError("Runtime bootstrap verification failed.") from exc
        _log_step(event_log_manager, "runtime_link_verification", "ready")

        _runtime_state = state
        _log_step(event_log_manager, "phase3_runtime", "ready")
        return _runtime_state


__all__ = ["Phase3RuntimeState", "bootstrap_event_bus"]
