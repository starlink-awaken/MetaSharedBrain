"""
MemoryGateway — Unified Memory Interface for SharedBrain
========================================================
Single entry point for all memory operations. Replaces scattered direct
writes across brain_memory_mixin, EventLogManager, and file I/O.

Architecture role: L2-L5 bridge (Event → Experience → Semantic → Cognition)
"""
from __future__ import annotations

import json
import logging
import sys
import time
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Literal

logger = logging.getLogger(__name__)

ROOT_DIR = Path(__file__).resolve().parent.parent.parent.parent.parent


class MemoryResult:
    """A single recall result with source, content, and relevance score."""

    def __init__(self, source: str, content: str, score: float, result_type: str = "keyword"):
        self.source = source
        self.content = content
        self.score = score
        self.result_type = result_type

    def to_dict(self) -> dict[str, Any]:
        return {"source": self.source, "content": self.content[:300],
                "score": self.score, "type": self.result_type}


class ContextSnapshot:
    """A compressed context snapshot for task resumption."""

    def __init__(self, task_id: str, memories: list[MemoryResult], token_budget: int = 2000):
        self.task_id = task_id
        self.memories = memories
        self.token_budget = token_budget
        self.created_at = datetime.now().isoformat()

    def to_prompt(self) -> str:
        lines = [f"[CONTEXT: {self.task_id}]"]
        budget = self.token_budget
        for m in sorted(self.memories, key=lambda x: x.score, reverse=True):
            chunk = f"\n• [{m.source}] {m.content[:200]}"
            if budget - len(chunk) < 0:
                break
            lines.append(chunk)
            budget -= len(chunk)
        return "\n".join(lines)


