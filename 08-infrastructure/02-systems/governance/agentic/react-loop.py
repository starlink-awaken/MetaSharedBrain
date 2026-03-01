"""
ReAct Loop Controller
基于 RFC-20260216-AGENTIC-WORKFLOW 实现的 ReAct 循环控制器

功能:
- 完整 ReAct 循环 (Reason → Act → Observe → Reflect → Replan)
- 超时和迭代限制
- 异常处理框架
- 置信度评估
"""

import asyncio
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any

try:
    from ..health_manager import SystemHealthManager
    from ..in_situ_governor import ActionIntent, ActionStatus, GovernanceViolation, InSituGovernor
    from ..interrupt_manager import InterruptLevel, InterruptManager
except ImportError:
    import sys
    from pathlib import Path

    ROOT_DIR = Path(__file__).resolve().parents[4]
    sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/governance"))
    sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/core"))

    try:
        from health_manager import SystemHealthManager
        from in_situ_governor import ActionIntent, ActionStatus, GovernanceViolation, InSituGovernor
        from interrupt_manager import InterruptLevel, InterruptManager
    except ImportError:
        from enum import IntEnum

        class InterruptLevel(IntEnum):
            CRITICAL = 1
            HIGH = 2
            NORMAL = 3
            LOW = 4

        class InterruptManager:
            def check_for_preemption(self, priority: int) -> None:
                return None

        class SystemHealthManager:
            def get_degradation_level(self, load: float) -> int:
                return 0

            def handle_emergency(self) -> None:
                pass

        InSituGovernor = None
        ActionIntent = None
        ActionStatus = None
        GovernanceViolation = None


class ExecutionStatus(str, Enum):
    """执行状态枚举"""

    IDLE = "idle"
    REASONING = "reasoning"
    ACTING = "acting"
    OBSERVING = "observing"
    REFLECTING = "reflecting"
    REPLANNING = "replanning"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    TIMEOUT = "timeout"


class Phase(str, Enum):
    """ReAct 循环的四个阶段"""

    REASON = "reason"
    ACT = "act"
    OBSERVE = "observe"
    REFLECT = "reflect"


@dataclass
class ReActContext:
    task_id: str
    current_state: dict[str, Any] = field(default_factory=dict)
    available_tools: list[str] = field(default_factory=list)
    constraints: list[str] = field(default_factory=list)
    memory: dict[str, Any] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)
    context_load: float = 0.0
    interrupt_priority: int = 3


@dataclass
class ReasoningResult:
    """推理阶段结果"""

    phase: str = Phase.REASON.value
    analysis: str = ""
    plan: list[dict] = field(default_factory=list)
    confidence: float = 0.0
    needs_tools: list[str] = field(default_factory=list)
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class ActionResult:
    """行动阶段结果"""

    phase: str = Phase.ACT.value
    action_type: str = ""
    action_params: dict = field(default_factory=dict)
    execution_result: Any = None
    success: bool = False
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class ObservationResult:
    """观察阶段结果"""

    phase: str = Phase.OBSERVE.value
    observation: str = ""
    changes_detected: list[str] = field(default_factory=list)
    success_indicators: list[str] = field(default_factory=list)
    failure_indicators: list[str] = field(default_factory=list)
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class ReflectionResult:
    """反思阶段结果"""

    phase: str = Phase.REFLECT.value
    confidence: float = 0.0
    needs_replan: bool = False
    reasoning_summary: str = ""
    adjustment_suggestions: list[str] = field(default_factory=list)
    quality_score: float = 0.0
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())


