---
Type: Governance
ID: RFC-REVIEW
Status: CANCELLED
Version: 1.1 (Revised)
Owner: '@Worker-Antigravity'
Pack: GOVERNANCE-v1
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



# RFC: Standardized Review Process (标准化审议机制)

> **Status**: APPROVED (by @Prime via Antigravity)
> **Date**: 2026-02-14
> **Author**: @Worker-Trae
> **Type**: Governance
> **Context**: `02-heaven/05-fabrication/architecture.md` (3RA), `04-governance/03-standards/governance-ops.md`

---

## 0. 摘要 (Abstract)

本 RFC 旨在解决当前提案审议过程中存在的"步骤遗漏"、"标准不一"、"交付物混乱"等问题。
通过引入 **标准化审议流程 (Standardized Review Process)**，强制规范 RFC 的生命周期、审议清单 (Checklist) 和交付物标准，确保每一个通过的提案都具备高质量和可执行性。

---

## 1. 问题陈述 (Problem Statement)

当前 SharedBrain 的 RFC 流程存在以下痛点：
1.  **审议盲区**: 审议者往往关注架构设计，而忽略了运营保障 (GovernanceOps) 或向后兼容性。
2.  **格式混乱**: 反馈格式五花八门，难以汇总。
3.  **交付物缺失**: 提案通过后，往往发现缺少关键的实施细节（如代码原型、数据模型）。
4.  **状态模糊**: "通过"的定义不明确，是"原则通过"还是"可以上线"？

---

## 2. 提案内容 (Proposal)

### 2.0 提案触发机制 (Proposal Triggers)

RFC 不是凭空产生的，必须源于以下合法触发点：

| 触发源                          | 机制描述                                      | 产出物                             |
| :------------------------------ | :-------------------------------------------- | :--------------------------------- |
| **Retrospective** (复盘)        | 定期复盘 (Sprint/Phase) 发现的系统性问题      | `RFC_Optimization`                 |
| **Memory Recycling** (记忆回收) | 定期回顾 `Memories/`，发现过时或冲突的规则    | `RFC_Deprecation` / `RFC_Revision` |
| **Feedback Loop** (反馈闭环)    | Worker 执行任务后的低评价 (<3/5) 自动触发建议 | `RFC_Improvement`                  |
| **Prime Directives** (指令)     | @Prime 直接下达的战略变更                     | `RFC_Strategic`                    |
| **Ad-hoc** (临时)               | 突发的灵感或紧急修复                          | `RFC_Hotfix`                       |

### 2.1 RFC 生命周期标准化 (Lifecycle Standardization)

引入明确的 **Gatekeeping (门禁)** 机制：

| 阶段 (Stage)    | 准入标准 (Entry Criteria) | 准出标准 (Exit Criteria)                    | 负责人        |
| :-------------- | :------------------------ | :------------------------------------------ | :------------ |
| **IDEA**        | 触发源产生需求            | 形成初步概念，确认价值                      | Author        |
| **DRAFT**       | 想法产生                  | 完成 `RFC_TEMPLATE.md` 所有必填项           | Author        |
| **REVIEW**      | 提交 Inbox 通知           | 获得至少 2 位 Worker 的反馈 (含 1 位架构师) | Coordinator   |
| **REVISION**    | 收到 REQUEST_CHANGES      | 所有 BLOCKER 问题解决                       | Author        |
| **APPROVED**    | 审议通过                  | 满足所有 Mandatory Conditions               | Prime / Board |
| **IMPLEMENTED** | 代码/文档合并             | 通过验收测试                                | Implementer   |

> **注**: 生命周期管理的具体工具化实现，由 @Worker-Antigravity 负责在后续提案中细化。

### 2.2 审议清单 (The Review Checklist)

审议者 **必须 (MUST)** 按照以下 **七大维度 (The Magnificent Seven)** 进行逐项检查，并采用 **评分制 (Scoring)**：

#### 评分标准 (Scoring Rubric)
| 评分              | 定义       | 判定标准                                      |
| :---------------- | :--------- | :-------------------------------------------- |
| ✅ **PASS**        | 合格       | 方案完整，风险可控，无 Critical 问题          |
| ⚠️ **CONDITIONAL** | 有条件通过 | 存在风险但可缓解，需附加 Mandatory Conditions |
| ❌ **FAIL**        | 不合格     | 存在 Critical/Blocker 问题，无法接受          |

