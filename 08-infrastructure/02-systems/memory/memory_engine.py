"""
Memory Engine (The Hippocampus)
Location: 08-infrastructure/02-systems/memory/memory_engine.py
Description: Connects Cortex to 07-memory backends (SQLite, Vector, Markdown).

@semantic-binding-layer: BootstrapVerification
@binding-type: instantiation
@binding-confidence: 1.0
"""

import os
import sqlite3
from pathlib import Path
from typing import Any


class MemoryEngine:
    def __init__(self, root_dir: Path):
        self.root_dir = root_dir
        self.db_path = self.root_dir / "07-memory/04-sqlite/memory.db"
        self.knowledge_dir = self.root_dir / "07-memory/05-knowledge"

    def recall(self, query: str, limit: int = 5) -> list[dict[str, Any]]:
        """
        Recall knowledge from Markdown knowledge base using keyword search.
        In the future, this will use Vector search.
        """
        results = []
        if not self.knowledge_dir.exists():
            return results

        # Simple keyword-based scan across knowledge base
        for root, _, files in os.walk(self.knowledge_dir):
            for file in files:
                if file.endswith(".md"):
                    path = Path(root) / file
                    try:
                        content = path.read_text(encoding='utf-8')
                        if query.lower() in content.lower():
                            results.append({
                                "source": str(path.relative_to(self.root_dir)),
                                "content": content[:200] + "...",
                                "type": "Markdown"
                            })
                    except Exception:
                        continue
                if len(results) >= limit:
                    break
        return results

    def record_experience(self, concept: str, event: str, outcome: str, metadata: dict[str, Any] = None):
        """Record a SENSE-ACT experience in SQLite."""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO experiences (timestamp, concept, event, outcome, metadata) VALUES (datetime('now'), ?, ?, ?, ?)",
            (concept, event, outcome, str(metadata or {}))
        )
        conn.commit()
        conn.close()
        print(f"[MemoryEngine] Recorded experience for: {concept}")

if __name__ == "__main__":
    # Test run
    current_path = Path(__file__).resolve()
    for parent in current_path.parents:
        if parent.name == "SharedBrain":
            root = parent
            break
    else:
        root = Path.cwd()

    engine = MemoryEngine(root)
    print("Testing Recall for 'Matrix':")
    results = engine.recall("Matrix")
    for r in results:
        print(f"- {r['source']}")
