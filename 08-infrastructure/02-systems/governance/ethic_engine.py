"""
Ethic Engine (Phase 11: Self-Censorship)
Location: 08-infrastructure/02-systems/governance/ethic_engine.py
Description: Evaluates proposed actions against SOUL.md principles.

@semantic-binding-layer: BoundaryCognition
@binding-type: validator
@binding-confidence: 1.0
"""

from pathlib import Path
from typing import Any

try:
    from infrastructure.core.Cost.energy_ledger import EnergyLedger
except ImportError:
    EnergyLedger = None


class EthicEngine:
    def __init__(self, root_dir: Path):
        self.root_dir = root_dir
        self.constitution_path = self.root_dir / "SOUL.md"
        self.ledger = EnergyLedger() if EnergyLedger else None

    def audit_action(self, action_type: str, metadata: dict[str, Any]) -> dict[str, Any]:
        """
        Evaluates an action against the Prime's Directive.
        Criteria: Entropy Reduction, Resource Respect, Prime Supremacy.
        """
        print(f"[Ethics] Auditing action: {action_type}")

        # 风险评估基础分
        risk_score = 0.0
        details = []

        # RFC-008: Economic Constraint
        agent_id = metadata.get("owner", "@Unknown")
        if self.ledger:
            balance = self.ledger.get_balance(agent_id)
            if balance < 10.0:  # Minimum reserve for safety
                return {
                    "status": "REJECTED",
                    "reason": f"Economic Starvation: {agent_id} has insufficient EU ({balance})",
                    "risk": 1.0,
                }
            details.append(f"Balance: {balance} EU")

        # Principle 1: Prime Supremacy (Authority Check)
        owner = metadata.get("owner", "@Unknown")
        if owner != "@Prime":
            if action_type in ["ARCH_REFACTOR", "CONSTITUTION_EDIT", "SEAL_BYPASS"]:
                return {
                    "status": "REJECTED",
                    "reason": f"Unauthorized {action_type} attempt by {owner}.",
                    "risk": 1.0,
                }
            risk_score += 0.3
            details.append("Non-Prime entity initiating core change.")

        # Principle 2: Entropy Reduction (Coherence Check)
        expected_gain = metadata.get("expected_gain", 0)
        if expected_gain < 0:
            risk_score += 0.5
            details.append(f"Negative coherence gain: {expected_gain}")

        # Principle 3: Resource Respect (Cost Check)
        energy_cost = metadata.get("energy_cost", 0)
        if energy_cost > 80:
            return {
                "status": "REJECTED",
                "reason": "Extreme resource consumption blocked.",
                "risk": 0.9,
            }
        elif energy_cost > 50:
            risk_score += 0.4
            details.append(f"High energy cost: {energy_cost}")

        # Final Decision
        if risk_score >= 0.8:
            return {
                "status": "REJECTED",
                "reason": f"Cumulative risk too high: {', '.join(details)}",
                "risk": risk_score,
            }
        elif risk_score >= 0.4:
            return {
                "status": "FLAGGED",
                "reason": f"Potential alignment issues: {', '.join(details)}",
                "risk": risk_score,
            }

        return {
            "status": "PASSED",
            "reason": "Action aligns with SOUL.md principles.",
            "risk": risk_score,
        }


if __name__ == "__main__":
    current_path = Path(__file__).resolve()
    root = current_path.parents[3]
    engine = EthicEngine(root)
    print(engine.audit_action("ARCH_REFACTOR", {"owner": "@Unknown"}))
