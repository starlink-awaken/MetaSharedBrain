import hashlib
import json
import os
import re
import sqlite3
from collections import defaultdict
from dataclasses import dataclass
from typing import Any


@dataclass
class ConsolidatedFact:
    """High-density fact aggregated from events."""

    content: str
    source_count: int
    frequency: int
    vector_id: str


class DreamingMode:
    """
    Dreaming Mode: Offline memory consolidation and distillation.
    Runs during idle periods to reduce entropy and strengthen high-value patterns.
    """

    def __init__(
        self,
        db_path: str = "07-memory/02-state/event_log.db",
        knowledge_dir: str = "07-memory/05-knowledge",
        matrix_path: str = "08-infrastructure/02-systems/matrix/matrix_data.json",
    ):
        self.db_path = db_path
        self.knowledge_dir = knowledge_dir
        self.matrix_path = matrix_path

    def enter_dream_state(self):
        print("🌙 [Dreaming] Entering dream state for memory consolidation...")

        distilled = self._distill_recent_events()
        deduplicated = self._deduplicate_knowledge()
        strengthened = self._strengthen_patterns()

        print("✨ [Dreaming] Awakening. Memory is now more coherent.")
        return {
            "distilled_facts": distilled,
            "deduplicated_count": deduplicated,
            "strengthened_relations": strengthened,
        }

    def _distill_recent_events(self) -> list[ConsolidatedFact]:
        """
        Aggregate recent SQLite events into high-density facts.
        Groups events by intent class, computes aggregate statistics.
        Returns: List of consolidated facts.
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute(
                """
                SELECT payload, type FROM events
                WHERE type IN ('user_command', 'system_event')
                ORDER BY timestamp DESC LIMIT 50
            """
            )
            rows = cursor.fetchall()
            conn.close()

            if not rows:
                print("  [Dreaming] No recent events to distill.")
                return []

            facts_by_intent = defaultdict(lambda: {"count": 0, "payloads": []})

            for payload_str, _event_type in rows:
                try:
                    payload = json.loads(payload_str)
                    query = payload.get("query", "")
                    intent_class = self._extract_intent_class(query)

                    facts_by_intent[intent_class]["count"] += 1
                    facts_by_intent[intent_class]["payloads"].append(payload)
                except (json.JSONDecodeError, KeyError):
                    pass

            consolidated_facts = []
            for intent_class, data in facts_by_intent.items():  # noqa: B007
                content = self._aggregate_payloads(data["payloads"])
                vector_id = hashlib.sha256(content.encode()).hexdigest()[:16]

                fact = ConsolidatedFact(
                    content=content,
                    source_count=len(data["payloads"]),
                    frequency=data["count"],
                    vector_id=vector_id,
                )
                consolidated_facts.append(fact)

            print(
                f"  [Dreaming] Processed {len(rows)} events into {len(consolidated_facts)} high-density facts."
            )
            return consolidated_facts

        except Exception as e:
            print(f"  [Dreaming] Distillation error: {e}")
            return []

    def _deduplicate_knowledge(self) -> int:
        """
        Scan knowledge base for semantic redundancy using Jaccard similarity.
        Identifies clusters of similar documents and proposes merging.
        Returns: count of redundancies found.
        """
        try:
            if not os.path.exists(self.knowledge_dir):
                print("  [Dreaming] Knowledge directory not found.")
                return 0

            files = [f for f in os.listdir(self.knowledge_dir) if f.endswith(".json")]

            if len(files) < 2:
                print("  [Dreaming] Insufficient files for deduplication.")
                return 0

            documents = {}
            for file in files:
                try:
                    with open(os.path.join(self.knowledge_dir, file)) as f:
                        doc = json.load(f)
                        content = str(doc.get("content", "")).lower()
                        documents[file] = self._extract_terms(content)
                except (OSError, json.JSONDecodeError):
                    pass

            redundancy_count = 0
            similarity_threshold = 0.7

            file_list = list(documents.keys())
            for i in range(len(file_list)):
                for j in range(i + 1, len(file_list)):
                    file1, file2 = file_list[i], file_list[j]
                    similarity = self._jaccard_similarity(documents[file1], documents[file2])

                    if similarity >= similarity_threshold:
                        redundancy_count += 1
                        print(f"    Found redundancy: {file1} ≈ {file2} ({similarity:.2f})")

            print(
                f"  [Dreaming] Semantic clustering complete. {redundancy_count} redundancies found."
            )
            return redundancy_count

        except Exception as e:
            print(f"  [Dreaming] Deduplication error: {e}")
            return 0

    def _strengthen_patterns(self) -> int:
        """
        Reinforce high-frequency neural pathways by increasing 'strength' in matrix.
        Updates relation strength based on usage frequency.
        Returns: count of strengthened relations.
        """
        try:
            if not os.path.exists(self.matrix_path):
                print("  [Dreaming] Matrix file not found.")
                return 0

            with open(self.matrix_path) as f:
                matrix_data = json.load(f)

            if "relations" not in matrix_data:
                print("  [Dreaming] No relations found in matrix.")
                return 0

            strengthened_count = 0
            for relation in matrix_data.get("relations", []):
                current_strength = relation.get("strength", 1.0)
                frequency = relation.get("frequency", 1)

                if frequency > 1:
                    new_strength = min(2.0, current_strength * (1.0 + 0.1 * (frequency - 1)))
                    relation["strength"] = new_strength
                    strengthened_count += 1

            if strengthened_count > 0:
                with open(self.matrix_path, "w") as f:
                    json.dump(matrix_data, f, indent=2)

            print(
                f"  [Dreaming] Neural pathways reinforced. {strengthened_count} relations strengthened."
            )
            return strengthened_count

        except Exception as e:
            print(f"  [Dreaming] Strengthening error: {e}")
            return 0

    def _extract_intent_class(self, query: str) -> str:
        """Extract semantic intent class from query."""
        query_lower = query.lower()

        if any(w in query_lower for w in ["read", "get", "fetch", "query", "search"]):
            return "RETRIEVE"
        elif any(w in query_lower for w in ["write", "append", "modify", "edit", "create"]):
            return "EDIT"
        elif any(w in query_lower for w in ["delete", "remove", "drop"]):
            return "DELETE"
        elif any(w in query_lower for w in ["execute", "run", "process"]):
            return "EXECUTE"
        else:
            return "OTHER"

    def _aggregate_payloads(self, payloads: list[dict[str, Any]]) -> str:
        """Aggregate multiple payloads into single consolidated statement."""
        if not payloads:
            return ""

        queries = [p.get("query", "") for p in payloads if "query" in p]
        if queries:
            return "; ".join(queries[:3])

        return json.dumps(payloads[0])

    def _extract_terms(self, text: str) -> set[str]:
        """Extract normalized terms from text."""
        terms = re.split(r"[\s_\-./]+", text)
        return {t for t in terms if len(t) > 2}

    def _jaccard_similarity(self, set1: set[str], set2: set[str]) -> float:
        """Compute Jaccard similarity between two sets."""
        if not set1 or not set2:
            return 1.0 if set1 == set2 else 0.0

        intersection = len(set1 & set2)
        union = len(set1 | set2)

        return intersection / max(union, 1)


if __name__ == "__main__":
    dreamer = DreamingMode()
    dreamer.enter_dream_state()
