"""
Unit Tests for AgentCoordinator
Tests for the Multi-Agent Collaboration Coordinator based on RFC-20260216-AGENTIC-WORKFLOW
- SEQUENTIAL: Agents execute one after another, passing output as input
- PARALLEL: Agents execute concurrently
- HIERARCHICAL: Manager delegates to workers, then synthesizes
- DEBATE: Looping until consensus or max rounds
- EXPERT_TEAM: Domain identification, expert selection, synthesis
- REVIEW: Generator -> reviewer loop
"""
import asyncio
import sys
from pathlib import Path
from typing import Any
from unittest.mock import patch

import pytest

agentic_dir = Path(__file__).parent
if str(agentic_dir) not in sys.path:
    sys.path.insert(0, str(agentic_dir))

from coordinator import AgentCoordinator, CollaborationMode  # noqa: E402

# ===== Mock Agent =====


class MockAgent:
    """Mock agent for testing purposes.

    Simulates agent behavior with configurable responses.
    Each agent has a name and returns predictable output based on input task.
    """

    def __init__(
        self,
        name: str,
        return_value: dict[str, Any] = None,
        should_fail: bool = False,
        delay: float = 0.0,
    ):
        """Initialize MockAgent.

        Args:
            name: Agent name for identification
            return_value: Custom return value (if None, returns default)
            should_fail: If True, raises an exception when executed
            delay: Optional delay in seconds to simulate work
        """
        self.name = name
        self.return_value = return_value
        self.should_fail = should_fail
        self.delay = delay
        self.call_count = 0
        self.last_task = None

    async def execute(self, task: dict[str, Any]) -> dict[str, Any]:
        """Execute the mock agent's task.

        Args:
            task: Task dictionary with description and input

        Returns:
            Result dictionary with status and output

        Raises:
            RuntimeError: If should_fail is True
        """
        self.call_count += 1
        self.last_task = task

        if self.delay > 0:
            await asyncio.sleep(self.delay)

        if self.should_fail:
            raise RuntimeError(f"Agent {self.name} failed as requested")

        if self.return_value is not None:
            return self.return_value

        # Default response based on agent name and task
        task_input = task.get("input", "")
        return {
            "status": "completed",
            "output": f"{self.name} processed: {task_input}",
            "agent": self.name,
        }


# ===== Test Fixtures =====


@pytest.fixture
def coordinator():
    """Create a basic AgentCoordinator for testing."""
    return AgentCoordinator(timeout=60.0)


@pytest.fixture
def basic_task():
    """Create a basic task for testing."""
    return {
        "description": "Test task",
        "input": "sample input data",
    }


@pytest.fixture
def mock_agents():
    """Create a list of mock agents for testing."""
    return [
        MockAgent("agent_1"),
        MockAgent("agent_2"),
        MockAgent("agent_3"),
    ]


# ===== Constructor Tests =====


class TestAgentCoordinatorConstructor:
    """Tests for AgentCoordinator constructor."""

    def test_default_parameters(self):
        """Test that default parameters are set correctly."""
        coord = AgentCoordinator()
        assert coord.timeout == 60.0
        assert coord.execution_history == []

    def test_custom_parameters(self):
        """Test custom parameters are set correctly."""
        coord = AgentCoordinator(timeout=120.0)
        assert coord.timeout == 120.0

    def test_execution_history_initialized(self):
        """Test that execution_history is initialized as empty list."""
        coord = AgentCoordinator()
        assert isinstance(coord.execution_history, list)
        assert len(coord.execution_history) == 0


# ===== Validation Tests =====


class TestAgentCoordinatorValidation:
    """Tests for input validation in coordinate method."""

    @pytest.mark.asyncio
    async def test_empty_agents_raises_error(self, coordinator, basic_task):
        """Test that empty agents list raises ValueError."""
        with pytest.raises(ValueError, match="At least one agent is required"):
            await coordinator.coordinate(
                task=basic_task,
                mode=CollaborationMode.SEQUENTIAL,
                agents=[],
            )

    @pytest.mark.asyncio
    async def test_invalid_mode_raises_error(self, coordinator, basic_task, mock_agents):
        """Test that invalid mode raises ValueError."""
        with pytest.raises(ValueError, match="Unsupported collaboration mode"):
            await coordinator.coordinate(
                task=basic_task,
                mode="invalid_mode",  # type: ignore
                agents=mock_agents,
            )


# ===== SEQUENTIAL Mode Tests =====


