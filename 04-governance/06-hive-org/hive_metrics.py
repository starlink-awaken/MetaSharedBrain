import json
import os


class HiveMetrics:
    """
    RFC-013 Implementation: Digital Holacracy Evaluator.
    Calculates CCI (Coherence Contribution Index) for roles.
    """

    def __init__(self, root_dir: str):
        self.okr_path = os.path.join(root_dir, "04-governance/05-hive-org/role_okrs.json")
        self.ledger_path = os.path.join(root_dir, "07-memory/02-state/energy_ledger.db")

    def update_cci(
        self, agent_id: str, success_count: int, total_gain: float, eu_efficiency: float
    ):
        """
        CCI = (Success_Rate * 0.4) + (Normalized_Gain * 0.4) + (Efficiency * 0.2)
        """
        with open(self.okr_path) as f:
            data = json.load(f)

        if agent_id not in data["roles"]:
            data["roles"][agent_id] = {"objective": "New Role", "key_results": [], "cci_score": 0.0}

        # Logic to update KR progress and CCI
        new_score = min((total_gain / max(success_count, 1)) * 1.5, 1.0)  # Dummy for implementation
        data["roles"][agent_id]["cci_score"] = round(new_score, 2)

        with open(self.okr_path, "w") as f:
            json.dump(data, f, indent=2)

        print(f"📈 [Hive] Updated CCI for {agent_id}: {new_score}")

    def get_rankings(self) -> dict[str, float]:
        with open(self.okr_path) as f:
            data = json.load(f)
        return {k: v["cci_score"] for k, v in data["roles"].items()}