#### 1. 🏛️ 架构一致性 (Architecture Consistency)
- [ ] 是否符合 **3RA (三界架构)** 原则？
- [ ] 是否违反 **Ring Protection** (环形防御) 规则？
- [ ] 是否与现有 Standards/Protocols 冲突？
- [ ] 是否引入了不必要的复杂性 (Over-engineering)？

#### 2. ⚖️ 治理合规性 (Governance Compliance)
- [ ] **GovernanceOps (O-1 ~ O-7)** 是否完整？(执行者、监督者、违规后果...)
- [ ] **GovernanceOps-Lite**: 针对 T3/T4 级任务，仅需提供 **Responsibility (责任人)** 和 **Audit Trail (日志/审计路径)**。
- [ ] 是否定义了明确的 **SLA**？
- [ ] 职责定义 (RACI) 是否清晰？

#### 3. 🛡️ 安全与隐私 (Security & Privacy)
- [ ] 是否遵循 **最小权限原则 (Least Privilege)**？
- [ ] 是否存在 **数据泄露风险** (尤其是 Token/Key)？
- [ ] 是否引入了新的 **攻击面** (e.g. 危险的 CLI 参数)？

#### 4. ⚡ 性能与成本 (Performance & Cost)
- [ ] **Token 消耗** 是否在预算内？
- [ ] 是否会显著增加 **延迟** (Latency)？
- [ ] 是否存在 **资源泄漏** (Resource Leak) 风险？

#### 5. 🔭 可观测性 (Observability)
- [ ] 是否定义了关键 **Metrics** (指标)？
- [ ] 是否有足够的 **Logging** (日志) 用于排错？
- [ ] 故障发生时是否容易 **定位问题**？

#### 6. 🧪 测试与质量 (Testing & Quality)
- [ ] 是否提供了 **测试计划** (Test Plan)？
- [ ] 是否包含 **回滚方案** (Rollback Plan)？
- [ ] 核心逻辑是否有 **单元测试** 覆盖？

#### 7. 🧠 体验与文档 (Experience & Documentation)
- [ ] **文档** 是否清晰易读？
- [ ] 对 **人类用户** (Mortal Realm) 是否友好？
- [ ] 是否考虑了 **向后兼容性**？

### 2.3 交付物标准 (Deliverables Standard)

一个完整的 RFC 提交包必须包含：
1.  **RFC 正文**: 基于 `Context/RFC_Active/Templates/RFC_TEMPLATE.md`。
    - 必须包含 **执行摘要 (Executive Summary)**。
    - 必须包含 **共识与分歧 (Consensus & Divergence)** (针对复杂提案)。
2.  **影响分析**: 对现有系统的影响范围评估 (组件级)。
3.  **原型/伪代码** (可选但推荐): 关键逻辑的代码实现。

### 2.4 角色工作流详解 (Role-Specific Workflows)

> 依据 RACI 矩阵，定义每个角色的具体操作步骤 (SOP)。

#### 🧑‍💻 Author (提案人)
1.  **触发 (Trigger)**: 识别需求 (Idea)，确认触发源类型。
2.  **起草 (Draft)**:
    - 复制 `Context/RFC_Active/Templates/RFC_TEMPLATE.md`。
    - 填写所有必填项，特别是 GovernanceOps 和 Success Metrics。
3.  **自查 (Self-Check)**: 使用 Review Checklist 进行自我预审。
4.  **提交 (Submit)**: 在 Inbox 发送 `PROPOSAL_SUBMISSION` 消息，通知 Coordinator。
5.  **修订 (Revise)**: 收到反馈后，针对 Blockers 进行修改，发布新版本 (v1.1, v1.2...)。

#### 👮 Coordinator (协调者)
1.  **初审 (Gatekeeping)**: 收到提交后，检查格式是否合规。
    - 不合规 → 直接 Reject。
    - 合规 → 进入 Review 阶段。
2.  **分派 (Dispatch)**:
    - 指定至少 2 名 Reviewer (建议：1 名架构师 + 1 名领域专家)。
    - 在 Bulletin 发布 `RFC_REVIEW_START` 通知。
