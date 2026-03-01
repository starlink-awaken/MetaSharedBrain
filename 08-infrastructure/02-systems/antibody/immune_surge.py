"""
Immune Surge Engine
Location: 08-infrastructure/02-systems/antibody/immune_surge.py
Description: Reactive defense mechanism that locks the system and forces remediation.

@semantic-binding-layer: BoundaryCognition
@binding-type: validator
@binding-confidence: 1.0
"""

import os
import sqlite3
import subprocess
from pathlib import Path


class ImmuneSurge:
    def __init__(self, root_dir: Path):
        self.root_dir = root_dir
        self.db_memory = self.root_dir / "07-memory/04-sqlite/memory.db"
        self.lock_file = self.root_dir / ".system_locked"

    def check_surge_trigger(self, current_coherence: float) -> bool:
        """Analyzes recent coherence trends to trigger a surge."""
        try:
            with sqlite3.connect(str(self.db_memory)) as conn:
                res = conn.execute(
                    "SELECT outcome FROM experiences WHERE concept='CortexPulse' ORDER BY id DESC LIMIT 1"
                ).fetchone()

                if not res:
                    return False

                # Extract score from "Coherence=0.3905"
                last_score = float(res[0].split('=')[-1])

                # Trigger: Drop > 10%
                if (last_score - current_coherence) > 0.1:
                    print(f"[ImmuneSurge] ⚠️ COHERENCE COLLAPSE DETECTED: {last_score:.4f} -> {current_coherence:.4f}")
                    return True
        except Exception:
            pass
        return False

    def activate(self):
        """Locks the system and triggers emergency remediation."""
        print("[ImmuneSurge] 🔴 ACTIVATING SYSTEM LOCK.")
        self.lock_file.touch()

        # In a real surge, we might disable git push via hook or other means
        # Here we trigger the Perfect Pulse cleanup
        print("[ImmuneSurge] Triggering emergency Perfect Pulse...")
        try:
            pulse_script = self.root_dir / "08-infrastructure/02-systems/antibody/bots/perfect_pulse.py"
            if pulse_script.exists():
                subprocess.run(["python3", str(pulse_script)], check=True)
        except Exception as e:
            print(f"[ImmuneSurge] Cleanup Error: {e}")

    def deactivate(self):
        if self.lock_file.exists():
            os.remove(self.lock_file)
            print("[ImmuneSurge] 🟢 System Restored. Lock removed.")

if __name__ == "__main__":
    current_path = Path(__file__).resolve()
    root = current_path.parents[3]
    surge = ImmuneSurge(root)
    # Simulate a drop for testing
    if surge.check_surge_trigger(0.25):
        surge.activate()
