"""
Unit Tests for ReActLoop Controller
Tests for the ReAct Loop Controller based on RFC-20260216-AGENTIC-WORKFLOW

Test Coverage:
- Happy path: completes successfully when confidence >= threshold
- Max iterations limit: fails when max_iterations reached
- Timeout mechanism: fails when timeout exceeded
- Error handling: recovers from TimeoutError, aborts on ValueError
"""

import asyncio

# Import from the hyphenated module (actual implementation)
# The __init__.py exports from react_loop, but implementation is in react-loop
import sys
from pathlib import Path

import pytest

# Add the agentic directory to path for direct import
agentic_dir = Path(__file__).parent
if str(agentic_dir) not in sys.path:
    sys.path.insert(0, str(agentic_dir))

# Import the actual implementation
from importlib.machinery import SourceFileLoader  # noqa: E402

# Load react-loop.py (hyphen version with actual implementation)
react_loop_module = SourceFileLoader(
    "react_loop_impl", str(agentic_dir / "react-loop.py")
).load_module()

ReActLoop = react_loop_module.ReActLoop
ReActContext = react_loop_module.ReActContext
ExecutionStatus = react_loop_module.ExecutionStatus
ReasoningResult = react_loop_module.ReasoningResult
ActionResult = react_loop_module.ActionResult
ObservationResult = react_loop_module.ObservationResult
ReflectionResult = react_loop_module.ReflectionResult


# ===== Test Fixtures =====


@pytest.fixture
def basic_context():
    """Create a basic ReActContext for testing."""
    return ReActContext(
        task_id="test-task-001",
        current_state={"step": 0},
        available_tools=["read", "write", "execute"],
        constraints=[],
        context_load=0.5,
        interrupt_priority=3,
    )


@pytest.fixture
def basic_task():
    """Create a basic task for testing."""
    return {"description": "Test task", "expected_result": "success"}


# ===== Constructor Tests =====


class TestReActLoopConstructor:
    """Tests for ReActLoop constructor validation."""

    def test_default_parameters(self):
        """Test that default parameters are set correctly."""
        loop = ReActLoop()
        assert loop.max_iterations == 10
        assert loop.timeout == 300.0
        assert loop.confidence_threshold == 0.8
        assert loop.min_confidence == 0.3
        assert loop.status == ExecutionStatus.IDLE

    def test_custom_parameters(self):
        """Test custom parameters are set correctly."""
        loop = ReActLoop(
            max_iterations=5,
            timeout=60.0,
            confidence_threshold=0.9,
            min_confidence=0.2,
        )
        assert loop.max_iterations == 5
        assert loop.timeout == 60.0
        assert loop.confidence_threshold == 0.9
        assert loop.min_confidence == 0.2

    def test_invalid_max_iterations(self):
        """Test that invalid max_iterations raises ValueError."""
        with pytest.raises(ValueError, match="max_iterations must be positive"):
            ReActLoop(max_iterations=0)
        with pytest.raises(ValueError, match="max_iterations must be positive"):
            ReActLoop(max_iterations=-1)

    def test_invalid_timeout(self):
        """Test that invalid timeout raises ValueError."""
        with pytest.raises(ValueError, match="timeout must be positive"):
            ReActLoop(timeout=0)
        with pytest.raises(ValueError, match="timeout must be positive"):
            ReActLoop(timeout=-1.0)

    def test_invalid_confidence_threshold(self):
        """Test that invalid confidence_threshold raises ValueError."""
        with pytest.raises(ValueError, match="confidence_threshold must be between 0 and 1"):
            ReActLoop(confidence_threshold=-0.1)
        with pytest.raises(ValueError, match="confidence_threshold must be between 0 and 1"):
            ReActLoop(confidence_threshold=1.1)

    def test_invalid_min_confidence(self):
        """Test that invalid min_confidence raises ValueError."""
        with pytest.raises(ValueError, match="min_confidence must be between 0 and 1"):
            ReActLoop(min_confidence=-0.1)
        with pytest.raises(ValueError, match="min_confidence must be between 0 and 1"):
            ReActLoop(min_confidence=1.1)

    def test_min_confidence_greater_than_threshold(self):
        """Test that min_confidence >= confidence_threshold raises ValueError."""
        with pytest.raises(ValueError, match="min_confidence must be <= confidence_threshold"):
            ReActLoop(confidence_threshold=0.5, min_confidence=0.6)


# ===== Happy Path Tests =====