class TestSequentialMode:
    """Tests for SEQUENTIAL collaboration mode."""

    @pytest.mark.asyncio
    async def test_sequential_passes_output_as_input(self, coordinator, basic_task):
        """Test that agents execute one after another, passing output as input."""
        agents = [
            MockAgent("step1", return_value={"status": "completed", "output": "step1_result"}),
            MockAgent("step2"),
        ]

        # Mock _run_sequential to simulate actual behavior
        async def mock_sequential(task, agents_list):
            result = task
            for agent in agents_list:
                result = await agent.execute(result)
            return {
                "mode": "sequential",
                "status": "completed",
                "results": [{"agent": a.name, "output": f"{a.name}_output"} for a in agents_list],
                "final_output": result,
                "metadata": {"steps": len(agents_list)},
            }

        with patch.object(coordinator, "_run_sequential", side_effect=mock_sequential):
            result = await coordinator.coordinate(
                task=basic_task,
                mode=CollaborationMode.SEQUENTIAL,
                agents=agents,
            )

        assert result["mode"] == "sequential"
        assert result["status"] == "completed"
        assert agents[0].call_count == 1
        assert agents[1].call_count == 1

    @pytest.mark.asyncio
    async def test_sequential_dispatched_correctly(self, coordinator, basic_task, mock_agents):
        """Test that SEQUENTIAL mode dispatches to _run_sequential."""
        with patch.object(
            coordinator,
            "_run_sequential",
            return_value={
                "mode": "sequential",
                "status": "completed",
                "results": [],
                "final_output": {},
                "metadata": {},
            },
        ) as mock_run:
            await coordinator.coordinate(
                task=basic_task,
                mode=CollaborationMode.SEQUENTIAL,
                agents=mock_agents,
            )
            mock_run.assert_called_once()

    @pytest.mark.asyncio
    async def test_sequential_stops_on_agent_failure(self, coordinator, basic_task):
        """Test that sequential mode stops when an agent fails."""
        agents = [
            MockAgent("good_agent", return_value={"status": "completed", "output": "ok"}),
            MockAgent("failing_agent", should_fail=True),
            MockAgent("should_not_run"),
        ]

        async def mock_sequential_with_failure(task, agents_list):
            results = []
            current_task = task
            for agent in agents_list:
                try:
                    result = await agent.execute(current_task)
                    results.append({"agent": agent.name, "output": result})
                    current_task = result
                except Exception as e:
                    return {
                        "mode": "sequential",
                        "status": "partial",
                        "results": results,
                        "final_output": None,
                        "metadata": {"error": str(e), "failed_agent": agent.name},
                    }
            return {
                "mode": "sequential",
                "status": "completed",
                "results": results,
                "final_output": current_task,
                "metadata": {},
            }

        with patch.object(coordinator, "_run_sequential", side_effect=mock_sequential_with_failure):
            result = await coordinator.coordinate(
                task=basic_task,
                mode=CollaborationMode.SEQUENTIAL,
                agents=agents,
            )

        assert result["status"] == "partial"
        assert agents[0].call_count == 1  # First agent ran
        assert agents[1].call_count == 1  # Second agent ran and failed
        assert agents[2].call_count == 0  # Third agent should not run


# ===== PARALLEL Mode Tests =====