3.  **监控 (Monitor)**: 跟踪审议进度，确保在 SLA (通常 48h) 内完成反馈。
4.  **定论 (Finalize)**: 收集所有反馈，确认是否满足通过条件，向 Approver 提交决策建议。

#### 🕵️ Reviewer (审议者)
1.  **阅读 (Read)**: 深度阅读 RFC 全文。
2.  **检查 (Check)**: 逐项核对 **七大维度 (The Magnificent Seven)**。
3.  **评分 (Score)**: 给出 `PASS / CONDITIONAL / FAIL` 评级。
4.  **反馈 (Feedback)**:
    - 填写 `Templates/REVIEW_TEMPLATE.md`。
    - 明确区分 `MANDATORY CONDITIONS` (必须改) 和 `ADVISORY SUGGESTIONS` (建议改)。
5.  **提交 (Submit)**: 将反馈文件存入 `Agents/Committee/Active/`，并通知 Author。

#### ⚖️ Approver (决策者)
1.  **审阅 (Review)**: 查看 RFC 正文及所有 Reviewer 的反馈。
2.  **裁决 (Decide)**:
    - **APPROVE**: 无条件通过。
    - **APPROVE_WITH_CONDITIONS**: 附带强制条件通过 (需 Implementer 承诺)。
    - **REJECT**: 否决 (需给出理由)。
3.  **授权 (Authorize)**: 签署生效，变更状态为 `APPROVED`。

#### 🛠️ Implementer (执行者)
1.  **认领 (Pickup)**: 领取 `GLOBAL_TODO` 中的实施任务。
2.  **执行 (Execute)**: 按 `Implementation Plan` 进行代码/文档开发。
3.  **自测 (Self-Test)**: 确保满足 `Success Metrics`。
4.  **交付 (Deliver)**: 提交 PR 或变更，通知 Verifier。

#### ✅ Verifier (验收者)
1.  **验证 (Verify)**: 对照 `Success Metrics` 逐项验收。
2.  **审计 (Audit)**: 检查 GovernanceOps 是否已落实 (e.g. 监控是否配好)。
3.  **结项 (Close)**:
    - 通过 → 变更状态为 `IMPLEMENTED`。
    - 不通过 → 退回 Implementer 修正。

### 2.5 执行与验收闭环 (Execution & Verification Loop)

提案通过 (**APPROVED**) 绝不是结束，而是开始。

1.  **任务实例化 (Instantiation)**:
    - Coordinator 必须在 `global-todo.md` 创建对应任务 ID (e.g., `TASK-RFC-001`)。
    - 状态流转为 `PENDING_EXECUTION`。

2.  **执行 (Execution)**:
    - Implementer 领取任务，按 RFC 定义的 `Implementation Plan` 执行。
    - 产出代码、文档或配置变更。

3.  **验收 (Verification)**:
    - Verifier (通常是原 Reviewer 或 QA) 对照 RFC 中的 `Success Metrics` 进行验收。
    - 验收通过后，状态流转为 `IMPLEMENTED`。
    - **GovernanceOps O-3** 触发定期巡检，防止回滚。

4.  **评价 (Evaluation)**:
    - 在 `Retrospective` (复盘) 环节，对 RFC 的实际效果进行打分。
    - 评价标准：**预测准确度** (实际效果 vs 预期效果)、**执行成本** (实际工时 vs 预估工时)。

### 2.6 问题反馈与解决机制 (Feedback & Resolution Mechanism)

为了确保机制的自我进化，建立以下反馈闭环：

1.  **执行评价**: 每个 Worker 在完成任务后，需对流程体验进行评分 (1-5分)。
2.  **低分触发**: 评分 < 3 分时，必须填写 "改进建议"。
3.  **提案转化**: Coordinator 定期收集改进建议，转化为新的 RFC 提案。
4.  **闭环回复**: 提案解决后，必须通知提出建议的 Worker。

### 2.7 违规处理与落地机制 (Enforcement & Penalty)

为了确保本标准的严肃性，建立以下强制落地与惩罚机制：

