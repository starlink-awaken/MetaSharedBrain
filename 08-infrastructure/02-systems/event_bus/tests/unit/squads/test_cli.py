from __future__ import annotations

import threading
from dataclasses import FrozenInstanceError

import pytest
from event_bus.core.constants import GateLevel
from event_bus.squads import cli
from event_bus.squads.cli import (
    CLI_ERROR_CODES,
    CLIResult,
    squad_dissolve,
    squad_form,
    squad_pause,
    squad_resume,
    squad_status,
)
from event_bus.squads.lifecycle import LifecycleManager
from event_bus.squads.models import SquadRegistry


@pytest.fixture
def isolated_squad_runtime(
    monkeypatch: pytest.MonkeyPatch,
) -> tuple[SquadRegistry, LifecycleManager]:
    registry = SquadRegistry()
    lifecycle = LifecycleManager(registry=registry)
    monkeypatch.setattr(cli, "_singleton_handles", lambda: (registry, lifecycle))
    return registry, lifecycle


def _form_default() -> CLIResult:
    return squad_form(
        intent_id="INT-20260220-001",
        squad_type="implementation",
        requested_by="squad_lead",
    )


def test_squad_form_success(isolated_squad_runtime: tuple[SquadRegistry, LifecycleManager]) -> None:
    _ = isolated_squad_runtime
    result = _form_default()
    assert result.success is True
    assert result.error_code is None
    assert result.data["action"] == "form"
    assert result.data["squad"]["state"] == "active"
    assert result.data["squad"]["intent_id"] == "INT-20260220-001"


def test_squad_form_unauthorized_role_fails(
    isolated_squad_runtime: tuple[SquadRegistry, LifecycleManager],
) -> None:
    _ = isolated_squad_runtime
    result = squad_form(
        intent_id="INT-20260220-001",
        squad_type="implementation",
        requested_by="worker",
    )
    assert result.success is False
    assert result.error_code == 4101
    assert result.data["error_name"] == "unauthorized_role"


def test_squad_form_invalid_intent_id_fails(
    isolated_squad_runtime: tuple[SquadRegistry, LifecycleManager],
) -> None:
    _ = isolated_squad_runtime
    result = squad_form(
        intent_id="INT-BAD",
        squad_type="implementation",
        requested_by="board",
    )
    assert result.success is False
    assert result.error_code == 4103
    assert result.data["error_name"] == "invalid_intent_id"


def test_squad_form_invalid_metadata_type_fails(
    isolated_squad_runtime: tuple[SquadRegistry, LifecycleManager],
) -> None:
    _ = isolated_squad_runtime
    result = squad_form(
        intent_id="INT-20260220-001",
        squad_type="implementation",
        requested_by="board",
        metadata="oops",  # type: ignore[arg-type]
    )
    assert result.success is False
    assert result.error_code == 4102


def test_squad_form_with_custom_definition_fields(
    isolated_squad_runtime: tuple[SquadRegistry, LifecycleManager],
) -> None:
    _ = isolated_squad_runtime
    result = squad_form(
        intent_id="INT-20260220-002",
        squad_type="delivery",
        requested_by="board",
        metadata={
            "objective": "Ship release candidate",
            "success_criteria": ["release tagged", "smoke green"],
            "constraints": ["no hotfix shortcuts"],
            "max_duration_hours": 6,
            "min_size": 2,
            "max_size": 6,
            "max_concurrent": 2,
            "capability_requirements": [
                {
                    "capability_id": "CAP-20260220-100",
                    "name": "release_ops",
                    "required": True,
                    "min_proficiency": 0.8,
                }
            ],
            "gate_requirements": [
                {"gate_level": GateLevel.G1.value, "required_before": "active", "blocking": True}
            ],
        },
    )
    assert result.success is True
    assert result.data["squad"]["squad_type"] == "delivery"


def test_squad_pause_success(
    isolated_squad_runtime: tuple[SquadRegistry, LifecycleManager],
) -> None:
    _ = isolated_squad_runtime
    formed = _form_default()
    squad_id = formed.data["squad"]["squad_id"]
    paused = squad_pause(squad_id=squad_id, reason="awaiting dependency", paused_by="squad_lead")
    assert paused.success is True
    assert paused.data["squad"]["state"] == "paused"
    assert paused.data["squad"]["metadata"]["pause_reason"] == "awaiting dependency"


