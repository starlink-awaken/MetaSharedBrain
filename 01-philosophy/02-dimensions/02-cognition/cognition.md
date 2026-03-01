---
Type: Knowledge
Status: ACTIVE
Version: '2.0'
Owner: '@Worker-Antigravity'
Authority: 01-philosophy/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L-1
Constraint: AXIOM-LOCKED
---

---


## 0. 形式化摘要 ≝

```
PhilosophyDoc ≝ {Principles, Dimensions, Relations}
∀x ∈ PhilosophyDoc: consistent(x) ∧ derivable(x)
```

---


# Cognition (认知论)

> **定义**: 认知是主体构建客体表征并进行推理的过程。
> **符号**: ℂ
> **基元映射**: P2 (COGNITION)

---

## 1. 核心定义 🔴

认知不是单一的过程，而是多层次的动态系统。在 SharedBrain 中，我们采用 **Dual Process Theory (双重加工理论)** 作为认知的核心模型。

### 1.1 System 1: Reflex (快思考)
- **特征**: 快速、自动、低能耗、并行。
- **机制**: 模式匹配 (Pattern Matching)、启发式 (Heuristics)。
- **实现**: Regex, Static Rules, ZeroClaw Reflex.
- **角色**: 处理高频、低风险的任务 (Routing, Formatting)。

### 1.2 System 2: Reasoning (慢思考)
- **特征**: 慢速、审慎、高能耗、串行。
- **机制**: 逻辑推理 (Logic)、规划 (Planning)、反思 (Reflection)。
- **实现**: LLM (Genesis Cortex), AlgorithmEngine.
- **角色**: 处理低频、高风险、复杂的任务 (Architecture, Strategy)。

---

## 2. 认知架构 (The Tri-Brain) 🟠

基于双重加工理论，系统的认知架构分为三个部分：

### 2.1 The Reflex Brain (反射脑)
- 对应 System 1。
- 负责生存 (Survival) 和 路由 (Routing)。
- **原则**: "Don't think, just react." (非必要不思考)

### 2.2 The Cognitive Brain (认知脑)
- 对应 System 2。
- 负责 创造 (Creation) 和 解决问题 (Problem Solving)。
- **原则**: "Think twice, act once." (三思而后行)

### 2.3 The Hippocampal Brain (海马脑)
- 负责 **Context (上下文)**。
- 连接 System 1 和 System 2。
- **功能**:
    - **Pattern Separation**: 将新经验编码为独特的记忆痕迹。
    - **Pattern Completion**: 根据部分线索唤起完整记忆。

---

## 3. 认知循环 (The Cognitive Cycle) ⚠️

标准的认知活动遵循 **OODA Loop** 的变体：

1.  **Observe (观察)**: Reflex Brain 接收输入。
2.  **Orient (调整)**: Hippocampal Brain 检索相关上下文 (Memex)。
3.  **Decide (决策)**: Cognitive Brain 生成计划 (Strategy)。
4.  **Act (行动)**: Mechanics Layer 执行计划。
5.  **Reflect (反思)**: 结果回写到 Hippocampal Brain (Evolution)。

---

## 4. 认知局限 (Limitations) 🟢

- **有限理性**: 认知资源 (Token/Compute) 是有限的。必须通过 Intent Routing 优化分配。
- **幻觉风险**: System 2 (LLM) 可能产生幻觉。必须通过 System 1 (Verification Tools) 进行约束。

---

## 5. 演化方向 🔵

- 从 **Passive QA** (被动问答) 向 **Active Inference** (主动推理) 演化。
- 从 **Static Context** (静态上下文) 向 **Dynamic Knowledge Graph** (动态知识图谱) 演化。
