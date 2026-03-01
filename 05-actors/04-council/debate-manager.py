"""
The Council — Multi-Agent Debate & Consensus System.
Part of Epoch 3: Symbiosis.
"""

import uuid
from dataclasses import dataclass


@dataclass
class AgentPersona:
    name: str
    role: str
    bias: str


@dataclass
class Argument:
    speaker: str
    content: str
    timestamp: float


class DebateManager:
    def __init__(self):
        self.personas = self._load_default_personas()
        self.active_debates = {}

    def _load_default_personas(self) -> list[AgentPersona]:
        return [
            AgentPersona("Architect", "System Designer", "Structure, Scalability, Governance"),
            AgentPersona("Critic", "Red Team", "Security, Flaws, Edge Cases"),
            AgentPersona("Implementer", "Engineer", "Feasibility, Cost, Time"),
            AgentPersona("Oracle", "Synthesizer", "Truth, Balance, Consensus"),
        ]

    def create_debate(self, topic: str, max_rounds: int = 3) -> str:
        debate_id = str(uuid.uuid4())[:8]
        self.active_debates[debate_id] = {
            "id": debate_id,
            "topic": topic,
            "max_rounds": max_rounds,
            "transcript": [],
            "status": "OPEN",
        }
        print(f"[Council] Debate {debate_id} created: '{topic}'")
        return debate_id

    def run_round(self, debate_id: str):
        debate = self.active_debates.get(debate_id)
        if not debate or debate["status"] != "OPEN":
            return

        # Placeholder for actual LLM calls
        # In a real system, this would call `task()` for each persona

        print(f"[Council] Running round for {debate_id}...")

        # Simulating a round
        debate["transcript"].append(
            Argument(
                "Architect",
                f"We should approach '{debate['topic']}' by defining strict boundaries.",
                0,
            )
        )
        debate["transcript"].append(
            Argument("Critic", "But boundaries might limit innovation. What about edge cases?", 0)
        )
        debate["transcript"].append(
            Argument(
                "Implementer", "Strict boundaries make it easier to code. I support Architect.", 0
            )
        )

        print("[Council] Round complete.")

    def conclude_debate(self, debate_id: str) -> dict:
        debate = self.active_debates.get(debate_id)
        if not debate:
            return {}

        debate["status"] = "CLOSED"
        # Simulate synthesis
        consensus = (
            "The Council agrees to proceed with strict boundaries but allow 20% flexibility."
        )
        debate["consensus"] = consensus

        print(f"[Council] Debate {debate_id} closed. Consensus: {consensus}")
        return debate


if __name__ == "__main__":
    dm = DebateManager()
    did = dm.create_debate("Should we allow L3 agents to modify L2 protocols?")
    dm.run_round(did)
    dm.conclude_debate(did)
