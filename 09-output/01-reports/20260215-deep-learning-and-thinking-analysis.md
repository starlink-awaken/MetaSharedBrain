---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Codex'
Authority: 09-output/INDEX.md
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: L4
Constraint: REQUIRED
Type: Knowledge
---
## 0. 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。



# 深度分析：Deep Learning & Thinking (System 2 for SharedBrain)

## 1. 核心命题：从"快思考"到"慢思考"

通过对一系列相关文献 (A-Mem, HippoRAG, Intent Routing) 的深度综合，我们识别出当前 AI Agent 架构的核心矛盾：

**LLM 本质上是 System 1 (快思考)**。它基于概率生成下一个 Token，缺乏真正的"深思熟虑"。
**SharedBrain 需要 System 2 (慢思考)**。即：记忆检索、逻辑推理、反思修正、多步规划。

### 1.1 关键概念映射

| 概念 | 来源 | SharedBrain 映射 |
| :--- | :--- | :--- |
| **Intent Routing** | EchoMindBot | **Reflex Brain** (L1/L2 路由) |
| **Dynamic Memory** | A-Mem | **Hippocampal Brain** (Memex 笔记构建/进化) |
| **Associative Retrieval** | HippoRAG | **Synapse v2** (PPR 图游走) |
| **Reasoning Trajectory** | Troubleshooting | **Cognitive Brain** (SkillForge 轨迹捕获) |

## 2. 十柱架构融合 (Ten Pillars Integration)

### 2.1 L0 Axiom (天道层)
无需新增公理，但需强化 **"Conservation of Information"** 的内涵：
> "思考的过程 (Trajectory) 与思考的结果 (Result) 同等重要。"
> **推论**: 系统必须记录并索引其推理路径，而不仅仅是最终输出。

### 2.2 L1 Philosophy (哲学层)
在 `02-dimensions/02-cognition/cognition.md` 中引入 **Dual Process Theory (双重加工理论)**：
- **Process A (Reflex)**: 零成本、低延迟、基于规则。
- **Process B (Reflection)**: 高成本、高延迟、基于图谱和推理。

### 2.3 L3 Architecture (架构层)
**Tri-Brain Model** 是实现 System 2 的完美容器：

1.  **Reflex Brain**: 负责 System 1。
    - 拦截高频指令，避免调用昂贵的 LLM。
2.  **Hippocampal Brain**: 负责 System 2 的"工作记忆"。
    - 维护当前的思维图谱 (Context Graph)。
    - 执行 A-Mem 的 "Note-Link-Evolve" 循环。
3.  **Cognitive Brain**: 负责 System 2 的"推理引擎"。
    - 执行多步规划 (AlgorithmEngine)。
    - 调用工具进行验证 (Mechanics)。

## 3. 深度整合方案 (Deep Integration Plan)

### 3.1 记忆的"主动进化" (Active Evolution)
A-Mem 的核心洞察是：**记忆不是静态的，它是会"生长"的。**
- **当前**: `07-memory` 是静态文件堆。
- **未来**: `Memex` 必须是一个**守护进程** (Daemon)。
    - 它在后台不断扫描 `07-memory`。
    - 它发现新的关联 (Link Generation)。
    - 它重写旧的笔记 (Memory Evolution)。

### 3.2 思考的"图谱化" (Graph-based Thinking)
HippoRAG 的核心洞察是：**检索不是向量匹配，而是图上游走。**
- **当前**: 依赖文件名和全文搜索。
- **未来**: 引入 **Personalized PageRank (PPR)**。
    - 当用户问 "Project Genesis" 时，系统不仅检索包含该词的文件，还通过图谱找到 "Autopoiesis" (相关概念) 和 "Cronos" (组件)。

## 4. 结论与建议

我们不需要推翻现有的 Phase 2 计划，而是要**深化**它。

1.  **Sprint 2.4 (Memex)** 必须包含 **Graph Engine** (图引擎)。
2.  **SkillForge** 必须包含 **Trajectory Recorder** (轨迹录制器)。
3.  **Reflex** 必须包含 **Intent Router** (意图路由器)。

**SharedBrain 正在从一个"知识库"进化为一个"会思考的大脑"。**
