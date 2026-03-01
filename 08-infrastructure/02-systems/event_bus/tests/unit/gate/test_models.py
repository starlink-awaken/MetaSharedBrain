from __future__ import annotations

import re
import threading
from dataclasses import FrozenInstanceError
from datetime import datetime, timezone
from types import MappingProxyType
from unittest.mock import patch

import pytest
from event_bus.core.constants import GateLevel
from event_bus.gate import models
from event_bus.gate.models import (
    GateDefinition,
    GateInstance,
    GateRegistry,
    GateResult,
    create_gate_id,
    get_gate_registry,
    load_gate_definitions,
)


def _definition() -> GateDefinition:
    return GateDefinition(
        level=GateLevel.G0,
        name="Constitutional Fit",
        threshold=0.8,
        timeout_seconds=300,
        required_evidence_types=frozenset({"constitutional_alignment"}),
        auto_approve=True,
        description="Validate constitutional alignment.",
    )


def _instance(
    gate_id: str = "G0-20260220-001", intent_id: str = "INT-20260220-001"
) -> GateInstance:
    return GateInstance(
        gate_id=gate_id,
        definition=_definition(),
        intent_id=intent_id,
        state_machine=models.create_gate_machine(),
        evidence_refs=("EV-1",),
        score=0.95,
        evaluator="auto",
        created_at=1.0,
        evaluated_at=2.0,
        metadata={"source": "test"},
    )


def test_gate_definition_is_valid_and_frozen() -> None:
    definition = _definition()
    assert definition.level == GateLevel.G0
    assert definition.threshold == 0.8
    with pytest.raises(FrozenInstanceError):
        definition.name = "changed"  # type: ignore[misc]


@pytest.mark.parametrize(
    ("name", "threshold"),
    [("", 0.8), ("ok", 1.2)],
)
def test_gate_definition_rejects_invalid_values(name: str, threshold: float) -> None:
    with pytest.raises(ValueError):
        GateDefinition(
            level=GateLevel.G0,
            name=name,
            threshold=threshold,
            timeout_seconds=300,
            required_evidence_types=frozenset({"constitutional_alignment"}),
            auto_approve=True,
            description="desc",
        )


def test_gate_instance_wraps_mapping_proxy_and_rejects_invalid_ids() -> None:
    instance = _instance()
    assert isinstance(instance.metadata, MappingProxyType)
    with pytest.raises(TypeError):
        instance.metadata["new"] = "value"  # type: ignore[index]
    with pytest.raises(ValueError, match="gate_id"):
        _instance(gate_id="BAD")
    with pytest.raises(ValueError, match="intent_id"):
        _instance(intent_id="BAD")


def test_gate_instance_rejects_score_out_of_range() -> None:
    with pytest.raises(ValueError, match="score"):
        GateInstance(
            gate_id="G0-20260220-001",
            definition=_definition(),
            intent_id="INT-20260220-001",
            state_machine=models.create_gate_machine(),
            evidence_refs=(),
            score=2.0,
            evaluator=None,
            created_at=1.0,
            evaluated_at=None,
            metadata={},
        )


def test_gate_result_creation_and_invalid_evaluator() -> None:
    result = GateResult(
        gate_id="G1-20260220-001",
        level=GateLevel.G1,
        passed=True,
        score=1.0,
        threshold=1.0,
        evidence_count=2,
        evaluator="reviewer-1",
        evaluated_at=10.0,
        reason="All checks passed",
    )
    assert result.passed is True
    with pytest.raises(ValueError, match="evaluator"):
        GateResult(
            gate_id="G1-20260220-001",
            level=GateLevel.G1,
            passed=True,
            score=1.0,
            threshold=1.0,
            evidence_count=2,
            evaluator="",
            evaluated_at=10.0,
            reason="ok",
        )


def test_load_gate_definitions_returns_all_implemented_gates() -> None:
    definitions = load_gate_definitions()
    assert set(definitions) == {GateLevel.G0, GateLevel.G1, GateLevel.G2, GateLevel.G3}
    assert definitions[GateLevel.G0].threshold == 0.8
    assert definitions[GateLevel.G0].timeout_seconds == 300
    assert definitions[GateLevel.G0].required_evidence_types == frozenset(
        {"constitutional_alignment"}
    )
    assert definitions[GateLevel.G0].auto_approve is True
    assert definitions[GateLevel.G1].threshold == 1.0
    assert definitions[GateLevel.G1].timeout_seconds == 300
    assert definitions[GateLevel.G1].required_evidence_types == frozenset(
        {"schema_validation", "cross_ref_check"}
    )
    assert definitions[GateLevel.G1].auto_approve is False


def test_create_gate_id_format_and_monotonic_counter() -> None:
    first = create_gate_id(GateLevel.G0)
    second = create_gate_id(GateLevel.G0)
    assert re.fullmatch(r"^G[0-4]-[0-9]{8}-[0-9]{3,}$", first)
    assert int(second.rsplit("-", maxsplit=1)[1]) == int(first.rsplit("-", maxsplit=1)[1]) + 1


