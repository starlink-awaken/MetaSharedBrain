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


## 0. 形式化摘要 ≝

```
Reasoningprotocol ≝ { ... }
```





---


# 📐 Reasoning Protocol: 十柱推理协议 (Protocol-T)



---

## 形式化摘要 ≝

```
Protocol_T : Protocol
内涵  ≝ {TriggerCondition, CoverageMatrix, CompletenessRule, ExemptionMechanism}
外延  ≝ {p | p ∈ L2 ∧ governs(p, ReasoningCoverage)}
公理  ≝
    (T1) ∀idea ∈ SignificantInput: has_coverage(idea, TenPillar)
    (T2) complete_coverage(idea) ≝ tier1_covered(idea) ∧ coverage(idea) ≥ 60%
    (T3) incomplete_reasoning → marked_as(incomplete) ∧ requires(supplement)
    (T4) Protocol_T.subordinateTo(Rule_R, Rule_T, Rule_I)
前置  ⊣ {L-1: CoverageConstraint(extensions.md), L0: Meta-Rules(R/T/I)}
衍化  ⊢ {L3: Context_Execution, L4: Template(ten-pillar-template.md)}
约束  ⚠️ REQUIRED — 重大输入必须执行
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须执行
>
> Protocol-T 确保重大想法/需求输入经过系统性的十柱维度覆盖分析。
> 本协议**从属于** L0 元规则 (Rule-R/T/I)，不可与之冲突。

---

## 1. 协议目标

1. **防止实现偏见**: 阻止 AI 在收到想法/需求时直接跳入实现层 (L3-L4)
2. **系统性思维**: 确保重大输入覆盖从起源 (L-2) 到支持 (L4) 的全系统维度
3. **分层约束**: 通过 Tier-1/2/3 分层，平衡完整性与效率
4. **可追溯性**: 每个想法的维度覆盖记录可审计

---

## 2. 触发条件

### 2.1 触发清单 — Protocol-T 仅在以下条件满足时触发

| 条件              | 定义                                       | 示例                     |
| :---------------- | :----------------------------------------- | :----------------------- |
| **新想法/新需求** | 用户提出尚未在系统中存在的功能、项目或变更 | "我想做一个任务管理系统" |
| **战略级决策**    | 涉及 L1-L2 层级的方向或流程变更            | "我们要改变技术栈"       |
| **架构级变更**    | 影响多个十柱层级的跨系统修改               | "重构记忆系统"           |

### 2.2 豁免清单 — Protocol-T 不触发

| 类别               | 示例                             |
| :----------------- | :------------------------------- |
| 简单查询           | "今天天气如何"、"解释一下X概念"  |
| Bug 修复           | "这个函数报错了"                 |
| 文档修正           | "修正错别字"                     |
| L3/L4 日常执行     | "运行测试"、"部署到生产"         |
| 已分析想法的子任务 | 已通过十柱分析的项目下的具体任务 |

### 2.3 触发判断流程

```
Input Received
    │
    ├── 属于豁免清单？ ──Yes──▶ 跳过 Protocol-T，正常执行
    │
    ├── 新想法/新需求？ ──Yes──▶ 触发 Protocol-T
    │
    ├── 战略级决策？ ──Yes──▶ 触发 Protocol-T
    │
    ├── 架构级变更？ ──Yes──▶ 触发 Protocol-T
    │
    └── 不确定？ ──▶ 默认不触发，记录到日志供后续审计
```

---

## 3. 十柱覆盖矩阵

### 3.1 覆盖矩阵定义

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

### 3.2 Tier 说明

**Tier-1 (🔴 必须)**: 缺失任一即阻断执行。这三柱回答"为什么"和"能不能"的根本性问题。

**Tier-2 (🟠 应该)**: 至少覆盖 2/3。这三柱回答"怎么做"的方法论问题。

**Tier-3 (⚠️ 推荐)**: 按需覆盖。这五柱回答"用什么"的执行性问题，可根据输入复杂度选择性覆盖。

---

## 4. 完整性规则

### 4.1 完整分析定义

```
complete_analysis ≝
    ∀pillar ∈ Tier1: covered(pillar)         [Tier-1 全覆盖: 必须]
    ∧ |covered(Tier2)| ≥ 2                   [Tier-2 至少2/3: 应该]
    ∧ |covered(Tier1∪Tier2∪Tier3)| / 11 ≥ 60% [总覆盖度 ≥ 60%]