def test_squad_pause_wrong_state_fails(
    isolated_squad_runtime: tuple[SquadRegistry, LifecycleManager],
) -> None:
    _ = isolated_squad_runtime
    formed = _form_default()
    squad_id = formed.data["squad"]["squad_id"]
    first = squad_pause(squad_id=squad_id, reason="one", paused_by="board")
    second = squad_pause(squad_id=squad_id, reason="two", paused_by="board")
    assert first.success is True
    assert second.success is False
    assert second.error_code == 4105


def test_squad_pause_unauthorized_fails(
    isolated_squad_runtime: tuple[SquadRegistry, LifecycleManager],
) -> None:
    _ = isolated_squad_runtime
    formed = _form_default()
    squad_id = formed.data["squad"]["squad_id"]
    result = squad_pause(squad_id=squad_id, reason="no access", paused_by="worker")
    assert result.success is False
    assert result.error_code == 4101


def test_squad_pause_unknown_squad_fails(
    isolated_squad_runtime: tuple[SquadRegistry, LifecycleManager],
) -> None:
    _ = isolated_squad_runtime
    result = squad_pause(squad_id="SQD-20260220-999", reason="none", paused_by="board")
    assert result.success is False
    assert result.error_code == 4104


def test_squad_resume_success(
    isolated_squad_runtime: tuple[SquadRegistry, LifecycleManager],
) -> None:
    _ = isolated_squad_runtime
    formed = _form_default()
    squad_id = formed.data["squad"]["squad_id"]
    _ = squad_pause(squad_id=squad_id, reason="blocked", paused_by="board")
    resumed = squad_resume(squad_id=squad_id, resumed_by="squad_lead")
    assert resumed.success is True
    assert resumed.data["squad"]["state"] == "active"
    assert resumed.data["squad"]["metadata"]["resumed_by"] == "squad_lead"


def test_squad_resume_wrong_state_fails(
    isolated_squad_runtime: tuple[SquadRegistry, LifecycleManager],
) -> None:
    _ = isolated_squad_runtime
    formed = _form_default()
    squad_id = formed.data["squad"]["squad_id"]
    resumed = squad_resume(squad_id=squad_id, resumed_by="board")
    assert resumed.success is False
    assert resumed.error_code == 4105


def test_squad_resume_unauthorized_fails(
    isolated_squad_runtime: tuple[SquadRegistry, LifecycleManager],
) -> None:
    _ = isolated_squad_runtime
    formed = _form_default()
    squad_id = formed.data["squad"]["squad_id"]
    _ = squad_pause(squad_id=squad_id, reason="blocked", paused_by="board")
    resumed = squad_resume(squad_id=squad_id, resumed_by="worker")
    assert resumed.success is False
    assert resumed.error_code == 4101


def test_squad_dissolve_success(
    isolated_squad_runtime: tuple[SquadRegistry, LifecycleManager],
) -> None:
    _ = isolated_squad_runtime
    formed = _form_default()
    squad_id = formed.data["squad"]["squad_id"]
    dissolved = squad_dissolve(squad_id=squad_id, reason="objective met", dissolved_by="board")
    assert dissolved.success is True
    assert dissolved.data["squad"]["state"] == "dissolved"
    assert dissolved.data["squad"]["metadata"]["dissolved_reason"] == "objective met"


def test_squad_dissolve_unauthorized_not_board_fails(
    isolated_squad_runtime: tuple[SquadRegistry, LifecycleManager],
) -> None:
    _ = isolated_squad_runtime
    formed = _form_default()
    squad_id = formed.data["squad"]["squad_id"]
    dissolved = squad_dissolve(squad_id=squad_id, reason="stop", dissolved_by="squad_lead")
    assert dissolved.success is False
    assert dissolved.error_code == 4101


def test_squad_status_by_id(isolated_squad_runtime: tuple[SquadRegistry, LifecycleManager]) -> None:
    _ = isolated_squad_runtime
    formed = _form_default()
    squad_id = formed.data["squad"]["squad_id"]
    status = squad_status(squad_id=squad_id)
    assert status.success is True
    assert status.data["squad"]["squad_id"] == squad_id


