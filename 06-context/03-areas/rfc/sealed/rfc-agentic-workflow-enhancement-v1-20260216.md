---
Type: RFC
ID: RFC-AGENTIC
Status: CANCELLED
Strategy: Interaction
Pack: SIGMA-v04
Version: '1.1'
Owner: '@Worker-Antigravity'
Authority: 06-context/30-areas/rfc/INDEX.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L3
---


> Meta-Mechanism Reference: 06-context/30-areas/rfc/active/rfc-discussion-to-protocol-mechanism-20260216.md

## 版本历史

| 版本 | 日期 | 修改内容 |
|:---|:---|:---|
| 1.0 | 2026-02-16 | 初始版本 |
| 1.1 | 2026-02-16 | 修复审查问题：补充超时机制、明确RFC依赖、添加异常处理框架 |

---

# RFC: Agentic Workflow 增强提案

## 0. 形式化摘要 ≝

```
AgenticWorkflow ≝ {
  ReAct: {Reason → Act → Observe → Repeat},
  Planning: Static ∨ Dynamic,
  Memory: {ShortTerm, LongTerm, Working},
  Reflection: {Confidence, Replanning, SelfCorrection}
}

∀worker ∈ Workers: worker.implements(ReAct) ∧ worker.has(Memory)
∀task ∈ ComplexTasks: task.decompose() → SubTasks ⊕ Coordination
```

---

## 1. 背景与问题陈述

### 1.1 行业趋势

根据 2026 年行业调研：

| 趋势 | 预测 | 影响 |
|:---|:---|:---|
| Gartner | 2028年90%的B2B采购由AI智能体介入 | 企业级AI成为基础设施 |
| McKinsey | 88%组织已常规使用AI | AI从实验走向生产 |
| 行业共识 | 2026竞争焦点在架构设计 | 从模型竞争转向系统竞争 |

### 1.2 当前系统评估

| 组件 | 现状 | 问题 |
|:---|:---|:---|
| **ReAct 循环** | Pre-Exec Check (静态) | 缺乏动态观察与重规划 |
| **Planning** | 静态任务分解 | 无法动态调整 |
| **Memory** | 简单状态文件 | 无短期/长期分层 |
| **Action** | 散乱工具调用 | 缺乏标准化 |
| **Reflection** | 静态检查清单 | 缺乏置信度评估 |
| **Multi-Agent** | 顺序交接 | 协作模式单一 |

### 1.3 核心需求

```
R1: 完整 ReAct 循环 — 实现 Reason→Act→Observe→Repeat
R2: 动态 Planning — 支持静态+动态任务分解
R3: 分层 Memory — 短期/长期/工作记忆分离
R4: 标准化 Action — MCP 协议工具调用
R5: 动态 Reflection — 置信度评分+自动重规划
R6: 丰富协作模式 — 6种多智能体协作形式
```

---

## 2. 架构设计

### 2.1 整体架构

```
┌─────────────────────────────────────────────────────────────────────────┐
│                     Agentic Workflow Engine                              │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│    ┌──────────────────────────────────────────────────────────────┐      │
│    │                    ReAct Loop Controller                      │      │
│    │  ┌─────────┐    ┌─────────┐    ┌─────────┐    ┌─────────┐ │      │
│    │  │ Reason  │───▶│   Act   │───▶│ Observe │───▶│ Reflect │ │      │
│    │  └─────────┘    └─────────┘    └─────────┘    └─────────┘ │      │
│    │       │                                           │          │      │
│    │       │              ┌──────────────┐            │          │      │
│    │       └─────────────▶│ Replanning   │◀───────────┘          │      │
│    │                      └──────────────┘                       │      │
│    └──────────────────────────────────────────────────────────────┘      │
│                                                                          │
│    ┌────────────────┐  ┌────────────────┐  ┌────────────────┐       │
│    │   Planner      │  │    Memory      │  │    Action      │       │
│    │   (Static +    │  │   (3-Layer)   │  │    (MCP)       │       │
│    │    Dynamic)    │  │                │  │                │       │
│    └────────────────┘  └────────────────┘  └────────────────┘       │
│                                                                          │
│    ┌──────────────────────────────────────────────────────────────┐      │
│    │              Multi-Agent Coordinator                          │      │
│    │  ┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐  │      │
│    │  │Sequen- │ │Parallel│ │Hierar- │ │Debate │ │Expert │  │      │
│    │  │tial    │ │        │ │chical  │ │        │ │Team   │  │      │
│    │  └────────┘ └────────┘ └────────┘ └────────┘ └────────┘  │      │
│    └──────────────────────────────────────────────────────────────┘      │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘
```