```

### 4.2 不完整分析处理

```
incomplete_analysis ≝ ¬complete_analysis

处理流程：
├── Tier-1 缺失 → 🔴 阻断执行，要求补充
├── Tier-2 不足 → 🟠 标记为不完整，要求补充后可继续
└── 仅 Tier-3 缺失 → ⚠️ 建议补充，不阻断
```

### 4.3 覆盖度计算

```
覆盖度 = |已覆盖柱| / 11 × 100%

示例：
  覆盖 Tier-1(3) + Tier-2(2) + Tier-3(2) = 7/11 ≈ 63.6% ✅
  覆盖 Tier-1(2) + Tier-2(3) + Tier-3(5) = 10/11 ≈ 90.9% ❌ (Tier-1 缺失)
```

---

## 5. 与 L0 元规则的关系

Protocol-T 作为 L2 协议，**严格从属于** L0 元规则：

| 元规则              | Protocol-T 遵从方式                                            |
| :------------------ | :------------------------------------------------------------- |
| Rule-R (资源守恒)   | 分析深度与输入复杂度成正比；简单输入豁免；分层覆盖避免过度分析 |
| Rule-T (时间相对性) | 十柱分析应在 30 秒内完成；不延迟人类交付时间线                 |
| Rule-I (中断优先级) | INT-0/INT-1 可跳过 Protocol-T；INT-2 完成当前分析后处理        |

**冲突解决**: 当 Protocol-T 与 Rule-R/T/I 冲突时，**元规则优先**。Protocol-T 不得要求超出 Rule-R 预算的分析，不得违反 Rule-T 的交付时间线。

---

## 6. 豁免机制

| 豁免类型 | 审批人           | 条件                        | 记录要求       |
| :------- | :--------------- | :-------------------------- | :------------- |
| 临时豁免 | @Worker 自行判断 | 输入明确属于豁免清单 (§2.2) | 无需记录       |
| 正式豁免 | @Prime 或 Board  | 复杂场景，触发条件模糊      | 记录到任务日志 |
| 紧急豁免 | 自动             | INT-0/INT-1 级别中断        | 事后补录       |

---

## 7. 执行模板

Worker 执行 Protocol-T 时应使用标准模板：

- **模板位置**: `10-support/03-templates/ten-pillar-template.md`
- **使用方式**: 复制模板，填写各柱分析，计算覆盖度
- **输出位置**: 嵌入任务交付文件或独立存档至 `07-memory/01-feedback/`

---

## 8. 与其他协议的关系

| 协议              | 关系                                                |
| :---------------- | :-------------------------------------------------- |
| Protocol-A (分配) | Protocol-T 在 Protocol-A 之前执行（先分析，再分配） |
| Protocol-B (执行) | Protocol-T 的产出作为 Protocol-B 的输入上下文       |
| Protocol-C (复盘) | Protocol-C 评估 Protocol-T 的执行质量               |
| RFC 协议          | 涉及 L0/L1/L2 变更的想法，Protocol-T 完成后触发 RFC |

---

## 9. 验收标准

| 标准              | 指标                         | 目标       |
| :---------------- | :--------------------------- | :--------- |
| **Tier-1 覆盖率** | 重大输入的 Tier-1 全覆盖比例 | ≥ 90%      |
| **总覆盖率**      | 重大输入的总覆盖度           | ≥ 60%      |
| **响应时间**      | 十柱分析额外耗时             | < 30 秒/次 |
| **误触发率**      | 简单查询被错误触发的比例     | < 5%       |
| **满意度**        | @Prime 对分析质量的评价      | ≥ 4/5      |

---

*Protocol-T — "先思后行，覆盖全局。"*

_— @Worker-OpenCode, 2026-02-15 (per RFC-PROTOCOL-20260215-01)_