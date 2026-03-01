"""
Tests for MultiPolicyOptimizer — Pareto-optimal policy scheduling.
"""

from __future__ import annotations

from datetime import timedelta

from age.models import (
    Actions,
    Constraints,
    Layer,
    Policy,
    Priority,
    ResourceLimits,
    Trigger,
    TriggerType,
)
from age.multi_policy_optimizer import MultiPolicyOptimizer

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_policy(
    name: str,
    capability: str = "cap_a",
    trigger_type: TriggerType = TriggerType.PULSE,
    trigger_pattern: str | None = None,
    layer: Layer = Layer.L4,
) -> Policy:
    """Build a minimal Policy for tests."""
    if trigger_pattern is not None:
        trigger = Trigger(type=TriggerType.EVENT, pattern=trigger_pattern)
    else:
        trigger = Trigger(type=trigger_type, interval=3)

    return Policy(
        name=name,
        description="Test policy",
        layer=layer,
        capability=capability,
        triggers=[trigger],
        constraints=Constraints(
            max_duration=timedelta(seconds=300),
            priority=Priority.MEDIUM,
            resource_limits=ResourceLimits(cpu_percent=1, memory_mb=10),
        ),
        actions=Actions(),
    )


# ---------------------------------------------------------------------------
# Tests: build_conflict_graph
# ---------------------------------------------------------------------------


class TestBuildConflictGraph:
    def test_same_capability_creates_conflict(self):
        """Two policies sharing the same capability should conflict."""
        optimizer = MultiPolicyOptimizer()
        pa = _make_policy("policy-a", capability="cap_x")
        pb = _make_policy("policy-b", capability="cap_x")
        graph = optimizer.build_conflict_graph([pa, pb])

        assert "policy-b" in graph["policy-a"]
        assert "policy-a" in graph["policy-b"]

    def test_different_capabilities_no_conflict(self):
        """Policies with distinct capabilities and no overlapping patterns should not conflict."""
        optimizer = MultiPolicyOptimizer()
        pa = _make_policy("policy-a", capability="cap_x")
        pb = _make_policy("policy-b", capability="cap_y")
        graph = optimizer.build_conflict_graph([pa, pb])

        assert "policy-b" not in graph["policy-a"]
        assert "policy-a" not in graph["policy-b"]

    def test_overlapping_file_patterns_creates_conflict(self):
        """Policies with overlapping EVENT patterns should conflict."""
        optimizer = MultiPolicyOptimizer()
        pa = _make_policy("policy-a", capability="cap_x", trigger_pattern="docs/*.md")
        pb = _make_policy("policy-b", capability="cap_y", trigger_pattern="docs/*.md")
        graph = optimizer.build_conflict_graph([pa, pb])

        assert "policy-b" in graph["policy-a"]

    def test_empty_list_returns_empty_graph(self):
        optimizer = MultiPolicyOptimizer()
        graph = optimizer.build_conflict_graph([])
        assert graph == {}

    def test_single_policy_has_no_conflicts(self):
        optimizer = MultiPolicyOptimizer()
        pa = _make_policy("only-policy")
        graph = optimizer.build_conflict_graph([pa])
        assert graph["only-policy"] == set()

    def test_graph_is_symmetric(self):
        """Conflict relationship must be undirected (symmetric)."""
        optimizer = MultiPolicyOptimizer()
        policies = [
            _make_policy("p1", capability="shared"),
            _make_policy("p2", capability="shared"),
            _make_policy("p3", capability="other"),
        ]
        graph = optimizer.build_conflict_graph(policies)
        for node, neighbours in graph.items():
            for n in neighbours:
                assert node in graph[n], f"{node} conflicts with {n} but not vice-versa"


# ---------------------------------------------------------------------------
# Tests: compute_optimal_schedule
# ---------------------------------------------------------------------------