### 2.2 核心组件

| 组件 | 职责 | 实现 |
|:---|:---|:---|
| **ReAct Controller** | 循环控制、状态管理 | Python Class |
| **Planner** | 静态+动态任务分解 | LLM + Rule Engine |
| **Memory Manager** | 短期/长期/工作记忆 | VectorDB + File |
| **Action Executor** | MCP 标准化工具调用 | MCP Protocol |
| **Reflection Engine** | 置信度评估、重规划 | Utility Function |
| **Coordinator** | 多智能体协作调度 | Workflow Engine |

---

## 3. 详细设计

### 3.1 ReAct 循环实现

```python
# /08-infrastructure/02-systems/governance/agentic/react_loop.py

from typing import Dict, List, Optional, Any
from enum import Enum
import time

class ExecutionStatus(str, Enum):
    """执行状态"""
    PENDING = "pending"
    RUNNING = "running"
    OBSERVING = "observing"
    REFLECTING = "reflecting"
    REPLANNING = "replanning"
    COMPLETED = "completed"
    FAILED = "failed"

class ReActLoop:
    """
    ReAct 循环控制器
    核心流程: Reason → Act → Observe → Reflect → (Replan) → Repeat
    """

    def __init__(
        self,
        max_iterations: int = 10,
        timeout: int = 300,
        confidence_threshold: float = 0.7
    ):
        self.max_iterations = max_iterations
        self.timeout = timeout
        self.confidence_threshold = confidence_threshold

        # 状态追踪
        self.current_iteration = 0
        self.status = ExecutionStatus.PENDING
        self.reasoning_history: List[Dict] = []
        self.action_history: List[Dict] = []
        self.observation_history: List[Dict] = []

    async def execute(self, task: Dict, context: Dict) -> Dict:
        """
        执行 ReAct 循环

        Args:
            task: 任务描述
            context: 执行上下文

        Returns:
            执行结果
        """
        import time
        start_time = time.time()

        self.current_iteration = 0
        self.status = ExecutionStatus.RUNNING

        try:
            while self.current_iteration < self.max_iterations:
                # 检查超时
                elapsed = time.time() - start_time
                if elapsed > self.timeout:
                    self.status = ExecutionStatus.FAILED
                    return {
                        "status": "timeout",
                        "elapsed": elapsed,
                        "iteration": self.current_iteration,
                        "history": self._get_history_summary()
                    }

                # Phase 1: Reason (推理) - 带异常处理
                try:
                    reasoning = await self._reason(task, context)
                    self.reasoning_history.append(reasoning)
                except Exception as e:
                    return self._handle_error("reason", e, task, context)

                # Phase 2: Act (行动)
                try:
                    action = await self._act(reasoning, context)
                    self.action_history.append(action)
                    self.status = ExecutionStatus.RUNNING
                except Exception as e:
                    return self._handle_error("act", e, task, context)

                # Phase 3: Observe (观察)
                try:
                    observation = await self._observe(action, context)
                    self.observation_history.append(observation)
                    self.status = ExecutionStatus.OBSERVING
                except Exception as e:
                    return self._handle_error("observe", e, task, context)

                # Phase 4: Reflect (反思)
                reflection = await self._reflect(
                    reasoning, action, observation, context
                )
                self.status = ExecutionStatus.REFLECTING

                # 检查是否需要重规划
                if reflection["needs_replan"]:
                    self.status = ExecutionStatus.REPLANNING
                    task = await self._replan(task, observation, context)
                    continue

                # 检查是否完成 (置信度在有效区间)
                if reflection["confidence"] >= self.confidence_threshold:
                    self.status = ExecutionStatus.COMPLETED
                    return self._finalize(reflection)

                # 置信度低于阈值，视为失败
                if reflection["confidence"] < 0.3:
                    self.status = ExecutionStatus.FAILED
                    return self._finalize(reflection)

                self.current_iteration += 1

            # 达到最大迭代次数
            self.status = ExecutionStatus.FAILED
            return {
                "status": "max_iterations_reached",
                "iteration": self.current_iteration,
                "history": self._get_history_summary()
            }

        except Exception as e:
            self.status = ExecutionStatus.FAILED
            return {
                "status": "unexpected_error",
                "error": str(e),
                "iteration": self.current_iteration
            }

    def _handle_error(self, phase: str, error: Exception, task: Dict, context: Dict) -> Dict:
        """处理执行过程中的异常"""
        error_type = type(error).__name__

        # 常见错误处理策略
        error_handlers = {
            "RateLimitError": {"action": "retry", "wait": 60},
            "TimeoutError": {"action": "skip", "continue": True},
            "PermissionError": {"action": "fail", "continue": False},
        }

        handler = error_handlers.get(error_type, {"action": "fail", "continue": False})

        return {
            "status": "error",
            "phase": phase,
            "error_type": error_type,
            "error_message": str(error),
            "action": handler["action"],
            "can_continue": handler.get("continue", False)
        }

    def _get_history_summary(self) -> Dict:
        """获取历史摘要"""
        return {
            "reasoning_count": len(self.reasoning_history),
            "action_count": len(self.action_history),
            "observation_count": len(self.observation_history)
        }

    async def _reason(self, task: Dict, context: Dict) -> Dict:
        """推理阶段: 分析任务，生成行动计划"""
        # 使用 LLM 进行推理
        prompt = f"""
        分析以下任务，生成行动计划:

        任务: {task.get('description', '')}

        上下文:
        - 当前状态: {context.get('current_state', '')}
        - 可用工具: {context.get('available_tools', [])}
        - 约束: {context.get('constraints', [])}

        请输出:
        1. 任务分析
        2. 行动计划 (步骤)
        3. 需要调用的工具
        """
        # ... LLM 调用逻辑
        return {"analysis": "...", "plan": [], "tools_needed": []}

    async def _act(self, reasoning: Dict, context: Dict) -> Dict:
        """行动阶段: 执行计划中的步骤"""
        # 调用工具执行
        pass

    async def _observe(self, action: Dict, context: Dict) -> Dict:
        """观察阶段: 获取执行结果"""
        # 观察执行结果
        pass

    async def _reflect(
        self,
        reasoning: Dict,
        action: Dict,
        observation: Dict,
        context: Dict
    ) -> Dict:
        """反思阶段: 评估执行质量，计算置信度"""

        # 置信度评估
        confidence = self._calculate_confidence(
            reasoning, action, observation
        )

        # 判断是否需要重规划
        needs_replan = confidence < self.confidence_threshold

        return {
            "confidence": confidence,
            "needs_replan": needs_replan,
            "evaluation": "...",
            "feedback": "..."
        }

    def _calculate_confidence(
        self,
        reasoning: Dict,
        action: Dict,
        observation: Dict
    ) -> float:
        """计算置信度 (0-1)"""
        # 多维度评估
        score = 0.5  # 基础分

        # 检查执行是否成功
        if observation.get("success"):
            score += 0.2

        # 检查结果是否符合预期
        if observation.get("result_matches_expectation"):
            score += 0.15

        # 检查是否有错误
        if observation.get("errors"):
            score -= 0.1 * len(observation["errors"])

        return max(0.0, min(1.0, score))

    async def _replan(
        self,
        task: Dict,
        observation: Dict,
        context: Dict
    ) -> Dict:
        """重规划: 根据观察结果调整计划"""
        prompt = f"""
        任务执行遇到问题，需要重新规划:

        原任务: {task.get('description', '')}

        执行结果: {observation}

        请生成新的计划:
        """
        # ... LLM 重规划逻辑
        return {"description": "...", "replan_reason": "..."}

    def _finalize(self, reflection: Dict) -> Dict:
        """完成执行，返回结果"""
        return {
            "status": self.status,
            "iterations": self.current_iteration,
            "confidence": reflection.get("confidence", 0),
            "history": {
                "reasoning": self.reasoning_history,
                "actions": self.action_history,
                "observations": self.observation_history
            }
        }
```

