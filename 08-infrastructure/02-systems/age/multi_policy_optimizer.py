"""
AGE Multi-Policy Optimizer
Pareto-optimal scheduling of concurrent policies to minimize makespan,
resource contention, and governor rejection rate.
"""

from __future__ import annotations

import logging
from collections import defaultdict
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    pass

from .models import Policy, TriggerType

logger = logging.getLogger(__name__)


def _extract_file_patterns(policy: Policy) -> frozenset[str]:
    """Extract file-path patterns from a policy's EVENT triggers."""
    patterns: set[str] = set()
    for trigger in policy.triggers:
        if trigger.type == TriggerType.EVENT and trigger.pattern:
            patterns.add(trigger.pattern)
    return frozenset(patterns)


def _patterns_overlap(a: frozenset[str], b: frozenset[str]) -> bool:
    """Return True when two sets of file patterns share at least one common entry."""
    if not a or not b:
        return False
    return bool(a & b)


class MultiPolicyOptimizer:
    """Optimize scheduling of multiple concurrent policies.

    The optimizer solves three objectives simultaneously:
    1. **Makespan** – minimise total wall-clock time by maximising parallelism.
    2. **Resource contention** – avoid running policies whose EVENT triggers
       reference overlapping file-path patterns at the same time.
    3. **Governor rejection rate** – policies sharing the same *capability*
       are placed in separate batches to reduce the chance that the governor
       rejects two in the same evaluation window.

    All three objectives are addressed by a *greedy graph-colouring* strategy:
    build a conflict graph and colour it greedily so that no two conflicting
    policies share a colour (= parallel batch).
    """

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def build_conflict_graph(self, policies: list[Policy]) -> dict[str, set[str]]:
        """Return adjacency mapping: ``policy.name → {conflicting policy names}``.

        Two policies are considered conflicting when **any** of the following
        hold:

        * They reference the same ``capability`` (same executor, shared state).
        * Their EVENT trigger patterns overlap (same file paths).
        """
        graph: dict[str, set[str]] = {p.name: set() for p in policies}

        for i, pa in enumerate(policies):
            for pb in policies[i + 1 :]:
                if self._are_conflicting(pa, pb):
                    graph[pa.name].add(pb.name)
                    graph[pb.name].add(pa.name)

        return graph

    def compute_optimal_schedule(
        self, policies: list[Policy]
    ) -> list[list[Policy]]:
        """Return batches of policies that can safely run in parallel.

        Uses a greedy graph-colouring algorithm: iterate over policies in
        descending degree order (most-constrained first) and assign each
        to the lowest-numbered colour whose existing members do not conflict.

        Returns
        -------
        list[list[Policy]]
            Ordered list of batches.  Policies in the same batch have no
            mutual conflicts and can execute concurrently.
        """
        if not policies:
            return []

        conflict_graph = self.build_conflict_graph(policies)

        # Sort by descending degree (most conflicted first) then by name
        # for determinism.
        sorted_policies = sorted(
            policies,
            key=lambda p: (-len(conflict_graph[p.name]), p.name),
        )

        # colour_map: policy.name → colour index (batch index)
        colour_map: dict[str, int] = {}

        for policy in sorted_policies:
            # Colours used by immediate neighbours
            neighbour_colours = {
                colour_map[n]
                for n in conflict_graph[policy.name]
                if n in colour_map
            }
            # Assign the smallest colour not used by any neighbour
            colour = 0
            while colour in neighbour_colours:
                colour += 1
            colour_map[policy.name] = colour

        # Group policies by colour
        colour_to_policies: dict[int, list[Policy]] = defaultdict(list)
        for policy in policies:
            colour_to_policies[colour_map[policy.name]].append(policy)

        # Return batches ordered by colour index
        return [
            colour_to_policies[c]
            for c in sorted(colour_to_policies)
        ]

    def score_schedule(self, schedule: list[list[Policy]]) -> dict[str, float]:
        """Score a schedule along three dimensions.

        Returns
        -------
        dict with keys:

        * ``makespan`` – number of sequential batches (lower is better).
        * ``conflict_score`` – fraction of intra-batch pairs that conflict
          (0.0 = perfect, 1.0 = all pairs conflict).
        * ``parallelism`` – average batch size relative to the maximum
          achievable (1.0 = all policies in one batch, close to 0 = serial).
        """
        if not schedule:
            return {"makespan": 0, "conflict_score": 0.0, "parallelism": 0.0}

        makespan = float(len(schedule))

        # Conflict score: check intra-batch conflicts
        total_pairs = 0
        conflicting_pairs = 0
        for batch in schedule:
            for i, pa in enumerate(batch):
                for pb in batch[i + 1 :]:
                    total_pairs += 1
                    if self._are_conflicting(pa, pb):
                        conflicting_pairs += 1

        conflict_score = conflicting_pairs / total_pairs if total_pairs else 0.0

        # Parallelism: mean batch size / total policy count
        total_policies = sum(len(b) for b in schedule)
        max_batch = max(len(b) for b in schedule) if schedule else 1
        parallelism = max_batch / total_policies if total_policies else 0.0

        return {
            "makespan": makespan,
            "conflict_score": conflict_score,
            "parallelism": parallelism,
        }

    def recommend_merge_candidates(
        self, policies: list[Policy]
    ) -> list[tuple[Policy, Policy]]:
        """Find policy pairs that are strong candidates for merging.

        A pair is recommended when both policies:
        * Share the same ``capability`` (same executor).
        * Have identical trigger types.
        * Share at least one overlapping file pattern **or** have no
          file patterns at all (pure pulse/manual policies with the same
          capability are prime candidates).

        Returns
        -------
        list[tuple[Policy, Policy]]
            Unique, unordered pairs.  Each pair appears only once.
        """
        candidates: list[tuple[Policy, Policy]] = []
        for i, pa in enumerate(policies):
            for pb in policies[i + 1 :]:
                if self._is_merge_candidate(pa, pb):
                    candidates.append((pa, pb))
        return candidates

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _are_conflicting(self, pa: Policy, pb: Policy) -> bool:
        """Return True when *pa* and *pb* should not run concurrently."""
        # Same capability → shared executor / resource
        if pa.capability == pb.capability:
            return True

        # Overlapping EVENT trigger file patterns
        if _patterns_overlap(
            _extract_file_patterns(pa),
            _extract_file_patterns(pb),
        ):
            return True

        return False

    def _is_merge_candidate(self, pa: Policy, pb: Policy) -> bool:
        """Return True when *pa* and *pb* could be merged into one policy."""
        if pa.capability != pb.capability:
            return False

        trigger_types_a = {t.type for t in pa.triggers}
        trigger_types_b = {t.type for t in pb.triggers}
        if trigger_types_a != trigger_types_b:
            return False

        patterns_a = _extract_file_patterns(pa)
        patterns_b = _extract_file_patterns(pb)

        # Both have no file patterns (pulse/manual) → same scope
        if not patterns_a and not patterns_b:
            return True

        # Both have overlapping file patterns
        if _patterns_overlap(patterns_a, patterns_b):
            return True

        return False
