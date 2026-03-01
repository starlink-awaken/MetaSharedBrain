"""
E2E Integration Tests for AgenticWorkflowEngine
Tests for the unified facade based on RFC-20260216-AGENTIC-WORKFLOW Phase 5

Tests the run_task routing logic:
- mode=None: Single-agent execution via ReActLoop.execute
- mode=<CollaborationMode>: Multi-agent execution via AgentCoordinator.coordinate
"""

import asyncio
import sys
import tempfile
from pathlib import Path
from typing import Any
from unittest.mock import AsyncMock, patch

import pytest

agentic_dir = Path(__file__).parent
if str(agentic_dir) not in sys.path:
    sys.path.insert(0, str(agentic_dir))

from coordinator import CollaborationMode  # noqa: E402
from engine import AgenticWorkflowEngine  # noqa: E402

# ===== Mock Agent for Multi-Agent Tests =====


class MockAgent:
    """Mock agent for testing purposes.

    Simulates agent behavior with configurable responses.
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


# ===== Fixtures =====


@pytest.fixture
def temp_base_dir():
    """Create a temporary directory for the engine's base_dir."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def engine(temp_base_dir):
    """Create an AgenticWorkflowEngine instance with a temp directory."""
    return AgenticWorkflowEngine(
        base_dir=temp_base_dir,
        worker_id="test_worker",
        max_iterations=5,
        timeout=30.0,
        confidence_threshold=0.8,
    )


@pytest.fixture
def basic_task():
    """Create a basic task for testing."""
    return {
        "description": "Test task for integration",
        "input": "sample input data",
    }


# ===== Single-Agent Mode Tests (mode=None) =====


class TestSingleAgentMode:
    """Tests for single-agent execution via ReActLoop."""

    @pytest.mark.asyncio
    async def test_single_agent_delegates_to_react_loop(self, engine, basic_task):
        """Test that mode=None delegates to react_loop.execute()."""
        expected_result = {
            "status": "completed",
            "confidence": 0.9,
            "iterations": 2,
            "result": "Task completed successfully",
        }

        with patch.object(
            engine.react_loop,
            "execute",
            new_callable=AsyncMock,
            return_value=expected_result,
        ) as mock_execute:
            result = await engine.run_task(basic_task)

        # Verify react_loop.execute was called with the task
        mock_execute.assert_called_once_with(task=basic_task)

        # Verify result includes engine_metadata
        assert "engine_metadata" in result
        assert result["engine_metadata"]["worker_id"] == "test_worker"
        assert result["engine_metadata"]["execution_mode"] == "single"

        # Verify the core result is passed through
        assert result["status"] == "completed"
        assert result["confidence"] == 0.9

    @pytest.mark.asyncio
    async def test_single_agent_returns_react_loop_result(self, engine, basic_task):
        """Test that the engine returns the result from ReActLoop.execute()."""
        expected_result = {
            "status": "completed",
            "confidence": 0.95,
            "iterations": 3,
            "result": "Analysis complete",
            "history": [
                {"phase": "reason", "output": "..."},
                {"phase": "act", "output": "..."},
            ],
        }

        with patch.object(
            engine.react_loop,
            "execute",
            new_callable=AsyncMock,
            return_value=expected_result,
        ):
            result = await engine.run_task(basic_task)

        assert result["status"] == "completed"
        assert result["confidence"] == 0.95
        assert result["iterations"] == 3
        assert result["result"] == "Analysis complete"
        assert "history" in result

    @pytest.mark.asyncio
    async def test_single_agent_with_default_worker_id(self, temp_base_dir):
        """Test that default worker_id is used when not specified."""
        engine = AgenticWorkflowEngine(base_dir=temp_base_dir)
        basic_task = {"description": "Test task"}

        with patch.object(
            engine.react_loop,
            "execute",
            new_callable=AsyncMock,
            return_value={"status": "completed"},
        ):
            result = await engine.run_task(basic_task)

        assert result["engine_metadata"]["worker_id"] == "default"


# ===== Multi-Agent Mode Tests =====


