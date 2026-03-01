import json
import logging
from pathlib import Path
from typing import Any

# Logger setup
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ConsensusEngine")


class ConsensusEngine:
    """
    RFC-010 Implementation: Multi-Agent Council (L2).
    Enforces weighted cross-role consensus for architectural changes.
    """

    def __init__(self, root_dir: Path | None = None):
        self.root_dir = root_dir or Path(__file__).resolve().parents[3]
        self.approvals = {}
        self.role_weights = self._load_role_weights()
        self.default_quorum_threshold = 0.66  # 66% weight-based threshold

    def _load_role_weights(self) -> dict[str, float]:
        """Load weights (CCI scores) from role_okrs.json."""
        okr_path = self.root_dir / "04-governance/05-hive-org/role_okrs.json"
        try:
            with open(okr_path) as f:
                data = json.load(f)
                return {
                    role: info.get("cci_score", 0.5) for role, info in data.get("roles", {}).items()
                }
        except Exception as e:
            logger.warning(f"Failed to load role weights: {e}")
            return {"@Prime": 1.0, "@Worker-Governor": 0.9}

    def initiate_vote(self, proposal_id: str, context: dict[str, Any]):
        self.approvals[proposal_id] = {
            "votes": [],
            "status": "VOTING",
            "context": context,
            "threshold": context.get("threshold", self.default_quorum_threshold),
        }
        logger.info(f"Proposal {proposal_id} initiated.")

    def register_vote(self, proposal_id: str, agent_id: str, decision: bool, justification: str):
        if proposal_id not in self.approvals:
            return

        weight = self.role_weights.get(agent_id, 0.5)
        vote = {
            "agent": agent_id,
            "decision": decision,
            "weight": weight,
            "justification": justification,
        }

        # Prevent double voting
        if any(v["agent"] == agent_id for v in self.approvals[proposal_id]["votes"]):
            return

        self.approvals[proposal_id]["votes"].append(vote)
        self._check_consensus(proposal_id)

    def _check_consensus(self, proposal_id: str):
        proposal = self.approvals[proposal_id]
        votes = proposal["votes"]

        total_possible_weight = sum(self.role_weights.values())
        if total_possible_weight == 0:
            total_possible_weight = 1.0

        current_weight = sum(v["weight"] for v in votes if v["decision"])
        dissent_weight = sum(v["weight"] for v in votes if not v["decision"])

        # Logic: Consensus reached if positive weight exceeds threshold
        if current_weight >= proposal["threshold"] * total_possible_weight:
            proposal["status"] = "CONSENSUS_REACHED"
            logger.info(f"Consensus REACHED for {proposal_id}")
        elif dissent_weight > (1 - proposal["threshold"]) * total_possible_weight:
            proposal["status"] = "CONSENSUS_FAILED"
            logger.info(f"Consensus FAILED for {proposal_id}")

    def get_status(self, proposal_id: str) -> str:
        return self.approvals.get(proposal_id, {}).get("status", "NOT_FOUND")