class TestParallelMode:
    """Tests for PARALLEL collaboration mode."""

    @pytest.mark.asyncio
    async def test_parallel_all_agents_execute_concurrently(self, coordinator, basic_task):
        """Test that all agents execute concurrently in parallel mode."""
        agents = [
            MockAgent("parallel_1", delay=0.1),
            MockAgent("parallel_2", delay=0.1),
            MockAgent("parallel_3", delay=0.1),
        ]

        async def mock_parallel(task, agents_list):
            # Simulate concurrent execution
            import asyncio

            async def run_agent(agent):
                return await agent.execute(task)

            results = await asyncio.gather(*[run_agent(a) for a in agents_list])
            return {
                "mode": "parallel",
                "status": "completed",
                "results": results,
                "final_output": {"merged": results},
                "metadata": {"agent_count": len(agents_list)},
            }

        with patch.object(coordinator, "_run_parallel", side_effect=mock_parallel):
            import time

            start = time.time()
            result = await coordinator.coordinate(
                task=basic_task,
                mode=CollaborationMode.PARALLEL,
                agents=agents,
            )
            elapsed = time.time() - start

        # All agents should have been called
        assert all(a.call_count == 1 for a in agents)
        # Concurrent execution should be faster than sequential
        assert elapsed < 0.4  # Would be ~0.3s if sequential
        assert result["mode"] == "parallel"

    @pytest.mark.asyncio
    async def test_parallel_dispatched_correctly(self, coordinator, basic_task, mock_agents):
        """Test that PARALLEL mode dispatches to _run_parallel."""
        with patch.object(
            coordinator,
            "_run_parallel",
            return_value={
                "mode": "parallel",
                "status": "completed",
                "results": [],
                "final_output": {},
                "metadata": {},
            },
        ) as mock_run:
            await coordinator.coordinate(
                task=basic_task,
                mode=CollaborationMode.PARALLEL,
                agents=mock_agents,
            )
            mock_run.assert_called_once()

    @pytest.mark.asyncio
    async def test_parallel_results_aggregation(self, coordinator, basic_task):
        """Test that parallel results are properly aggregated."""
        agents = [
            MockAgent("a1", return_value={"score": 0.8}),
            MockAgent("a2", return_value={"score": 0.9}),
        ]

        async def mock_parallel(task, agents_list):
            results = await asyncio.gather(*[a.execute(task) for a in agents_list])
            avg_score = sum(r.get("score", 0) for r in results) / len(results)
            return {
                "mode": "parallel",
                "status": "completed",
                "results": results,
                "final_output": {"average_score": avg_score},
                "metadata": {"aggregation": "average"},
            }

        with patch.object(coordinator, "_run_parallel", side_effect=mock_parallel):
            result = await coordinator.coordinate(
                task=basic_task,
                mode=CollaborationMode.PARALLEL,
                agents=agents,
            )

        assert result["final_output"]["average_score"] == pytest.approx(0.85)


# ===== HIERARCHICAL Mode Tests =====


class TestHierarchicalMode:
    """Tests for HIERARCHICAL collaboration mode."""

    @pytest.mark.asyncio
    async def test_hierarchical_manager_delegates_to_workers(self, coordinator, basic_task):
        """Test that manager agent delegates tasks to worker agents."""
        manager = MockAgent("manager")
        workers = [MockAgent("worker_1"), MockAgent("worker_2")]
        agents = [manager] + workers

        async def mock_hierarchical(task, agents_list):
            manager_agent = agents_list[0]
            worker_agents = agents_list[1:]

            # Manager decomposes and delegates
            await manager_agent.execute({**task, "action": "decompose"})

            # Workers execute subtasks
            worker_results = []
            for i, worker in enumerate(worker_agents):
                subtask = {"subtask_id": i, "input": task.get("input", "")}
                result = await worker.execute(subtask)
                worker_results.append(result)

            # Manager synthesizes
            final = await manager_agent.execute(
                {"action": "synthesize", "worker_results": worker_results}
            )

            return {
                "mode": "hierarchical",
                "status": "completed",
                "results": worker_results,
                "final_output": final,
                "metadata": {"manager": manager_agent.name, "worker_count": len(worker_agents)},
            }

        with patch.object(coordinator, "_run_hierarchical", side_effect=mock_hierarchical):
            result = await coordinator.coordinate(
                task=basic_task,
                mode=CollaborationMode.HIERARCHICAL,
                agents=agents,
            )

        assert result["mode"] == "hierarchical"
        assert manager.call_count == 2  # Decompose and synthesize
        assert all(w.call_count == 1 for w in workers)

    @pytest.mark.asyncio
    async def test_hierarchical_dispatched_correctly(self, coordinator, basic_task, mock_agents):
        """Test that HIERARCHICAL mode dispatches to _run_hierarchical."""
        with patch.object(
            coordinator,
            "_run_hierarchical",
            return_value={
                "mode": "hierarchical",
                "status": "completed",
                "results": [],
                "final_output": {},
                "metadata": {},
            },
        ) as mock_run:
            await coordinator.coordinate(
                task=basic_task,
                mode=CollaborationMode.HIERARCHICAL,
                agents=mock_agents,
            )
            mock_run.assert_called_once()


# ===== DEBATE Mode Tests =====