class TestComputeOptimalSchedule:
    def test_empty_returns_empty(self):
        optimizer = MultiPolicyOptimizer()
        schedule = optimizer.compute_optimal_schedule([])
        assert schedule == []

    def test_non_conflicting_policies_in_one_batch(self):
        """Policies with distinct capabilities can all be batched together."""
        optimizer = MultiPolicyOptimizer()
        policies = [
            _make_policy("p1", capability="cap_a"),
            _make_policy("p2", capability="cap_b"),
            _make_policy("p3", capability="cap_c"),
        ]
        schedule = optimizer.compute_optimal_schedule(policies)
        assert len(schedule) == 1
        assert len(schedule[0]) == 3

    def test_conflicting_policies_in_separate_batches(self):
        """Conflicting policies must land in different batches."""
        optimizer = MultiPolicyOptimizer()
        pa = _make_policy("p-a", capability="shared_cap")
        pb = _make_policy("p-b", capability="shared_cap")
        schedule = optimizer.compute_optimal_schedule([pa, pb])

        # Each policy in its own batch
        assert len(schedule) == 2
        for batch in schedule:
            assert len(batch) == 1

    def test_schedule_contains_all_policies(self):
        """Every input policy must appear in exactly one batch."""
        optimizer = MultiPolicyOptimizer()
        policies = [_make_policy(f"p{i}", capability=f"cap_{i % 3}") for i in range(9)]
        schedule = optimizer.compute_optimal_schedule(policies)
        scheduled_names = {p.name for batch in schedule for p in batch}
        assert scheduled_names == {p.name for p in policies}

    def test_schedule_minimises_batches_for_clique(self):
        """A complete conflict graph (clique) requires N batches for N policies."""
        optimizer = MultiPolicyOptimizer()
        # All share the same capability → clique
        policies = [_make_policy(f"p{i}", capability="same") for i in range(4)]
        schedule = optimizer.compute_optimal_schedule(policies)
        assert len(schedule) == 4

    def test_mixed_conflict_schedule_is_valid(self):
        """No batch should contain two mutually conflicting policies."""
        optimizer = MultiPolicyOptimizer()
        policies = [
            _make_policy("a", capability="cap_1"),
            _make_policy("b", capability="cap_1"),
            _make_policy("c", capability="cap_2"),
            _make_policy("d", capability="cap_2"),
            _make_policy("e", capability="cap_3"),
        ]
        schedule = optimizer.compute_optimal_schedule(policies)
        conflict_graph = optimizer.build_conflict_graph(policies)
        for batch in schedule:
            names = [p.name for p in batch]
            for i, pa in enumerate(batch):
                for pb in batch[i + 1:]:
                    assert pb.name not in conflict_graph[pa.name], (
                        f"Conflicting policies {pa.name} and {pb.name} "
                        f"are in the same batch: {names}"
                    )


# ---------------------------------------------------------------------------
# Tests: score_schedule
# ---------------------------------------------------------------------------


class TestScoreSchedule:
    def test_empty_schedule_returns_zeros(self):
        optimizer = MultiPolicyOptimizer()
        score = optimizer.score_schedule([])
        assert score["makespan"] == 0
        assert score["conflict_score"] == 0.0
        assert score["parallelism"] == 0.0

    def test_makespan_equals_batch_count(self):
        optimizer = MultiPolicyOptimizer()
        p1 = _make_policy("p1", capability="shared")
        p2 = _make_policy("p2", capability="shared")
        schedule = [[p1], [p2]]
        score = optimizer.score_schedule(schedule)
        assert score["makespan"] == 2

    def test_perfect_schedule_has_zero_conflict_score(self):
        optimizer = MultiPolicyOptimizer()
        p1 = _make_policy("p1", capability="cap_a")
        p2 = _make_policy("p2", capability="cap_b")
        schedule = [[p1, p2]]
        score = optimizer.score_schedule(schedule)
        assert score["conflict_score"] == 0.0

    def test_parallelism_is_one_when_single_batch(self):
        optimizer = MultiPolicyOptimizer()
        policies = [_make_policy(f"p{i}", capability=f"c{i}") for i in range(4)]
        score = optimizer.score_schedule([policies])
        assert score["parallelism"] == 1.0


# ---------------------------------------------------------------------------
# Tests: recommend_merge_candidates
# ---------------------------------------------------------------------------


class TestRecommendMergeCandidates:
    def test_same_capability_same_trigger_type_no_pattern_are_candidates(self):
        optimizer = MultiPolicyOptimizer()
        pa = _make_policy("p-a", capability="cap_x", trigger_type=TriggerType.PULSE)
        pb = _make_policy("p-b", capability="cap_x", trigger_type=TriggerType.PULSE)
        candidates = optimizer.recommend_merge_candidates([pa, pb])
        assert len(candidates) == 1
        pair = candidates[0]
        names = {pair[0].name, pair[1].name}
        assert names == {"p-a", "p-b"}

    def test_different_capability_not_candidate(self):
        optimizer = MultiPolicyOptimizer()
        pa = _make_policy("p-a", capability="cap_x")
        pb = _make_policy("p-b", capability="cap_y")
        candidates = optimizer.recommend_merge_candidates([pa, pb])
        assert len(candidates) == 0

    def test_overlapping_file_patterns_same_capability_is_candidate(self):
        optimizer = MultiPolicyOptimizer()
        pa = _make_policy("p-a", capability="cap_x", trigger_pattern="src/*.py")
        pb = _make_policy("p-b", capability="cap_x", trigger_pattern="src/*.py")
        candidates = optimizer.recommend_merge_candidates([pa, pb])
        assert len(candidates) == 1

    def test_no_duplicates_in_candidates(self):
        """Each pair should appear at most once."""
        optimizer = MultiPolicyOptimizer()
        policies = [_make_policy(f"p{i}", capability="shared") for i in range(5)]
        candidates = optimizer.recommend_merge_candidates(policies)
        pair_sets = [frozenset({a.name, b.name}) for a, b in candidates]
        assert len(pair_sets) == len(set(pair_sets))