def test_create_gate_id_uses_current_date_token() -> None:
    frozen_now = datetime(2026, 2, 20, tzinfo=timezone.utc)
    with patch("phase3.gate.models.datetime") as mock_datetime:
        mock_datetime.now.return_value = frozen_now
        gate_id = create_gate_id(GateLevel.G1)
    assert gate_id.startswith("G1-20260220-")


def test_registry_create_and_get_instance() -> None:
    registry = GateRegistry()
    created = registry.create_instance(level=GateLevel.G0, intent_id="INT-20260220-101")
    fetched = registry.get_instance(created.gate_id)
    assert fetched == created
    assert fetched is created
    assert fetched.state_machine.current_state == "pending"


def test_registry_create_instance_rejects_invalid_or_duplicate_gate_id() -> None:
    registry = GateRegistry()
    with pytest.raises(ValueError, match="gate_id"):
        registry.create_instance(level=GateLevel.G0, intent_id="INT-20260220-101", gate_id="BAD")
    registry.create_instance(
        level=GateLevel.G0,
        intent_id="INT-20260220-101",
        gate_id="G0-20260220-900",
    )
    with pytest.raises(ValueError, match="already exists"):
        registry.create_instance(
            level=GateLevel.G0,
            intent_id="INT-20260220-102",
            gate_id="G0-20260220-900",
        )


def test_registry_create_instance_rejects_invalid_intent_id() -> None:
    registry = GateRegistry()
    with pytest.raises(ValueError, match="intent_id"):
        registry.create_instance(level=GateLevel.G0, intent_id="BAD")


def test_registry_update_instance_is_immutable_and_rewraps_metadata() -> None:
    registry = GateRegistry()
    created = registry.create_instance(level=GateLevel.G0, intent_id="INT-20260220-101")
    updated = registry.update_instance(
        created.gate_id,
        evidence_refs=("EV-1", "EV-2"),
        evaluator="auto",
        score=0.97,
        metadata={"source": "runtime"},
    )
    assert updated is not created
    assert updated.evidence_refs == ("EV-1", "EV-2")
    assert updated.evaluator == "auto"
    assert updated.score == 0.97
    assert isinstance(updated.metadata, MappingProxyType)
    assert updated.metadata["source"] == "runtime"


def test_registry_update_instance_rejects_unknown_id() -> None:
    registry = GateRegistry()
    with pytest.raises(KeyError, match="Unknown gate_id"):
        registry.update_instance("G0-20260220-404", evaluator="auto")


def test_registry_list_instances_filters_by_level_and_state() -> None:
    registry = GateRegistry()
    g0 = registry.create_instance(level=GateLevel.G0, intent_id="INT-20260220-101")
    registry.create_instance(level=GateLevel.G1, intent_id="INT-20260220-102")
    registry.update_instance(g0.gate_id, state_machine=g0.state_machine.transition("evaluating"))
    assert len(registry.list_instances(level=GateLevel.G0)) == 1
    evaluating = registry.list_instances(state="evaluating")
    assert len(evaluating) == 1
    assert evaluating[0].state_machine.current_state == "evaluating"


def test_registry_list_instances_without_filter_returns_all() -> None:
    registry = GateRegistry()
    registry.create_instance(level=GateLevel.G0, intent_id="INT-20260220-101")
    registry.create_instance(level=GateLevel.G1, intent_id="INT-20260220-102")
    assert len(registry.list_instances()) == 2


def test_registry_remove_instance_behavior() -> None:
    registry = GateRegistry()
    instance = registry.create_instance(level=GateLevel.G0, intent_id="INT-20260220-101")
    assert registry.remove_instance(instance.gate_id) is True
    assert registry.get_instance(instance.gate_id) is None
    assert registry.remove_instance("G0-20260220-999") is False


def test_registry_get_instance_missing_returns_none() -> None:
    registry = GateRegistry()
    assert registry.get_instance("G0-20260220-999") is None


def test_registry_thread_safety_concurrent_create() -> None:
    registry = GateRegistry()
    gate_ids: list[str] = []
    gate_ids_lock = threading.Lock()

    def _create(index: int) -> None:
        instance = registry.create_instance(
            level=GateLevel.G0,
            intent_id=f"INT-20260220-{index + 100:03d}",
        )
        with gate_ids_lock:
            gate_ids.append(instance.gate_id)

    threads = [threading.Thread(target=_create, args=(index,)) for index in range(20)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    assert len(gate_ids) == 20
    assert len(set(gate_ids)) == 20
    assert len(registry.list_instances()) == 20


def test_get_gate_registry_singleton() -> None:
    with patch("phase3.gate.models._registry", None):
        first = get_gate_registry()
        second = get_gate_registry()
    assert first is second