class TestMultiAgentMode:
    """Tests for multi-agent execution via AgentCoordinator."""

    @pytest.mark.asyncio
    async def test_sequential_mode_delegates_to_coordinator(self, engine, basic_task):
        """Test that mode=CollaborationMode.SEQUENTIAL delegates to coordinator.coordinate()."""
        agents = [
            MockAgent("agent_1"),
            MockAgent("agent_2"),
        ]

        expected_result = {
            "mode": "sequential",
            "status": "completed",
            "results": [
                {"agent": "agent_1", "output": "step1_result"},
                {"agent": "agent_2", "output": "step2_result"},
            ],
            "final_output": {"output": "step2_result"},
            "metadata": {"steps": 2},
        }

        with patch.object(
            engine.coordinator,
            "coordinate",
            new_callable=AsyncMock,
            return_value=expected_result,
        ) as mock_coordinate:
            result = await engine.run_task(
                task=basic_task,
                mode=CollaborationMode.SEQUENTIAL,
                agents=agents,
            )

        # Verify coordinator.coordinate was called with correct params
        mock_coordinate.assert_called_once_with(
            task=basic_task,
            mode=CollaborationMode.SEQUENTIAL,
            agents=agents,
        )

        # Verify result includes engine_metadata
        assert "engine_metadata" in result
        assert result["engine_metadata"]["worker_id"] == "test_worker"
        assert result["engine_metadata"]["execution_mode"] == "sequential"

        # Verify core result is passed through
        assert result["mode"] == "sequential"
        assert result["status"] == "completed"

    @pytest.mark.asyncio
    async def test_parallel_mode_delegates_to_coordinator(self, engine, basic_task):
        """Test that mode=CollaborationMode.PARALLEL delegates to coordinator.coordinate()."""
        agents = [
            MockAgent("parallel_1"),
            MockAgent("parallel_2"),
            MockAgent("parallel_3"),
        ]

        expected_result = {
            "mode": "parallel",
            "status": "completed",
            "results": [
                {"agent": "parallel_1", "output": "result_1"},
                {"agent": "parallel_2", "output": "result_2"},
                {"agent": "parallel_3", "output": "result_3"},
            ],
            "final_output": {"merged": "all_results"},
            "metadata": {"agent_count": 3},
        }

        with patch.object(
            engine.coordinator,
            "coordinate",
            new_callable=AsyncMock,
            return_value=expected_result,
        ) as mock_coordinate:
            result = await engine.run_task(
                task=basic_task,
                mode=CollaborationMode.PARALLEL,
                agents=agents,
            )

        mock_coordinate.assert_called_once_with(
            task=basic_task,
            mode=CollaborationMode.PARALLEL,
            agents=agents,
        )

        assert result["mode"] == "parallel"
        assert result["engine_metadata"]["execution_mode"] == "parallel"

    @pytest.mark.asyncio
    async def test_multi_agent_requires_agents_list(self, engine, basic_task):
        """Test that providing mode without agents raises ValueError."""
        with pytest.raises(ValueError, match="agents list is required"):
            await engine.run_task(
                task=basic_task,
                mode=CollaborationMode.SEQUENTIAL,
                agents=None,
            )

    @pytest.mark.asyncio
    async def test_multi_agent_with_empty_agents_raises_error(self, engine, basic_task):
        """Test that providing mode with empty agents list raises ValueError."""
        with pytest.raises(ValueError, match="agents list is required"):
            await engine.run_task(
                task=basic_task,
                mode=CollaborationMode.SEQUENTIAL,
                agents=[],
            )


# ===== Engine Initialization Tests =====


class TestEngineInitialization:
    """Tests for AgenticWorkflowEngine initialization."""

    def test_engine_initializes_subsystems(self, temp_base_dir):
        """Test that engine initializes all subsystems."""
        engine = AgenticWorkflowEngine(
            base_dir=temp_base_dir,
            worker_id="init_test",
        )

        # Verify all subsystems are initialized
        assert engine.memory is not None
        assert engine.tool_registry is not None
        assert engine.skill_registry is not None
        assert engine.react_loop is not None
        assert engine.coordinator is not None

        # Verify worker_id is set
        assert engine.worker_id == "init_test"

    def test_engine_uses_temp_dir_by_default(self):
        """Test that engine uses temp directory by default."""
        engine = AgenticWorkflowEngine()
        assert "agentic" in str(engine.base_dir)
        assert engine.base_dir.parent.exists()  # temp dir exists

    def test_engine_passes_react_loop_config(self, temp_base_dir):
        """Test that engine passes configuration to ReActLoop."""
        engine = AgenticWorkflowEngine(
            base_dir=temp_base_dir,
            max_iterations=20,
            timeout=600.0,
            confidence_threshold=0.95,
        )

        assert engine.react_loop.max_iterations == 20
        assert engine.react_loop.timeout == 600.0
        assert engine.react_loop.confidence_threshold == 0.95

    def test_engine_passes_coordinator_config(self, temp_base_dir):
        """Test that engine passes configuration to AgentCoordinator."""
        engine = AgenticWorkflowEngine(
            base_dir=temp_base_dir,
            coordinator_timeout=120.0,
        )

        assert engine.coordinator.timeout == 120.0


# ===== Run tests if executed directly =====


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
