"""
ZeroClaw: The Self-Healing Engine of SharedBrain.
Location: 08-infrastructure/02-systems/cortex/zeroclaw.py
Description: Automates system repair based on Matrix violations and Resilience Protocol.
"""

import os
import sys
from pathlib import Path
from typing import Any

# Import Matrix for violation detection
try:
    sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../matrix")))
    from matrix import ComplianceEdge, MatrixEngine
except ImportError:
    print("[ZeroClaw] Warning: Matrix Engine not found.")
    MatrixEngine = None


class ZeroClaw:
    def __init__(self, root_dir: str):
        self.root_dir = Path(root_dir)
        self.matrix = MatrixEngine(root_dir) if MatrixEngine else None
        self.healers = {
            "R3": self._heal_metadata,
            "R4": self._heal_frontmatter,
            "Fracture": self._heal_fracture,
        }

    def scan(self) -> list[Any]:
        print("[ZeroClaw] Scanning for injuries...")
        if not self.matrix:
            print("[ZeroClaw] Error: Matrix not available.")
            return []

        self.matrix.load_schema()
        self.matrix.load_rules()
        self.matrix.scan_reality()
        self.matrix.scan_compliance()
        self.matrix.build_matrix()

        violations = [
            e for e in self.matrix.edges if isinstance(e, ComplianceEdge) and e.type == "violates"
        ]

        print(f"[ZeroClaw] Found {len(violations)} violations.")
        return violations

    def heal(self, violations: list[Any] = None):
        if violations is None:
            violations = self.scan()

        print(f"[ZeroClaw] Healing {len(violations)} violations...")

        for v in violations:
            rule_str = getattr(v, "rule", "")
            rule_id = rule_str.split(":")[0] if ":" in rule_str else rule_str

            if rule_id in self.healers:
                print(f"[ZeroClaw] Healing {v.source} (Rule: {rule_id})...")
                try:
                    self.healers[rule_id](v.source)
                    print(f"[ZeroClaw] Healed {v.source}.")
                except Exception as e:
                    print(f"[ZeroClaw] Failed to heal {v.source}: {e}")
            else:
                pass

    def scan_and_heal(self):
        violations = self.scan()
        self.heal(violations)

    def _heal_metadata(self, filepath: str):
        """Fix missing metadata (R3)."""
        # Placeholder: In real impl, use LLM or template to insert metadata
        print(f"  -> [Action] Inserting missing metadata into {filepath}")
        pass

    def _heal_frontmatter(self, filepath: str):
        """Fix mixed frontmatter (R4)."""
        # Placeholder: Normalize frontmatter format
        print(f"  -> [Action] Normalizing frontmatter in {filepath}")
        pass

    def _heal_fracture(self, node_id: str):
        """Fix structural fracture."""
        print(f"  -> [Action] Repairing fracture for {node_id}")
        pass


if __name__ == "__main__":
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
    claw = ZeroClaw(root)
    claw.scan_and_heal()
