from __future__ import annotations

import pytest
from event_bus.core.state_machines import (
    GATE_TRANSITIONS,
    MESSAGE_TRANSITIONS,
    RFC_TRANSITIONS,
    SQUAD_TRANSITIONS,
    TASK_TRANSITIONS,
    InvalidTransitionError,
    StateMachine,
    create_gate_machine,
    create_message_machine,
    create_rfc_machine,
    create_squad_machine,
    create_task_machine,
)

MACHINE_FIXTURES = (
    (create_task_machine, TASK_TRANSITIONS),
    (create_message_machine, MESSAGE_TRANSITIONS),
    (create_rfc_machine, RFC_TRANSITIONS),
    (create_gate_machine, GATE_TRANSITIONS),
    (create_squad_machine, SQUAD_TRANSITIONS),
)


@pytest.mark.parametrize(("factory", "transitions"), MACHINE_FIXTURES)
def test_factory_initial_state_matches_ssot(
    factory: object,
    transitions: object,
) -> None:
    machine = factory()
    transition_keys = tuple(transitions.keys())
    assert machine.current_state == transition_keys[0]


@pytest.mark.parametrize(("factory", "transitions"), MACHINE_FIXTURES)
def test_valid_transitions_are_allowed_and_return_new_instance(
    factory: object,
    transitions: object,
) -> None:
    for source, targets in transitions.items():
        machine = StateMachine(current_state=source, _transition_map=transitions)
        assert machine.valid_transitions() == targets
        assert machine.is_terminal() is (len(targets) == 0)

        for target in targets:
            assert machine.can_transition(target) is True
            transitioned = machine.transition(target)
            assert transitioned is not machine
            assert machine.current_state == source
            assert transitioned.current_state == target
            assert transitioned.valid_transitions() == transitions.get(target, frozenset())


@pytest.mark.parametrize(("factory", "transitions"), MACHINE_FIXTURES)
def test_invalid_transitions_raise_invalid_transition_error(
    factory: object,
    transitions: object,
) -> None:
    _ = factory
    all_states = frozenset(transitions.keys())

    for source, targets in transitions.items():
        machine = StateMachine(current_state=source, _transition_map=transitions)
        invalid_targets = all_states - targets
        if source in invalid_targets:
            invalid_targets = invalid_targets - {source}

        for invalid_target in invalid_targets:
            assert machine.can_transition(invalid_target) is False
            with pytest.raises(InvalidTransitionError):
                machine.transition(invalid_target)


@pytest.mark.parametrize(("factory", "transitions"), MACHINE_FIXTURES)
def test_terminal_states_have_no_valid_transitions_and_are_terminal(
    factory: object,
    transitions: object,
) -> None:
    _ = factory
    terminal_states = [state for state, targets in transitions.items() if not targets]
    assert terminal_states

    for terminal in terminal_states:
        machine = StateMachine(current_state=terminal, _transition_map=transitions)
        assert machine.valid_transitions() == frozenset()
        assert machine.is_terminal() is True


def test_can_transition_reports_true_and_false_correctly() -> None:
    task_machine = create_task_machine()
    assert task_machine.can_transition("assigned") is True
    assert task_machine.can_transition("review") is False


def test_transition_preserves_transition_map_instance() -> None:
    task_machine = create_task_machine()
    transitioned = task_machine.transition("assigned")

    assert transitioned is not task_machine
    assert transitioned._transition_map is task_machine._transition_map