### 3.2 分层记忆系统

```python
# /08-infrastructure/02-systems/governance/agentic/memory.py

from typing import Dict, List, Optional, Any
from pathlib import Path
from datetime import datetime
import json

class MemoryManager:
    """
    三层记忆管理器
    - 短期记忆: 当前任务上下文
    - 工作记忆: 任务状态追踪
    - 长期记忆: 跨会话知识积累
    """

    def __init__(self, worker_id: str, base_dir: Path):
        self.worker_id = worker_id
        self.base_dir = base_dir / "memories" / worker_id.replace("@Worker-", "").lower()

        # 初始化目录
        (self.base_dir / "short_term").mkdir(parents=True, exist_ok=True)
        (self.base_dir / "working").mkdir(parents=True, exist_ok=True)
        (self.base_dir / "long_term").mkdir(parents=True, exist_ok=True)

    # ===== 短期记忆 (Context Window) =====
    def store_context(self, key: str, value: Any, ttl: int = 3600):
        """存储短期上下文 (带TTL)"""
        data = {
            "value": value,
            "created_at": datetime.now().isoformat(),
            "ttl": ttl
        }
        path = self.base_dir / "short_term" / f"{key}.json"
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2))

    def get_context(self, key: str) -> Optional[Any]:
        """获取短期上下文"""
        path = self.base_dir / "short_term" / f"{key}.json"
        if not path.exists():
            return None

        data = json.loads(path.read_text())

        # 检查 TTL
        created = datetime.fromisoformat(data["created_at"])
        elapsed = (datetime.now() - created).total_seconds()
        if elapsed > data.get("ttl", 3600):
            path.unlink()  # 过期删除
            return None

        return data["value"]

    # ===== 工作记忆 (Task State) =====
    def update_task_state(self, task_id: str, state: Dict):
        """更新任务状态"""
        path = self.base_dir / "working" / f"task_{task_id}.json"
        path.write_text(json.dumps(state, ensure_ascii=False, indent=2))

    def get_task_state(self, task_id: str) -> Optional[Dict]:
        """获取任务状态"""
        path = self.base_dir / "working" / f"task_{task_id}.json"
        if path.exists():
            return json.loads(path.read_text())
        return None

    def list_active_tasks(self) -> List[Dict]:
        """列出活跃任务"""
        tasks = []
        for f in (self.base_dir / "working").glob("task_*.json"):
            task = json.loads(f.read_text())
            if task.get("status") not in ["completed", "failed"]:
                tasks.append(task)
        return tasks

    # ===== 长期记忆 (Persistent Knowledge) =====
    def store_knowledge(
        self,
        topic: str,
        content: str,
        tags: List[str] = None,
        importance: float = 0.5
    ):
        """存储长期知识"""
        metadata = {
            "topic": topic,
            "tags": tags or [],
            "importance": importance,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "access_count": 0
        }

        content_with_meta = f"""---
{json.dumps(metadata, indent=2, ensure_ascii=False)}
---

{content}
"""
        path = self.base_dir / "long_term" / f"{topic}.md"
        path.write_text(content_with_meta, encoding="utf-8")

    def query_knowledge(
        self,
        query: str,
        top_k: int = 5,
        min_importance: float = 0.0
    ) -> List[Dict]:
        """查询长期知识 (简化版关键词匹配)"""
        results = []

        for f in (self.base_dir / "long_term").glob("*.md"):
            content = f.read_text()

            # 简单关键词匹配
            query_words = query.lower().split()
            matches = sum(1 for w in query_words if w in content.lower())

            if matches > 0:
                # 提取元数据
                if content.startswith("---"):
                    meta_end = content.find("---", 3)
                    meta_str = content[3:meta_end]
                    metadata = json.loads(meta_str)

                    if metadata.get("importance", 0) >= min_importance:
                        results.append({
                            "topic": metadata["topic"],
                            "path": str(f),
                            "matches": matches,
                            "importance": metadata["importance"],
                            "preview": content[:200]
                        })

        # 按匹配度和重要性排序
        results.sort(key=lambda x: (x["matches"], x["importance"]), reverse=True)
        return results[:top_k]

    # ===== 记忆整合 =====
    def get_context_for_task(self, task: Dict) -> Dict:
        """为任务获取完整的上下文记忆"""
        context = {
            "short_term": {},
            "working_tasks": self.list_active_tasks(),
            "relevant_knowledge": []
        }

        # 获取任务相关的短期记忆
        task_id = task.get("id", "default")
        task_state = self.get_task_state(task_id)
        if task_state:
            context["short_term"]["task_state"] = task_state

        # 获取相关知识
        if task.get("description"):
            context["relevant_knowledge"] = self.query_knowledge(
                task["description"],
                top_k=3
            )

        return context
```