def test_squad_status_unknown_id_fails(
    isolated_squad_runtime: tuple[SquadRegistry, LifecycleManager],
) -> None:
    _ = isolated_squad_runtime
    status = squad_status(squad_id="SQD-20260220-888")
    assert status.success is False
    assert status.error_code == 4104


def test_squad_status_list_all(
    isolated_squad_runtime: tuple[SquadRegistry, LifecycleManager],
) -> None:
    _ = isolated_squad_runtime
    _ = squad_form("INT-20260220-010", "implementation", "board")
    _ = squad_form("INT-20260220-011", "implementation", "board")
    status = squad_status()
    assert status.success is True
    assert status.data["total"] == 2
    assert len(status.data["squads"]) == 2


def test_squad_status_filter_by_state(
    isolated_squad_runtime: tuple[SquadRegistry, LifecycleManager],
) -> None:
    _ = isolated_squad_runtime
    active = squad_form("INT-20260220-020", "implementation", "board")
    paused = squad_form("INT-20260220-021", "implementation", "board")
    _ = squad_pause(paused.data["squad"]["squad_id"], reason="wait", paused_by="board")
    status = squad_status(state="paused")
    assert status.success is True
    assert status.data["total"] == 1
    assert status.data["squads"][0]["squad_id"] != active.data["squad"]["squad_id"]


def test_cliresult_frozen() -> None:
    result = CLIResult(success=True, message="ok", data={}, error_code=None)
    with pytest.raises(FrozenInstanceError):
        result.message = "changed"  # type: ignore[misc]


def test_error_codes_are_consistent(
    isolated_squad_runtime: tuple[SquadRegistry, LifecycleManager],
) -> None:
    _ = isolated_squad_runtime
    failures = [
        squad_form("INT-BAD", "implementation", "board"),
        squad_form("INT-20260220-030", "implementation", "worker"),
        squad_pause("SQD-20260220-777", "x", "board"),
        squad_status("SQD-20260220-776"),
    ]
    for failure in failures:
        assert failure.success is False
        assert failure.error_code is not None
        assert failure.error_code in CLI_ERROR_CODES


def test_audit_metadata_recorded(
    isolated_squad_runtime: tuple[SquadRegistry, LifecycleManager],
) -> None:
    _ = isolated_squad_runtime
    formed = squad_form(
        intent_id="INT-20260220-040",
        squad_type="implementation",
        requested_by="board",
        metadata={"source": "unit-test"},
    )
    squad_id = formed.data["squad"]["squad_id"]
    paused = squad_pause(squad_id, reason="dependency blocked", paused_by="board")
    metadata = paused.data["squad"]["metadata"]
    assert metadata["source"] == "unit-test"
    assert metadata["audit_last_action"] == "form"
    assert metadata["audit_actor"] == "board"
    assert metadata["pause_reason"] == "dependency blocked"
    assert metadata["last_state_changed_by"] == "board"


def test_thread_safety_concurrent_form(
    isolated_squad_runtime: tuple[SquadRegistry, LifecycleManager],
) -> None:
    _ = isolated_squad_runtime
    results: list[CLIResult] = []
    errors: list[Exception] = []
    lock = threading.Lock()

    def _worker(index: int) -> None:
        try:
            result = squad_form(
                intent_id=f"INT-20260220-{index + 100:03d}",
                squad_type="implementation",
                requested_by="board",
            )
            with lock:
                results.append(result)
        except Exception as exc:
            with lock:
                errors.append(exc)

    threads = [threading.Thread(target=_worker, args=(index,)) for index in range(24)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    assert errors == []
    assert len(results) == 24
    assert all(item.success for item in results)
    squad_ids = [item.data["squad"]["squad_id"] for item in results]
    assert len(set(squad_ids)) == 24


def test_raci_input_trims_whitespace_for_actor(
    isolated_squad_runtime: tuple[SquadRegistry, LifecycleManager],
) -> None:
    _ = isolated_squad_runtime
    result = squad_form(
        intent_id="INT-20260220-090",
        squad_type="implementation",
        requested_by=" board ",
    )
    assert result.success is True
    assert result.data["audit"]["requested_by"] == "board"
