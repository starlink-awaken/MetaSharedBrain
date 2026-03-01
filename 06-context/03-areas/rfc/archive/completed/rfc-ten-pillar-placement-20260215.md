---
Type: Knowledge
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 04-governance/INDEX.md
Created: 2026-02-15
Updated: '2026-02-15'
Layer: L3
---


## 0. 形式化摘要 ≝

```
Rfctenpillarplacement20260215 ≝ { ... }
```





---


# RFC: 十柱覆盖协议 — Protocol-T

**RFC ID**: RFC-PROTOCOL-20260215-01
**Review Ref**: `07-memory/01-feedback/rfc-2026-0215-review.md`

---

## 形式化摘要 ≝

```
RFC_ProtocolT : RFC
内涵  ≝ {L2_Protocol, L1_CoverageConstraint, L4_Template}
外延  ≝ {p | p ∈ L2 ∧ implements(p, TenPillar_Coverage)}
公理  ≝
    (TP1) ∀idea ∈ SignificantInput: has_coverage(idea, TenPillar)
    (TP2) complete_coverage(idea) ≝ tier1_covered(idea) ∧ coverage(idea) ≥ 60%
    (TP3) incomplete_reasoning → marked_as(incomplete) ∧ requires(supplement)
前置  ⊣ {L-1: Constraint_Theory(boundary.md), L0: Meta-Rules(R/T/I), L1: Vision}
衍化  ⊢ {L2: Protocol-T, L3: Context_Execution, L4: Template_Output}
约束  ⚠️ REQUIRED — L2 协议新增
```

---

## 1. 摘要 (Summary)

本 RFC 提案在 **L2 治理层** 新增 **Protocol-T（十柱覆盖协议）**，并在 **L-1 约束扩展** 中追加 `CoverageConstraint` 子类作为理论基座。

**与 v1.0 的关键区别**:
- ❌ 不再提议 L0 Rule-S（尊重 SEALED 约束）
- ❌ 不再提议 L-1 第13维度（尊重不可还原性和最小性约束）
- ✅ 改为 L2 协议 + L-1 现有框架扩展（CoverageConstraint）
- ✅ 修复所有 RFC 格式合规性问题

**核心变更**:
1. 新增文件: `04-governance/02-protocols/protocol-t-ten-pillar.md` (L2 协议)
2. 追加内容: `01-philosophy/02-dimensions/03-constraint/extensions.md` (L-1 第四约束子类)
3. 新增文件: `10-support/03-templates/ten-pillar-template.md` (L4 工具)

---

## 2. 背景 (Context)

### 2.1 问题陈述

当前 AI 收到用户"想法/需求"输入时，过度关注**实现层面 (L3-L4)**，忽略**认知层面 (L-2~L0)** 和**上层维度 (L1-L2)**。

**现象**:
- 用户："我想做一个任务管理系统"
- AI：立即回答"可以用 React + Node.js 实现..."
- AI **忽略**：起源、哲学、合规、愿景、治理、角色、上下文、记忆、基础设施

### 2.2 根本原因

1. **训练数据偏见**: 代码库导向，实现思维被强化
2. **缺乏触发机制**: 没有机制让 AI 思考层级/界/系统
3. **缺少思考模板**: 没有"想法分析"的结构化模板
4. **约束层级缺失**: 十柱覆盖仅作为工具提及（AGENTS.md），而非协议执行

### 2.3 为什么不修改 L0/L-1

| 理由                     | 依据                                              |
| :----------------------- | :------------------------------------------------ |
| L0 SEALED 不可修改       | meta-rules.md:56 "L0 不可修改 — SEALED by @Prime" |
| "系统维度"可被约束论还原 | philosophy-charter.md §2.1 不可还原性要求         |
| 最小性约束原则           | philosophy-charter.md §3.1 "应尽可能少地定义维度" |
| L2 协议足以实现目标      | 十柱覆盖是操作性规范而非哲学维度                  |

**结论**: L2 协议层是十柱覆盖约束的正确放置位置。通过 L-1 现有约束论扩展提供理论基座，通过 L2 协议提供执行规范，无需触碰 L0 或新增 L-1 维度。

---

## 3. 方案 (Proposal)

### 3.1 方案架构

