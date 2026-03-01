---
Type: RFC
Status: SUPERSEDED
Version: '1.1'
Owner: '@Worker-GLM'
Authority: 06-context/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L3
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



# RFC-GOVERNANCE-SYNC-20260215: 治理同步系统 — 从"不知者无罪"到"知法守法"


---

## 1. 摘要 (Abstract)

本提案旨在解决多智能体协作中的 **"协议漂移" (Protocol Drift)** 问题。通过构建 **治理同步系统 (Governance Sync System)**，利用 UCF (统一约束框架) 的规则库作为单一真理源，在 Worker 冷启动阶段强制注入生效规则，并建立 RFC 实施后的影响传播机制，确保新协议能够被所有 Worker 感知并执行。

## 2. 背景 (Context)

### 2.1 问题陈述
1.  **无状态遗忘 (Stateless Amnesia)**: Worker 每次启动都是"重生"，无法自动感知新生效的协议（如 Protocol-T/M）。
2.  **缺乏强制力 (Lack of Enforcement)**: 仅靠文档阅读无法保证 Worker 在长上下文中始终遵守规则。
3.  **影响传播断裂 (Broken Propagation)**: RFC 批准后，下游 Worker（如 @Worker-Claude）往往不知道需要适配新协议。

### 2.2 现有方案局限
-   **文档约束**: 依赖 Worker 自觉阅读，容易被忽略。
-   **UCF (提案中)**: 侧重于"事后拦截" (Backend Enforcement)，缺乏"事前告知" (Frontend Awareness)。

## 3. 解决方案 (Solution)

构建 **"前端普法 + 后端执法"** 的闭环体系。

### 3.1 架构设计

```mermaid
graph TD
    A[UCF Rules Library] -->|Source of Truth| B(Governance Sync)
    B -->|Inject Prompt| C[Worker Context]
    C -->|Execute Task| D[Output]
    D -->|Validate| E[UCF Enforcer]
    E -->|Pass/Fail| F[Result]
```

### 3.2 核心机制

#### 机制一：规则即知识 (Rules as Knowledge)
复用 UCF 的 `04-governance/04-constraints/rules/*.yaml` 作为规则源。
-   **不重复定义**: 不需要单独维护 `active_protocols.yaml`。
-   **自动同步**: UCF 规则更新，Sync 系统自动感知。

#### 机制二：冷启动同步 (Session Sync)
新增 L4 工具 `10-support/01-scripts/governance_sync.py`。
-   **时机**: Worker 冷启动 (Phase 0) 必须执行。
-   **动作**: 读取 UCF 规则，生成精炼的 System Prompt 补丁。
-   **Token 控制**: 限制输出不超过 500 tokens，优先保留 MANDATORY 规则。
-   **Scope 参数**: 支持 `--scope` 参数，允许 Worker 根据任务类型 (Coding/Writing) 加载不同的规则子集。
-   **输出示例**:
    ```text
    [GOVERNANCE SYNC]
    当前生效的强制约束 (Enforced by UCF):
    1. Protocol-T: 重大变更需执行十柱分析 (Tier-1 100%)
    2. Meta-Rules: 禁止修改 L0 文件
    3. Naming: 文件名必须 kebab-case
    ...
    请在本次会话中严格遵守。
    ```

#### 机制三：影响传播 (Impact Propagation)
在 RFC 实施阶段引入 **"影响分发"** 环节。
-   **动作**: RFC 批准后，解析 `Impact` 章节。
-   **自动化**: 自动向 `global-todo.md` 注入下游任务。
    -   `[TASK] @Worker-Claude: 适配 Protocol-M 到代码生成模版 (P1)`
    -   `[TASK] @Worker-Trae: 更新 M6 文档以引用 Protocol-M (P2)`

## 4. 实施计划 (Implementation)

### Phase 1: 基础建设 (Week 1)
1.  开发 `10-support/01-scripts/governance_sync.py` 原型。
2.  定义 UCF 规则文件的 `description` 字段标准（用于生成 Prompt）。

### Phase 2: 集成测试 (Week 2)
1.  在 `SOUL.md` 冷启动协议中加入 `python governance_sync.py` 步骤。
2.  测试 @Worker-OpenCode 启动时是否能感知 Protocol-T。

### Phase 3: 全面推广 (Week 3+)
1.  将机制推广至所有 Worker。
2.  开发 RFC 影响分析工具。

## 5. 决策请求 (Decision)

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