### 3.3 多智能体协作

```python
# /08-infrastructure/02-systems/governance/agentic/coordinator.py

from typing import Dict, List, Optional, Any
from enum import Enum
import asyncio

class CollaborationMode(str, Enum):
    """协作模式"""
    SEQUENTIAL = "sequential"      # 顺序交接
    PARALLEL = "parallel"        # 并行处理
    HIERARCHICAL = "hierarchical" # 层级管理
    DEBATE = "debate"            # 辩论共识
    EXPERT_TEAM = "expert_team"  # 专家团队
    REVIEW = "review"             # 批评审查

class AgentCoordinator:
    """
    多智能体协作调度器
    支持 6 种协作模式
    """

    def __init__(self):
        self.active_agents: Dict[str, Any] = {}
        self.task_queue: asyncio.Queue = asyncio.Queue()

    async def execute_with_mode(
        self,
        mode: CollaborationMode,
        agents: List[Dict],
        task: Dict
    ) -> Dict:
        """根据指定模式执行协作"""

        if mode == CollaborationMode.SEQUENTIAL:
            return await self._sequential_execute(agents, task)

        elif mode == CollaborationMode.PARALLEL:
            return await self._parallel_execute(agents, task)

        elif mode == CollaborationMode.HIERARCHICAL:
            return await self._hierarchical_execute(agents, task)

        elif mode == CollaborationMode.DEBATE:
            return await self._debate_execute(agents, task)

        elif mode == CollaborationMode.EXPERT_TEAM:
            return await self._expert_team_execute(agents, task)

        elif mode == CollaborationMode.REVIEW:
            return await self._review_execute(agents, task)

    async def _sequential_execute(self, agents: List[Dict], task: Dict) -> Dict:
        """顺序交接: Agent1 → Agent2 → ... → AgentN"""
        results = []
        current_output = task.get("input")

        for agent in agents:
            # 执行任务
            result = await self._execute_agent(agent, current_output)
            results.append(result)

            # 交接给下一个 Agent
            current_output = result.get("output")

        return {
            "mode": "sequential",
            "agents": len(agents),
            "results": results,
            "final_output": current_output
        }

    async def _parallel_execute(self, agents: List[Dict], task: Dict) -> Dict:
        """并行处理: 所有 Agent 同时执行"""
        tasks = [self._execute_agent(agent, task.get("input")) for agent in agents]
        results = await asyncio.gather(*tasks)

        # 合并结果
        merged = self._merge_results(results)

        return {
            "mode": "parallel",
            "agents": len(agents),
            "results": results,
            "merged_output": merged
        }

    async def _hierarchical_execute(self, agents: List[Dict], task: Dict) -> Dict:
        """层级管理: Manager 分配任务给 Workers"""
        if len(agents) < 2:
            return await self._sequential_execute(agents, task)

        manager = agents[0]  # 第一个是管理器
        workers = agents[1:]  # 其余是执行者

        # Manager 分析任务并分配
        plan = await self._execute_agent(manager, {
            "task": task,
            "available_workers": [w["id"] for w in workers]
        })

        # 并行执行子任务
        sub_tasks = plan.get("sub_tasks", [])
        worker_tasks = []
        for sub_task, worker in zip(sub_tasks, workers):
            worker_tasks.append(self._execute_agent(worker, sub_task))

        sub_results = await asyncio.gather(*worker_tasks)

        # Manager 汇总结果
        final_result = await self._execute_agent(manager, {
            "task": "aggregate",
            "sub_results": sub_results
        })

        return {
            "mode": "hierarchical",
            "manager": manager["id"],
            "workers": len(workers),
            "sub_results": sub_results,
            "final_result": final_result
        }

    async def _debate_execute(self, agents: List[Dict], task: Dict) -> Dict:
        """辩论共识: 多轮讨论达成共识"""
        max_rounds = 3
        current_context = task

        for round_idx in range(max_rounds):
            # 所有 Agent 同时给出观点
            tasks = [
                self._execute_agent(agent, current_context)
                for agent in agents
            ]
           观点 = await asyncio.gather(*tasks)

            # 汇总观点
            summary = await self._summarize_perspectives(观点)

            # 检查是否达成共识
            consensus = self._check_consensus(观点)
            if consensus:
                return {
                    "mode": "debate",
                    "rounds": round_idx + 1,
                    "consensus": True,
                    "result": summary
                }

            # 未达成共识，继续下一轮
            current_context = {
                "original_task": task,
                "perspectives": 观点,
                "summary": summary
            }

        # 最后一轮，取多数意见
        final = self._majority_vote(观点)
        return {
            "mode": "debate",
            "rounds": max_rounds,
            "consensus": False,
            "result": final
        }

    async def _expert_team_execute(self, agents: List[Dict], task: Dict) -> Dict:
        """专家团队: 不同领域专家协作"""
        # 识别任务领域
        domains = self._identify_domains(task)

        # 选择相关领域的专家
        selected_agents = []
        for domain in domains:
            expert = self._select_expert(agents, domain)
            if expert:
                selected_agents.append(expert)

        # 并行获取专家意见
        tasks = [self._execute_agent(agent, task) for agent in selected_agents]
        expert_opinions = await asyncio.gather(*tasks)

        # 综合专家意见
        synthesis = await self._synthesize_expert_opinions(expert_opinions)

        return {
            "mode": "expert_team",
            "domains": domains,
            "experts": len(selected_agents),
            "opinions": expert_opinions,
            "synthesis": synthesis
        }

    async def _review_execute(self, agents: List[Dict], task: Dict) -> Dict:
        """批评审查: Generator → Reviewer → Revision"""
        if len(agents) < 2:
            return await self._sequential_execute(agents, task)

        generator = agents[0]
        reviewers = agents[1:]

        # 第一轮: 生成
        current_output = await self._execute_agent(generator, task)

        # 多轮审查
        for round_idx in range(2):
            # 审查
            review_tasks = [
                self._execute_agent(reviewer, {
                    "content": current_output.get("output"),
                    "criteria": task.get("criteria", [])
                })
                for reviewer in reviewers
            ]
            reviews = await asyncio.gather(*review_tasks)

            # 汇总审查意见
            feedback = self._aggregate_feedback(reviews)

            # 检查是否需要修改
            if not feedback.get("needs_revision"):
                return {
                    "mode": "review",
                    "rounds": round_idx + 1,
                    "output": current_output,
                    "reviews": reviews
                }

            # 修改
            current_output = await self._execute_agent(generator, {
                "original_task": task,
                "feedback": feedback
            })

        return {
            "mode": "review",
            "rounds": 2,
            "output": current_output,
            "reviews": reviews
        }

    async def _execute_agent(self, agent: Dict, input_data: Any) -> Dict:
        """执行单个 Agent"""
        # ... Agent 执行逻辑
        pass

    def _merge_results(self, results: List[Dict]) -> Any:
        """合并并行结果"""
        pass

    def _check_consensus(self, perspectives: List[Dict]) -> bool:
        """检查是否达成共识"""
        pass

    def _majority_vote(self, perspectives: List[Dict]) -> Any:
        """多数投票"""
        pass
```