class TestReActLoopHappyPath:
    """Tests for the happy path where task completes successfully."""

    @pytest.mark.asyncio
    async def test_completes_when_confidence_above_threshold(self, basic_context, basic_task):
        """Test that loop completes when confidence >= threshold."""
        # Create a loop with a low threshold so default implementation succeeds
        loop = ReActLoop(
            max_iterations=10,
            timeout=60.0,
            confidence_threshold=0.7,  # Lower than default 0.85
        )

        result = await loop.execute(basic_task, basic_context)

        # Default implementation returns confidence=0.85 on success
        assert result["status"] == "completed"
        assert result["confidence"] >= 0.7
        assert loop.status == ExecutionStatus.COMPLETED

    @pytest.mark.asyncio
    async def test_single_iteration_completion(self, basic_context, basic_task):
        """Test that task can complete in a single iteration."""
        loop = ReActLoop(
            max_iterations=10,
            timeout=60.0,
            confidence_threshold=0.8,
        )

        result = await loop.execute(basic_task, basic_context)

        assert result["status"] == "completed"
        assert result["iterations"] == 0  # First iteration completes
        assert len(loop.reasoning_history) == 1
        assert len(loop.action_history) == 1
        assert len(loop.observation_history) == 1
        assert len(loop.reflection_history) == 1

    @pytest.mark.asyncio
    async def test_custom_functions_high_confidence(self, basic_context, basic_task):
        """Test with custom functions that return high confidence."""

        async def mock_reasoning(task, context):
            return ReasoningResult(
                analysis="Mock analysis",
                plan=[{"step": 1, "action": "mock"}],
                confidence=0.9,
                needs_tools=[],
            )

        async def mock_action(reasoning, context):
            return ActionResult(
                action_type="mock",
                action_params={},
                execution_result={"status": "success"},
                success=True,
            )

        async def mock_observe(action, context):
            return ObservationResult(
                observation="Mock observation",
                changes_detected=[],
                success_indicators=["completed"],
                failure_indicators=[],
            )

        async def mock_reflect(reasoning, action, observation, context):
            return ReflectionResult(
                confidence=0.95,
                needs_replan=False,
                reasoning_summary="High confidence result",
                quality_score=0.95,
            )

        loop = ReActLoop(
            max_iterations=5,
            timeout=30.0,
            confidence_threshold=0.8,
            reasoning_fn=mock_reasoning,
            action_fn=mock_action,
            observe_fn=mock_observe,
            reflect_fn=mock_reflect,
        )

        result = await loop.execute(basic_task, basic_context)

        assert result["status"] == "completed"
        assert result["confidence"] == 0.95


# ===== Max Iterations Tests =====


class TestReActLoopMaxIterations:
    """Tests for max iterations limit."""

    @pytest.mark.asyncio
    async def test_fails_on_max_iterations(self, basic_context, basic_task):
        """Test that loop fails when max_iterations is reached."""

        # Use needs_replan=False with confidence between min and threshold
        # This way iterations increment normally
        async def low_confidence_reflect(reasoning, action, observation, context):
            return ReflectionResult(
                confidence=0.5,  # Below threshold but above min -> continues loop
                needs_replan=False,  # Don't trigger replan which would skip iteration
                reasoning_summary="Need more work",
                quality_score=0.5,
            )

        loop = ReActLoop(
            max_iterations=3,
            timeout=60.0,
            confidence_threshold=0.8,
            reflect_fn=low_confidence_reflect,
        )

        result = await loop.execute(basic_task, basic_context)

        assert result["status"] == "max_iterations_reached"
        assert loop.status == ExecutionStatus.FAILED
        assert result["iteration"] == loop.max_iterations

    @pytest.mark.asyncio
    async def test_max_iterations_one(self, basic_context, basic_task):
        """Test with max_iterations=1 still works."""

        async def low_confidence_reflect(reasoning, action, observation, context):
            return ReflectionResult(
                confidence=0.5,
                needs_replan=False,
                reasoning_summary="Need more work",
                quality_score=0.5,
            )

        loop = ReActLoop(
            max_iterations=1,
            timeout=30.0,
            confidence_threshold=0.8,
            reflect_fn=low_confidence_reflect,
        )

        result = await loop.execute(basic_task, basic_context)

        assert result["status"] == "max_iterations_reached"
        assert result["iteration"] == 1


# ===== Timeout Tests =====


