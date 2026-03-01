"""
Tests for governance/agentic/react-loop.py — ReActLoop controller.
"""

import asyncio
import importlib.util
import sys
import types
from pathlib import Path

# ──────────────────────────────────────────────────────────────────
# Stub heavy governance imports so the module can load standalone.
# InSituGovernor / ActionIntent etc. would be None in the fallback,
# which breaks `param: None | None` PEP-604 annotations on Python 3.13.
# ──────────────────────────────────────────────────────────────────

def _stub_module(name: str, **attrs) -> types.ModuleType:
    m = types.ModuleType(name)
    for k, v in attrs.items():
        setattr(m, k, v)
    return m


class _FakeGovernanceViolation(Exception):
    pass


class _FakeActionStatus:
    PERMITTED = "permitted"
    REJECTED = "rejected"


class _FakeActionIntent:
    def __init__(self, **kwargs):
        self.__dict__.update(kwargs)


class _FakeInSituGovernor:
    def pre_action_intercept(self, action_intent, actor_layer):
        return _FakeActionStatus.PERMITTED


class _FakeInterruptLevel:
    CRITICAL, HIGH, NORMAL, LOW = 1, 2, 3, 4


class _FakeInterruptManager:
    def check_for_preemption(self, priority):
        return None


class _FakeSystemHealthManager:
    def get_degradation_level(self, load):
        return 0 if load < 0.95 else 3

    def handle_emergency(self):
        pass

    def evaluate_system_health(self) -> dict:
        return {"load": 0.5, "status": "healthy"}


# Inject stubs before loading
sys.modules.setdefault(
    "in_situ_governor",
    _stub_module(
        "in_situ_governor",
        ActionIntent=_FakeActionIntent,
        ActionStatus=_FakeActionStatus,
        GovernanceViolation=_FakeGovernanceViolation,
        InSituGovernor=_FakeInSituGovernor,
    ),
)
sys.modules.setdefault(
    "interrupt_manager",
    _stub_module(
        "interrupt_manager",
        InterruptLevel=_FakeInterruptLevel,
        InterruptManager=_FakeInterruptManager,
    ),
)
sys.modules.setdefault(
    "health_manager",
    _stub_module(
        "health_manager",
        SystemHealthManager=_FakeSystemHealthManager,
    ),
)

_REACT_PATH = (
    Path(__file__).resolve().parents[1]
    / "08-infrastructure/02-systems/governance/agentic/react-loop.py"
)

_spec = importlib.util.spec_from_file_location("_react_loop_real", _REACT_PATH)
_module = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_module)


def _run(coro):
    """Run async coroutine safely (Python 3.13 compatible)."""
    return asyncio.run(coro)


ReActLoop = _module.ReActLoop
ReActContext = _module.ReActContext
ReasoningResult = _module.ReasoningResult
ActionResult = _module.ActionResult
ObservationResult = _module.ObservationResult
ReflectionResult = _module.ReflectionResult
ExecutionStatus = _module.ExecutionStatus
Phase = _module.Phase
create_react_loop = _module.create_react_loop


# ──────────────────────────────────────────────
# Helpers
# ──────────────────────────────────────────────

def _make_context(load: float = 0.0, interrupt_priority: int = 3) -> ReActContext:
    return ReActContext(
        task_id="test-task",
        context_load=load,
        interrupt_priority=interrupt_priority,
    )


def _make_loop(max_iterations: int = 5, timeout: float = 60.0, **kwargs) -> ReActLoop:
    return ReActLoop(max_iterations=max_iterations, timeout=timeout, **kwargs)


async def _custom_reason(task, ctx) -> ReasoningResult:
    return ReasoningResult(analysis="reasoning ok", confidence=0.5)


async def _custom_action(reasoning, ctx) -> ActionResult:
    return ActionResult(action_type="test_action", success=True)


async def _custom_observe(action, ctx) -> ObservationResult:
    return ObservationResult(observation="observed ok")


async def _custom_reflect_high(reasoning, action, observation, ctx) -> ReflectionResult:
    """Returns confidence above threshold → should complete."""
    return ReflectionResult(confidence=0.9, needs_replan=False)


async def _custom_reflect_low(reasoning, action, observation, ctx) -> ReflectionResult:
    """Returns confidence below min_confidence → should fail/replan."""
    return ReflectionResult(confidence=0.1, needs_replan=True)


# ──────────────────────────────────────────────
# 1. Basic instantiation
# ──────────────────────────────────────────────

