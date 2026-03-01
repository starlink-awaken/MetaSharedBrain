from __future__ import annotations

import threading
import time
from dataclasses import dataclass
from typing import cast

from event_bus.squads.models import SquadInstance, SquadRegistry, get_squad_registry

__all__ = (
    "ScheduleRequest",
    "ScheduleDecision",
    "SquadScheduler",
    "get_squad_scheduler",
)


def _require_non_empty(value: str, field_name: str) -> str:
    if not isinstance(value, str) or value.strip() == "":
        raise ValueError(f"{field_name} must be a non-empty string.")
    return value


@dataclass(frozen=True, slots=True)
class ScheduleRequest:
    agent_id: str
    target_squad_id: str
    requested_by: str
    allow_preemption: bool = False
    board_approved: bool = False

    def __post_init__(self) -> None:
        object.__setattr__(self, "agent_id", _require_non_empty(self.agent_id, "agent_id"))
        object.__setattr__(
            self,
            "target_squad_id",
            _require_non_empty(self.target_squad_id, "target_squad_id"),
        )
        object.__setattr__(
            self,
            "requested_by",
            _require_non_empty(self.requested_by, "requested_by"),
        )


@dataclass(frozen=True, slots=True)
class ScheduleDecision:
    accepted: bool
    reason: str
    agent_id: str
    target_squad_id: str
    active_squad_count: int
    preempted_squad_id: str | None
    decided_at: float

    def __post_init__(self) -> None:
        object.__setattr__(self, "agent_id", _require_non_empty(self.agent_id, "agent_id"))
        object.__setattr__(
            self,
            "target_squad_id",
            _require_non_empty(self.target_squad_id, "target_squad_id"),
        )
        if not isinstance(self.reason, str) or self.reason.strip() == "":
            raise ValueError("reason must be a non-empty string.")
        if int(self.active_squad_count) < 0:
            raise ValueError("active_squad_count must be >= 0.")
        object.__setattr__(self, "active_squad_count", int(self.active_squad_count))
        object.__setattr__(self, "decided_at", float(self.decided_at))


class SquadScheduler:
    MAX_ACTIVE_SQUADS_PER_AGENT = 2

    def __init__(self, registry: SquadRegistry | None = None) -> None:
        self._registry = registry or get_squad_registry()
        self._lock = threading.Lock()

    def evaluate(self, request: ScheduleRequest) -> ScheduleDecision:
        with self._lock:
            active_instances = self._active_squads_for_agent(request.agent_id)
            active_count = len(active_instances)
            active_ids = {instance.squad_id for instance in active_instances}

            if request.target_squad_id in active_ids:
                return self._decision(
                    accepted=True,
                    reason="Agent is already active in target squad.",
                    request=request,
                    active_squad_count=active_count,
                    preempted_squad_id=None,
                )

            if active_count < self.MAX_ACTIVE_SQUADS_PER_AGENT:
                return self._decision(
                    accepted=True,
                    reason="Scheduling approved within active squad limit.",
                    request=request,
                    active_squad_count=active_count,
                    preempted_squad_id=None,
                )

            if not request.allow_preemption:
                return self._decision(
                    accepted=False,
                    reason=(
                        "Scheduling denied: max 2 concurrent active squads reached and "
                        "preemption not requested."
                    ),
                    request=request,
                    active_squad_count=active_count,
                    preempted_squad_id=None,
                )

            if not request.board_approved:
                return self._decision(
                    accepted=False,
                    reason="Scheduling denied: preemption requires board approval.",
                    request=request,
                    active_squad_count=active_count,
                    preempted_squad_id=None,
                )

            preempted = self._select_preemption_candidate(active_instances)
            return self._decision(
                accepted=True,
                reason="Scheduling approved with board-approved preemption.",
                request=request,
                active_squad_count=active_count,
                preempted_squad_id=preempted,
            )

    def _active_squads_for_agent(self, agent_id: str) -> tuple[SquadInstance, ...]:
        _require_non_empty(agent_id, "agent_id")
        active_instances = self._registry.list_instances(state="active")
        matches = [
            instance
            for instance in active_instances
            if agent_id in {member.agent_id for member in instance.members}
        ]
        matches.sort(key=lambda instance: (instance.formed_at, instance.squad_id))
        return tuple(matches)

    def _select_preemption_candidate(
        self, active_instances: tuple[SquadInstance, ...]
    ) -> str | None:
        if not active_instances:
            return None
        return active_instances[0].squad_id

    def _decision(
        self,
        *,
        accepted: bool,
        reason: str,
        request: ScheduleRequest,
        active_squad_count: int,
        preempted_squad_id: str | None,
    ) -> ScheduleDecision:
        return ScheduleDecision(
            accepted=accepted,
            reason=reason,
            agent_id=request.agent_id,
            target_squad_id=request.target_squad_id,
            active_squad_count=active_squad_count,
            preempted_squad_id=preempted_squad_id,
            decided_at=time.time(),
        )


_scheduler: SquadScheduler | None = None
_scheduler_lock = threading.Lock()


def get_squad_scheduler() -> SquadScheduler:
    global _scheduler

    if _scheduler is not None:
        return _scheduler

    with _scheduler_lock:
        if _scheduler is None:
            _scheduler = SquadScheduler()
    return cast(SquadScheduler, _scheduler)
