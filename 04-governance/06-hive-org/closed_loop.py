import json
import os
from pathlib import Path
from typing import Any


class MetaReviewer:
    """
    RFC-014 Implementation: Meta-Reviewer Middleware.
    Forces multi-perspective audit before and after any system action.
    """

    def __init__(self, root_dir: Path | None = None):
        self.root_dir = root_dir or Path(__file__).resolve().parents[3]
        self.alignment_threshold = 0.8

    def evaluate_intent(self, intent: dict[str, Any]) -> tuple[bool, str]:
        """
        [PRE-ACTION] Evaluates if the task aligns with the system's Grand Blueprint.
        Evaluates from: Architect, Security, and Auditor perspectives.
        """
        operation = intent.get("operation", "unknown")
        target_path = intent.get("target_path", "")

        # 1. Vision Alignment Analysis (Dynamic check placeholder)
        vision_score = 0.9

        # 2. Multi-Perspective Analysis
        # Architect: Layer Violation Check
        if "00-origin" in target_path or "02-heaven" in target_path:
            if intent.get("actor_layer", 4) > 1:
                return False, "ARCHITECT_VETO: Cross-layer violation (L4 -> L0/L1) detected."

        # Security: Critical Operation Check
        if operation == "delete" and "governance" in target_path:
            return False, "SECURITY_VETO: Attempt to delete governance protocols blocked."

        if vision_score < self.alignment_threshold:
            return False, "DEVIATION_DETECTED: Intent misaligned with Grand Vision."

        return True, "ALIGNMENT_CONFIRMED"

    def analyze_impact(
        self, task_id: str, expected_gain: float, actual_gain: float
    ) -> dict[str, Any]:
        """
        [POST-ACTION] Analyzes if the outcome delivered the promised value.
        If Actual < Expected, flags for mandatory review.
        """
        efficiency = actual_gain / max(expected_gain, 0.001)
        status = "CONSISTENT" if efficiency > 0.8 else "NEEDS_REVIEW"

        analysis = {
            "task_id": task_id,
            "efficiency": round(efficiency, 2),
            "status": status,
            "feedback_required": (status == "NEEDS_REVIEW"),
        }
        return analysis


class ProjectLifeCycle:
    """
    RFC-014 Implementation: Mandatory 7-Stage State Machine.
    Ensures every task follows the full path from Research to Evolution.
    """

    STAGES = [
        "RESEARCH",
        "PROPOSAL",
        "TEAM_BUILDING",
        "EXECUTION",
        "ACCEPTANCE",
        "RETROSPECTIVE",
        "EVOLUTION",
    ]

    def __init__(self, root_dir: Path | None = None):
        self.root_dir = root_dir or Path(__file__).resolve().parents[3]
        self.registry_path = self.root_dir / "07-memory/02-state/project_registry.json"
        self.active_projects = self._load_registry()

    def _load_registry(self) -> dict[str, str]:
        if not self.registry_path.exists():
            return {}
        try:
            with open(self.registry_path) as f:
                return json.load(f)
        except Exception:
            return {}

    def _save_registry(self):
        try:
            os.makedirs(self.registry_path.parent, exist_ok=True)
            with open(self.registry_path, "w") as f:
                json.dump(self.active_projects, f, indent=2)
        except Exception as e:
            print(f"Failed to save project registry: {e}")

    def advance(self, project_id: str, current_stage: str) -> bool:
        """Enforces sequential stage transitions and persists state."""
        current_stage = current_stage.upper()
        if current_stage not in self.STAGES:
            return False

        if project_id not in self.active_projects:
            if current_stage == "RESEARCH":
                self.active_projects[project_id] = "RESEARCH"
                self._save_registry()
                return True
            return False

        current_stored_stage = self.active_projects[project_id]
        if current_stored_stage == "EVOLUTION":  # Final state
            return current_stage == "EVOLUTION"

        try:
            expected_idx = self.STAGES.index(current_stored_stage) + 1
            if expected_idx < len(self.STAGES) and self.STAGES[expected_idx] == current_stage:
                self.active_projects[project_id] = current_stage
                self._save_registry()
                return True
        except ValueError:
            pass

        return False

    def get_stage(self, project_id: str) -> str:
        return self.active_projects.get(project_id, "NOT_STARTED")