class ReActLoop:
    """
    ReAct 循环控制器

    实现完整的 Reason → Act → Observe → Reflect → Replan 循环
    支持超时、迭代限制、异常处理
    """

    def __init__(
        self,
        max_iterations: int = 10,
        timeout: float = 300.0,
        confidence_threshold: float = 0.8,
        min_confidence: float = 0.3,
        reasoning_fn: Callable | None = None,
        action_fn: Callable | None = None,
        observe_fn: Callable | None = None,
        reflect_fn: Callable | None = None,
        governor: InSituGovernor | None = None,
        actor_layer: int = 3,
    ):
        """
        初始化 ReAct 循环控制器

        Args:
            max_iterations: 最大迭代次数
            timeout: 超时时间（秒）
            confidence_threshold: 置信度阈值，高于此值认为任务完成
            min_confidence: 最小置信度，低于此值认为任务失败
            reasoning_fn: 自定义推理函数
            action_fn: 自定义行动函数
            observe_fn: 自定义观察函数
            reflect_fn: 自定义反思函数
            governor: InSituGovernor 实例（治理拦截器）
            actor_layer: 行动者权限层级 (0-4，默认 3 = Worker)
        """
        # 参数校验
        if max_iterations <= 0:
            raise ValueError("max_iterations must be positive")
        if timeout <= 0:
            raise ValueError("timeout must be positive")
        if not 0 <= confidence_threshold <= 1:
            raise ValueError("confidence_threshold must be between 0 and 1")
        if not 0 <= min_confidence <= 1:
            raise ValueError("min_confidence must be between 0 and 1")
        if min_confidence >= confidence_threshold:
            raise ValueError("min_confidence must be <= confidence_threshold")

        self.max_iterations = max_iterations
        self.timeout = timeout
        self.confidence_threshold = confidence_threshold
        self.min_confidence = min_confidence

        # 自定义函数
        self.reasoning_fn = reasoning_fn or self._default_reasoning
        self.action_fn = action_fn or self._default_action
        self.observe_fn = observe_fn or self._default_observe
        self.reflect_fn = reflect_fn or self._default_reflect

        self.health_manager = SystemHealthManager()
        self.interrupt_manager = InterruptManager()
        self.governor = InSituGovernor() if InSituGovernor else None
        self.actor_layer = actor_layer

        self.status = ExecutionStatus.IDLE
        self.current_iteration = 0
        self.start_time: float = 0

        # 历史记录
        self.reasoning_history: list[ReasoningResult] = []
        self.action_history: list[ActionResult] = []
        self.observation_history: list[ObservationResult] = []
        self.reflection_history: list[ReflectionResult] = []

    async def execute(self, task: dict[str, Any], context: ReActContext) -> dict:
        """
        执行 ReAct 循环

        Args:
            task: 任务描述
            context: 执行上下文

        Returns:
            执行结果字典
        """
        self.start_time = time.time()
        self.current_iteration = 0
        self.status = ExecutionStatus.RUNNING

        try:
            while self.current_iteration < self.max_iterations:
                load = context.context_load
                if self.health_manager.get_degradation_level(load) >= 2:
                    self.health_manager.handle_emergency()
                    if load > 0.95:
                        self.status = ExecutionStatus.FAILED
                        return {"status": "emergency_stop", "reason": "Rule-R violation"}

                interrupt = self.interrupt_manager.check_for_preemption(context.interrupt_priority)
                if interrupt:
                    print(f"[Interrupt] Preempted by {interrupt['id']} ({interrupt['source']})")
                    return {
                        "status": "preempted",
                        "interrupt_id": interrupt["id"],
                        "iteration": self.current_iteration,
                        "history": self._get_history_summary(),
                    }

                elapsed = time.time() - self.start_time
                if elapsed > self.timeout:
                    self.status = ExecutionStatus.TIMEOUT
                    return {
                        "status": "timeout",
                        "elapsed": elapsed,
                        "iteration": self.current_iteration,
                        "history": self._get_history_summary(),
                    }

                # Phase 1: Reason (推理)
                try:
                    self.status = ExecutionStatus.REASONING
                    reasoning = await self.reasoning_fn(task, context)
                    if isinstance(reasoning, ReasoningResult):
                        self.reasoning_history.append(reasoning)
                    else:
                        self.reasoning_history.append(
                            ReasoningResult(**reasoning)
                            if isinstance(reasoning, dict)
                            else ReasoningResult(analysis=str(reasoning))
                        )
                except Exception as e:
                    return self._handle_error("reason", e, task, context)

                # Phase 2: Act (行动) - 前置治理拦截
                try:
                    self.status = ExecutionStatus.ACTING

                    if self.governor and ActionIntent:
                        action_intent = ActionIntent(
                            id=f"{context.task_id}-act-{self.current_iteration}",
                            actor=context.metadata.get("actor", "Unknown"),
                            target_path=context.metadata.get(
                                "target_path", "08-infrastructure/02-systems"
                            ),
                            operation="execute",
                            target_layer=context.metadata.get("target_layer", 4),
                            reversible=context.metadata.get("reversible", True),
                            priority=context.interrupt_priority,
                        )
                        try:
                            status = self.governor.pre_action_intercept(
                                action_intent,
                                self.actor_layer,
                            )
                            if status != ActionStatus.PERMITTED:
                                return {
                                    "status": "governance_denied",
                                    "reason": f"Action blocked: {status.value}",
                                    "iteration": self.current_iteration,
                                }
                        except Exception as gov_error:
                            if hasattr(gov_error, "to_dict"):
                                violation = gov_error.to_dict()
                            else:
                                violation = {"error": str(gov_error)}
                            return {
                                "status": "governance_violation",
                                "violation": violation,
                                "iteration": self.current_iteration,
                            }

                    action = await self.action_fn(reasoning, context)
                    if isinstance(action, ActionResult):
                        self.action_history.append(action)
                    else:
                        self.action_history.append(
                            ActionResult(**action)
                            if isinstance(action, dict)
                            else ActionResult(action_type=str(action))
                        )
                except Exception as e:
                    return self._handle_error("act", e, task, context)

                # Phase 3: Observe (观察)
                try:
                    self.status = ExecutionStatus.OBSERVING
                    observation = await self.observe_fn(action, context)
                    if isinstance(observation, ObservationResult):
                        self.observation_history.append(observation)
                    else:
                        self.observation_history.append(
                            ObservationResult(**observation)
                            if isinstance(observation, dict)
                            else ObservationResult(observation=str(observation))
                        )
                except Exception as e:
                    return self._handle_error("observe", e, task, context)

                # Phase 4: Reflect (反思)
                try:
                    self.status = ExecutionStatus.REFLECTING
                    reflection = await self.reflect_fn(reasoning, action, observation, context)
                    if isinstance(reflection, ReflectionResult):
                        self.reflection_history.append(reflection)
                        reflection_dict = {
                            "confidence": reflection.confidence,
                            "needs_replan": reflection.needs_replan,
                        }
                    else:
                        self.reflection_history.append(
                            ReflectionResult(**reflection)
                            if isinstance(reflection, dict)
                            else reflection  # 已经是 ReflectionResult
                        )
                        # 统一转换为字典用于后续处理
                        reflection_dict = (
                            reflection
                            if isinstance(reflection, dict)
                            else {
                                "confidence": getattr(reflection, "confidence", 0.0),
                                "needs_replan": getattr(reflection, "needs_replan", False),
                            }
                        )

                    # 检查是否需要重规划
                    if reflection_dict.get("needs_replan", False):
                        self.status = ExecutionStatus.REPLANNING
                        # 重规划逻辑 — increment before continue to avoid infinite loop
                        self.current_iteration += 1
                        task = await self._replan(task, observation, context)
                        continue

                    # 检查是否完成 (置信度在有效区间)
                    confidence = reflection_dict.get("confidence", 0.0)
                    if confidence >= self.confidence_threshold:
                        self.status = ExecutionStatus.COMPLETED
                        return self._finalize(reflection)

                    # 置信度低于阈值，视为失败
                    if confidence < self.min_confidence:
                        self.status = ExecutionStatus.FAILED
                        return self._finalize(reflection)

                except Exception as e:
                    return self._handle_error("reflect", e, task, context)

                self.current_iteration += 1

            # 达到最大迭代次数
            self.status = ExecutionStatus.FAILED
            return {
                "status": "max_iterations_reached",
                "iteration": self.current_iteration,
                "history": self._get_history_summary(),
            }

        except Exception as e:
            self.status = ExecutionStatus.FAILED
            return {
                "status": "unexpected_error",
                "error": str(e),
                "iteration": self.current_iteration,
            }

    async def _replan(self, task: dict, observation: Any, context: ReActContext) -> dict:
        """重规划任务"""
        # 简单实现：基于观察结果调整任务
        if isinstance(observation, dict):
            adjustments = observation.get("adjustment_suggestions", [])
            if adjustments:
                task["adjustments"] = adjustments
        return task

    def _finalize(self, reflection: Any) -> dict:
        """完成执行，返回最终结果"""
        if isinstance(reflection, dict):
            confidence = reflection.get("confidence", 0.0)
            reflection_output = reflection
        else:
            confidence = getattr(reflection, "confidence", 0.0)
            reflection_output = {"confidence": confidence}

        return {
            "status": self.status.value,
            "confidence": confidence,
            "iterations": self.current_iteration,
            "reasoning_count": len(self.reasoning_history),
            "action_count": len(self.action_history),
            "observation_count": len(self.observation_history),
            "reflection": reflection_output,
        }

    def _handle_error(
        self, phase: str, error: Exception, task: dict, context: ReActContext
    ) -> dict:
        """处理执行过程中的异常"""
        error_type = type(error).__name__

        # 常见错误处理策略
        error_handlers = {
            "RateLimitError": {"action": "retry", "wait": 60},
            "TimeoutError": {"action": "skip", "continue": True},
            "PermissionError": {"action": "fail", "continue": False},
            "ConnectionError": {"action": "retry", "wait": 30},
            "ValueError": {"action": "fail", "continue": False},
        }

        handler = error_handlers.get(error_type, {"action": "fail", "continue": False})

        self.status = ExecutionStatus.FAILED

        return {
            "status": "error",
            "phase": phase,
            "error_type": error_type,
            "error_message": str(error),
            "action": handler["action"],
            "can_continue": handler.get("continue", False),
            "iteration": self.current_iteration,
        }

    def _get_history_summary(self) -> dict:
        """获取历史摘要"""
        return {
            "reasoning_count": len(self.reasoning_history),
            "action_count": len(self.action_history),
            "observation_count": len(self.observation_history),
            "reflection_count": len(self.reflection_history),
        }

    # ===== 默认实现 =====

    async def _default_reasoning(self, task: dict, context: ReActContext) -> ReasoningResult:
        """默认推理实现 (LLM stub — replace for production).

        LLM Integration Point:
            Inject a real reasoning_fn via ReActLoop(reasoning_fn=...) or create_react_loop().
            Expected interface:
                async def my_reasoning(task: dict, context: ReActContext) -> ReasoningResult:
                    response = await litellm.acompletion(
                        model="claude-3-5-sonnet",
                        messages=[{"role": "user", "content": task.get("description", "")}],
                    )
                    return ReasoningResult(
                        analysis=response.choices[0].message.content,
                        confidence=0.7,
                    )
            Wiring target: HybridCortex.ModelRouter → this fn via closure.
        """
        await asyncio.sleep(0.01)  # simulate latency

        return ReasoningResult(
            analysis=f"分析任务: {task.get('description', 'No description')}",
            plan=[{"step": 1, "action": "analyze"}],
            confidence=0.5,
            needs_tools=[],
        )

    async def _default_action(self, reasoning: Any, context: ReActContext) -> ActionResult:
        """默认行动实现 (LLM stub — replace for production).

        LLM Integration Point:
            Provide action_fn=... to translate reasoning into tool calls.
            Expected interface:
                async def my_action(reasoning: ReasoningResult, ctx: ReActContext) -> ActionResult:
                    tool = pick_tool(reasoning.needs_tools)
                    result = await tool.run(reasoning.plan)
                    return ActionResult(action_type=tool.name, success=result.ok,
                                        execution_result=result.data)
            Wiring target: ToolRegistry / MCP tool executor.
        """
        await asyncio.sleep(0.01)  # simulate latency

        return ActionResult(
            action_type="execute",
            action_params={},
            execution_result={"status": "success"},
            success=True,
        )

    async def _default_observe(self, action: Any, context: ReActContext) -> ObservationResult:
        """默认观察实现 (LLM stub — replace for production).

        LLM Integration Point:
            Provide observe_fn=... to parse tool output into structured observations.
            Expected interface:
                async def my_observe(action: ActionResult, ctx: ReActContext) -> ObservationResult:
                    parsed = parse_tool_output(action.execution_result)
                    return ObservationResult(
                        observation=parsed.summary,
                        success_indicators=parsed.successes,
                        failure_indicators=parsed.failures,
                    )
        """
        await asyncio.sleep(0.01)  # simulate latency

        return ObservationResult(
            observation="Action executed successfully",
            changes_detected=[],
            success_indicators=["action_completed"],
            failure_indicators=[],
        )

    async def _default_reflect(
        self, reasoning: Any, action: Any, observation: Any, context: ReActContext
    ) -> ReflectionResult:
        """默认反思实现"""
        await asyncio.sleep(0.01)  # 模拟反思时间

        # 简单置信度计算
        action_success = (
            action.get("success", False)
            if isinstance(action, dict)
            else getattr(action, "success", False)
        )

        if action_success:
            return ReflectionResult(
                confidence=0.85,
                needs_replan=False,
                reasoning_summary="Action completed successfully",
                quality_score=0.9,
            )
        else:
            return ReflectionResult(
                confidence=0.3,
                needs_replan=True,
                reasoning_summary="Action failed, need to replan",
                quality_score=0.3,
            )