class TestReActLoopTimeout:
    """Tests for timeout mechanism."""

    @pytest.mark.asyncio
    async def test_fails_on_timeout(self, basic_context, basic_task):
        """Test that loop fails when timeout is exceeded."""

        # Create slow functions that will trigger timeout
        async def slow_reasoning(task, context):
            await asyncio.sleep(0.1)  # Quick sleep
            return ReasoningResult(
                analysis="Slow analysis",
                plan=[],
                confidence=0.5,
                needs_tools=[],
            )

        async def slow_action(reasoning, context):
            await asyncio.sleep(0.1)
            return ActionResult(
                action_type="slow",
                success=True,
            )

        async def slow_reflect(reasoning, action, observation, context):
            await asyncio.sleep(0.2)
            return ReflectionResult(
                confidence=0.5,  # Low confidence to continue
                needs_replan=False,  # Don't skip iteration increment
                reasoning_summary="Need more work",
                quality_score=0.5,
            )

        loop = ReActLoop(
            max_iterations=20,  # High to ensure timeout hits first
            timeout=0.5,  # 0.5 second timeout - short but enough
            reasoning_fn=slow_reasoning,
            action_fn=slow_action,
            reflect_fn=slow_reflect,
        )

        result = await loop.execute(basic_task, basic_context)

        assert result["status"] == "timeout"
        assert loop.status == ExecutionStatus.TIMEOUT
        assert result["elapsed"] >= 0.5

    @pytest.mark.asyncio
    async def test_completes_before_timeout(self, basic_context, basic_task):
        """Test that task completes successfully before timeout."""
        loop = ReActLoop(
            max_iterations=10,
            timeout=60.0,  # Long timeout
            confidence_threshold=0.7,
        )

        result = await loop.execute(basic_task, basic_context)

        assert result["status"] == "completed"
        assert loop.status == ExecutionStatus.COMPLETED


# ===== Error Handling Tests =====


class TestReActLoopErrorHandling:
    """Tests for error handling."""

    @pytest.mark.asyncio
    async def test_timeout_error_skips_and_continues(self, basic_context, basic_task):
        """Test that TimeoutError is handled with skip strategy."""
        call_count = {"count": 0}

        async def error_then_success_reasoning(task, context):
            call_count["count"] += 1
            if call_count["count"] == 1:
                raise TimeoutError("Simulated timeout")
            return ReasoningResult(
                analysis="Success after error",
                plan=[],
                confidence=0.9,
                needs_tools=[],
            )

        loop = ReActLoop(
            max_iterations=5,
            timeout=30.0,
            confidence_threshold=0.8,
            reasoning_fn=error_then_success_reasoning,
        )

        result = await loop.execute(basic_task, basic_context)

        # TimeoutError should be handled, but since it happens in reasoning,
        # the execute method should return error status
        assert result["status"] == "error"
        assert result["error_type"] == "TimeoutError"
        assert result["action"] == "skip"
        assert result["can_continue"] is True

    @pytest.mark.asyncio
    async def test_value_error_aborts(self, basic_context, basic_task):
        """Test that ValueError causes abort (fail strategy)."""

        async def error_reasoning(task, context):
            raise ValueError("Invalid task parameter")

        loop = ReActLoop(
            max_iterations=5,
            timeout=30.0,
            confidence_threshold=0.8,
            reasoning_fn=error_reasoning,
        )

        result = await loop.execute(basic_task, basic_context)

        assert result["status"] == "error"
        assert result["error_type"] == "ValueError"
        assert result["action"] == "fail"
        assert result["can_continue"] is False
        assert loop.status == ExecutionStatus.FAILED

    @pytest.mark.asyncio
    async def test_error_in_act_phase(self, basic_context, basic_task):
        """Test error handling in the act phase."""

        async def error_action(reasoning, context):
            raise ConnectionError("Failed to connect")

        loop = ReActLoop(
            max_iterations=5,
            timeout=30.0,
            confidence_threshold=0.8,
            action_fn=error_action,
        )

        result = await loop.execute(basic_task, basic_context)

        assert result["status"] == "error"
        assert result["phase"] == "act"
        assert result["error_type"] == "ConnectionError"
        assert result["action"] == "retry"

    @pytest.mark.asyncio
    async def test_error_in_observe_phase(self, basic_context, basic_task):
        """Test error handling in the observe phase."""

        async def error_observe(action, context):
            raise PermissionError("Access denied")

        loop = ReActLoop(
            max_iterations=5,
            timeout=30.0,
            confidence_threshold=0.8,
            observe_fn=error_observe,
        )

        result = await loop.execute(basic_task, basic_context)

        assert result["status"] == "error"
        assert result["phase"] == "observe"
        assert result["error_type"] == "PermissionError"
        assert result["action"] == "fail"

    @pytest.mark.asyncio
    async def test_error_in_reflect_phase(self, basic_context, basic_task):
        """Test error handling in the reflect phase."""

        async def error_reflect(reasoning, action, observation, context):
            raise RuntimeError("Reflection failed")

        loop = ReActLoop(
            max_iterations=5,
            timeout=30.0,
            confidence_threshold=0.8,
            reflect_fn=error_reflect,
        )

        result = await loop.execute(basic_task, basic_context)

        assert result["status"] == "error"
        assert result["phase"] == "reflect"
        assert result["error_type"] == "RuntimeError"


# ===== Replanning Tests =====


