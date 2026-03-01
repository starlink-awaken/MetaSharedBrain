"""
RFC-018-C: Bio-SkillForge Pipeline — IEU Triplets → GENE publishing.

IEU Triplet = (skill_id, execution_context, reward_signal)

When a skill accumulates enough high-quality executions the pipeline
extracts an IEU triplet and publishes it as a GENE library entry.
Default promotion threshold: 5 successful runs, avg coherence_gain > 0.6.
"""

from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from pathlib import Path

logger = logging.getLogger(__name__)

# Fallback gene library (used when GeneMaster has no add_gene() method)
_ROOT = Path(__file__).resolve().parents[3]
GENE_LIBRARY_PATH = _ROOT / "07-memory/05-knowledge/gene_library.json"


class BioSkillForgePipeline:
    """IEU Triplet extraction → GENE publishing pipeline.

    IEU Triplet = (skill_id, execution_context, reward_signal)

    When a skill accumulates enough high-quality executions (threshold:
    ``min_runs`` successful runs, avg coherence_gain > ``min_avg_gain``),
    extract an IEU triplet and publish it as a GENE.

    Parameters
    ----------
    min_runs:
        Minimum number of *successful* executions required for promotion.
    min_avg_gain:
        Minimum average coherence gain required for promotion.
    """

    def __init__(self, min_runs: int = 5, min_avg_gain: float = 0.6) -> None:
        self.min_runs = min_runs
        self.min_avg_gain = min_avg_gain

    # ── Public API ────────────────────────────────────────────────────────────

    def run(self, distiller, gene_master) -> dict:
        """Main pipeline cycle.

        1. **HARVEST** — scan ``distiller.stats`` for skills that meet the
           promotion threshold and have not been promoted yet.
        2. **EXTRACT** — build an IEU triplet for every eligible skill.
        3. **PUBLISH** — register the triplet with *gene_master* (or write to
           the gene library JSON file as a fallback).
        4. **MARK** — set ``promoted = True`` in the distiller stats so the
           skill is never re-promoted.

        Parameters
        ----------
        distiller:
            A :class:`~skillforge.distiller.SkillDistiller` instance.
        gene_master:
            A :class:`~cortex.gene_master.GeneMaster` instance, or ``None``
            to use the file fallback unconditionally.

        Returns
        -------
        dict
            ``{"harvested": N, "published": N, "skipped": N}``
        """
        harvested = 0
        published = 0
        skipped = 0

        for skill_id, stats in list(distiller.stats.items()):
            # Skip already-promoted skills
            if stats.get("promoted"):
                skipped += 1
                continue

            # Evaluate promotion threshold
            if (
                stats.get("success", 0) >= self.min_runs
                and stats.get("avg_gain", 0.0) > self.min_avg_gain
            ):
                harvested += 1
                triplet = self._build_ieu_triplet(skill_id, stats)

                if self._publish_gene(triplet, gene_master):
                    # Mark promoted in-place so _save_stats persists the flag
                    distiller.stats[skill_id]["promoted"] = True
                    distiller._save_stats()
                    published += 1
                    logger.info(
                        "🧬 [BioForge] GENE published for skill=%s "
                        "(quality=%.3f)",
                        skill_id,
                        triplet["quality_score"],
                    )
                else:
                    logger.warning(
                        "⚠️ [BioForge] Failed to publish GENE for skill=%s",
                        skill_id,
                    )

        logger.info(
            "🔬 [BioForge] Pipeline complete — "
            "harvested=%d published=%d skipped=%d",
            harvested,
            published,
            skipped,
        )
        return {"harvested": harvested, "published": published, "skipped": skipped}

    # ── Internal helpers ──────────────────────────────────────────────────────

    def _build_ieu_triplet(self, skill_id: str, stats: dict) -> dict:
        """Build an IEU triplet for *skill_id*.

        Returns
        -------
        dict
            ``{skill_id, context_summary, reward_signal, quality_score,
            extracted_at, stats_snapshot}``
        """
        total = stats.get("total", 0)
        success = stats.get("success", 0)
        avg_gain = stats.get("avg_gain", 0.0)
        reliability = success / total if total > 0 else 0.0

        return {
            "skill_id": skill_id,
            "context_summary": (
                f"skill={skill_id} "
                f"runs={total} "
                f"success={success} "
                f"reliability={reliability:.2f}"
            ),
            "reward_signal": avg_gain,
            "quality_score": round(reliability * avg_gain, 4),
            "extracted_at": datetime.now(timezone.utc).isoformat(),
            "stats_snapshot": {
                "total": total,
                "success": success,
                "fail": stats.get("fail", 0),
                "avg_gain": avg_gain,
            },
        }

    def _publish_gene(self, triplet: dict, gene_master) -> bool:
        """Publish *triplet* to the gene library.

        Tries ``gene_master.add_gene(triplet)`` first; falls back to
        appending to ``GENE_LIBRARY_PATH`` (JSON array) when the method is
        unavailable or raises.

        Returns
        -------
        bool
            ``True`` if the gene was successfully published.
        """
        # Primary path — delegate to GeneMaster when capable
        if gene_master is not None and hasattr(gene_master, "add_gene"):
            try:
                gene_master.add_gene(triplet)
                return True
            except Exception as exc:
                logger.warning(
                    "[BioForge] gene_master.add_gene() raised %s; "
                    "falling back to file",
                    exc,
                )

        # Fallback — write to GENE_LIBRARY_PATH (JSON array, no duplicates)
        try:
            GENE_LIBRARY_PATH.parent.mkdir(parents=True, exist_ok=True)

            library: list[dict] = []
            if GENE_LIBRARY_PATH.exists():
                with GENE_LIBRARY_PATH.open() as fh:
                    library = json.load(fh)

            # Guard against duplicates
            existing_ids = {g.get("skill_id") for g in library}
            if triplet["skill_id"] in existing_ids:
                logger.debug(
                    "[BioForge] skill=%s already in gene library — skipping",
                    triplet["skill_id"],
                )
                return True  # already published; treat as success

            library.append(triplet)
            with GENE_LIBRARY_PATH.open("w") as fh:
                json.dump(library, fh, indent=2)
            return True

        except Exception as exc:
            logger.error("[BioForge] gene library write failed: %s", exc)
            return False