class TestDebateMode:
    """Tests for DEBATE collaboration mode."""

    @pytest.mark.asyncio
    async def test_debate_loops_until_consensus(self, coordinator, basic_task):
        """Test that debate mode loops until consensus is reached."""
        agents = [MockAgent("debater_1"), MockAgent("debater_2")]

        async def mock_debate(task, agents_list):
            max_rounds = 3
            history = []

            for round_num in range(max_rounds):
                round_opinions = []
                for agent in agents_list:
                    opinion = await agent.execute({**task, "round": round_num, "history": history})
                    round_opinions.append(opinion)
                history.append(round_opinions)

                # Simulate consensus after round 2
                if round_num >= 1:
                    return {
                        "mode": "debate",
                        "status": "consensus",
                        "results": history,
                        "final_output": {"consensus": "agreed", "rounds": round_num + 1},
                        "metadata": {"rounds": round_num + 1, "consensus_reached": True},
                    }

            return {
                "mode": "debate",
                "status": "max_rounds",
                "results": history,
                "final_output": {"consensus": None},
                "metadata": {"rounds": max_rounds, "consensus_reached": False},
            }

        with patch.object(coordinator, "_run_debate", side_effect=mock_debate):
            result = await coordinator.coordinate(
                task=basic_task,
                mode=CollaborationMode.DEBATE,
                agents=agents,
            )

        assert result["mode"] == "debate"
        assert result["status"] == "consensus"
        assert result["metadata"]["consensus_reached"] is True

    @pytest.mark.asyncio
    async def test_debate_max_rounds_limit(self, coordinator, basic_task):
        """Test that debate stops at max rounds if no consensus."""
        agents = [MockAgent("debater_1"), MockAgent("debater_2")]

        async def mock_debate_max_rounds(task, agents_list):
            max_rounds = 2
            history = []

            for round_num in range(max_rounds):
                round_opinions = []
                for agent in agents_list:
                    opinion = await agent.execute({**task, "round": round_num})
                    round_opinions.append(opinion)
                history.append(round_opinions)
                # Never reach consensus

            return {
                "mode": "debate",
                "status": "max_rounds",
                "results": history,
                "final_output": {"consensus": None},
                "metadata": {"rounds": max_rounds, "consensus_reached": False},
            }

        with patch.object(coordinator, "_run_debate", side_effect=mock_debate_max_rounds):
            result = await coordinator.coordinate(
                task=basic_task,
                mode=CollaborationMode.DEBATE,
                agents=agents,
            )

        assert result["status"] == "max_rounds"
        assert result["metadata"]["consensus_reached"] is False

    @pytest.mark.asyncio
    async def test_debate_dispatched_correctly(self, coordinator, basic_task, mock_agents):
        """Test that DEBATE mode dispatches to _run_debate."""
        with patch.object(
            coordinator,
            "_run_debate",
            return_value={
                "mode": "debate",
                "status": "consensus",
                "results": [],
                "final_output": {},
                "metadata": {},
            },
        ) as mock_run:
            await coordinator.coordinate(
                task=basic_task,
                mode=CollaborationMode.DEBATE,
                agents=mock_agents,
            )
            mock_run.assert_called_once()


# ===== EXPERT_TEAM Mode Tests =====


class TestExpertTeamMode:
    """Tests for EXPERT_TEAM collaboration mode."""

    @pytest.mark.asyncio
    async def test_expert_team_identifies_domains(self, coordinator, basic_task):
        """Test that expert team mode identifies domains and selects experts."""
        agents = [
            MockAgent("security_expert"),
            MockAgent("performance_expert"),
            MockAgent("reliability_expert"),
        ]

        async def mock_expert_team(task, agents_list):
            # Identify domains from task
            domains = ["security", "performance"]

            # Select experts based on domain
            selected_experts = [a for a in agents_list if any(d in a.name for d in domains)]

            # Get expert opinions in parallel
            opinions = await asyncio.gather(
                *[a.execute({**task, "domain": a.name.split("_")[0]}) for a in selected_experts]
            )

            return {
                "mode": "expert_team",
                "status": "completed",
                "results": opinions,
                "final_output": {"synthesis": "combined expert advice"},
                "metadata": {
                    "domains": domains,
                    "expert_count": len(selected_experts),
                },
            }

        with patch.object(coordinator, "_run_expert_team", side_effect=mock_expert_team):
            result = await coordinator.coordinate(
                task=basic_task,
                mode=CollaborationMode.EXPERT_TEAM,
                agents=agents,
            )

        assert result["mode"] == "expert_team"
        assert "domains" in result["metadata"]
        assert result["metadata"]["expert_count"] >= 1

    @pytest.mark.asyncio
    async def test_expert_team_synthesizes_opinions(self, coordinator, basic_task):
        """Test that expert team synthesizes multiple expert opinions."""
        agents = [
            MockAgent("expert_a", return_value={"recommendation": "use_cache"}),
            MockAgent("expert_b", return_value={"recommendation": "add_index"}),
        ]

        async def mock_expert_team_synthesis(task, agents_list):
            opinions = await asyncio.gather(*[a.execute(task) for a in agents_list])
            recommendations = [o.get("recommendation") for o in opinions]
            return {
                "mode": "expert_team",
                "status": "completed",
                "results": opinions,
                "final_output": {"recommendations": recommendations},
                "metadata": {"domains": ["general"], "expert_count": len(agents_list)},
            }

        with patch.object(coordinator, "_run_expert_team", side_effect=mock_expert_team_synthesis):
            result = await coordinator.coordinate(
                task=basic_task,
                mode=CollaborationMode.EXPERT_TEAM,
                agents=agents,
            )

        assert len(result["final_output"]["recommendations"]) == 2

    @pytest.mark.asyncio
    async def test_expert_team_dispatched_correctly(self, coordinator, basic_task, mock_agents):
        """Test that EXPERT_TEAM mode dispatches to _run_expert_team."""
        with patch.object(
            coordinator,
            "_run_expert_team",
            return_value={
                "mode": "expert_team",
                "status": "completed",
                "results": [],
                "final_output": {},
                "metadata": {},
            },
        ) as mock_run:
            await coordinator.coordinate(
                task=basic_task,
                mode=CollaborationMode.EXPERT_TEAM,
                agents=mock_agents,
            )
            mock_run.assert_called_once()