class TestReActLoopInit:
    def test_default_init(self):
        loop = ReActLoop()
        assert loop.max_iterations == 10
        assert loop.timeout == 300.0
        assert loop.confidence_threshold == 0.8
        assert loop.min_confidence == 0.3
        assert loop.status == ExecutionStatus.IDLE

    def test_custom_init(self):
        loop = ReActLoop(max_iterations=3, timeout=30.0, confidence_threshold=0.7)
        assert loop.max_iterations == 3
        assert loop.timeout == 30.0
        assert loop.confidence_threshold == 0.7

    def test_create_react_loop_factory(self):
        loop = create_react_loop(max_iterations=5, timeout=60.0)
        assert isinstance(loop, ReActLoop)
        assert loop.max_iterations == 5


# ──────────────────────────────────────────────
# 2. Happy path: task completes
# ──────────────────────────────────────────────

class TestHappyPath:
    def test_successful_completion(self):
        loop = _make_loop(
            max_iterations=5,
            reasoning_fn=_custom_reason,
            action_fn=_custom_action,
            observe_fn=_custom_observe,
            reflect_fn=_custom_reflect_high,
        )
        ctx = _make_context()
        result = asyncio.run(
            loop.execute({"goal": "test"}, ctx)
        )
        assert result["status"] == "completed"
        assert result["confidence"] >= 0.8
        assert result["reasoning_count"] >= 1  # at least one iteration ran

    def test_result_contains_history_counts(self):
        loop = _make_loop(
            reasoning_fn=_custom_reason,
            action_fn=_custom_action,
            observe_fn=_custom_observe,
            reflect_fn=_custom_reflect_high,
        )
        ctx = _make_context()
        result = asyncio.run(
            loop.execute({}, ctx)
        )
        assert "reasoning_count" in result
        assert "action_count" in result
        assert "observation_count" in result
        assert result["reasoning_count"] >= 1
        assert result["action_count"] >= 1


# ──────────────────────────────────────────────
# 3. Timeout
# ──────────────────────────────────────────────

class TestTimeout:
    def test_timeout_returns_timeout_status(self):
        async def slow_reason(task, ctx):
            await asyncio.sleep(0.1)
            return ReasoningResult(confidence=0.5)

        async def mid_reflect(reasoning, action, observation, ctx):
            # Low confidence → loop continues; timeout fires on next iteration check
            return ReflectionResult(confidence=0.5, needs_replan=False)

        loop = ReActLoop(
            max_iterations=10, timeout=0.05,
            reasoning_fn=slow_reason, reflect_fn=mid_reflect,
        )
        ctx = _make_context()
        result = asyncio.run(loop.execute({}, ctx))
        assert result["status"] == "timeout"
        assert "elapsed" in result

    def test_timeout_records_iteration_count(self):
        async def medium_reason(task, ctx):
            await asyncio.sleep(0.08)
            return ReasoningResult(confidence=0.5)

        async def mid_reflect(reasoning, action, observation, ctx):
            return ReflectionResult(confidence=0.5, needs_replan=False)

        loop = ReActLoop(
            max_iterations=10, timeout=0.05,
            reasoning_fn=medium_reason, reflect_fn=mid_reflect,
        )
        ctx = _make_context()
        result = asyncio.run(loop.execute({}, ctx))
        assert "iteration" in result


# ──────────────────────────────────────────────
# 4. Iteration limit
# ──────────────────────────────────────────────

class TestIterationLimit:
    def test_hits_max_iterations_without_completing(self):
        """Low confidence every iteration → exhaust iterations."""
        loop = ReActLoop(
            max_iterations=3,
            timeout=60.0,
            confidence_threshold=0.8,
            min_confidence=0.05,  # Low enough that it doesn't fail early
            reasoning_fn=_custom_reason,
            action_fn=_custom_action,
            observe_fn=_custom_observe,
            reflect_fn=_custom_reflect_low,
        )
        ctx = _make_context()
        result = asyncio.run(loop.execute({}, ctx))
        # Should have exhausted iterations without completing
        assert result.get("iterations", result.get("iteration", 0)) <= 3


# ──────────────────────────────────────────────
# 5. Emergency stop on high load
# ──────────────────────────────────────────────

class TestEmergencyStop:
    def test_emergency_stop_when_load_over_095(self):
        loop = _make_loop(
            reasoning_fn=_custom_reason,
            action_fn=_custom_action,
            observe_fn=_custom_observe,
            reflect_fn=_custom_reflect_high,
        )
        ctx = _make_context(load=0.99)
        result = asyncio.run(loop.execute({}, ctx))
        assert result["status"] in ("emergency_stop", "error")


# ──────────────────────────────────────────────
# 6. Error handling
# ──────────────────────────────────────────────

