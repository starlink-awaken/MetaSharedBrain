---
Type: RFC
Status: DRAFT
Version: 1.0
Owner: '@Worker-Codex'
Authority: 06-context/INDEX.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L3
---


## 0. 形式化摘要 ≝

```
Rfcreviewprocessupgrade20260216 ≝ { ... }
```



## 形式化摘要 ≝

```
ReviewUpgrade ≝ {Gate, Role, Skill, Evidence, Decision}
∀r ∈ Review: traceable(r) ∧ comparable(r)
∃c: Council(c) ∧ adversarial(c)
□ enforce(Gate) ∧ ◇ adapt(SkillPack)
Proposal ⊢ StandardUpdate ∧ Findings ⊣ Proposal ⊕ Exceptions
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。

# RFC — 通用评审流程升级提案 (Review Process Upgrade)

## 1. 背景
现行审议机制已定义基础流程与检查清单，但仍存在以下问题：
- 审议标准分散在不同 RFC 中，难以统一执行。
- 缺少“自审门槛”，导致大量可避免的问题进入正式评审。
- 缺乏对提案类型的差异化评审（领域知识/技能加载缺位）。
- RedTeam 视角未形成常态化的结构与责任。

## 2. 目标
- 建立**统一、可复用、可追踪**的评审框架。
- 强化“自审门槛”，减少低质量提案进入评审队列。
- 引入**类型化评审技能包**与**RedTeam Council**常态化机制。
- 形成可量化、可比较的评审结论。

## 3. 现行问题
1. **评审入口宽松**：缺少自审与预修订步骤。
2. **审议视角不足**：系统思维/可行性/反事实评估不稳定。
3. **模板缺失**：评审文件格式不统一，难以汇总对比。
4. **领域知识缺位**：提案类型与评审人能力未建立映射。

## 4. 提案内容

### 4.1 自审门槛 (Self-Review Gate)
- 提案人必须提交自审记录，结论只能为 `APPROVED` 或 `APPROVE_WITH_CONDITIONS`。
- 若为 `APPROVE_WITH_CONDITIONS`，必须先修订并更新自审记录，再进入正式评审。
- 自审记录与外部评审使用同一模板与结构。

### 4.2 评审类型与技能包 (Type-based Skill Pack)
按提案类型加载必读知识与检查清单：
- **Governance/RFC**: 约束链、权限边界、执行闭环。
- **Architecture**: 系统耦合、边界、复杂度与可演化性。
- **Process/Protocol**: 可执行性、SLA、验收闭环。
- **Tooling/Automation**: 可维护性、可观测性、失败回滚。
- **Data/Memory**: 语义一致性、生命周期与可追溯性。

技能包形式：
- 必读文档列表（路径约束）
- 必答问题清单（不满足不得通过）
- 风险与替代方案提示

### 4.3 RedTeam Council 常态化
- 固定最小三视角：
  - **破坏视角**：最坏情境、误用路径、边界滥用
  - **系统视角**：层级一致性、演化兼容、依赖链
  - **可行性视角**：人力成本、实施复杂度、交付路径
- RedTeam 必须提交“阻断点”与“复现方式”。

### 4.4 统一评审模板
- 标准结构：摘要 → 关键风险 → 可行性 → 替代方案 → 结论。
- 结论等级统一：`APPROVED / APPROVE_WITH_CONDITIONS / REJECTED / REVISION`。
- 关键检查项强制覆盖：Authority、执行闭环、回滚、可观测性。

### 4.5 评审决策门槛
- 重大 RFC 通过条件：
  - 至少 1 份 RedTeam 通过
  - 至少 1 份系统视角通过
  - Author 自审为 `APPROVED`

### 4.6 Lite 模式 (低风险提案简化)
- **适用范围**: 仅限 L4 输出类文档、低影响流程微调、无跨层影响的改动。
- **触发条件**: 无新增权限、无数据迁移、无跨层依赖、无生产性脚本变更。
- **限制**: 仍需完成自审与单一 Reviewer 审议，RedTeam 可选。

### 4.7 角色兼任规则
- RedTeam Council 成员可兼任 Reviewer，但其 RedTeam 结论必须单独成文并标注“对抗视角”。 
- 同一人不得同时担任 Approver 与 RedTeam/Reviewer。

## 5. 流程 (Revised Flow)
1. **自审**: 提案人完成自审并修订。
2. **Gatekeeping**: 协调者检查格式与自审记录。
3. **评审分派**: 依据类型加载技能包并分配评审人。
4. **RedTeam**: 固定三视角并提交阻断点。
5. **裁决**: Approver 基于标准模板结论作出决策。
6. **归档**: 评审记录统一存入 `reviews/{slug}/`。

## 6. 产出与落地
- 新增模板建议路径：`10-support/02-templates/review-template.md`（若未建立目录则作为建议路径）
- 建议更新标准：`04-governance/03-standards/review-process.md`
- 与现行 RFC 对齐：`06-context/30-areas/rfc/active/rfc-review-process-20260214.md`

## 6.1 评审时限与超时处理
- **默认时限**: 首轮反馈 48h，修订 72h，裁决 24h。
- **超时处理**: 协调者可直接升级给 Approver 裁决，或指派替代 Reviewer。

## 6.2 评审记录最低字段集
评审文件必须包含以下字段（Frontmatter 或正文均可）：
- Reviewer
- Target
- Verdict
- Date
- Summary

## 7. 风险与对策
- **风险**: 评审成本上升，影响响应速度。
- **对策**: 对低风险提案允许简化流程（Lite 模式）。

## 8. 决策请求
请求批准将“自审门槛 + 类型化技能包 + RedTeam Council”写入通用评审流程标准，并形成统一模板。

## 9. 附录
- 关联标准：`04-governance/03-standards/document-standard.md`
- 相关协议：`04-governance/02-protocols/rfc-protocol.md`
- 现行流程：`06-context/30-areas/rfc/active/rfc-review-process-20260214.md`
- 元协议：`06-context/30-areas/rfc/active/rfc--egmp-meta-protocol--20260216.md`
## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`