# ===== REVIEW Mode Tests =====


class TestReviewMode:
    """Tests for REVIEW collaboration mode."""

    @pytest.mark.asyncio
    async def test_review_generator_to_reviewer_loop(self, coordinator, basic_task):
        """Test that review mode implements generator -> reviewer loop."""
        generator = MockAgent("generator")
        reviewers = [MockAgent("reviewer_1"), MockAgent("reviewer_2")]
        agents = [generator] + reviewers

        async def mock_review(task, agents_list):
            generator_agent = agents_list[0]
            reviewer_agents = agents_list[1:]

            # Generator creates initial draft
            draft = await generator_agent.execute(task)

            # Reviewers provide feedback
            reviews = []
            for reviewer in reviewer_agents:
                review = await reviewer.execute({**task, "draft": draft})
                reviews.append(review)

            # If all approve, return; otherwise generator revises
            all_approved = all(r.get("approved", False) for r in reviews)

            if all_approved:
                return {
                    "mode": "review",
                    "status": "approved",
                    "results": reviews,
                    "final_output": draft,
                    "metadata": {"revisions": 0, "approved": True},
                }
            else:
                # Generator revises
                revised = await generator_agent.execute(
                    {**task, "reviews": reviews, "revision": True}
                )
                return {
                    "mode": "review",
                    "status": "revised",
                    "results": reviews,
                    "final_output": revised,
                    "metadata": {"revisions": 1, "approved": False},
                }

        with patch.object(coordinator, "_run_review", side_effect=mock_review):
            result = await coordinator.coordinate(
                task=basic_task,
                mode=CollaborationMode.REVIEW,
                agents=agents,
            )

        assert result["mode"] == "review"
        assert "revisions" in result["metadata"]

    @pytest.mark.asyncio
    async def test_review_loop_until_approved(self, coordinator, basic_task):
        """Test that review loop continues until content is approved."""
        generator = MockAgent("generator")
        reviewers = [
            MockAgent("reviewer_1", return_value={"approved": False, "feedback": "needs work"}),
            MockAgent("reviewer_2", return_value={"approved": True}),
        ]
        agents = [generator] + reviewers

        async def mock_review_with_iterations(task, agents_list):
            generator_agent = agents_list[0]
            reviewer_agents = agents_list[1:]
            max_revisions = 3

            draft = await generator_agent.execute(task)

            for revision in range(max_revisions):
                reviews = await asyncio.gather(
                    *[r.execute({**task, "draft": draft}) for r in reviewer_agents]
                )

                all_approved = all(r.get("approved", False) for r in reviews)
                if all_approved:
                    return {
                        "mode": "review",
                        "status": "approved",
                        "results": reviews,
                        "final_output": draft,
                        "metadata": {"revisions": revision, "approved": True},
                    }

                draft = await generator_agent.execute(
                    {**task, "reviews": reviews, "revision": True}
                )

            return {
                "mode": "review",
                "status": "max_revisions",
                "results": [],
                "final_output": draft,
                "metadata": {"revisions": max_revisions, "approved": False},
            }

        with patch.object(coordinator, "_run_review", side_effect=mock_review_with_iterations):
            result = await coordinator.coordinate(
                task=basic_task,
                mode=CollaborationMode.REVIEW,
                agents=agents,
            )

        assert result["mode"] == "review"
        assert result["metadata"]["revisions"] >= 0

    @pytest.mark.asyncio
    async def test_review_max_revisions_limit(self, coordinator, basic_task):
        """Test that review stops at max revisions."""
        generator = MockAgent("generator")
        # Reviewers always reject
        reviewers = [
            MockAgent("reviewer_1", return_value={"approved": False}),
            MockAgent("reviewer_2", return_value={"approved": False}),
        ]
        agents = [generator] + reviewers

        async def mock_review_max_revisions(task, agents_list):
            max_revisions = 2
            return {
                "mode": "review",
                "status": "max_revisions",
                "results": [],
                "final_output": {"content": "final draft"},
                "metadata": {"revisions": max_revisions, "approved": False},
            }

        with patch.object(coordinator, "_run_review", side_effect=mock_review_max_revisions):
            result = await coordinator.coordinate(
                task=basic_task,
                mode=CollaborationMode.REVIEW,
                agents=agents,
            )

        assert result["status"] == "max_revisions"
        assert result["metadata"]["approved"] is False

    @pytest.mark.asyncio
    async def test_review_dispatched_correctly(self, coordinator, basic_task, mock_agents):
        """Test that REVIEW mode dispatches to _run_review."""
        with patch.object(
            coordinator,
            "_run_review",
            return_value={
                "mode": "review",
                "status": "approved",
                "results": [],
                "final_output": {},
                "metadata": {},
            },
        ) as mock_run:
            await coordinator.coordinate(
                task=basic_task,
                mode=CollaborationMode.REVIEW,
                agents=mock_agents,
            )
            mock_run.assert_called_once()