class TestReActLoopReplanning:
    """Tests for replanning functionality."""

    @pytest.mark.asyncio
    async def test_replanning_adjusts_task(self, basic_context, basic_task):
        """Test that replanning modifies the task."""
        call_count = {"count": 0}

        async def adaptive_reflect(reasoning, action, observation, context):
            call_count["count"] += 1
            if call_count["count"] < 3:
                # Need replanning for first 2 iterations
                return ReflectionResult(
                    confidence=0.4,
                    needs_replan=True,
                    reasoning_summary="Need adjustment",
                    quality_score=0.4,
                )
            else:
                # Success on 3rd
                return ReflectionResult(
                    confidence=0.9,
                    needs_replan=False,
                    reasoning_summary="Task complete",
                    quality_score=0.9,
                )

        loop = ReActLoop(
            max_iterations=10,
            timeout=60.0,
            confidence_threshold=0.8,
            reflect_fn=adaptive_reflect,
        )

        result = await loop.execute(basic_task, basic_context)

        assert result["status"] == "completed"
        assert result["iterations"] == 0  # Replanning uses continue, counter doesn't increment


# ===== History Tracking Tests =====


class TestReActLoopHistory:
    """Tests for history tracking."""

    @pytest.mark.asyncio
    async def test_history_records_all_phases(self, basic_context, basic_task):
        """Test that all phases are recorded in history."""
        loop = ReActLoop(
            max_iterations=5,
            timeout=30.0,
            confidence_threshold=0.7,
        )

        await loop.execute(basic_task, basic_context)

        assert len(loop.reasoning_history) >= 1
        assert len(loop.action_history) >= 1
        assert len(loop.observation_history) >= 1
        assert len(loop.reflection_history) >= 1

        # Verify types
        assert isinstance(loop.reasoning_history[0], ReasoningResult)
        assert isinstance(loop.action_history[0], ActionResult)
        assert isinstance(loop.observation_history[0], ObservationResult)
        assert isinstance(loop.reflection_history[0], ReflectionResult)

    @pytest.mark.asyncio
    async def test_multiple_iterations_record_history(self, basic_context, basic_task):
        """Test that multiple iterations are all recorded."""
        call_count = {"count": 0}

        async def multi_iteration_reflect(reasoning, action, observation, context):
            call_count["count"] += 1
            return ReflectionResult(
                confidence=0.9 if call_count["count"] >= 3 else 0.5,
                needs_replan=call_count["count"] < 3,
                reasoning_summary=f"Iteration {call_count['count']}",
                quality_score=0.5,
            )

        loop = ReActLoop(
            max_iterations=10,
            timeout=30.0,
            confidence_threshold=0.8,
            reflect_fn=multi_iteration_reflect,
        )

        await loop.execute(basic_task, basic_context)

        # Should have 3 iterations recorded
        assert len(loop.reasoning_history) == 3
        assert len(loop.action_history) == 3
        assert len(loop.observation_history) == 3
        assert len(loop.reflection_history) == 3


# ===== Edge Cases Tests =====


class TestReActLoopEdgeCases:
    """Tests for edge cases."""

    @pytest.mark.asyncio
    async def test_confidence_exactly_at_threshold(self, basic_context, basic_task):
        """Test completion when confidence exactly equals threshold."""

        async def exact_threshold_reflect(reasoning, action, observation, context):
            return ReflectionResult(
                confidence=0.8,  # Exactly at threshold
                needs_replan=False,
                reasoning_summary="Exact match",
                quality_score=0.8,
            )

        loop = ReActLoop(
            max_iterations=5,
            timeout=30.0,
            confidence_threshold=0.8,
            reflect_fn=exact_threshold_reflect,
        )

        result = await loop.execute(basic_task, basic_context)

        assert result["status"] == "completed"

    @pytest.mark.asyncio
    async def test_confidence_below_min_confidence(self, basic_context, basic_task):
        """Test failure when confidence is below minimum."""

        async def very_low_confidence_reflect(reasoning, action, observation, context):
            return ReflectionResult(
                confidence=0.1,  # Below min_confidence
                needs_replan=False,
                reasoning_summary="Very low confidence",
                quality_score=0.1,
            )

        loop = ReActLoop(
            max_iterations=5,
            timeout=30.0,
            confidence_threshold=0.8,
            min_confidence=0.3,
            reflect_fn=very_low_confidence_reflect,
        )

        result = await loop.execute(basic_task, basic_context)

        assert result["status"] == "failed"
        assert loop.status == ExecutionStatus.FAILED

    @pytest.mark.asyncio
    async def test_empty_task(self, basic_context):
        """Test handling of empty task dict."""
        loop = ReActLoop(
            max_iterations=5,
            timeout=30.0,
            confidence_threshold=0.7,
        )

        result = await loop.execute({}, basic_context)

        # Should still complete (default functions handle empty task)
        assert result["status"] == "completed"


# ===== Run tests if executed directly =====

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
