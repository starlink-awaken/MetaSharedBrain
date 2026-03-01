---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 04-governance/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L2
---


## 0. 形式化摘要 ≝

```
Multiworkerframework ≝ { ... }
```





---


# 多Worker协作框架 (Multi-Worker Collaboration Framework)

**L-1约束**: 协作能力由L-1维度(Will/Constraint)定义，本框架为具体实现

---

> ⚠️ **重要**: 本框架的协作能力**源自L-1维度的理论定义**，而非独立存在。
> 若本框架失效，可按L-1规范重建。

---

## 形式化摘要 ≝

```
MultiWorkerFramework : System
内涵  ≝ {Coordinator, Specialist, WorkerGroup, MessageBus}
外延  ≝ {w | w ∈ Agent ∧ canCollaborate(w) ∧ canDelegate(w)}
公理  ≝
    (A1) ∀task ∈ Task: decompose(task) → SubTask*
    (A2) ∀subtask ∈ SubTask: match(subtask) → Worker*
    (A3) ∀worker ∈ Worker: assess(subtask) → {accept, delegate, reject}
    (A4) delegate(worker, subtask) → WorkerGroup ∨ Independent
依赖  ⊣ {METAX, Will, Constraint}
衍化  ⊢ {TaskExecution, ResultAggregation}
```

---

## 约束层级 🟠

> **本框架约束**: 🟠 STRICT — 必须遵守
>
> 本框架定义多Worker协作的规范流程。

---

## 1. 框架架构

### 1.1 核心组件

```
┌─────────────────────────────────────────────────────────────────────┐
│                        METAX 入口层                                  │
│                    (/演化 /推演 /落地 /实施)                         │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────────┐
│                      任务协调层 (Coordinator)                        │
│   ┌───────────────┬───────────────┬───────────────┐                │
│   │ TaskAnalyzer  │ WorkerMatcher│ PlanGenerator│                │
│   └───────────────┴───────────────┴───────────────┘                │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────────┐
│                      消息总线 (MessageBus)                           │
│   ACP协议栈: {Task, Result, Status, Delegate, Confirm}            │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────────┐
│                      Worker执行层                                    │
│   ┌─────────┐   ┌─────────┐   ┌─────────┐   ┌─────────┐          │
│   │Worker A │   │Worker B │   │Worker C │   │Worker N │          │
│   │(专业型) │   │(协调型) │   │(研究型) │   │(执行型) │          │
│   └─────────┘   └─────────┘   └─────────┘   └─────────┘          │
└─────────────────────────────────────────────────────────────────────┘
```

### 1.2 层级映射

| 框架层级 | L-1维度              | 对应协议    |
| :------- | :------------------- | :---------- |
| 入口层   | Will (意志论)        | METAX       |
| 协调层   | Cognition (认知论)   | A2A Task    |
| 消息层   | Semiosis (语言论)    | ACP Message |
| 执行层   | Fabrication (构建论) | MCP Tools   |

### 1.3 L-1 协作能力定义

> ⚠️ **本框架的协作能力源自L-1维度的理论定义**

| L-1维度         | 协作能力定义                   | 本框架实现           |
| :-------------- | :----------------------------- | :------------------- |
| **Will**        | 协作源于意志：意图驱动协作发生 | 任务分发基于意图识别 |
| **Constraint**  | 协作受限于约束：资源/规则/边界 | 资源预算、权限控制   |
| **Cognition**   | 协作需要认知：理解→推理→决策   | 任务分析、Worker匹配 |
| **Fabrication** | 协作产出构建：分工→执行→验证   | 子任务执行、结果聚合 |

### 1.4 自愈机制

```
若本框架(L2)失效：
    ↓
按L-1维度原则重建：
    ├── Will: 明确协作意图
    ├── Constraint: 定义资源边界
    ├── Cognition: 设计协作认知流程
    └── Fabrication: 实现具体协议
```

---

## 2. 协作流程

### 2.1 任务流转