```
┌─────────────────────────────────────────────────────────────────┐
│                      约束层级架构 (v2.0)                         │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  L-2 (Meta-Vision)  ──────────────  最高原则 (不修改)           │
│         ↓                                                       │
│  L-1 (Philosophy)   ──── 约束论扩展：CoverageConstraint (追加)  │
│         ↓                                                       │
│  L0 (Meta-Rules)    ──────────────  R/T/I (不修改, SEALED)      │
│         ↓                                                       │
│  L1 (Vision)        ──────────────  方向 (不修改)               │
│         ↓                                                       │
│  L2 (Governance)    ──── Protocol-T：十柱覆盖协议 (新增) ◀──   │
│         ↓                                                       │
│  L3-L4 (执行层)     ──── 十柱分析模板 (新增)                    │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### 3.2 L-1 约束扩展: CoverageConstraint

**操作**: 在现有 `01-philosophy/02-dimensions/03-constraint/extensions.md` 末尾**追加**第四约束子类。

**不新增维度，不新增文件**。仅在现有约束论扩展框架中添加 `CoverageConstraint`，与 `FileConstraint`、`ArchitectureConstraint`、`ModelConstraint` 并列。

**追加内容**:

```markdown
## 第四部分补充：覆盖约束 (CoverageConstraint)

### CC.1 形式化定义 ≝

CoverageConstraint : MetaConstraint ⊂ Constraint
内涵  ≝ {PillarCoverage, CompletenessRule, TierRule}
外延  ≝ {c | c ∈ Constraint ∧ governs(c, ReasoningCompleteness)}
公理：
    (CC1) ∀input ∈ SignificantInput: hasCoverage(input, TenPillar)
    (CC2) ∀coverage ∈ PillarCoverage: tier1Required(coverage)
    (CC3) ∀output ∈ Output: traceable(output, coverageRecord)

### CC.2 覆盖治理维度

| 维度   | 形式化表达       | 说明             |
| :----- | :--------------- | :--------------- |
| 柱覆盖 | PillarCoverage   | 十柱维度覆盖检查 |
| 完整性 | CompletenessRule | 覆盖阈值与分级   |
| 分层   | TierRule         | 柱优先级分层     |

### CC.3 L0 对应

CoverageConstraint 遵守 Rule-R (资源守恒): 分析深度应与输入
复杂度成正比，避免为简单查询消耗过度资源。
```

**约束优先级更新**（追加至 §4.2）:

```
ModelConstraint > ArchitectureConstraint > CoverageConstraint > FileConstraint
```

### 3.3 L2 协议: Protocol-T — 十柱覆盖协议

**新增文件**: `04-governance/02-protocols/protocol-t-ten-pillar.md`

**协议内容**:

#### 3.3.1 协议目标

确保重大想法/需求输入经过系统性的十柱维度覆盖分析，防止 AI 过度聚焦实现层 (L3-L4) 而忽略认知层 (L-2~L0) 和治理层 (L1-L2)。

#### 3.3.2 触发条件

Protocol-T **仅在以下条件满足时触发**:

| 条件              | 定义                                       | 示例                     |
| :---------------- | :----------------------------------------- | :----------------------- |
| **新想法/新需求** | 用户提出尚未在系统中存在的功能、项目或变更 | "我想做一个任务管理系统" |
| **战略级决策**    | 涉及 L1-L2 层级的方向或流程变更            | "我们要改变技术栈"       |
| **架构级变更**    | 影响多个十柱层级的跨系统修改               | "重构记忆系统"           |

Protocol-T **不触发**（豁免清单）:

| 类别               | 示例                             |
| :----------------- | :------------------------------- |
| 简单查询           | "今天天气如何"、"解释一下X概念"  |
| Bug 修复           | "这个函数报错了"                 |
| 文档修正           | "修正错别字"                     |
| L3/L4 日常执行     | "运行测试"、"部署到生产"         |
| 已分析想法的子任务 | 已通过十柱分析的项目下的具体任务 |

#### 3.3.3 十柱覆盖矩阵

| 层级              | 柱                | 核心问题               | 优先级 |
| :---------------- | :---------------- | :--------------------- | :----: |
| **Tier-1 (必须)** | 00-origin         | 为什么做？起源动机     |   🔴    |
|                   | 02-heaven         | 违反元规则吗？合规检查 |   🔴    |
|                   | 03-vision         | 如何服务愿景？战略对齐 |   🔴    |
| **Tier-2 (应该)** | 01-philosophy     | 符合什么原则？         |   🟠    |
|                   | 04-governance     | 需要什么流程？         |   🟠    |
|                   | 05-actors         | 谁来执行？角色分配     |   🟠    |
| **Tier-3 (推荐)** | 06-context        | 当前状态如何？         |   ⚠️    |
|                   | 07-memory         | 需要记住什么？         |   ⚠️    |
|                   | 08-infrastructure | 需要什么基础设施？     |   ⚠️    |
|                   | 09-output         | 产出是什么？           |   ⚠️    |
|                   | 10-support        | 需要什么工具？         |   ⚠️    |

#### 3.3.4 完整性规则

```
complete_analysis ≝
    ∀pillar ∈ Tier1: covered(pillar)         [Tier-1 全覆盖: 必须]
    ∧ |covered(Tier2)| ≥ 2                   [Tier-2 至少2/3: 应该]
    ∧ |covered(Tier1∪Tier2∪Tier3)| / 11 ≥ 60% [总覆盖度 ≥ 60%]

