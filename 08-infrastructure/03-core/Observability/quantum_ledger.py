import json
import time
from pathlib import Path
from typing import Any


class QuantumLedger:
    """
    RFC-012 Extension: The Quantum Ledger.
    Dynamically counts and categorizes all system DNA primitives.
    """

    def __init__(self, root_dir: str):
        self.root_dir = Path(root_dir)
        self.ledger_path = self.root_dir / "09-output/01-reports/system_dna_ledger.json"

    def audit_dna(self) -> dict[str, Any]:
        """Exhaustive count of all logic and physical primitives."""
        print("🧬 [QuantumLedger] Sequencing System DNA...")

        dna = {
            "timestamp": time.time(),
            "layers": {
                "L-2": self._count_layer("00-origin", "Axiom"),
                "L-1": self._count_layer("01-philosophy", "Principle"),
                "L0": self._count_layer("02-heaven", "Law"),
                "L1": self._count_layer("03-vision", "Goal"),
                "L2": self._count_layer("04-governance", "Protocol"),
                "L3": self._count_layer("05-actors", "Role"),
                "L4": self._count_layer("08-infrastructure", "Engine"),
            },
            "primitives": {
                "axioms": self._grep_count("Axiom"),
                "principles": self._grep_count("Principle"),
                "laws": self._grep_count("Law"),
                "rules": self._grep_count("Rule"),
                "protocols": self._grep_count("Protocol"),
                "standards": self._grep_count("Standard"),
                "mechanisms": self._grep_count("Mechanism"),
                "processes": self._grep_count("Process"),
                "constraints": self._grep_count("Constraint"),
                "files": self._file_count(),
            },
        }

        with open(self.ledger_path, "w") as f:
            json.dump(dna, f, indent=2)
        return dna

    def _count_layer(self, path: str, primary_marker: str) -> dict[str, int]:
        p = self.root_dir / path
        if not p.exists():
            return {"files": 0, "markers": 0}

        files = list(p.glob("**/*"))
        file_count = len([f for f in files if f.is_file()])

        # Count primary markers via grep
        marker_count = self._grep_count(primary_marker, path)

        return {"files": file_count, "primitives": marker_count}

    def _grep_count(self, pattern: str, subdir: str = ".") -> int:
        import subprocess

        try:
            cmd = f'grep -riE "{pattern}" {subdir} --exclude-dir={{.git,node_modules,venv}} | wc -l'
            result = subprocess.check_output(cmd, shell=True, cwd=self.root_dir).decode().strip()
            return int(result)
        except Exception:
            return 0

    def _file_count(self) -> int:
        import subprocess

        try:
            cmd = "find . -type f -not -path '*/.*' -not -path '*/node_modules/*' | wc -l"
            result = subprocess.check_output(cmd, shell=True, cwd=self.root_dir).decode().strip()
            return int(result)
        except Exception:
            return 0


if __name__ == "__main__":
    ledger = QuantumLedger("/Volumes/Model/Workspace/SharedBrain")
    print(json.dumps(ledger.audit_dna(), indent=2))
