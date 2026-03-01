"""
Trajectory Predictor (Phase 8: Foresight)
Location: 08-infrastructure/02-systems/cortex/trajectory_predictor.py
Description: Predicts system coherence trends based on memory.
"""

import sqlite3
from pathlib import Path
from typing import Any


class TrajectoryPredictor:
    def __init__(self, root_dir: Path):
        self.root_dir = root_dir
        self.db_memory = self.root_dir / "07-memory/04-sqlite/memory.db"

    def predict_entropy_trend(self) -> dict[str, Any]:
        """Calculates the velocity of coherence change."""
        try:
            with sqlite3.connect(str(self.db_memory)) as conn:
                # Get last 10 pulse outcomes
                rows = conn.execute(
                    "SELECT outcome FROM experiences WHERE concept='CortexPulse' ORDER BY id DESC LIMIT 10"
                ).fetchall()

                if len(rows) < 3:
                    return {"trend": "NEUTRAL", "velocity": 0.0, "risk": "LOW"}

                # Extract scores: "Coherence=0.9572"
                scores = []
                for r in rows:
                    try:
                        scores.append(float(r[0].split('=')[-1]))
                    except Exception:
                        continue

                # Reverse to chronological order
                scores.reverse()

                # Simple Delta calculation
                deltas = [scores[i] - scores[i-1] for i in range(1, len(scores))]
                avg_delta = sum(deltas) / len(deltas)

                trend = "STABLE"
                if avg_delta < -0.01:
                    trend = "DECLINING"
                elif avg_delta > 0.01:
                    trend = "IMPROVING"

                risk = "HIGH" if avg_delta < -0.05 else "MEDIUM" if avg_delta < 0 else "LOW"

                return {
                    "trend": trend,
                    "velocity": round(avg_delta, 6),
                    "risk": risk,
                    "confidence": len(scores) / 10.0
                }
        except Exception:
            return {"trend": "UNKNOWN", "velocity": 0.0, "risk": "HIGH"}

if __name__ == "__main__":
    current_path = Path(__file__).resolve()
    root = current_path.parents[3]
    tp = TrajectoryPredictor(root)
    print(f"Entropy Prediction: {tp.predict_entropy_trend()}")
