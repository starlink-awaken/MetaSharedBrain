from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType
from typing import Final, Generic, Literal, TypeAlias, TypeVar

StateT = TypeVar("StateT")


class InvalidTransitionError(Exception):
    pass


@dataclass(frozen=True)
class StateMachine(Generic[StateT]):
    current_state: StateT
    _transition_map: Mapping[StateT, frozenset[StateT]]

    def transition(self, target_state: StateT) -> StateMachine[StateT]:
        if not self.can_transition(target_state):
            allowed = sorted(str(state) for state in self.valid_transitions())
            message = (
                f"Invalid transition: {self.current_state!r} -> {target_state!r}. "
                f"Allowed targets: {allowed}."
            )
            raise InvalidTransitionError(message)

        return StateMachine(
            current_state=target_state,
            _transition_map=self._transition_map,
        )

    def can_transition(self, target: StateT) -> bool:
        return target in self.valid_transitions()

    def valid_transitions(self) -> frozenset[StateT]:
        return self._transition_map.get(self.current_state, frozenset())

    def is_terminal(self) -> bool:
        return not self.valid_transitions()


TaskState: TypeAlias = Literal[
    "draft",
    "assigned",
    "in_progress",
    "review",
    "completed",
    "blocked",
    "cancelled",
]

MessageState: TypeAlias = Literal["PENDING", "READ", "ACKNOWLEDGED", "ARCHIVED"]

RfcState: TypeAlias = Literal[
    "DRAFT",
    "REVIEW",
    "APPROVED",
    "IMPLEMENTED",
    "REJECTED",
    "REVISION",
]

GateState: TypeAlias = Literal["pending", "evaluating", "passed", "failed", "waived"]

SquadState: TypeAlias = Literal["forming", "active", "paused", "dissolved"]


def _freeze_transition_map(
    transition_map: Mapping[StateT, frozenset[StateT]],
) -> Mapping[StateT, frozenset[StateT]]:
    return MappingProxyType(dict(transition_map))


TASK_TRANSITIONS: Final[Mapping[TaskState, frozenset[TaskState]]] = _freeze_transition_map(
    {
        "draft": frozenset(("assigned", "cancelled")),
        "assigned": frozenset(("in_progress", "blocked", "cancelled")),
        "in_progress": frozenset(("review", "blocked", "cancelled")),
        "review": frozenset(("completed", "in_progress")),
        "blocked": frozenset(("in_progress", "cancelled")),
        "completed": frozenset(),
        "cancelled": frozenset(),
    }
)

MESSAGE_TRANSITIONS: Final[Mapping[MessageState, frozenset[MessageState]]] = _freeze_transition_map(
    {
        "PENDING": frozenset(("READ",)),
        "READ": frozenset(("ACKNOWLEDGED",)),
        "ACKNOWLEDGED": frozenset(("ARCHIVED",)),
        "ARCHIVED": frozenset(),
    }
)

RFC_TRANSITIONS: Final[Mapping[RfcState, frozenset[RfcState]]] = _freeze_transition_map(
    {
        "DRAFT": frozenset(("REVIEW",)),
        "REVIEW": frozenset(("APPROVED", "REJECTED", "REVISION")),
        "REVISION": frozenset(("REVIEW",)),
        "APPROVED": frozenset(("IMPLEMENTED",)),
        "IMPLEMENTED": frozenset(),
        "REJECTED": frozenset(),
    }
)

GATE_TRANSITIONS: Final[Mapping[GateState, frozenset[GateState]]] = _freeze_transition_map(
    {
        "pending": frozenset(("evaluating",)),
        "evaluating": frozenset(("passed", "failed", "waived")),
        "passed": frozenset(),
        "failed": frozenset(("pending",)),
        "waived": frozenset(),
    }
)

SQUAD_TRANSITIONS: Final[Mapping[SquadState, frozenset[SquadState]]] = _freeze_transition_map(
    {
        "forming": frozenset(("active", "dissolved")),
        "active": frozenset(("paused", "dissolved")),
        "paused": frozenset(("active", "dissolved")),
        "dissolved": frozenset(),
    }
)


TaskStateMachine: TypeAlias = StateMachine[TaskState]
MessageStateMachine: TypeAlias = StateMachine[MessageState]
RfcStateMachine: TypeAlias = StateMachine[RfcState]
GateStateMachine: TypeAlias = StateMachine[GateState]
SquadStateMachine: TypeAlias = StateMachine[SquadState]


def create_task_machine() -> TaskStateMachine:
    return StateMachine(current_state="draft", _transition_map=TASK_TRANSITIONS)


def create_message_machine() -> MessageStateMachine:
    return StateMachine(current_state="PENDING", _transition_map=MESSAGE_TRANSITIONS)


def create_rfc_machine() -> RfcStateMachine:
    return StateMachine(current_state="DRAFT", _transition_map=RFC_TRANSITIONS)


def create_gate_machine() -> GateStateMachine:
    return StateMachine(current_state="pending", _transition_map=GATE_TRANSITIONS)


def create_squad_machine() -> SquadStateMachine:
    return StateMachine(current_state="forming", _transition_map=SQUAD_TRANSITIONS)


__all__ = [
    "GATE_TRANSITIONS",
    "GateState",
    "GateStateMachine",
    "InvalidTransitionError",
    "MESSAGE_TRANSITIONS",
    "MessageState",
    "MessageStateMachine",
    "RFC_TRANSITIONS",
    "RfcState",
    "RfcStateMachine",
    "SQUAD_TRANSITIONS",
    "SquadState",
    "SquadStateMachine",
    "StateMachine",
    "TASK_TRANSITIONS",
    "TaskState",
    "TaskStateMachine",
    "create_gate_machine",
    "create_message_machine",
    "create_rfc_machine",
    "create_squad_machine",
    "create_task_machine",
]
