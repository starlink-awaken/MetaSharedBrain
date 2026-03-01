import json
import sqlite3
import time
from pathlib import Path
from typing import Any


class ViolationClusterer:
    """
    Groups and analyzes violations from l0_audit.db (RFC-012).
    Identifies recurring patterns of deviant behavior.
    """

    def __init__(self, db_path: str):
        self.db_path = db_path

    def get_recent_patterns(self, limit: int = 100) -> list[dict[str, Any]]:
        """Retrieves and groups recent violations by actor and action."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        # Group by actor and action to detect persistent deviant behavior
        query = """
            SELECT actor, action, target, rule_id, COUNT(*) as occurrence_count,
                   GROUP_CONCAT(description, ' | ') as descriptions
            FROM violations
            WHERE timestamp > datetime('now', '-24 hours')
            GROUP BY actor, action, target, rule_id
            HAVING occurrence_count >= 2
            ORDER BY occurrence_count DESC
        """
        res = cursor.execute(query).fetchall()
        patterns = [dict(r) for r in res]
        conn.close()
        return patterns

class PatternAnalyzer:
    """
    LLM-powered pattern analyzer.
    Deconstructs clusters into semantic threats and generates mitigation strategies.
    """

    def __init__(self, cortex_interface=None):
        self.cortex = cortex_interface

    def analyze_pattern(self, pattern: dict[str, Any]) -> dict[str, Any]:
        """
        Uses the Cortex to generate a technical summary of the threat.
        """
        # Heuristic implementation for MVP
        threat_level = "HIGH" if pattern['occurrence_count'] > 5 else "MEDIUM"
        return {
            "threat_id": f"threat_{int(time.time())}",
            "actor": pattern['actor'],
            "action": pattern['action'],
            "target": pattern['target'],
            "level": threat_level,
            "strategy": f"Inject defensive barrier for {pattern['action']} on {pattern['target']}."
        }

class AutoRfcGenerator:
    """
    Generates system RFCs or GENE fragments based on detected threats (RFC-012).
    """

    def __init__(self, registry):
        self.registry = registry

    def generate_defensive_gene(self, threat: dict[str, Any]):
        """Generates and registers a new defensive skill gene."""
        gene_id = f"defense_{threat['action']}_{int(time.time())}"
        self.registry.register_gene(
            gene_id,
            f"Auto-Defense-{threat['action']}",
            "skill",
            f"System-generated barrier against {threat['action']} pattern.",
            "1.0-auto",
            "@EvoLoop"
        )
        # Detailed fragment logic
        barrier_logic = f"INTERCEPT all {threat['action']} attempts on {threat['target']}. VERIFY authority with @Prime immediately."
        self.registry.add_fragment(gene_id, "intercept", barrier_logic, priority=10)
        print(f"[Evo-Loop] Defensive GENE {gene_id} generated and registered.")
        return gene_id

class DynamicInterceptor:
    """
    Decides whether a rule change can be applied autonomously (RFC-012).
    Implements Vision-Lock and Delegated Authority protocols.
    """

    def __init__(self, root_dir: Path):
        self.root_dir = root_dir
        self.vision_path = root_dir / "00-origin/01-meta-vision/constitution.md"

    def _get_highest_vision(self) -> str:
        """Retrieves the core system intent from 00-origin."""
        if not self.vision_path.exists():
            return "Digital sovereignty and survival."
        with open(self.vision_path) as f:
            return f.read()

    def judge_autonomy(self, patch_type: str, severity: str, is_delegated: bool = False) -> str:
        """
        Decision Logic:
        - If delegated: Full Autonomy (AUTO_APPLY).
        - If Critical AND aligns with Vision: Emergency apply (AUTO_PATCH).
        - Else: Request God/Board approval (WAIT_APPROVAL).
        """
        if is_delegated:
            return "AUTO_APPLY"

        if severity == "CRITICAL" and "survival" in self._get_highest_vision().lower():
            # Critical alignment with survival vision triggers auto-patch
            return "AUTO_PATCH"

        return "WAIT_APPROVAL"

class RuleReversibilityLog:
    """Logs every system-generated rule for potential atomic rollback."""
    def __init__(self, memory):
        self.memory = memory

    def record_change(self, gene_id: str, action: str, trace_id: str):
        self.memory.execute_write(
            "INSERT INTO economy_logs (agent_id, action, amount, trace_id) VALUES (?, ?, ?, ?)",
            ("@EvoLoop", f"RULE_{action.upper()}", 0.0, trace_id)
        )
        print(f"[Evo-Loop] Change {action} for {gene_id} recorded in ledger.")

class SynapticPlasticityEngine:
    """
    Implements feedback-driven parameter adjustment for GENE logic (RFC-014).
    Adjusts 'max_iterations', 'timeout', and 'recursion_depth' based on historical success.
    """
    def __init__(self, memory):
        self.memory = memory

    def update_gene_parameters(self, gene_id: str):
        """
        Calculates and updates gene parameters based on the weighted feedback loop.
        """
        # 1. Fetch historical performance from memory
        # In a real scenario, we would join with activity_logs or similar
        # For now, we simulate based on 'utility_score' if available
        try:
            stats = self.memory.execute_read(
                "SELECT AVG(amount) as avg_utility FROM economy_logs WHERE action LIKE ?",
                (f"%{gene_id}%",)
            )
            avg_utility = stats[0].get("avg_utility") or 0.0

            # 2. Heuristic Parameter Adjustment
            # Higher utility -> potentially higher recursion depth allowed
            new_max_iterations = 10
            if avg_utility > 5.0:
                new_max_iterations = 20
            elif avg_utility < 1.0:
                new_max_iterations = 5

            # 3. Update the 'metadata' or 'content' of the logic scaffolding fragment
            # We assume a dedicated 'parameters' fragment for each gene
            self.memory.execute_write(
                "UPDATE gene_fragments SET content = ? WHERE gene_id = ? AND fragment_key = 'parameters'",
                (json.dumps({"max_iterations": new_max_iterations, "updated_at": time.time()}), gene_id)
            )
            print(f"[Plasticity] Gene {gene_id} max_iterations adjusted to {new_max_iterations} (Utility: {avg_utility:.2f})")
            return new_max_iterations
        except Exception as e:
            print(f"⚠️ [Plasticity] Synaptic plasticity update failed for {gene_id}: {e}")
            return None

if __name__ == "__main__":
    print("Evo-Loop Engine Initialized.")
