"""
Dream Engine — Nightly Gene Distillation from Experiences
=========================================================
While the system "sleeps", DreamEngine:
  1. Reads all experiences from 07-memory/02-state/dream_queue/
  2. Clusters by tag/domain to find patterns
  3. Distills high-utility clusters into Gene candidates
  4. Writes validated Genes to 07-memory/07-memrl/genes.json
  5. Archives processed experiences out of the dream queue
  6. Emits a DreamSession event to HIVE_CORE.db

Design Axioms (from Living Memory Stack ADR):
  - Genes are distilled from patterns, not single events
  - Utility threshold > 0.7 to qualify for Gene
  - Gene quality = avg(experience_utilities) in cluster
  - A Gene that contradicts an existing Gene triggers a review
"""
from __future__ import annotations

import hashlib
import json
import logging
from collections import defaultdict
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)

ROOT_DIR = Path(__file__).resolve().parent.parent.parent.parent.parent
EXPERIENCES_PATH = ROOT_DIR / "07-memory/07-memrl/experiences.json"
GENES_PATH = ROOT_DIR / "07-memory/07-memrl/genes.json"
DREAM_QUEUE_DIR = ROOT_DIR / "07-memory/02-state/dream_queue"
DREAM_ARCHIVE_DIR = ROOT_DIR / "07-memory/02-state/dream_archive"

# Thresholds
GENE_UTILITY_THRESHOLD = 0.7
GENE_CLUSTER_MIN_SIZE = 2       # Need ≥2 similar experiences to form a Gene
GENE_QUALITY_MIN = 0.65