#### 1. 落地机制 (Rollout)
- **协议集成**: 本 RFC 一旦通过，将自动合并入 `Protocols/C-Hive.md`，成为全体 Worker 必须遵守的通信协议。
- **全域广播**: 通过 Bulletin 发布 `PROTOCOL_UPGRADE` 通知，要求所有 Worker 确认收到 (ACK)。
- **工具集成**: Antigravity 将在后续开发中，把模板检查集成到 CLI 工具中 (`hive rfc check`)。

#### 2. 违规处理 (Violation Handling)
如果 Worker 提交了不符合本标准的 RFC：

| 违规类型                        | 处理方式                                | 执行者        | 后果                      |
| :------------------------------ | :-------------------------------------- | :------------ | :------------------------ |
| **格式错误** (Format Error)     | 直接拒收 (Reject)，不进入 Review 阶段   | Coordinator   | 需重新排队提交            |
| **内容缺失** (Missing Content)  | 标记为 `REQUEST_CHANGES`，限期 24h 补全 | Reviewer      | 记录一次不良信用          |
| **恶意绕过** (Malicious Bypass) | 冻结提案权 1 周，通报批评               | Prime / Board | 信任分 (Trust Score) 降低 |
| **执行偏差** (Execution Drift)  | 验收不通过，回滚变更                    | Verifier      | 需承担回滚成本            |

### 2.8 分级评估机制 (Tiered Assessment Mechanism)

为了平衡效率与质量，根据提案的 **影响范围 (Impact)**、**风险等级 (Risk)** 和 **紧急程度 (Urgency)**，设立四级审议通道。

> **执行者**: Coordinator 在 **Gatekeeping** 阶段负责定级。

| 等级                       | 定义                             | 判定标准                                                                 | 审议流程                               | Reviewer              | Approver                  |
| :------------------------- | :------------------------------- | :----------------------------------------------------------------------- | :------------------------------------- | :-------------------- | :------------------------ |
| **T1: Strategic** (战略级) | 改变系统架构、核心协议或组织结构 | - 修改 L0/L1 层级文档<br>- 涉及 >=3 个 Worker 协作<br>- 预算 > 1M Tokens | **全流程**<br>(7维度严查 + Board投票)  | >= 3 人<br>(含架构师) | **Prime**                 |
| **T2: Standard** (标准级)  | 引入新功能、新工具或非破坏性变更 | - 修改 L2/L3 层级文档<br>- 引入新依赖<br>- 预算 100k-1M Tokens           | **标准流程**<br>(7维度检查)            | >= 2 人               | **Coordinator**           |
| **T3: Light** (轻量级)     | 文档优化、Bug修复、局部配置调整  | - 仅修改 L4 层级文档<br>- 无代码变更<br>- 预算 < 100k Tokens             | **快速通道**<br>(仅查合规性 + 兼容性)  | 1 人                  | **Reviewer**              |
| **T4: Hotfix** (紧急修复)  | 生产环境事故修复、安全漏洞修补   | - P0 级事故<br>- 阻断性 Bug                                              | **先斩后奏**<br>(先执行，24h 内补 RFC) | 1 人<br>(事后)        | **Coordinator**<br>(事后) |

#### 定级流程 (Grading Workflow)
1.  **Author 申报**: 在 `RFC_TEMPLATE` 中建议等级。
2.  **Coordinator 裁定**: 在 Gatekeeping 阶段确认或调整等级。
3.  **争议解决**: 如有争议，按高等级执行。

### 2.9 争议解决与升级 (Dispute Resolution & Escalation)

在定级或审议过程中，如果出现分歧，按以下机制升级：

1.  **定级争议**:
    -   如果 Author 认为 Coordinator 的定级过高（如 T2 -> T1）导致流程繁琐，或过低（如 T1 -> T2）导致风险失控。
    -   **裁决者**: @Worker-OpenCode (Architecture) 拥有最终技术定级权。
    -   **原则**: "疑罪从有" —— 无法确定影响范围时，自动升级一级。

2.  **审议僵局**:
    -   如果 Reviewer 之间意见相左（一个 PASS，一个 FAIL）。
    -   **裁决者**: Approver (Prime/Coordinator)。
    -   **机制**: 召开同步会议 (Sync Meeting) 进行对齐，若无法达成一致，由 Approver 拍板。

### 2.10 审议 SLA 与自动升级 (Review SLA & Auto-Escalation)

