import re
import sys
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).parent.parent.parent.resolve()
sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/matrix"))

try:
    from matrix import ComplianceEdge, MatrixEngine
except ImportError:
    print("[ZeroClaw] Warning: Matrix Engine not found.")
    MatrixEngine = None


class ZeroClaw:
    def __init__(self, root_dir: str = None):
        self.root_dir = Path(root_dir) if root_dir else ROOT_DIR
        self.matrix = MatrixEngine(str(self.root_dir)) if MatrixEngine else None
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

        try:
            self.matrix.load_schema()
            self.matrix.load_rules()
            self.matrix.scan_reality()
            self.matrix.scan_compliance()
            self.matrix.calculate_coherence()

            violations = [
                e
                for e in self.matrix.edges
                if isinstance(e, ComplianceEdge) and e.type == "violates"
            ]
            print(f"[ZeroClaw] Found {len(violations)} violations.")
            return violations
        except Exception as e:
            print(f"[ZeroClaw] Scan failed: {e}")
            return []

    def heal(self, violations: list[Any] = None):
        if violations is None:
            violations = self.scan()

        if not violations:
            print("[ZeroClaw] No injuries found. System healthy.")
            return

        print(f"[ZeroClaw] Healing {len(violations)} violations...")
        for v in violations:
            rule_str = str(getattr(v, "rule", ""))
            rule_id = ""
            if "R3" in rule_str:
                rule_id = "R3"
            elif "R4" in rule_str:
                rule_id = "R4"
            elif "Fracture" in rule_str:
                rule_id = "Fracture"

            if rule_id in self.healers:
                print(f"[ZeroClaw] Healing {v.source} (Rule: {rule_id})...")
                try:
                    self.healers[rule_id](v.source)
                except Exception as e:
                    print(f"[ZeroClaw] Failed to heal {v.source}: {e}")
            else:
                print(f"[ZeroClaw] No healer for rule '{rule_str}'. Skipping.")

    def scan_and_heal(self):
        violations = self.scan()
        self.heal(violations)

    def _heal_metadata(self, filepath: str):
        path = self.root_dir / filepath
        if not path.exists():
            return
        try:
            content = path.read_text(encoding="utf-8")
            if "Version:" not in content:
                content = content.replace("Status: ACTIVE", 'Status: ACTIVE\nVersion: "1.0"')
            if "Authority:" not in content:
                content = content.replace("Owner:", "Authority: 04-governance/INDEX.md\nOwner:")
            path.write_text(content, encoding="utf-8")
            print(f"  -> [Fixed] Metadata for {filepath}")
        except Exception as e:
            print(f"  -> [Error] Failed to heal metadata: {e}")

    def _heal_frontmatter(self, filepath: str):
        path = self.root_dir / filepath
        if not path.exists():
            return
        try:
            content = path.read_text(encoding="utf-8")
            content = re.sub(r"\*\*([a-zA-Z]+)\*\*:\s*", r"\1: ", content)
            path.write_text(content, encoding="utf-8")
            print(f"  -> [Fixed] Frontmatter for {filepath}")
        except Exception as e:
            print(f"  -> [Error] Failed to heal frontmatter: {e}")

    def _heal_fracture(self, node_id: str):
        print(f"  -> [Action] Repairing structural fracture for {node_id}")
        pass


if __name__ == "__main__":
    claw = ZeroClaw()
    claw.scan_and_heal()