class MemoryGateway:
    """
    Unified gateway for all memory operations.

    Usage:
        gw = MemoryGateway()
        gw.record("user_command", payload, intent_id="i-001", value_vector={"quality": 0.9})
        results = gw.recall("how to optimize CSS")
        gw.learn("CSS optimization", "Use PurgeCSS to remove unused rules", tags=["css", "frontend"])
    """

    def __init__(self, root_dir: Path | None = None):
        self.root = root_dir or ROOT_DIR
        self._event_log: Any = None  # EventLogManager, lazy-loaded
        self._vector_store: Any = None  # VectorStoreManager, lazy-loaded
        self._qmd_store: Any = None  # QMDStore, lazy-loaded
        self._memrl: Any = None  # MEMRLEngine, lazy-loaded

    # ------------------------------------------------------------------
    # Internal lazy loaders
    # ------------------------------------------------------------------

    def _get_event_log(self):
        if self._event_log is None:
            try:
                sys.path.insert(0, str(self.root / "08-infrastructure/02-systems"))
                from memory.event_log import EventLogManager
                db_path = str(self.root / "07-memory/02-state/event_log.db")
                audit_dir = str(self.root / "07-memory/09-audit/events")
                self._event_log = EventLogManager(db_path=db_path, audit_dir=audit_dir)
            except Exception as e:
                logger.warning("[MemoryGateway] EventLogManager unavailable: %s", e)
        return self._event_log

    def _get_vector_store(self):
        if self._vector_store is None:
            try:
                from memory.vector_storage import VectorStoreManager
                db_path = self.root / "07-memory/03-vector/embeddings.sqlite"
                self._vector_store = VectorStoreManager(db_path)
            except Exception as e:
                logger.warning("[MemoryGateway] VectorStoreManager unavailable: %s", e)
        return self._vector_store

    def _get_qmd_store(self):
        if self._qmd_store is None:
            try:
                from matrix.qmd_store import QMDStore
                self._qmd_store = QMDStore(str(self.root / "07-memory/11-qmd"))
            except Exception as e:
                logger.warning("[MemoryGateway] QMDStore unavailable: %s", e)
        return self._qmd_store

    def _get_memrl(self):
        if self._memrl is None:
            try:
                sys.path.insert(0, str(self.root / "08-infrastructure/02-systems/evolution"))
                from memrl_engine import MEMRLEngine
                self._memrl = MEMRLEngine()
            except Exception as e:
                logger.warning("[MemoryGateway] MEMRLEngine unavailable: %s", e)
        return self._memrl

    # ------------------------------------------------------------------
    # WRITE — record()
    # ------------------------------------------------------------------

    def record(
        self,
        event_type: str,
        payload: dict[str, Any],
        intent_id: str | None = None,
        value_vector: dict[str, float] | None = None,
        causality_id: str | None = None,
    ) -> str:
        """
        Record an event through the full write pipeline.

        Returns event_id.
        """
        event_id = str(uuid.uuid4())[:8]
        if value_vector:
            payload = {**payload, "_value_vector": value_vector}

        log = self._get_event_log()
        if log:
            try:
                return log.append_event(
                    event_type=event_type,
                    payload=payload,
                    intent_id=intent_id,
                    causality_id=causality_id,
                )
            except Exception as e:
                logger.warning("[MemoryGateway] append_event failed: %s", e)

        # Fallback: write to JSONL log
        self._fallback_write(event_id, event_type, payload, intent_id)
        return event_id

    def _fallback_write(self, event_id: str, event_type: str,
                        payload: dict, intent_id: str | None) -> None:
        """Write to a JSONL file when EventLogManager is unavailable."""
        log_path = self.root / "07-memory/15-log/events.jsonl"
        log_path.parent.mkdir(parents=True, exist_ok=True)
        entry = {
            "id": event_id, "type": event_type, "payload": payload,
            "intent_id": intent_id, "timestamp": time.time(),
        }
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    # ------------------------------------------------------------------
    # WRITE — learn()
    # ------------------------------------------------------------------

    def learn(self, topic: str, content: str, tags: list[str] | None = None) -> str:
        """
        Persist a learning into long-term memory.
        Also creates a QMD graph node and schedules vector embedding.

        Returns file path (relative to root).
        """
        tags = tags or []
        now = datetime.now()
        slug = topic.lower().replace(" ", "-").replace("/", "-")
        filename = f"learning-{slug}-{now.strftime('%Y%m%d')}.md"
        target = self.root / "07-memory/07-memrl" / filename

        frontmatter = f"""---
Type: Learning
Status: ACTIVE
Owner: '@Agent'
Created: '{now.strftime("%Y-%m-%d")}'
Layer: L4
Tags: {json.dumps(tags, ensure_ascii=False)}
Authority: 04-governance/INDEX.md
---

# Learning: {topic}

{content}
"""
        target.write_text(frontmatter, encoding="utf-8")
        rel = str(target.relative_to(self.root))

        # Create QMD node
        self._create_knowledge_node(topic, content, tags, rel)

        # Record the learning event
        self.record(
            "memory.learn",
            {"topic": topic, "path": rel, "tags": tags},
            intent_id=f"learn-{slug}",
            value_vector={"knowledge": 1.0},
        )

        logger.info("[MemoryGateway] Learning persisted: %s", rel)
        return rel

    # ------------------------------------------------------------------
    # WRITE — capture_intent()
    # ------------------------------------------------------------------

    def capture_intent(self, description: str, goal: str,
                       constraints: list[str] | None = None) -> str:
        """Register an intent and return intent_id."""
        memrl = self._get_memrl()
        if memrl:
            try:
                return memrl.capture_intent(description, goal, constraints or [])
            except Exception as e:
                logger.warning("[MemoryGateway] capture_intent failed: %s", e)

        # Fallback: generate a simple ID
        slug = description[:30].lower().replace(" ", "-")
        return f"intent-{slug}-{datetime.now().strftime('%Y%m%d%H%M%S')}"

    # ------------------------------------------------------------------
    # READ — recall()
    # ------------------------------------------------------------------

    def recall(
        self,
        query: str,
        mode: Literal["semantic", "keyword", "graph"] = "semantic",
        limit: int = 5,
        activate: bool = True,
    ) -> list[MemoryResult]:
        """
        Recall memories using semantic vector search (with keyword fallback).

        activate=True updates node access weights (side effect).
        """
        results: list[MemoryResult] = []

        if mode in ("semantic", "graph"):
            results = self._vector_recall(query, limit)

        if not results or mode == "keyword":
            results = self._keyword_recall(query, limit)

        if mode == "graph" and results:
            results = self._graph_expand(results, limit)

        if activate and results:
            self._record_recall_access(query, results)

        return results

    def _vector_recall(self, query: str, limit: int) -> list[MemoryResult]:
        """Vector similarity search via embeddings.sqlite."""
        vs = self._get_vector_store()
        if not vs:
            return []
        try:
            from memory.embedding_worker import embed_text
            q_vec = embed_text(query)
            if q_vec is None:
                return []
            all_vecs = vs.get_all_vectors()
            if not all_vecs:
                return []

            import math
            scored = []
            for path, vec in all_vecs.items():
                if len(vec) != len(q_vec):
                    continue
                dot = sum(a * b for a, b in zip(q_vec, vec, strict=False))
                na = math.sqrt(sum(a * a for a in q_vec))
                nb = math.sqrt(sum(b * b for b in vec))
                cos = dot / (na * nb + 1e-8)
                scored.append((cos, path))

            scored.sort(reverse=True)
            results = []
            for score, path in scored[:limit]:
                full_path = self.root / path
                try:
                    content = full_path.read_text(encoding="utf-8")[:400]
                except Exception:
                    content = path
                results.append(MemoryResult(path, content, score, "semantic"))
            return results
        except Exception as e:
            logger.debug("[MemoryGateway] vector_recall failed: %s", e)
            return []

    def _keyword_recall(self, query: str, limit: int) -> list[MemoryResult]:
        """Keyword scan over knowledge base and memrl files."""
        results = []
        search_dirs = [
            self.root / "07-memory/05-knowledge",
            self.root / "07-memory/07-memrl",
        ]
        query_parts = query.lower().split()
        for search_dir in search_dirs:
            if not search_dir.exists():
                continue
            for path in search_dir.rglob("*.md"):
                try:
                    content = path.read_text(encoding="utf-8")
                    score = sum(1 for p in query_parts if p in content.lower())
                    if score > 0:
                        rel = str(path.relative_to(self.root))
                        results.append(MemoryResult(rel, content, float(score), "keyword"))
                except Exception:
                    continue
                if len(results) >= limit * 3:
                    break

        results.sort(key=lambda x: x.score, reverse=True)
        return results[:limit]

    def _graph_expand(self, base_results: list[MemoryResult],
                      limit: int) -> list[MemoryResult]:
        """Expand results via QMD knowledge graph (1-hop activation)."""
        try:
            from memory.linear_rag_core import LinearRAG
            rag = LinearRAG(self.root)
            seed_entities = set()
            for r in base_results:
                seed_entities.update(rag.extract_entities(r.content))
            activated = rag.spread_activation(seed_entities, depth=1)
            # Map activated entities back to source files
            for ent in activated - seed_entities:
                if ent in rag.entity_map:
                    for fpath in list(rag.entity_map[ent])[:2]:
                        try:
                            content = Path(fpath).read_text(encoding="utf-8")[:300]
                            rel = str(Path(fpath).relative_to(self.root))
                            base_results.append(MemoryResult(rel, content, 0.5, "graph"))
                        except Exception:
                            pass
        except Exception as e:
            logger.debug("[MemoryGateway] graph_expand failed: %s", e)
        return base_results[:limit]

    def _record_recall_access(self, query: str, results: list[MemoryResult]) -> None:
        """Side effect: log the recall access (Axiom-M2)."""
        self.record(
            "memory.recall",
            {"query": query, "result_count": len(results),
             "top_source": results[0].source if results else None},
            intent_id=f"recall-{query[:20]}",
            value_vector={"knowledge": 0.5},
        )

    # ------------------------------------------------------------------
    # READ — get_context()
    # ------------------------------------------------------------------

    def get_context(self, task_id: str, depth: int = 2) -> ContextSnapshot:
        """
        Load compressed context for a task (controls token budget).
        Combines mind-snapshot + semantic recall.
        """
        memories: list[MemoryResult] = []

        # 1. Load mind snapshot if exists
        snapshot_path = self.root / "07-memory/14-dialectic" / f"mind-snapshot-{task_id}.json"
        if snapshot_path.exists():
            try:
                data = json.loads(snapshot_path.read_text(encoding="utf-8"))
                mind = json.dumps(data.get("mind_map", {}), ensure_ascii=False)[:400]
                memories.append(MemoryResult(
                    str(snapshot_path.relative_to(self.root)), mind, 1.0, "snapshot"
                ))
            except Exception:
                pass

        # 2. Semantic recall for task context
        recalled = self.recall(task_id, mode="semantic", limit=5, activate=False)
        memories.extend(recalled)

        return ContextSnapshot(task_id, memories)

    # ------------------------------------------------------------------
    # WRITE — create_knowledge_node()
    # ------------------------------------------------------------------

    def _create_knowledge_node(self, topic: str, content: str,
                                tags: list[str], source_path: str) -> str | None:
        """Auto-create a QMD graph node for new knowledge."""
        qmd = self._get_qmd_store()
        if not qmd:
            return None
        try:
            from matrix.qmd_store import QMDNode
            node_id = f"learn-{topic.lower().replace(' ', '-')[:30]}"
            node = QMDNode(
                node_id=node_id,
                node_type="thematic",
                tags=tags + ["auto-learn"],
                links=[],
            )
            node.set_content(content[:500])
            return qmd.add_node(node)
        except Exception as e:
            logger.debug("[MemoryGateway] create_knowledge_node failed: %s", e)
            return None

    # ------------------------------------------------------------------
    # STATS
    # ------------------------------------------------------------------

    def health(self) -> dict[str, Any]:
        """Return memory system health summary."""
        vs = self._get_vector_store()
        qmd = self._get_qmd_store()

        event_count = 0
        try:
            import sqlite3
            db = self.root / "07-memory/02-state/event_log.db"
            if db.exists():
                with sqlite3.connect(str(db)) as c:
                    event_count = c.execute("SELECT COUNT(*) FROM events").fetchone()[0]
        except Exception:
            pass

        vector_count = 0
        if vs:
            try:
                vector_count = len(vs.get_hash_map())
            except Exception:
                pass

        qmd_count = 0
        if qmd:
            try:
                qmd_count = qmd.get_index_size().get("node_count", 0)
            except Exception:
                pass

        return {
            "hot_events": event_count,
            "vector_indexed": vector_count,
            "qmd_nodes": qmd_count,
            "vector_coverage": f"{vector_count}/{max(event_count, 1)} ({100*vector_count//max(event_count,1)}%)",
        }
