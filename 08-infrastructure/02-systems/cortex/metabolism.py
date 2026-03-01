import json
import time
from pathlib import Path


class EmotionalMetabolism:
    """Emotional Residual Extraction & Handoff (RFC-007)."""

    def __init__(self, memory, root_dir: Path):
        self.memory = memory
        self.root_dir = root_dir
        self.buffer_path = root_dir / "07-memory/02-state/thought_buffer.json"

    def distill_residual(self, agent_id: str) -> dict:
        """Extracts behavioral traits from the thought buffer."""
        if not self.buffer_path.exists():
            return {"traits": [], "focus": "general"}

        try:
            thoughts = json.loads(self.buffer_path.read_text(encoding='utf-8'))
            agent_thoughts = [t['thought'] for t in thoughts if t['actor'] == agent_id]

            if not agent_thoughts:
                return {"traits": [], "focus": "idle"}

            # Simple Distillation (Heuristic)
            all_text = " ".join(agent_thoughts).lower()

            traits = []
            if any(word in all_text for word in ["risk", "danger", "security", "illegal"]):
                traits.append("Security-Conscious")
            if any(word in all_text for word in ["speed", "fast", "quick", "optimize"]):
                traits.append("Performance-Oriented")
            if any(word in all_text for word in ["clean", "refactor", "pretty", "aesthetic"]):
                traits.append("Aesthetic-Driven")
            if any(word in all_text for word in ["save", "persist", "sqlite", "database"]):
                traits.append("Persistence-Focused")

            return {
                "traits": list(set(traits)),
                "sample_count": len(agent_thoughts),
                "timestamp": time.time()
            }
        except Exception as e:
            print(f"Metabolism Error: {e}")
            return {"traits": [], "error": str(e)}

    def store_residual(self, role_class: str, trait_data: dict):
        """Persists the distilled residual into HiveMemory."""
        trait_str = json.dumps(trait_data)
        self.memory.execute_write(
            "INSERT INTO role_residuals (role_class, trait, timestamp) VALUES (?, ?, ?)",
            (role_class, trait_str, time.time())
        )

    def get_lineage(self, role_class: str, limit: int = 3) -> list[dict]:
        """Recalls the most recent residuals for prompt injection."""
        res = self.memory.execute_read(
            "SELECT trait FROM role_residuals WHERE role_class = ? ORDER BY timestamp DESC LIMIT ?",
            (role_class, limit)
        )
        return [json.loads(r['trait']) for r in res]

    def clear_buffer(self):
        """Flushes the volatile buffer after distillation."""
        if self.buffer_path.exists():
            self.buffer_path.write_text("[]", encoding='utf-8')