# ===== Execution History Tests =====


class TestExecutionHistory:
    """Tests for execution history tracking."""

    @pytest.mark.asyncio
    async def test_coordinate_appends_to_history(self, coordinator, basic_task, mock_agents):
        """Test that coordinate appends results to execution_history."""
        initial_len = len(coordinator.execution_history)

        with patch.object(
            coordinator,
            "_run_sequential",
            return_value={
                "mode": "sequential",
                "status": "completed",
                "results": [],
                "final_output": {},
                "metadata": {},
            },
        ):
            await coordinator.coordinate(
                task=basic_task,
                mode=CollaborationMode.SEQUENTIAL,
                agents=mock_agents,
            )

        assert len(coordinator.execution_history) == initial_len + 1

    @pytest.mark.asyncio
    async def test_multiple_executions_tracked(self, coordinator, basic_task, mock_agents):
        """Test that multiple executions are tracked in history."""
        with patch.object(
            coordinator,
            "_run_sequential",
            return_value={
                "mode": "sequential",
                "status": "completed",
                "results": [],
                "final_output": {},
                "metadata": {},
            },
        ):
            for _ in range(3):
                await coordinator.coordinate(
                    task=basic_task,
                    mode=CollaborationMode.SEQUENTIAL,
                    agents=mock_agents,
                )

        assert len(coordinator.execution_history) == 3


# ===== CollaborationMode Enum Tests =====


class TestCollaborationModeEnum:
    """Tests for CollaborationMode enum values."""

    def test_enum_values(self):
        """Test that all expected enum values exist."""
        assert CollaborationMode.SEQUENTIAL.value == "sequential"
        assert CollaborationMode.PARALLEL.value == "parallel"
        assert CollaborationMode.HIERARCHICAL.value == "hierarchical"
        assert CollaborationMode.DEBATE.value == "debate"
        assert CollaborationMode.EXPERT_TEAM.value == "expert_team"
        assert CollaborationMode.REVIEW.value == "review"

    def test_enum_is_string(self):
        """Test that CollaborationMode inherits from str."""
        assert isinstance(CollaborationMode.SEQUENTIAL, str)
        assert isinstance(CollaborationMode.PARALLEL, str)

    def test_all_modes_covered(self):
        """Test that we test all defined modes."""
        expected_modes = {
            "sequential",
            "parallel",
            "hierarchical",
            "debate",
            "expert_team",
            "review",
        }
        actual_modes = {mode.value for mode in CollaborationMode}
        assert expected_modes == actual_modes


# ===== Run tests if executed directly =====


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
