from __future__ import annotations

from dataclasses import dataclass

import pytest
from event_bus.core.constants import MessageType
from event_bus.runtime import bootstrap as bootstrap_module


@dataclass
class _FakeEventLogManager:
    events: list[dict[str, str]]

    def append_event(
        self,
        *,
        event_type: str,
        payload: dict[str, str],
        intent_id: str,
        causality_id: str,
    ) -> str:
        self.events.append(
            {
                "event_type": event_type,
                "step": payload["step"],
                "status": payload["status"],
                "intent_id": intent_id,
                "causality_id": causality_id,
            }
        )
        return "EVT-20260221-001"


class _FakeRouter:
    def route(self, envelope: object) -> list[object]:
        return [envelope]


class _FakeBridge:
    def __init__(self, event_types: tuple[str, ...] = (MessageType.STATUS_UPDATE.value,)) -> None:
        self._event_types = event_types

    @property
    def registered_event_types(self) -> tuple[str, ...]:
        return self._event_types


@pytest.fixture(autouse=True)
def _reset_runtime_state(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(bootstrap_module, "_runtime_state", None)


def _patch_happy_path(
    monkeypatch: pytest.MonkeyPatch,
) -> tuple[_FakeEventLogManager, list[str], _FakeRouter]:
    fake_logger = _FakeEventLogManager(events=[])
    init_order: list[str] = []
    router = _FakeRouter()

    monkeypatch.setattr(bootstrap_module, "_create_event_log_manager", lambda: fake_logger)

    def _core_config() -> object:
        init_order.append("core_config")
        return object()

    def _gate_engine() -> object:
        init_order.append("gate_engine")
        return object()

    def _squad_manager() -> object:
        init_order.append("squad_manager")
        return type("SquadManager", (), {"_router": router})()

    def _kpi_manager() -> object:
        init_order.append("kpi_manager")
        return type("KPIManager", (), {"_router": router})()

    def _bridge(_: object) -> _FakeBridge:
        init_order.append("reflex_bridge")
        return _FakeBridge()

    monkeypatch.setattr(bootstrap_module, "get_control_plane", _core_config)
    monkeypatch.setattr(bootstrap_module, "_router", router)
    monkeypatch.setattr(bootstrap_module, "get_gate_engine", _gate_engine)
    monkeypatch.setattr(bootstrap_module, "get_squad_coordination_manager", _squad_manager)
    monkeypatch.setattr(bootstrap_module, "get_kpi_alert_manager", _kpi_manager)
    monkeypatch.setattr(bootstrap_module, "_activate_reflex_bridge", _bridge)

    return fake_logger, init_order, router


def test_bootstrap_event_bus_initializes_in_required_order_and_logs_steps(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    fake_logger, init_order, router = _patch_happy_path(monkeypatch)

    state = bootstrap_module.bootstrap_event_bus()

    assert state.bus_router is router
    assert init_order[:5] == [
        "core_config",
        "gate_engine",
        "squad_manager",
        "kpi_manager",
        "reflex_bridge",
    ]

    starts = [item["step"] for item in fake_logger.events if item["status"] == "starting"]
    assert starts[:5] == [
        "core_config",
        "bus_router",
        "gate_engine",
        "squad_manager",
        "kpi_manager",
    ]


def test_bootstrap_event_bus_is_idempotent(monkeypatch: pytest.MonkeyPatch) -> None:
    _, _, _ = _patch_happy_path(monkeypatch)

    first = bootstrap_module.bootstrap_event_bus()
    second = bootstrap_module.bootstrap_event_bus()

    assert first is second


def test_bootstrap_event_bus_fails_fast_when_module_init_fails(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    fake_logger, _, router = _patch_happy_path(monkeypatch)

    def _boom() -> object:
        raise ValueError("gate unavailable")

    monkeypatch.setattr(bootstrap_module, "get_gate_engine", _boom)

    with pytest.raises(RuntimeError, match="Failed to initialize 'gate_engine'"):
        bootstrap_module.bootstrap_event_bus()

    assert any(
        item["step"] == "gate_engine" and item["status"] == "failed" for item in fake_logger.events
    )
    assert bootstrap_module._runtime_state is None
    assert router is not None


def test_bootstrap_event_bus_fails_when_required_singleton_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _patch_happy_path(monkeypatch)
    monkeypatch.setattr(bootstrap_module, "_router", None)

    with pytest.raises(RuntimeError, match="Failed to initialize 'bus_router'"):
        bootstrap_module.bootstrap_event_bus()


def test_bootstrap_event_bus_fails_when_reflex_bridge_not_active(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _patch_happy_path(monkeypatch)

    monkeypatch.setattr(
        bootstrap_module,
        "_activate_reflex_bridge",
        lambda _: _FakeBridge(event_types=()),
    )

    with pytest.raises(RuntimeError, match="Runtime bootstrap verification failed"):
        bootstrap_module.bootstrap_event_bus()