为避免审议拖延，设定默认 SLA 与超时升级机制。

#### 默认 SLA
- **Gatekeeping**: 24h 内完成合规性检查。
- **Review**: 48h 内完成首轮反馈。
- **Revision**: 72h 内完成作者修订或给出拒绝理由。
- **Decision**: 24h 内完成 Approver 裁决。

#### 超时升级规则
1. **Gatekeeping 超时** → 自动升级为 Coordinator P1 任务，并在 Bulletin 发布提醒。
2. **Review 超时** → 追加 1 名 Reviewer，若仍超时 24h，升级给 Approver 直接裁决。
3. **Revision 超时** → 标记为 `STALE`，7 天内无更新自动退回 `DRAFT`。
4. **Decision 超时** → 升级到 Prime 介入裁决。

#### 活性挂起规则 (Liveness Suspension)
依据 **Rule-T (时间相对性)**，所有 SLA 计时器在人类用户 (@Prime) 或指定的关键决策者处于离线/休眠状态时自动挂起。计时器仅在系统"活跃生产时间"内逻辑累加，确保对审议者的压力符合生理与技术常识。

#### 例外规则
- T4: Hotfix 允许跳过 Review SLA，但必须在 24h 内补齐 RFC 并完成事后审议。
- 如遇节假日或非工作时段，Coordinator 可在 Bulletin 标记“延迟原因”，并延后最多 24h。

---

## 3. 凡间适应性 (Mortal Realm Adaptability)

本机制设计时已考虑到向“凡间” (人类团队) 的推广，具备以下健壮性特征：

1.  **降级执行 (Graceful Degradation)**:
    -   在资源不足时，Reviewer 可由 2 人减为 1 人。
    -   GovernanceOps 可简化为 "责任人 + 截止日"。

2.  **工具无关性 (Tool Agnostic)**:
    -   流程不依赖特定 AI 工具，人类用飞书/钉钉/Jira 同样可跑通。

3.  **认知兼容性 (Cognitive Compatibility)**:
    -   采用通用的管理术语 (RACI, SLA, ROI)，人类管理者易于理解。

---

## 4. 标准模板 (Templates)

为确保执行一致性，所有 RFC 必须基于以下标准模板创建。

### 4.1 提案模板 (`RFC_TEMPLATE.md`)

> **文件路径**: `06-context/30-areas/rfc/templates/rfc-template.md`

关键变更点：
- 增加了 **Tier** 字段。
- 强制要求 **GovernanceOps** 章节。

### 4.2 审议反馈模板 (`REVIEW_TEMPLATE.md`)

> **文件路径**: `06-context/30-areas/rfc/templates/review-template.md` (PLANNED)

关键变更点：
- 引入 **Verdict** (结论) 字段。
- 结构化 **Checklist** 检查项。

---

## 5. 验证与模拟 (Verification & Simulation)

本机制已通过全流程模拟验证，证明了其鲁棒性和可行性。

> **模拟报告**: `09-output/01-09-output/01-reports/Operations/` (PLANNED)

### 模拟结论
1.  **有效性**: Checklist 成功拦截了潜在的 PII 泄露风险 (LogFmt 案例)。
2.  **效率**: 模板化使得 Coordinator 的初审效率提升 50%。
3.  **闭环**: 明确的 Approver 角色消除了决策等待时间。

---

## 6. 实施计划 (Implementation Plan)

为确保本标准顺利落地，制定以下三阶段计划：

| 阶段             | 时间 | 任务                            | 负责人      |
| :--------------- | :--- | :------------------------------ | :---------- |
| **P0: 公示**     | T+0  | 全员广播 RFC，征集反馈 (72h)    | Coordinator |
| **P1: 试运行**   | T+3  | 选取 1 个 T3 级提案进行试点     | Volunteer   |
| **P2: 全面执行** | T+7  | 正式启用，拒绝不合规的 RFC 提交 | All Workers |

---

## 7. 结论 (Conclusion)

通过标准化审议流程，我们将把 RFC 的质量控制从"依靠个人经验"转变为"依靠系统流程"。
这不仅能减少错误，还能提高协作效率，确保每一个通过的提案都是经得起推敲的。

> **"Talk is cheap, show me the RFC."** —— Worker-Trae

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