# ===== 便捷函数 =====


def create_react_loop(
    max_iterations: int = 10,
    timeout: float = 300.0,
    confidence_threshold: float = 0.8,
    **custom_fns,
) -> ReActLoop:
    """
    创建 ReAct 循环控制器

    Args:
        max_iterations: 最大迭代次数
        timeout: 超时时间（秒）
        confidence_threshold: 置信度阈值
        **custom_fns: 自定义函数 (reasoning_fn, action_fn, observe_fn, reflect_fn)

    Returns:
        ReActLoop 实例
    """
    return ReActLoop(
        max_iterations=max_iterations,
        timeout=timeout,
        confidence_threshold=confidence_threshold,
        **custom_fns,
    )


# ===== 测试 =====

if __name__ == "__main__":

    async def test_react_loop():
        """测试 ReAct 循环"""
        # 创建上下文
        context = ReActContext(
            task_id="test-001",
            current_state={"step": 0},
            available_tools=["read", "write", "execute"],
            constraints=["安全第一", "遵循协议"],
        )

        # 创建任务
        task = {"description": "测试任务：计算 1+1", "expected_result": 2}

        # 创建 ReAct 循环
        loop = ReActLoop(max_iterations=5, timeout=30.0, confidence_threshold=0.8)

        # 执行
        result = await loop.execute(task, context)

        print("执行结果:")
        print(f"  状态: {result.get('status')}")
        print(f"  迭代次数: {result.get('iterations')}")
        print(f"  置信度: {result.get('confidence')}")
        print(f"  历史: {result.get('history')}")

        return result

    # 运行测试
    result = asyncio.run(test_react_loop())
