"""
IntentPredictor (The Neural Wake-up)
Location: 08-infrastructure/02-systems/perception/intent_predictor.py
Description: Predicts system evolution needs based on historical pulse outcome.

@semantic-binding-layer: BoundaryCognition
@binding-type: instantiation
@binding-confidence: 1.0
"""

import json
import sqlite3
from pathlib import Path
from typing import Any


class IntentPredictor:
    def __init__(self, root_dir: Path):
        self.root_dir = root_dir
        self.db_path = self.root_dir / "07-memory/04-sqlite/memory.db"

    def predict_evolution_intent(self) -> dict[str, Any]:
        """
        Analyze recent pulse outcomes from memory to predict the next evolution focus.
        """
        print("[IntentPredictor] Analyzing system state trends...")

        if not self.db_path.exists():
            return {"intent": "stabilize", "target": "system", "reason": "No memory DB found."}

        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            # Fetch last 5 pulse outcomes
            cursor.execute(
                "SELECT outcome, metadata FROM experiences WHERE concept='CortexPulse' ORDER BY id DESC LIMIT 5"
            )
            rows = cursor.fetchall()
            conn.close()

            if not rows:
                return {"intent": "explore", "target": "foundation", "reason": "No pulse records found."}

            # Strategy: If Coherence is stagnant or declining, trigger 'fix'
            # If Coherence is stable and > 0.9, trigger 'expand'
            latest_outcome = rows[0][0]
            try:
                # outcome format: "Coherence=0.9572"
                latest_coherence = float(latest_outcome.split('=')[-1])
            except Exception:
                latest_coherence = 0.0

            if latest_coherence < 0.9:
                return {
                    "intent": "remediate",
                    "target": "governance",
                    "reason": f"Coherence ({latest_coherence:.4f}) is below evolution threshold (0.90)."
                }
            else:
                return {
                    "intent": "evolve",
                    "target": "capability",
                    "reason": f"System is stable (Coherence={latest_coherence:.4f}). Ready for expansion."
                }

        except Exception as e:
            return {"intent": "debug", "target": "self", "reason": str(e)}

if __name__ == "__main__":
    # Test
    current_path = Path(__file__).resolve()
    for parent in current_path.parents:
        if parent.name == "SharedBrain":
            root = parent
            break
    else:
        root = Path.cwd()

    predictor = IntentPredictor(root)
    prediction = predictor.predict_evolution_intent()
    print(f"Prediction: {json.dumps(prediction, indent=2)}")