incomplete_analysis ≝ ¬complete_analysis
    → mark_as("不完整")
    → request_supplement(missing_pillars)
    → block_execution() [仅限 Tier-1 缺失时]
```

**逻辑一致性说明** (回应 Review L0-4):
- Tier-1 缺失 = 阻断执行（硬约束）
- Tier-2 部分缺失 = 要求补充（软约束）
- Tier-3 缺失 = 建议补充（推荐）
- 不再使用 v1.0 中 S1/S2 的矛盾定义

#### 3.3.5 与 Rule-R/T 的关系 (回应 Review L0-3/L0-5)

Protocol-T 作为 L2 协议，**从属于** L0 元规则：

| 元规则              | Protocol-T 遵从方式                                            |
| :------------------ | :------------------------------------------------------------- |
| Rule-R (资源守恒)   | 分析深度与输入复杂度成正比；简单输入豁免；分层覆盖避免过度分析 |
| Rule-T (时间相对性) | 十柱分析应在 30 秒内完成；不延迟人类交付时间线                 |
| Rule-I (中断优先级) | INT-0/INT-1 可跳过 Protocol-T；INT-2 完成当前分析后处理        |

#### 3.3.6 豁免机制

| 豁免类型 | 审批人           | 条件                 |
| :------- | :--------------- | :------------------- |
| 临时豁免 | @Worker 自行判断 | 输入明确属于豁免清单 |
| 正式豁免 | @Prime 或 Board  | 复杂场景需正式申请   |
| 紧急豁免 | 自动             | INT-0/INT-1 级别中断 |

### 3.4 L4 工具: 十柱分析模板

**新增文件**: `10-support/03-templates/ten-pillar-template.md`

提供结构化模板，Worker 可快速执行十柱分析。模板包含：
- 十柱问题清单（对应 3.3.3 矩阵）
- Tier 标记字段
- 覆盖度自动计算指引
- 豁免声明区域

---

## 4. 影响分析 (Impact)

### 4.1 正面影响

| 影响项         | 描述                           | 程度  |
| :------------- | :----------------------------- | :---: |
| **思维完整性** | AI 思考覆盖十柱系统维度        |  高   |
| **合规性保证** | 想法/需求首先经过合规检查      |  高   |
| **愿景对齐**   | 所有想法明确服务愿景           |  中   |
| **可追溯性**   | 每个想法的维度覆盖可审计       |  中   |
| **治理前置**   | RFC/Protocol 流程在执行前触发  |  中   |
| **L0 完整性**  | 不触碰 SEALED 文件，零 L0 风险 |  高   |

### 4.2 对各层级的影响

| 层级            | 影响                         | 性质           |
| :-------------- | :--------------------------- | :------------- |
| L-2 Meta-Vision | 无影响                       | —              |
| L-1 Philosophy  | 追加 CoverageConstraint 子类 | 扩展（非修改） |
| L0 Meta-Rules   | **无任何修改**               | SEALED 保持    |
| L1 Vision       | 无影响                       | —              |
| L2 Governance   | 新增 Protocol-T              | 新增协议       |
| L3-L4 Execution | 新增分析模板                 | 工具辅助       |

### 4.3 兼容性

| 兼容项                    | 状态  | 说明                         |
| :------------------------ | :---: | :--------------------------- |
| 与 L0 Meta-Rules          |   ✅   | 不修改，协议从属于 R/T/I     |
| 与 L-1 Philosophy         |   ✅   | 使用现有约束论框架扩展       |
| 与现有 Protocol A/B/C/D/H |   ✅   | Protocol-T 独立运作          |
| 与 extensions.md 现有内容 |   ✅   | 追加第四子类，不修改前三部分 |
| 与现有 Worker 工作流      |   ✅   | 仅改变思维模式，不改变工具链 |

### 4.4 资源消耗预估

| 资源   | 消耗            | 说明                            |
| :----- | :-------------- | :------------------------------ |
| Token  | +200~500/次分析 | 仅重大输入触发                  |
| 时间   | +15~30 秒/次    | 模板辅助下可控                  |
| 存储   | < 0.5 MB        | 三个新增文件                    |
| 注意力 | 低              | Worker 执行，不增加 @Prime 负担 |

---

## 5. 风险评估 (Risk)

### 5.1 风险矩阵

| 风险     | 概率  | 影响  | 等级  | 缓解措施                               |
| :------- | :---: | :---: | :---: | :------------------------------------- |
| 认知过载 |  中   |  中   |   🟠   | 分层覆盖 (Tier-1/2/3) 降低每次分析负担 |
| 形式主义 |  中   |  中   |   🟠   | Tier-1 要求实质分析而非勾选            |
| 过度触发 |  低   |  中   |   🟡   | 明确豁免清单 (§3.3.2)                  |
| 触发不足 |  中   |  低   |   🟡   | 试运行期间收集数据调整触发条件         |
| 模板僵化 |  低   |  低   |   🟢   | 模板可按 RFC 流程迭代                  |

### 5.2 回滚计划

若试运行评估不达标，按以下步骤回滚:

| 阶段    | 动作                                                         | 责任人           |
| :------ | :----------------------------------------------------------- | :--------------- |
| 1. 暂停 | 停止执行 Protocol-T                                          | @Worker-OpenCode |
| 2. 评估 | 收集失败数据并分析原因                                       | @Builder         |
| 3. 决策 | @Prime 裁定回滚或调整                                        | @Prime           |
| 4. 执行 | 删除 `protocol-t-ten-pillar.md`；回滚 extensions.md 追加内容 | @Worker          |
| 5. 记录 | 将回滚经验写入 `07-memory/06-learnings/`                     | @Keeper          |

**回滚成本**: 低。L2 协议和 L-1 追加内容可安全移除，不影响任何上层约束。

---

## 6. 实施计划

### 6.1 实施阶段

| 阶段        | 内容                        | 里程碑                        |   时间   |
| :---------- | :-------------------------- | :---------------------------- | :------: |
| **Phase 1** | L-1 CoverageConstraint 追加 | extensions.md 更新            |  Week 1  |
| **Phase 2** | L2 Protocol-T 创建          | protocol-t-ten-pillar.md 生效 |  Week 1  |
| **Phase 3** | L4 模板创建                 | ten-pillar-template.md 可用   |  Week 1  |
| **Phase 4** | 试运行                      | 仅 @Worker-OpenCode 执行      | Week 2-3 |
| **Phase 5** | 评估与调整                  | 收集反馈，调整触发条件/阈值   |  Week 4  |
| **Phase 6** | 全面推行（或回滚）          | 所有 Worker 执行 / 或回滚     | Week 5+  |

### 6.2 验收标准

| 标准              | 指标                         | 目标       |
| :---------------- | :--------------------------- | :--------- |
| **Tier-1 覆盖率** | 重大输入的 Tier-1 全覆盖比例 | ≥ 90%      |
| **总覆盖率**      | 重大输入的总覆盖度           | ≥ 60%      |
| **响应时间**      | 十柱分析额外耗时             | < 30 秒/次 |
| **误触发率**      | 简单查询被错误触发的比例     | < 5%       |
| **满意度**        | @Prime 对分析质量的评价      | ≥ 4/5      |

### 6.3 验证方法

1. **抽样审计**: 每周随机抽取 10 个输入，审计覆盖率
2. **日志分析**: 统计触发/豁免比例，优化触发条件
3. **反馈收集**: @Prime 每月评价分析质量
4. **回滚评判**: 若 Week 4 评估中任一指标未达 50%，启动回滚流程

---

## 7. 决策请求 @Prime

请求 @Prime 和 Board 审批以下内容:

1. ☑️ 批准 L-1 约束扩展方案（CoverageConstraint 追加至 extensions.md）
2. ☑️ 批准 L2 Protocol-T 新增（十柱覆盖协议）
3. ☑️ 批准 L4 模板新增（十柱分析模板）
4. ☑️ 批准 6 阶段实施计划
5. ☑️ 批准试运行范围（@Worker-OpenCode，Week 2-3）

**批准条件** (per rfc.md §3.3):
- L-1 追加: @Prime 批准 + Board 多数票 ✅
- L2 新增: Board 多数票 ✅

**批准日期**: 2026-02-15
**批准人**: @Prime

---

## 8. 审议记录 (Review Log)

### 8.1 v1.0 评审反馈

- **@Worker-OpenCode (Red Team)**: REQUEST_CHANGES — 3 关键 + 5 重大问题
  - 详见: `07-memory/01-feedback/rfc-2026-0215-review.md`
  - 核心结论: 降级方案层级，移除 L0/L-1 维度变更

### 8.2 Antigravity 审议记录

- **@Worker-Antigravity**: [APPROVE_WITH_MANDATORY_CONDITIONS (2026-02-15)](../../reviews/rfc-ten-pillar-antigravity-review-20260215.md)

### 8.3 Board 审议

| 角色     | 评估项               | 意见                                 | 日期       |
| :------- | :------------------- | :----------------------------------- | :--------- |
| @Builder | 可行性 (Feasibility) | ✅ APPROVE - 实施已完成，文件已创建   | 2026-02-15 |
| @Devil   | 风险 (Risk)          | ✅ APPROVE - 回滚计划完善，L0无风险   | 2026-02-15 |
| @Sage    | 一致性 (Alignment)   | ✅ APPROVE - 与系统愿景对齐           | 2026-02-15 |
| @Keeper  | 记录                 | ✅ RECORDED - RFC状态已更新为APPROVED | 2026-02-15 |

**Board 决议**: 全票通过 (4/4)

---

## 附录

### A. 参考文档

| 文档               | 位置                                                            | 关联              |
| :----------------- | :-------------------------------------------------------------- | :---------------- |
| RFC 协议           | `04-governance/02-protocols/rfc.md`                             | 本提案格式标准    |
| 约束论扩展         | `01-philosophy/02-dimensions/03-constraint/extensions.md`       | L-1 扩展目标      |
| Meta-Rules         | `02-heaven/03-constraint/meta-rules.md`                         | L0 约束（不修改） |
| Philosophy INDEX   | `01-philosophy/INDEX.md`                                        | L-1 维度体系      |
| Philosophy Charter | `01-philosophy/01-constitution/philosophy-charter.md`           | 维度生成法理      |
| v1.0 评审报告      | `07-memory/01-feedback/rfc-2026-0215-review.md`                 | 本次重构依据      |
| 十柱覆盖分析       | `07-memory/01-feedback/ten-pillar-coverage-analysis.md`         | 问题分析          |
| 层级约束分析       | `07-memory/01-feedback/ten-pillar-layer-constraint-analysis.md` | 方案分析          |

### B. v1.0 → v2.0 变更追踪

| Review 问题             | 严重性 | v2.0 处理方式                                        |
| :---------------------- | :----: | :--------------------------------------------------- |
| F-1: RFC ID 格式        |   🔴    | ✅ 修正为 RFC-PROTOCOL-20260215-01                    |
| F-2: 存储位置           |   🔴    | ⚠️ 文件名已修正；待 06-context/30-areas/rfc/ 目录建立后迁移 |
| F-3: Frontmatter 字段   |   🟠    | ✅ Owner → Author；补充 RFC ID                        |
| F-4: 审议记录缺失       |   🟠    | ✅ 新增 §8 审议记录                                   |
| L1-1: 不可还原性        |   🔴    | ✅ 移除第13维度，改为 CoverageConstraint 子类         |
| L1-2: 最小性约束        |   🟠    | ✅ 使用现有 extensions.md 框架                        |
| L1-3: 生成程序缺失      |   🟠    | ✅ 不再需要（不新增维度）                             |
| L1-4: 目标文件冲突      |   🟠    | ✅ 追加而非覆盖                                       |
| L1-5: 编号越界          |   🟠    | ✅ 不再使用"第13维度"编号                             |
| L0-1: SEALED 违规       |   🔴    | ✅ 不修改任何 L0 文件                                 |
| L0-2: 三条设计冲突      |   🟠    | ✅ 不新增 Rule-S                                      |
| L0-3: Rule-S/R 隐性冲突 |   🟠    | ✅ Protocol-T 从属 R/T/I (§3.3.5)                     |
| L0-4: S1/S2 内部矛盾    |   🟠    | ✅ 重新设计分层模型 (§3.3.4)                          |
| L0-5: 元规则关系缺失    |   🟡    | ✅ 定义 Protocol-T 与 R/T/I 关系 (§3.3.5)             |
| 回滚计划缺失            |   🟡    | ✅ 新增 §5.2 回滚计划                                 |

### C. 相关 RFC

| RFC                             |    状态    | 关联             |
| :------------------------------ | :--------: | :--------------- |
| RFC-PROTOCOL-20260215-01 (v1.0) | SUPERSEDED | 本文件 v2.0 替代 |
| RFC-2026-0212                   |   ACTIVE   | RFC 协议基础     |

---

*Draft by @Worker-OpenCode*
*Date: 2026-02-15*
*Version: 2.0 — Refactored per Review Feedback*
*Status: IMPLEMENTED — Board Approved 2026-02-15*