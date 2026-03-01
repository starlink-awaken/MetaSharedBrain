"""
Feedback Analyzer (Phase 17: Semantic Feedback)
Location: 08-infrastructure/02-systems/perception/feedback_analyzer.py
Description: Analyzes user feedback to adjust system evolution weights.

@semantic-binding-layer: TriadicStructure
@binding-type: instantiation
@binding-confidence: 1.0
"""

import sqlite3
import time
from pathlib import Path
from typing import Any


class FeedbackAnalyzer:
    def __init__(self, root_dir: Path):
        self.root_dir = root_dir
        self.db_path = self.root_dir / "07-memory/04-sqlite/memory.db"
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(str(self.db_path)) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS semantic_feedback (
                    id INTEGER PRIMARY KEY,
                    timestamp REAL,
                    source TEXT,
                    sentiment TEXT,
                    feedback_text TEXT,
                    applied_adjustment REAL
                )
            """)
            conn.commit()

    def analyze_feedback(self, text: str) -> dict[str, Any]:
        """Simple sentiment-based heuristic for weight adjustment."""
        print(f"[Feedback] Analyzing stimulus: '{text}'")

        # Simple keywords for heuristic analysis
        negative_signals = ["redundant", "useless", "wrong", "broken", "stop", "bad", "耦合"]
        positive_signals = ["good", "great", "excellent", "proceed", "correct", "对"]

        score = 0.0
        if any(word in text.lower() for word in negative_signals):
            score = -0.2
        elif any(word in text.lower() for word in positive_signals):
            score = 0.1

        result = {
            "sentiment": "NEGATIVE" if score < 0 else "POSITIVE" if score > 0 else "NEUTRAL",
            "adjustment": score,
            "timestamp": time.time()
        }

        self._record_feedback(text, result)
        return result

    def _record_feedback(self, text: str, result: dict[str, Any]):
        with sqlite3.connect(str(self.db_path)) as conn:
            conn.execute(
                "INSERT INTO semantic_feedback (timestamp, source, sentiment, feedback_text, applied_adjustment) VALUES (?, ?, ?, ?, ?)",
                (result['timestamp'], "Prime", result['sentiment'], text, result['adjustment'])
            )
            conn.commit()

if __name__ == "__main__":
    current_path = Path(__file__).resolve()
    root = current_path.parents[3]
    analyzer = FeedbackAnalyzer(root)
    print(analyzer.analyze_feedback("刚才那个重构有点冗余"))
