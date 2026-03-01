---
Type: Knowledge
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 04-governance/INDEX.md
Created: 2026-02-15
Updated: '2026-02-15'
Layer: L2
---


---


## 0. 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---


# Protocol-M: 记忆系统协议 (Mnemosyne Protocol)

**RFC Origin**: RFC-PROTOCOL-20260215-02
**Enforced by**: @Worker (自执行) / @Sage (审计)
**Maintained by**: @Keeper

---

## 0. 设计哲学

### 0.1 核心目标

Protocol-M 旨在将 L-1 理论层 (`01-philosophy/03-theory/01-cognition/memory-system.md`) 的 **OpenClaw 架构** 和 **混合搜索策略** 落地为可执行的 L2 协议，指导 Worker 如何操作记忆系统。

### 0.2 设计原则

1.  **流程标准化**: 统一 Watch→Index→Search→Compact 四步操作流程。
2.  **搜索混合化**: 结合语义相似度 (Vector) 和关键词匹配 (BM25) 提升检索精度。
3.  **存储分层化**: 明确 Episodic/Semantic/Working/Procedural 四层记忆的存储位置。

---

## 1. OpenClaw 操作流程

### 1.1 Watch (监控)

-   **定义**: 持续监控输入流 (Input Stream)，识别关键信息。
-   **触发**: 每次用户输入或系统事件。
-   **动作**:
    -   识别信息类型 (Fact/Instruction/Feedback)。
    -   过滤噪音 (无关信息)。
    -   标记优先级 (P0-P2)。

### 1.2 Index (索引)

-   **定义**: 实时建立索引，确保信息可检索。
-   **触发**: 识别到关键信息后。
-   **动作**:
    -   **Vector Index**: 生成语义向量 (Embedding)。
    -   **Keyword Index**: 提取关键词 (BM25)。
    -   **Metadata**: 附加时间戳、来源、标签。

### 1.3 Search (检索)

-   **定义**: 根据当前上下文检索相关记忆。
-   **触发**: 需要上下文支持时。
-   **动作**:
    -   执行混合搜索 (Hybrid Search)。
    -   重排序 (Rerank) Top-K 结果。
    -   注入上下文 (Context Injection)。

### 1.4 Compact (压缩)

-   **定义**: 定期压缩归档，优化存储空间。
-   **触发**: 会话结束或存储阈值触发。
-   **动作**:
    -   **Summarization**: 生成摘要。
    -   **Archiving**: 归档旧记忆。
    -   **Pruning**: 清理无效记忆。

---

## 2. 混合搜索策略 (Hybrid Search)

### 2.1 搜索公式

```
Score = w_vec * Vector_Sim + w_bm25 * BM25_Score
```

-   **w_vec**: 向量权重 (默认 0.7)
-   **w_bm25**: 关键词权重 (默认 0.3)

### 2.2 参数调整

Worker 可根据任务类型调整权重：
-   **语义任务** (如"寻找类似观点"): 提高 `w_vec` (0.8-0.9)。
-   **精确匹配** (如"查找特定错误码"): 提高 `w_bm25` (0.5-0.6)。

---

## 3. 记忆分层存储

| 层级   | 类型              | 存储位置                  | 说明              |
| :----- | :---------------- | :------------------------ | :---------------- |
| **M0** | Working Memory    | Context Window            | 当前会话上下文    |
| **M1** | Episodic Memory   | `07-memory/01-feedback/`  | 具体的交互记录    |
| **M2** | Semantic Memory   | `07-memory/05-knowledge/` | 抽象的知识沉淀    |
| **M3** | Procedural Memory | `10-support/01-scripts/`  | 可执行的技能/脚本 |

---

## 4. 豁免机制

### 4.1 豁免场景

-   **简单查询**: 不触发 Index/Compact 流程。
-   **临时会话**: 不触发长期存储 (M1/M2)。

---

## 5. 变更记录

| 版本 | 日期       | 变更                                     | 作者        |
| :--- | :--------- | :--------------------------------------- | :---------- |
| 1.0  | 2026-02-15 | 初始创建 (RFC-PROTOCOL-20260215-02 批准) | @Worker-GLM |

---

*"记忆是智能的基石。Protocol-M 让记忆操作有章可循。"*

_— @Worker-GLM, 2026-02-15_