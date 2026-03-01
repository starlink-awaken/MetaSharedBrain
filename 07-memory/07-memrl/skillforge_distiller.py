import hashlib
import json


class SkillForgeDistiller:
    def __init__(self, db_path: str = "event_log.db"):
        self.db_path = db_path

    def get_high_utility_trajectories(self, threshold: float = 0.8) -> list[dict]:
        """Fetch event chains that resulted in high utility."""
        # This assumes event_log.db has a utility column or related feedback
        # Mocking for now
        return [
            {"task_id": "task_123", "intent": "Fix broken links", "utility": 0.95, "steps": ["find", "replace", "verify"]}
        ]

    def distill_to_gene(self, trajectory: dict) -> dict:
        """
        Compress a trajectory into a GEP Gene.
        In a real scenario, this would call a teacher LLM.
        """
        name = trajectory['intent'].lower().replace(" ", "-")
        logic = f"Steps to {trajectory['intent']}: " + " -> ".join(trajectory['steps'])

        gene_content = {
            "name": name,
            "logic": logic,
            "origin_task": trajectory['task_id']
        }

        gene_id = hashlib.sha256(json.dumps(gene_content).encode()).hexdigest()
        gene_content['gene_id'] = gene_id
        return gene_content

    def save_gene(self, gene: dict):
        path = f"07-memory/07-memrl/gene_{gene['gene_id'][:8]}.json"
        with open(path, "w") as f:
            json.dump(gene, f, indent=2)
        print(f"Saved Gene: {gene['name']} to {path}")

if __name__ == "__main__":
    distiller = SkillForgeDistiller()
    trajectories = distiller.get_high_utility_trajectories()
    for t in trajectories:
        gene = distiller.distill_to_gene(t)
        distiller.save_gene(gene)
