"""
Agentic Workflow Engine — 智能体工作流引擎门面
基于 RFC-20260216-AGENTIC-WORKFLOW Phase 5 实现

AgenticWorkflowEngine 作为整个智能体子系统的统一入口，
封装 MemoryManager、ToolRegistry、SkillRegistry、ReActLoop 和 AgentCoordinator，
对外提供单一的 run_task 接口。

使用方式:
    单 Agent 模式（默认）:
        engine = AgenticWorkflowEngine(base_dir=Path("/tmp/agentic"))
        result = await engine.run_task({"description": "分析代码"})

    多 Agent 协作模式:
        result = await engine.run_task(
            task={"description": "代码审查"},
            mode=CollaborationMode.REVIEW,
            agents=[generator, reviewer],
        )
"""

from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Any

# V5 Imports
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))
try:
    from cortex.gene_master import GeneMaster
    from cortex.residual_extractor import ResidualExtractor
    from governance.economy import NectarLedger, ResonanceBucket
    from memory.hive_memory import HiveMemory
    V5_ENABLED = True
except ImportError as e:
    print(f"[Engine] V5 components not fully available: {e}")
    V5_ENABLED = False

from .coordinator import AgentCoordinator, CollaborationMode
from .memory import MemoryManager
from .react_loop import ReActLoop
from .tools import SkillRegistry, ToolRegistry, create_tool_registry


class AgenticWorkflowEngine:
    """
    智能体工作流引擎 — 系统统一入口门面。

    整合五大子系统:
    - MemoryManager:    三层记忆管理（短期/工作/长期）
    - ToolRegistry:     工具注册与发现
    - SkillRegistry:    高级技能注册
    - ReActLoop:        单 Agent ReAct 循环执行器
    - AgentCoordinator: 多 Agent 协作调度器

    通过 run_task 方法自动路由:
    - mode=None  → 单 Agent，委托 ReActLoop.execute
    - mode=<CollaborationMode> → 多 Agent，委托 AgentCoordinator.coordinate
    """

    def __init__(
        self,
        base_dir: Path | None = None,
        worker_id: str = "default",
        max_iterations: int = 10,
        timeout: float = 300.0,
        confidence_threshold: float = 0.8,
        coordinator_timeout: float = 60.0,
    ) -> None:
        """
        初始化智能体工作流引擎。

        Args:
            base_dir: 基础目录，用于记忆持久化。默认为系统临时目录下的 agentic 子目录。
            worker_id: Worker 标识符，用于隔离不同 Worker 的记忆空间。默认 "default"。
            max_iterations: ReAct 循环最大迭代次数。默认 10。
            timeout: ReAct 循环超时时间（秒）。默认 300.0。
            confidence_threshold: ReAct 循环置信度阈值。默认 0.8。
            coordinator_timeout: AgentCoordinator 单 Agent 超时时间（秒）。默认 60.0。
        """
        import tempfile

        self.base_dir: Path = base_dir or Path(tempfile.gettempdir()) / "agentic"
        self.worker_id: str = worker_id
        self.memory: MemoryManager = MemoryManager(
            worker_id=self.worker_id,
            base_dir=self.base_dir,
        )
        self.tool_registry: ToolRegistry = create_tool_registry(include_builtins=True)
        self.skill_registry: SkillRegistry = SkillRegistry()
        self.react_loop: ReActLoop = ReActLoop(
            max_iterations=max_iterations,
            timeout=timeout,
            confidence_threshold=confidence_threshold,
            tool_registry=self.tool_registry,
        )
        self.coordinator: AgentCoordinator = AgentCoordinator(
            timeout=coordinator_timeout,
        )

        # V5 Initialization
        if V5_ENABLED:
            self.v5_memory = HiveMemory()
            self.gene_master = GeneMaster()
            self.extractor = ResidualExtractor()
            self.nectar = NectarLedger(self.v5_memory)
            self.resonance = ResonanceBucket(self.v5_memory)

    async def run_task(
        self,
        task: dict[str, Any],
        mode: CollaborationMode | None = None,
        agents: list[Any] | None = None,
    ) -> dict[str, Any]:
        """
        执行任务 — 引擎的统一入口。

        根据是否提供协作模式自动路由:
        - mode 为 None: 单 Agent 模式，委托 ReActLoop.execute
        - mode 非 None: 多 Agent 协作模式，委托 AgentCoordinator.coordinate

        Args:
            task: 任务描述字典，至少包含 'description' 键。
            mode: 协作模式。None 表示单 Agent 模式。
            agents: Agent 列表，多 Agent 模式必需。
                    每个 agent 需实现 async def execute(task) -> Dict。

        Returns:
            执行结果字典，包含:
            - status: 执行状态
            - result/results: 执行结果
            - mode: 使用的模式 ("single" 或 CollaborationMode 值)
            - engine_metadata: 引擎元信息

        Raises:
            ValueError: 当 mode 非 None 但 agents 为空时。
        """
        # V5 Pre-flight checks
        task.get("trace_id", "default-trace")

        if V5_ENABLED:
            # 1. Hybrid Incubation (RFC-002)
            entropy_seed = self.gene_master.calculate_entropy_seed("device1", "epoch1", "core_values")
            hybrid_prompt = self.gene_master.construct_hybrid_prompt("Worker", "Follow Prime Axiom", "Be helpful", entropy_seed)
            task["_v5_hybrid_prompt"] = hybrid_prompt

            # 2. Economy Staking (RFC-004)
            try:
                self.nectar.stake(self.worker_id, 10.0)
            except ValueError as e:
                return {"status": "failed", "error": f"V5 Economy Blocked: {e}"}

        if mode is not None:
            if not agents:
                raise ValueError(f"agents list is required for collaboration mode '{mode.value}'")
            result = await self.coordinator.coordinate(
                task=task,
                mode=mode,
                agents=agents,
            )
            result["engine_metadata"] = {
                "worker_id": self.worker_id,
                "execution_mode": mode.value,
            }
            return result
        else:
            result = await self.react_loop.execute(task=task)
            result["engine_metadata"] = {
                "worker_id": self.worker_id,
                "execution_mode": "single",
            }

            # V5 Post-flight
            if V5_ENABLED:
                if result.get("status") == "success":
                    self.nectar.mint(self.worker_id, 15.0)
                    # Extract residuals
                    traits = self.extractor.extract_traits(self.extractor.sanitize_transcript(str(result)))
                    result["_v5_residuals"] = traits
                else:
                    self.nectar.slash(self.worker_id, 10.0)

            return result