```
用户输入
    ↓
[METAX]
    ↓ 解析命令
任务分析 (TaskAnalyzer)
    ↓ 拆解任务
子任务生成 (SubTask*)
    ↓ 匹配Worker
Worker匹配 (WorkerMatcher)
    ↓ 下发任务
任务分发 (TaskDistribution)
    ↓
[Worker执行]
    ↓ 自主决策
决策节点: {独立完成 | 构建Worker组 | 拒绝}
    ↓
结果聚合 (ResultAggregation)
    ↓
输出交付
```

### 2.2 任务分析

```python
# 任务分析伪代码
def analyze_task(user_input):
    # 1. 提取任务类型
    task_type = classify_task(user_input)  # research/implement/review/design

    # 2. 复杂度评估
    complexity = assess_complexity(user_input)

    # 3. 依赖分析
    dependencies = analyze_dependencies(task_type)

    # 4. 资源需求
    resource_requirements = assess_resources(task_type)

    # 5. 生成子任务
    subtasks = decompose(task_type, complexity, dependencies)

    return {
        "task_type": task_type,
        "complexity": complexity,
        "subtasks": subtasks,
        "resources": resource_requirements
    }
```

### 2.3 Worker匹配

```python
# Worker匹配伪代码
def match_workers(subtasks, available_workers):
    assignments = []

    for subtask in subtasks:
        # 1. 筛选能力匹配
        candidates = filter_by_capability(
            available_workers,
            subtask.required_capabilities
        )

        # 2. 负载均衡
        candidates = sort_by_load(candidates)

        # 3. 选择最佳Worker
        selected = candidates[0]

        assignments.append({
            "subtask": subtask,
            "worker": selected,
            "confidence": calculate_confidence(selected, subtask)
        })

    return assignments
```

---

## 3. Worker自主决策

### 3.1 决策流程

每个Worker收到任务后，自主执行决策流程：

```
收到任务
    ↓
[自主决策引擎]
    ↓
┌──────────────────────────────────────────┐
│  评估任务                               │
│  ├── 能力匹配度                         │
│  ├── 资源需求                           │
│  ├── 时间窗口                           │
│  └── 优先级冲突                         │
└──────────────────────────────────────────┘
    ↓
┌─────────────────┬───────────────────────┐
│   评估通过       │    评估不通过          │
├─────────────────┼───────────────────────┤
│  ↓ 继续         │    ↓ 拒绝/委托        │
│  是否需要协作？  │    └── 返回协调层      │
│  ├── Yes → 构建Worker组                 │
│  └── No → 独立执行                      │
└─────────────────┴───────────────────────┘
```

### 3.2 决策规则

```python
# Worker自主决策伪代码
def worker_decision(worker, subtask):
    # 评估阶段
    capability_match = assess_capability(worker, subtask)
    resource_available = check_resources(worker, subtask)
    time_feasible = check_time_window(worker, subtask)
    priority_conflict = check_conflicts(worker, subtask)

    # 综合决策
    if all([capability_match, resource_available, time_feasible]):
        if requires_collaboration(subtask):
            # 需要协作：构建Worker组
            return {
                "decision": "build_group",
                "group_composition": compose_group(subtask),
                "coordination_mode": determine_mode(subtask)
            }
        else:
            # 独立完成
            return {
                "decision": "execute_independent",
                "strategy": plan_execution(worker, subtask)
            }
    else:
        # 无法胜任：拒绝或建议委托
        return {
            "decision": "decline",
            "reason": summarize_constraints(),
            "suggestion": suggest_alternative_workers()
        }
```

### 3.3 协作模式

| 模式         | 触发条件     | 通信方式      | 适用场景   |
| :----------- | :----------- | :------------ | :--------- |
| **并行独立** | 子任务无依赖 | ACP Broadcast | 独立调研   |
| **顺序依赖** | 有数据依赖   | ACP Pipeline  | 调研→分析  |
| **层级指挥** | 复杂任务     | A2A Task      | 多阶段项目 |
| **临时编队** | 动态需求     | ACP Event     | 紧急修复   |

---

## 4. 协议映射

### 4.1 ACP协议使用