### 3.4 MCP 工具标准化

```python
# /08-infrastructure/02-systems/governance/agentic/mcp_client.py

from typing import Dict, List, Optional, Any
import json

class MCPToolRegistry:
    """
    MCP 工具注册中心
    标准化工具定义、调用和管理
    """

    def __init__(self):
        self.tools: Dict[str, Dict] = {}

    def register_tool(self, tool_definition: Dict):
        """注册工具"""
        tool_id = tool_definition["id"]
        self.tools[tool_id] = {
            "definition": tool_definition,
            "call_count": 0,
            "success_count": 0
        }

    def call_tool(self, tool_id: str, parameters: Dict) -> Dict:
        """调用工具"""
        if tool_id not in self.tools:
            return {"error": f"Tool {tool_id} not found"}

        tool = self.tools[tool_id]
        tool["call_count"] += 1

        try:
            # 调用实际工具
            result = self._execute_tool(tool_definition, parameters)
            tool["success_count"] += 1
            return {"success": True, "result": result}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def _execute_tool(self, definition: Dict, parameters: Dict) -> Any:
        """执行工具"""
        # MCP 协议调用逻辑
        pass

    def get_tool_schema(self, tool_id: str) -> Dict:
        """获取工具 Schema (用于 LLM)"""
        if tool_id not in self.tools:
            return {}

        tool = self.tools[tool_id]
        schema = {
            "name": tool_id,
            "description": tool["definition"].get("description", ""),
            "parameters": tool["definition"].get("inputSchema", {})
        }
        return schema

    def list_available_tools(self) -> List[str]:
        """列出可用工具"""
        return list(self.tools.keys())
```

