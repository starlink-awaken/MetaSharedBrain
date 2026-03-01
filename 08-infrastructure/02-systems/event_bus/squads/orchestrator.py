#!/usr/bin/env python3
"""
🤝 Squad Orchestrator — SharedBrain Phase 3.2
Orchestrates the formation of dynamic squads based on task priority and worker CCI.
"""

import random
import re
import sys
import time
from pathlib import Path
from typing import Any

# Add project paths
ROOT_DIR = Path(__file__).resolve().parent.parent.parent.parent.parent
sys.path.insert(0, str(ROOT_DIR / "04-governance/03-standards"))
sys.path.insert(0, str(ROOT_DIR / "08-infrastructure/02-systems"))
sys.path.insert(0, str(ROOT_DIR / "08-infrastructure/02-systems/phase3"))
sys.path.insert(0, str(ROOT_DIR / "08-infrastructure/02-systems/memory"))

from event_bus.squads.matcher import AgentLoad, get_squad_matcher  # noqa: E402
from event_bus.squads.models import (  # noqa: E402
    CapabilityRequirement,
    SquadDefinition,
    SquadMandate,
    get_squad_registry,
)
from event_bus.squads.worker_registry import WorkerRegistry  # noqa: E402
from ils_core import EventType, get_ils  # noqa: E402

# Manual Mapping: Profile Skill Name -> System Capability ID
SKILL_MAP = {
    "Architecture Design": "CAP-L3-evolution_engine-001",
    "架构设计": "CAP-L3-evolution_engine-001",
    "Advanced Coding": "CAP-L3-lifecycle_orchestration-013",
    "深度推理": "CAP-L3-lifecycle_orchestration-013",
    "Security & Red Teaming": "CAP-L0-hard_isolation-S4",
    "Observability": "CAP-L4-telemetry_pipeline-004",
}

class SquadOrchestrator:
    def __init__(self):
        self.registry = get_squad_registry()
        self.matcher = get_squad_matcher()
        self.worker_registry = WorkerRegistry()
        self.ils = get_ils()
        self.todo_path = ROOT_DIR / "06-context/20-projects/todos/GLOBAL_TODO.md"

    def run_cycle(self):
        """Main orchestration cycle: Scan -> Match -> Form."""
        print("🤝 [Orchestrator] Starting cycle...")

        # 1. Discover Workers and their current capabilities
        raw_workers = self.worker_registry.discover_workers()

        available_agents = []
        for wid, _data in raw_workers.items():
            active_count = len([s for s in self.registry.list_instances(state="active")
                              if any(m.agent_id == wid for m in s.members)])
            available_agents.append(AgentLoad(
                agent_id=wid,
                active_squad_count=active_count,
                pending_task_count=0,
                last_updated=time.time()
            ))

        # 2. Parse GLOBAL_TODO for P0/P1 tasks needing squads
        tasks = self._parse_tasks()
        print(f"   Detected {len(tasks)} tasks needing squads.")

        for task in tasks:
            if self._is_task_assigned(task['id']):
                continue

            print(f"   Processing Task: {task['name']} (Priority: {task['priority']})")

            # 3. Match and Form
            definition = SquadDefinition(
                squad_type="hacker_squad",
                min_size=2,
                max_size=3,
                capability_requirements=(
                    CapabilityRequirement("CAP-L3-evolution_engine-001", "Arch", True, 0.6),
                    CapabilityRequirement("CAP-L3-lifecycle_orchestration-013", "Code", True, 0.6),
                ),
                gate_requirements=(),
                max_concurrent=5
            )

            result = self.matcher.find_candidates(definition, available_agents)

            if result.success:
                squad = self._form_squad(task, definition, result.selected_agents)
                member_names = ", ".join([m.agent_id for m in squad.members])
                print(f"   ✅ Squad Formed: {squad.squad_id} with {len(squad.members)} members: {member_names}")
            else:
                print(f"   ⚠️ Match Failed for {task['id']}: {result.failure_reason}")

    def _parse_tasks(self) -> list[dict]:
        """Parses GLOBAL_TODO.md for P0/P1 items using robust regex."""
        tasks = []
        if not self.todo_path.exists():
            return tasks

        try:
            content = self.todo_path.read_text()
            # Find P0 and P1 sections
            p0_section = re.search(r"## .*?P0.*?\n(.*?)(##|$)", content, re.DOTALL)
            p1_section = re.search(r"## .*?P1.*?\n(.*?)(##|$)", content, re.DOTALL)

            if p0_section:
                for match in re.finditer(r"- \[ \] (.*)", p0_section.group(1)):
                    name = match.group(1).strip()
                    tasks.append({"id": f"INT-20260221-{random.randint(1000, 9999)}", "name": name, "priority": "p0"})

            if p1_section:
                for match in re.finditer(r"- \[ \] (.*)", p1_section.group(1)):
                    name = match.group(1).strip()
                    tasks.append({"id": f"INT-20260221-{random.randint(1000, 9999)}", "name": name, "priority": "p1"})

        except Exception as e:
            print(f"Error parsing TODO: {e}")
        return tasks

    def _is_task_assigned(self, task_id: str) -> bool:
        """Checks if a squad already exists for this task (intent)."""
        return len(self.registry.list_instances(intent_id=task_id)) > 0

    def _form_squad(self, task, definition, agent_ids) -> Any:
        mandate = SquadMandate(
            intent_id=task['id'],
            objective=task['name'],
            success_criteria=("Task marked as [x] in GLOBAL_TODO",),
            constraints=("Follow ILS S1-S5",),
            max_duration_hours=24
        )

        squad = self.registry.create_instance(
            definition=definition,
            mandate=mandate,
            metadata={"priority": task['priority']}
        )

        # Add members
        from event_bus.squads.models import SquadMember
        members = []
        for aid in agent_ids:
            members.append(SquadMember(
                agent_id=aid,
                role="worker",
                capabilities=frozenset(),
                joined_at=time.time()
            ))

        # Transition to active
        machine = squad.state_machine.transition("active")
        squad = self.registry.update_instance(squad.squad_id, members=tuple(members), state_machine=machine)

        # Log to Bus
        self.ils.log_event(
            event_type=EventType.SYSTEM,
            actor="@Orchestrator",
            action="squad_formation",
            target=squad.squad_id,
            result="success",
            payload={
                "task": task['name'],
                "members": agent_ids,
                "priority": task['priority']
            }
        )

        return squad

if __name__ == "__main__":
    orchestrator = SquadOrchestrator()
    orchestrator.run_cycle()