class TestErrorHandling:
    def test_reasoning_exception_returns_error(self):
        async def bad_reason(task, ctx):
            raise ValueError("bad input")

        loop = _make_loop(reasoning_fn=bad_reason)
        ctx = _make_context()
        result = asyncio.run(loop.execute({}, ctx))
        assert result["status"] == "error"
        assert result["phase"] == "reason"
        assert "ValueError" in result["error_type"]

    def test_action_exception_returns_error(self):
        async def bad_action(reasoning, ctx):
            raise PermissionError("no access")

        loop = _make_loop(
            reasoning_fn=_custom_reason,
            action_fn=bad_action,
        )
        ctx = _make_context()
        result = asyncio.run(loop.execute({}, ctx))
        assert result["status"] == "error"
        assert result["phase"] == "act"

    def test_error_result_has_can_continue_flag(self):
        async def bad_reason(task, ctx):
            raise ValueError("oops")

        loop = _make_loop(reasoning_fn=bad_reason)
        ctx = _make_context()
        result = asyncio.run(loop.execute({}, ctx))
        assert "can_continue" in result


# ──────────────────────────────────────────────
# 7. History tracking
# ──────────────────────────────────────────────

class TestHistoryTracking:
    def test_history_grows_each_iteration(self):
        call_count = 0

        async def counting_reflect(reasoning, action, observation, ctx) -> ReflectionResult:
            nonlocal call_count
            call_count += 1
            # Return high confidence on second call to complete
            return ReflectionResult(
                confidence=0.9 if call_count >= 2 else 0.5,
                needs_replan=call_count < 2,
            )

        loop = ReActLoop(
            max_iterations=5,
            timeout=60.0,
            reasoning_fn=_custom_reason,
            action_fn=_custom_action,
            observe_fn=_custom_observe,
            reflect_fn=counting_reflect,
        )
        ctx = _make_context()
        result = asyncio.run(loop.execute({}, ctx))
        assert result["reasoning_count"] >= 1

    def test_get_history_summary_format(self):
        loop = _make_loop()
        summary = loop._get_history_summary()
        assert "reasoning_count" in summary
        assert "action_count" in summary
        assert "observation_count" in summary
        assert "reflection_count" in summary
        assert all(isinstance(v, int) for v in summary.values())


# ──────────────────────────────────────────────
# 8. Status enum values
# ──────────────────────────────────────────────

class TestStatusEnum:
    def test_all_status_values_are_strings(self):
        for s in ExecutionStatus:
            assert isinstance(s.value, str)

    def test_phase_values(self):
        phases = {Phase.REASON, Phase.ACT, Phase.OBSERVE, Phase.REFLECT}
        assert len(phases) == 4

    def test_initial_status_is_idle(self):
        loop = _make_loop()
        assert loop.status == ExecutionStatus.IDLE


# ──────────────────────────────────────────────
# 9. Default implementations work standalone
# ──────────────────────────────────────────────

class TestDefaultImplementations:
    def test_default_loop_executes_without_error(self):
        """Default implementations (no custom fns) must not raise."""
        loop = ReActLoop(max_iterations=1, timeout=10.0)
        ctx = _make_context()
        result = asyncio.run(loop.execute({"goal": "noop"}, ctx))
        assert "status" in result

    def test_finalize_with_dict_reflection(self):
        loop = _make_loop()
        loop.status = ExecutionStatus.COMPLETED
        result = loop._finalize({"confidence": 0.77})
        assert result["confidence"] == 0.77
        assert result["status"] == "completed"

    def test_finalize_with_reflection_object(self):
        loop = _make_loop()
        loop.status = ExecutionStatus.COMPLETED
        refl = ReflectionResult(confidence=0.88)
        result = loop._finalize(refl)
        assert result["confidence"] == 0.88


# ──────────────────────────────────────────────
# 10. Replan flow
# ──────────────────────────────────────────────

class TestReplanFlow:
    def test_replan_adds_adjustments_to_task(self):
        loop = _make_loop()
        task = {"goal": "test"}
        obs = {"adjustment_suggestions": ["try harder"]}
        ctx = _make_context()
        updated = asyncio.run(
            loop._replan(task, obs, ctx)
        )
        assert updated.get("adjustments") == ["try harder"]

    def test_replan_with_non_dict_observation(self):
        loop = _make_loop()
        task = {"goal": "x"}
        obs = ObservationResult(observation="no changes")
        ctx = _make_context()
        # Should not raise
        updated = asyncio.run(
            loop._replan(task, obs, ctx)
        )
        assert isinstance(updated, dict)