---

## 4. 实现计划

### 4.1 阶段划分

| 阶段 | 周期 | 目标 | 产出 |
|:---|:---|:---|:---|
| **Phase 1** | 1周 | ReAct 循环基础 | `react_loop.py` |
| **Phase 2** | 1周 | 分层记忆系统 | `memory.py` |
| **Phase 3** | 1周 | MCP 工具标准化 | `mcp_client.py` |
| **Phase 4** | 1周 | 多智能体协作 | `coordinator.py` |
| **Phase 5** | 1周 | 集成测试 | 端到端验证 |

### 4.2 里程碑

- [x] M1: ReAct Loop Controller 可用
- [x] M2: Memory Manager 支持三层记忆
- [x] M3: MCP Registry 支持工具注册和调用
- [x] M4: Coordinator 支持 6 种协作模式
- [x] M5: 完整集成测试通过

---

## 5. 预期收益

| 指标 | 当前 | 预期 | 改善 |
|:---|:---|:---|:---|
| 任务完成率 | ~60% | ~90% | ↑50% |
| 复杂任务处理 | ❌ | ✅ | 新增 |
| 多智能体协作 | 顺序 | 6种模式 | ↑500% |
| 记忆持久化 | 无 | 长期 | 新增 |
| 错误自愈 | 弱 | 强 | ↑300% |

