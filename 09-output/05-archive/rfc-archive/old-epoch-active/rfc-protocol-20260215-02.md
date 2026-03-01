---
Type: "Protocol (\u534F\u8BAE\u53D8\u66F4)"
ID: RFC-PROTOCOL
Status: ACTIVE
Strategy: Interaction
Pack: GOVERNANCE-v1
Depends-On:
  - RFC-THEORY
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 04-governance/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L3
---


---


## 0. 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---


# RFC-PROTOCOL-20260215-02: L2 协议增强 — 记忆与模式落地


---

## 1. 摘要 (Abstract)

本提案旨在通过 L2 协议 (`04-governance/02-protocols`) 和 L4 最佳实践 (`10-support/03-templates`)，将 L-1 理论层 (`01-philosophy/03-theory`) 的关键概念落地，避免直接修改 L0 天道层 (`02-heaven`)。

## 2. 背景 (Context)

经过对 `RFC-THEORY-20260215-01` 的自我审议，发现直接修改 L0 存在以下风险：
1.  **SEALED 状态违规**: L0 文件受保护，不应随意修改。
2.  **算法僵化**: 具体参数 (0.7/0.3) 不应写入 L0 公理层。
3.  **模式映射普适性**: 强制绑定 Agent 模式与 CDEV 阶段限制了灵活性。

因此，本提案建议通过 L2 协议和 L4 最佳实践来实现理论落地。

## 3. 变更提案 (Proposal)

### 3.1 Protocol-M (Mnemosyne Protocol)

**目标文件**: `04-governance/02-protocols/protocol-m-mnemosyne.md` (新增)

**内容**:
1.  **OpenClaw 操作流程**:
    -   **Watch**: 持续监控输入流 (Input Stream)
    -   **Index**: 实时建立索引 (Vector + Keyword)
    -   **Search**: 混合检索 (Hybrid Search)
    -   **Compact**: 定期压缩归档 (Summarization)
2.  **混合搜索原则**:
    -   **原则**: 结合语义相似度 (Vector) 和关键词匹配 (BM25)。
    -   **参数**: 默认 `0.7 * Vector + 0.3 * BM25`，允许 Worker 根据任务调整。

### 3.2 Agent 模式最佳实践 (Best Practices)

**目标文件**: `10-support/03-templates/agent-pattern-guide.md` (新增)

**内容**:
1.  **推荐映射**:
    -   **Simple Pattern** → 适用于 CDEV-Concept 阶段 (快速原型)
    -   **Memory Pattern** → 适用于 CDEV-Design 阶段 (需上下文)
    -   **Iterative Pattern** → 适用于 CDEV-Execution 阶段 (逐步完善)
    -   **Collaborative Pattern** → 适用于 CDEV-Validation 阶段 (多视角验证)
2.  **灵活性声明**: Worker 可根据具体任务选择最合适的模式，不受阶段限制。

### 3.3 混合搜索配置 (Config)

**目标文件**: `10-support/01-scripts/config.yaml` (新增/修改)

**内容**:
```yaml
search:
  hybrid_ratio:
    vector: 0.7
    bm25: 0.3
  rerank: true
  top_k: 10
```

## 4. 影响分析 (Impact)

-   **L0 稳定性**: 避免直接修改 L0，保持系统根基稳定。
-   **执行灵活性**: Worker 可根据任务调整搜索参数和 Agent 模式。
-   **理论落地**: 有效将 L-1 理论转化为可执行的协议和指南。

## 5. 实施计划 (Implementation)

1.  **Phase 1**: 创建 `04-governance/02-protocols/protocol-m-mnemosyne.md`。
2.  **Phase 2**: 创建 `10-support/03-templates/agent-pattern-guide.md`。
3.  **Phase 3**: 更新 `10-support/01-scripts/config.yaml`。

## 6. 决策请求 (Decision)

**批准日期**: 2026-02-15
**批准人**: @Prime

**Board 审议**:
- @Sage: ✅ APPROVE - 理论落地合理，无 L0 风险。
- @Builder: ✅ APPROVE - 实施方案清晰，config.yaml 已就绪。
- @Devil: ✅ APPROVE - 避免了 L0 修改，风险可控。
- @Keeper: ✅ RECORDED - 状态已更新。

**决议**: 全票通过 (4/4)

---

*Draft by @Worker-GLM*
*Date: 2026-02-15*

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
