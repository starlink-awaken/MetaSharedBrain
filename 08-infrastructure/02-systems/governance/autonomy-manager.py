import json
import os
from typing import Any


class AutonomyManager:
    def __init__(self, matrix_path: str = "08-infrastructure/02-systems/matrix/matrix-data.json"):
        self.matrix_path = matrix_path
        # Base action types with default levels
        self.base_action_matrix = {
            "TOOL_SELECTION": "HIGH",
            "PARAM_ADJUSTMENT": "MEDIUM",
            "RESOURCE_ALLOCATION": "LOW",
            "PROTOCOL_CHANGE": "NONE",
        }

    def _get_evolution_level(self) -> float:
        """Read evolution_level (maturity_score) from Matrix. Range [0.5, 1.0] mapped from [50, 100]."""
        try:
            if not os.path.exists(self.matrix_path):
                return 0.5  # Default: minimum evolution

            with open(self.matrix_path, encoding="utf-8") as f:
                matrix = json.load(f)

            # Look for 08-infrastructure node with metrics
            infra_node = next(
                (n for n in matrix.get("nodes", []) if n.get("id") == "08-infrastructure"), None
            )
            if infra_node and "metrics" in infra_node:
                metrics = infra_node["metrics"]
                sync_rate = metrics.get("sync_rate", 0.5)
                maturity = 50 + sync_rate * 50
                return maturity / 100.0  # Normalize to [0.5, 1.0]

            return 0.5
        except Exception as e:
            print(f"[AutonomyManager] Failed to read evolution level: {e}")
            return 0.5

    def _compute_dynamic_matrix(self, trust_score: float, evolution_level: float) -> dict[str, str]:
        """
        Dynamically compute decision matrix based on trust_score and evolution_level.

        Evolution levels:
        - 0.5-0.65: LOW (nascent system, high oversight)
        - 0.65-0.85: MEDIUM (mature but not proven)
        - 0.85-1.0: HIGH (highly evolved, autonomous)
        """
        dynamic_matrix = {}

        for action_type, base_level in self.base_action_matrix.items():
            if base_level == "HIGH":
                # HIGH actions always stay HIGH regardless of evolution
                dynamic_matrix[action_type] = "HIGH"
            elif base_level == "MEDIUM":
                # MEDIUM actions upgrade to HIGH if system is highly evolved
                if evolution_level >= 0.85 and trust_score > 0.8:
                    dynamic_matrix[action_type] = "HIGH"
                elif evolution_level >= 0.65:
                    dynamic_matrix[action_type] = "MEDIUM"
                else:
                    dynamic_matrix[action_type] = "LOW"
            elif base_level == "LOW":
                # LOW actions become MEDIUM if system is evolved
                if evolution_level >= 0.85 and trust_score > 0.9:
                    dynamic_matrix[action_type] = "HIGH"
                elif evolution_level >= 0.65 and trust_score > 0.7:
                    dynamic_matrix[action_type] = "MEDIUM"
                else:
                    dynamic_matrix[action_type] = "LOW"
            else:  # NONE
                # NONE actions stay NONE unless system is fully evolved (0.95+)
                if (
                    evolution_level >= 0.95
                    and trust_score > 0.95
                    and action_type == "PROTOCOL_CHANGE"
                ):
                    dynamic_matrix[action_type] = "HIGH"
                else:
                    dynamic_matrix[action_type] = "NONE"

        return dynamic_matrix

    def check_autonomy(self, action_type: str, worker_profile: dict[str, Any]) -> bool:
        """
        Check if action is authorized based on:
        1. Worker trust_score
        2. System evolution_level (from Matrix)
        3. Worker admin status
        4. Dynamically computed decision matrix
        """
        trust_score = worker_profile.get("trust_score", 0.0)
        is_admin = worker_profile.get("is_admin", False)

        # Read current evolution level from Matrix
        evolution_level = self._get_evolution_level()

        # Compute dynamic matrix
        dynamic_matrix = self._compute_dynamic_matrix(trust_score, evolution_level)
        level = dynamic_matrix.get(action_type, "NONE")

        # Decision logic: level gates trust_score requirement
        if level == "HIGH":
            return True  # Always allowed
        elif level == "MEDIUM":
            # MEDIUM requires trust_score > 0.7 OR evolution >= 0.75
            return trust_score > 0.7 or evolution_level >= 0.75
        elif level == "LOW":
            # LOW requires admin OR (trust > 0.8 AND evolution > 0.8)
            return is_admin or (trust_score > 0.8 and evolution_level >= 0.8)
        else:  # NONE
            # NONE only allowed if is_admin AND evolution > 0.9
            return is_admin and evolution_level >= 0.9

    def validate_permission(
        self, skill_name: str, required_perms: list[str], worker_perms: list[str]
    ) -> bool:
        """Standard permission validation (unchanged)."""
        for perm in required_perms:
            if perm not in worker_perms:
                return False
        return True


if __name__ == "__main__":
    autonomy = AutonomyManager()

    # Test 1: Low evolution (nascent system)
    profile_low_trust = {"trust_score": 0.5, "is_admin": False}
    profile_high_trust = {"trust_score": 0.85, "is_admin": False}
    profile_admin = {"trust_score": 0.6, "is_admin": True}

    print("[AutonomyManager] Test: Low evolution system")
    print(
        f"  Low trust + PARAM_ADJUSTMENT: {autonomy.check_autonomy('PARAM_ADJUSTMENT', profile_low_trust)}"
    )
    print(
        f"  High trust + PARAM_ADJUSTMENT: {autonomy.check_autonomy('PARAM_ADJUSTMENT', profile_high_trust)}"
    )
    print(
        f"  Admin + RESOURCE_ALLOCATION: {autonomy.check_autonomy('RESOURCE_ALLOCATION', profile_admin)}"
    )

    # Simulates evolution_level from Matrix
    print("\n[AutonomyManager] Matrix-driven autonomy matrix:")
    ev = autonomy._get_evolution_level()
    print(f"  Current evolution_level: {ev:.2f}")
    dm = autonomy._compute_dynamic_matrix(0.8, ev)
    print(f"  Computed matrix: {dm}")