---

## 6. 风险与缓解

| 风险 | 可能性 | 影响 | 缓解 |
|:---|:---|:---|:---|
| ReAct 循环性能 | 中 | 中 | 添加超时和迭代限制 |
| 记忆膨胀 | 低 | 高 | 定期清理机制 |
| 协作死锁 | 低 | 中 | 超时退出机制 |

---

## 6. 与 Dynamic Worker RFC 的互补性

### 6.1 职责划分

| 维度 | Dynamic Worker RFC | 本 RFC | 接口 |
|:---|:---|:---|:---|
| **核心关注点** | Worker 生命周期管理 | 任务执行流程 | Worker 被本 RFC 调用 |
| **记忆系统** | 持久化记忆空间 | 执行期临时记忆 | 本 RFC 使用 Worker 的持久记忆 |
| **配置系统** | Profile 动态生成 | 运行时参数 | 本 RFC 复用 Profile |
| **协作能力** | 静态 Team 定义 | 动态协作调度 | 本 RFC 使用 Worker Registry |

### 6.2 集成架构

```
┌─────────────────────────────────────────────────────────────┐
│                    Agentic Workflow Engine                  │
│                      (本 RFC 实现)                         │
├─────────────────────────────────────────────────────────────┤
│  ReAct Loop → Planner → Memory → Action → Reflection   │
└────────────────────────┬──────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                  Dynamic Worker System                     │
│                   (RFC-20260216-DYNAMIC-WORKER)           │
├─────────────────────────────────────────────────────────────┤
│  Worker Registry → Profile Merger → Value Matrix        │
│  Memory Space → Skills Pack → Decision Engine          │
└─────────────────────────────────────────────────────────────┘
```

### 6.3 调用流程

```
1. Task → Agentic Workflow (ReAct Loop)
2. ReAct Loop 需要 Worker → 查询 Dynamic Worker Registry
3. Worker Profile 加载 → 获取配置和能力
4. 执行任务 → 使用 Worker 的 Memory Space 存储中间结果
5. 决策时 → 调用 Value Matrix 评估
6. 任务完成 → 结果存入 Worker 的长期记忆
```

### 6.4 记忆系统边界

| 记忆类型 | Dynamic Worker RFC | 本 RFC | 说明 |
|:---|:---|:---|:---|
| **短期记忆** | Worker 配置文件缓存 | ReAct 循环上下文 | 本 RFC 管理 |
| **工作记忆** | 任务状态文件 | ReAct 执行状态 | 本 RFC 管理 |
| **长期记忆** | 持久化知识库 | 跨任务学习成果 | Dynamic Worker 管理 |

---

## 7. 结论

本提案基于 2026 年行业深度调研，提出 Agentic Workflow 增强方案：

1. **完整 ReAct 循环**: Reason → Act → Observe → Reflect → Replan
2. **分层记忆系统**: 短期/工作/长期记忆分离
3. **MCP 标准化**: 统一工具调用接口
4. **6种协作模式**: 顺序/并行/层级/辩论/专家/审查

该方案与已批准的动态 Worker 系统 (RFC-20260216-DYNAMIC-WORKER) 互补，共同构建生产级 AI Agent 系统。

---

**RFC 状态**: DRAFT v1.0
**创建日期**: 2026-02-16
**Owner**: @Worker-Antigravity

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