class DreamEngine:
    """
    Distills experiences into Genes via pattern clustering.
    """

    def __init__(self):
        DREAM_QUEUE_DIR.mkdir(parents=True, exist_ok=True)
        DREAM_ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)

    def run_dream_session(self) -> dict:
        """
        Execute one Dream Session.
        Returns: {session_id, experiences_processed, genes_distilled, genes_updated}
        """
        session_id = f"dream-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
        logger.info("[DreamEngine] Starting dream session: %s", session_id)

        candidates = self._load_dream_queue()
        if not candidates:
            logger.info("[DreamEngine] No candidates in queue")
            return {"session_id": session_id, "experiences_processed": 0,
                    "genes_distilled": 0, "genes_updated": 0}

        high_utility = [e for e in candidates if e.get("utility", 0) >= GENE_UTILITY_THRESHOLD]
        logger.info("[DreamEngine] %d/%d candidates qualify (u≥%.1f)",
                    len(high_utility), len(candidates), GENE_UTILITY_THRESHOLD)

        clusters = self._cluster_experiences(high_utility)
        genes = self._load_genes()

        new_count = 0
        updated_count = 0
        for tag, cluster_exps in clusters.items():
            if len(cluster_exps) < GENE_CLUSTER_MIN_SIZE:
                continue
            result = self._distill_gene(tag, cluster_exps, genes)
            if result == "new":
                new_count += 1
            elif result == "updated":
                updated_count += 1

        self._save_genes(genes)
        self._archive_processed(candidates)
        self._emit_dream_event(session_id, len(candidates), new_count, updated_count)

        stats = {
            "session_id": session_id,
            "experiences_processed": len(candidates),
            "genes_distilled": new_count,
            "genes_updated": updated_count,
        }
        logger.info("[DreamEngine] Session complete: %s", stats)
        return stats

    def _load_dream_queue(self) -> list[dict]:
        """Load all pending experiences from the dream queue."""
        items = []
        for path in DREAM_QUEUE_DIR.glob("*.json"):
            try:
                items.append(json.loads(path.read_text(encoding="utf-8")))
            except Exception as e:
                logger.debug("[DreamEngine] Skip %s: %s", path.name, e)
        return items

    def _cluster_experiences(self, experiences: list[dict]) -> dict[str, list[dict]]:
        """
        Cluster experiences by their primary tag.
        Uses first meaningful tag as cluster key.
        """
        clusters: dict[str, list[dict]] = defaultdict(list)
        skip_tags = {"auto-captured", "negative", "completed", "error"}
        for exp in experiences:
            tags = [t for t in exp.get("tags", []) if t not in skip_tags]
            key = tags[0] if tags else "general"
            clusters[key].append(exp)
        return dict(clusters)

    def _distill_gene(self, tag: str, experiences: list[dict],
                      genes: list[dict]) -> str:
        """
        Attempt to distill a Gene from a cluster of experiences.
        Returns: "new" | "updated" | "skipped"
        """
        avg_utility = sum(e.get("utility", 0) for e in experiences) / len(experiences)
        if avg_utility < GENE_QUALITY_MIN:
            return "skipped"

        # Find pattern: most common action prefix or result theme
        actions = [e.get("action", "") for e in experiences]
        results = [e.get("result", "") for e in experiences]

        # Build gene content
        gene_content = self._synthesize_gene_content(tag, actions, results, avg_utility)
        gene_hash = hashlib.sha256(gene_content.encode()).hexdigest()[:12]

        # Check for existing gene with same tag
        existing = next((g for g in genes if tag in g.get("tags", [])), None)

        if existing:
            # Update existing gene if new evidence improves quality
            if avg_utility > existing.get("utility", 0):
                existing["utility"] = round(avg_utility, 3)
                existing["evidence_count"] = existing.get("evidence_count", 1) + len(experiences)
                existing["updated_at"] = datetime.now().isoformat()
                existing["content"] = gene_content
                logger.info("[DreamEngine] Gene updated: %s (u=%.2f)", existing["id"], avg_utility)
                return "updated"
            return "skipped"

        # New gene
        gene_id = f"gene-{tag[:12]}-{gene_hash[:8]}"
        gene = {
            "id": gene_id,
            "type": "behavioral",
            "content": gene_content,
            "utility": round(avg_utility, 3),
            "tags": [tag] + list({
                t for e in experiences for t in e.get("tags", [])
            })[:6],
            "evidence_count": len(experiences),
            "source_experiences": [e["id"] for e in experiences[:5]],
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
        }
        genes.append(gene)
        logger.info("[DreamEngine] New Gene distilled: %s (u=%.2f)", gene_id, avg_utility)
        return "new"

    def _synthesize_gene_content(self, tag: str, actions: list[str],
                                  results: list[str], utility: float) -> str:
        """Synthesize a concise Gene content string from patterns."""
        # Find common prefix in actions
        if actions:
            words = actions[0].split()[:3]
            common_prefix = " ".join(words)
        else:
            common_prefix = tag.title()

        positive_results = [r for r in results if "ERROR" not in r and "fail" not in r.lower()]
        example = positive_results[0][:100] if positive_results else ""

        return (
            f"[Pattern: {tag}] When performing '{common_prefix}' actions, "
            f"the system achieves high utility (avg={utility:.2f}). "
            f"Example outcome: {example}"
        )

    def _load_genes(self) -> list[dict]:
        if GENES_PATH.exists():
            try:
                return json.loads(GENES_PATH.read_text(encoding="utf-8"))
            except Exception:
                pass
        return []

    def _save_genes(self, genes: list[dict]) -> None:
        GENES_PATH.parent.mkdir(parents=True, exist_ok=True)
        GENES_PATH.write_text(
            json.dumps(genes, indent=2, ensure_ascii=False), encoding="utf-8"
        )

    def _archive_processed(self, candidates: list[dict]) -> None:
        """Move processed candidates from queue to archive."""
        date_key = datetime.now().strftime("%Y-%m-%d")
        archive_path = DREAM_ARCHIVE_DIR / f"processed-{date_key}.jsonl"
        with archive_path.open("a", encoding="utf-8") as f:
            for exp in candidates:
                f.write(json.dumps(exp, ensure_ascii=False) + "\n")

        # Remove from queue
        for exp in candidates:
            q_path = DREAM_QUEUE_DIR / f"{exp['id']}.json"
            if q_path.exists():
                q_path.unlink()

    def _emit_dream_event(self, session_id: str, processed: int,
                          genes_new: int, genes_updated: int) -> None:
        """Write dream session event via EventLogManager (safe INSERT)."""
        try:
            import sys
            _memory_dir = str(Path(__file__).resolve().parent)
            if _memory_dir not in sys.path:
                sys.path.insert(0, _memory_dir)
            from event_log import EventLogManager
            mgr = EventLogManager()
            mgr.append_event("dream.session.completed", {
                "session_id": session_id,
                "experiences_processed": processed,
                "genes_new": genes_new,
                "genes_updated": genes_updated,
            })
        except Exception as e:
            logger.debug("[DreamEngine] emit_event failed: %s", e)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    engine = DreamEngine()
    stats = engine.run_dream_session()
    print(json.dumps(stats, indent=2, ensure_ascii=False))