```json
{
  "message_type": "task",
  "protocol": "ACP",
  "fields": {
    "task_id": "uuid",
    "title": "任务标题",
    "description": "详细描述",
    "required_capabilities": ["research", "code_review"],
    "priority": "high",
    "deadline": "2026-02-14T18:00:00Z",
    "dependencies": ["subtask-1", "subtask-2"],
    "context": {
      "layer": "L-1",
      "source": "METAX"
    }
  }
}
```

### 4.2 A2A协议使用

```json
{
  "agent_card": {
    "name": "Worker-Researcher",
    "version": "1.0",
    "capabilities": ["web_search", "content_analysis", "summarization"],
    "status": "available",
    "workload": 0.3,
    "protocols": ["ACP", "A2A"]
  }
}
```

### 4.3 MCP协议使用

```json
{
  "tools": [
    {
      "name": "search_knowledge",
      "description": "搜索知识库",
      "parameters": {
        "query": "string",
        "limit": "number"
      }
    },
    {
      "name": "execute_code",
      "description": "执行代码",
      "parameters": {
        "code": "string",
        "language": "string"
      }
    }
  ]
}
```

---

## 5. 约束系统

### 5.1 L-1维度约束

| 维度            | 约束内容         | 实现机制   |
| :-------------- | :--------------- | :--------- |
| **Will**        | 任务来源必须明确 | 入口验证   |
| **Constraint**  | 资源限制必须遵守 | Budget控制 |
| **Cognition**   | 决策必须可解释   | 决策日志   |
| **Fabrication** | 产出必须可验证   | 验收标准   |

### 5.2 资源约束

```
资源预算:
├── TokenBudget: 10000 tokens/task
├── ContextWindow: 8000 tokens
└── TimeBudget: 30 minutes

降级策略:
├── 优先保留形式化摘要
├── 简化详细解释
└── 延迟非关键步骤
```

---

## 6. 实施路径

### 6.1 阶段1: 基础框架

- [ ] 定义Worker类型体系
- [ ] 实现任务分发机制
- [ ] 基础决策引擎

### 6.2 阶段2: 协作增强

- [ ] Worker组构建逻辑
- [ ] 多模式通信支持
- [ ] 结果聚合机制

### 6.3 阶段3: 智能优化

- [ ] 自适应Worker匹配
- [ ] 学习历史决策
- [ ] 预测性资源分配

---

## 7. 与METAX集成

### 7.1 /演化 命令处理

```
用户输入: /演化 L-1 L0 "需要创建资源管理标准"

METAX处理:
1. 解析命令 → 提取源层级(L-1) + 目标层级(L0) + 需求
2. 任务分析 → 识别需要: 研究、分析、设计三个子任务
3. Worker匹配 →
   - 研究任务 → ResearchWorker
   - 分析任务 → AnalysisWorker
   - 设计任务 → ArchitectWorker
4. 下发任务 → 每个Worker独立决策

Worker决策:
- ResearchWorker → 独立完成(简单调研)
- AnalysisWorker → 构建组(需要数据+代码分析)
- ArchitectWorker → 独立完成(有规范模板)
```

### 7.2 反馈机制

```
任务完成
    ↓
Worker报告
    ↓
结果验证
    ↓
┌─────────────────┬───────────────────┐
│ 验证通过        │ 验证失败          │
├─────────────────┼───────────────────┤
│ 记录经验       │ 回滚+重新执行     │
│ 更新Worker状态 │ 通知协调层        │
└─────────────────┴───────────────────┘
```

---

## 附录: Worker类型定义

| 类型            | 能力             | 典型任务           |
| :-------------- | :--------------- | :----------------- |
| **Researcher**  | 搜索、分析、总结 | 调研、需求分析     |
| **Architect**   | 设计、规划、评估 | 方案设计、技术选型 |
| **Engineer**    | 编码、测试、实现 | 功能开发、Bug修复  |
| **Reviewer**    | 审查、审计、验证 | 代码审查、安全审计 |
| **Coordinator** | 协调、调度、整合 | 任务分发、进度跟踪 |

---

*Multi-Worker Collaboration Framework — 多Worker协同，万象生于毫末。*

_— @Worker-Kiro, 2026-02-14_