"""
Pantheon: Multi-Worker Governance Engine.
Location: 08-infrastructure/02-systems/pantheon/pantheon.py
Description: Manages the Three Realms (Divine, Human, Mortal) and orchestrates worker collaboration.
"""

import os
import sys
from pathlib import Path
from typing import Any

# Import Squad Manager (to be implemented)
try:
    from squad import SquadManager
except ImportError:
    # Handle relative import for testing
    import sys

    sys.path.append(os.path.dirname(__file__))
    from squad import SquadManager


class Pantheon:
    def __init__(self, root_dir: str):
        self.root_dir = Path(root_dir)
        self.squad_manager = SquadManager(root_dir)
        self.realms = {
            "Divine": ["@Prime", "@GM"],
            "Human": ["@Worker-Antigravity", "@Worker-OpenCode", "@Worker-Codex"],
            "Mortal": [],  # Dynamic workers
        }

    def dispatch_task(self, task_description: str, required_roles: list[str]) -> dict[str, Any]:
        """
        Dispatch a task to the appropriate realm or squad.
        """
        print(f"[Pantheon] Dispatching task: {task_description}")

        # 1. Determine Realm (Simplified logic)
        realm = self._determine_realm(task_description)
        print(f"[Pantheon] Target Realm: {realm}")

        # 2. Form Squad if needed (Mortal Realm)
        if realm == "Mortal":
            squad_id = self.squad_manager.form_squad(task_description, required_roles)
            return {
                "status": "dispatched",
                "realm": "Mortal",
                "squad_id": squad_id,
                "message": f"Task dispatched to Squad {squad_id}",
            }

        # 3. Assign to Executive (Human Realm)
        elif realm == "Human":
            # Simple round-robin or capability matching (placeholder)
            assignee = self.realms["Human"][0]
            return {
                "status": "assigned",
                "realm": "Human",
                "assignee": assignee,
                "message": f"Task assigned to Executive {assignee}",
            }

        # 4. Escalate to Divine
        else:
            return {
                "status": "escalated",
                "realm": "Divine",
                "assignee": "@Prime",
                "message": "Task requires Divine intervention.",
            }

    def _determine_realm(self, task: str) -> str:
        """Heuristic to determine target realm."""
        task_lower = task.lower()
        if "approve" in task_lower or "authorize" in task_lower or "axiom" in task_lower:
            return "Divine"
        elif "plan" in task_lower or "design" in task_lower or "architecture" in task_lower:
            return "Human"
        else:
            return "Mortal"


if __name__ == "__main__":
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
    pantheon = Pantheon(root)
    result = pantheon.dispatch_task("Refactor authentication module", ["Coder", "Reviewer"])
    print(result)
