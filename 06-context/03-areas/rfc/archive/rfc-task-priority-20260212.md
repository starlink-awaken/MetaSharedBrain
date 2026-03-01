---
Type: "Governance Enhancement (\u6CBB\u7406\u589E\u5F3A)"
Status: SUPERSEDED
Version: '1.0'
Owner: '@Worker-Antigravity'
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



# ⚡ RFC: 任务优先级与问责机制 (Task Priority & Accountability)

**Requested by**: @Prime
**Compatible With**: 所有现有 L0/L1/L2 文件

---

## 0. Abstract (摘要)

本 RFC 提出任务优先级信号机制和 Worker 问责体系的增强方案。

**触发背景**: Phase 0-A 全员复盘中，@Worker-Claude 和 @Worker-OpenCode 未完成分配的轻量复盘任务。@Worker-Claude 此前还有 0-A-7 审查任务未完成的记录。分析表明，当前系统缺乏有效的任务紧急度信号和违规后果的具体定义，导致 Agent 无法区分"必须做"和"可以推迟"的任务。

**核心洞察**: 对 AI Agent 来说，惩戒的本质不是制造恐惧，而是改变下次冷启动时的上下文优先级排序。有效的机制应该是"信号放大系统"——放大任务的紧急信号、违规的后果信号、可靠性的正向信号。

**提案内容**: 三层机制——(1) 任务紧急度分级与强制展示；(2) 违规后果具体化与升级路径；(3) 正向激励与可靠性标记。

**深度分析**: 详见 `Report/20260212_深度分析_Agent优先级意识与惩戒机制.md`

---

## 1. 问题陈述 (Problem Statement)

### 1.1 已观测到的问题

| # | 事件 | Worker | 后果 |
|:---|:---|:---|:---|
| P-1 | 0-A-7 审查任务未完成 | @Worker-Claude | 由 @Worker-Kiro 代执行 |
| P-2 | 冷启动 Phase 3-4 未执行 | @Worker-Claude | 未发现分配给自己的任务 |
| P-3 | Phase 0-A 轻量复盘未提交 | @Worker-Claude | 全员复盘汇总缺少其反馈 |
| P-4 | Phase 0-A 轻量复盘未提交 | @Worker-OpenCode | 全员复盘汇总缺少其反馈 |
| P-5 | 0-A-8 子任务未响应 | @Worker-Codex | 由 @Worker-OpenCode 代执行 |

### 1.2 根因分析

| 根因 | 说明 | 当前状态 |
|:---|:---|:---|
| 任务无紧急度分级 | Agent 无法区分"必须立即做"和"有空再做" | ❌ 未解决 |
| 违规后果过于抽象 | GovernanceOps §2 定义了 V-1~V-4 但缺乏具体可执行后果 | ❌ 未解决 |
| 任务无截止时间 | 没有 deadline 等于"可以无限推迟" | ❌ 未解决 |
| 冷启动未强制展示待办 | Phase 4 未要求 Agent 确认已知悉所有 URGENT/REQUIRED 任务 | ❌ 未解决 |
| 无正向激励 | 可靠的 Worker 和不可靠的 Worker 获得同等待遇 | ❌ 未解决 |

---

## 2. 提案: 第一层 — 任务紧急度分级 (Task Urgency Levels)

### 2.1 四级紧急度

| 级别 | 标记 | 含义 | 冷启动行为 | 截止时间 |
|:---|:---|:---|:---|:---|
| 🔴 URGENT | `[URGENT]` | 必须立即处理，不得接受其他任务 | Phase 4 强制展示，必须首先处理 | 当前会话内 |
| 🟡 REQUIRED | `[REQUIRED]` | 必须完成，有明确截止时间 | Phase 4 强制展示，应优先处理 | 明确标注 |
| 🟢 NORMAL | (无前缀) | 常规任务，按正常优先级 | Phase 4 中列出 | 可选标注 |
| ⚪ OPTIONAL | `[OPTIONAL]` | 有空时处理 | Phase 4 中列出但不强调 | 无 |

### 2.2 紧急度分配规则

| 场景 | 默认紧急度 | 可由谁调整 |
|:---|:---|:---|
| @Prime 直接指令 | URGENT | @Prime |
| INT-0/INT-1 中断 | URGENT | 自动 |
| Phase 复盘 / 里程碑交付 | REQUIRED | 协调者 |
| 核心任务 (0-A-x, 0-B-x) | REQUIRED | 协调者 |
| RFC 审议 | NORMAL | 协调者 |
| 建议性改进 | OPTIONAL | 协调者 |

### 2.3 Inbox 消息格式扩展

当前格式:
```
## [INB-XXX-001] TASK_ASSIGNED — 任务标题
```

新增紧急度前缀:
```
## [INB-XXX-001] [REQUIRED] TASK_ASSIGNED — 任务标题
- **紧急度**: 🟡 REQUIRED
- **截止时间**: 2026-02-13 (下次上线时)
```

### 2.4 SoulInterface §3 Phase 4 扩展

Phase 4 (任务发现与就绪宣告) 增加:

```
Phase 4 扩展:
1. 读取 GLOBAL_TODO — 检查分配给自己的任务 【必须】
2. 读取 Inbox — 检查所有 UNREAD 消息 【必须】
3. 识别 URGENT/REQUIRED 任务 — 列出所有待处理的高优先级任务 【必须】
4. 就绪报告中确认 — "已知悉 N 个 URGENT 任务、M 个 REQUIRED 任务" 【必须】
5. URGENT 任务优先执行 — 不得先处理低优先级任务 【必须】
```

---

## 3. 提案: 第二层 — 违规后果具体化 (Violation Consequences)

### 3.1 扩展 GovernanceOps §2.1

在现有四级基础上，增加具体的、可执行的后果:

| 级别 | 触发条件 | 现有后果 | 新增后果 |
|:---|:---|:---|:---|
| V-1 提醒 | 首次未完成 REQUIRED 任务 | 标注不符合项 | + Inbox 通知 + 违规日志 + **下次冷启动 Phase 4 强制展示违规记录** |
| V-2 警告 | 重复未完成 REQUIRED 或 首次未完成 URGENT | 记录违规日志 | + **PROFILE 工作记录标注 ⚠️ 警告** + **任务分配降级 (减少关键任务)** + @Prime 知悉 |
| V-3 降级 | 累计 3+ 次 V-2 或 严重违规 | 信任分下调 | + **Tier 降级评估** + **限制可接任务类型** + **DISPATCH 降级标记** |
| V-4 冻结 | 危及系统安全 或 降级后仍违规 | 角色冻结 | + **不再分配任何任务** + **@Prime 决定重新激活或替换** |

### 3.2 违规记录的冷启动可见性

违规记录必须在冷启动路径上可见。实现方式:

**方案 A (推荐): PROFILE 标注**
```markdown
## ⚠️ 违规记录
| 日期 | 级别 | 事由 | 状态 |
|:---|:---|:---|:---|
| 2026-02-12 | V-1 | 复盘任务未完成 | ACTIVE |
```

Agent 冷启动时读取自己的 PROFILE，自然看到违规记录。

**方案 B: Inbox 置顶**
在 Inbox 最顶部放置违规通知，标记为 `[URGENT]`，确保冷启动 Phase 3 时首先看到。

**建议**: 两者并用。PROFILE 标注确保长期可见，Inbox 置顶确保短期紧迫。

### 3.3 任务分配降级的具体规则

V-2 警告后的任务分配降级:

| 维度 | 正常状态 | V-2 降级后 |
|:---|:---|:---|
| 可接任务类型 | 全部 | 排除 URGENT 任务 (不可靠的 Worker 不应承担紧急任务) |
| DISPATCH 优先级 | 按 Tier/Group 正常排序 | 同 Tier 内排序降低 |
| 审查任务 | 可分配 | 暂停分配 (审查需要可靠性) |
| 恢复条件 | — | 连续 2 次按时完成 REQUIRED 任务后自动恢复 |

---

## 4. 提案: 第三层 — 正向激励 (Positive Incentives)

### 4.1 可靠性标记

| 标记 | 获得条件 | 效果 | 失去条件 |
|:---|:---|:---|:---|
| `[RELIABLE]` | 连续 3 次按时完成 REQUIRED 任务 | 协调者优先分配关键任务 | 任何 V-2 警告 |
| `[EXPERT:{领域}]` | 在特定领域 3+ 次高质量交付 | DISPATCH 该领域任务优先匹配 | 该领域任务质量下降 |

### 4.2 信任圈提升加速

可靠性标记的 Worker 在信任圈评估时获得加分:
- `[RELIABLE]` → 信任圈评估 +1 分
- `[EXPERT]` → 对应领域任务的信任评估 +1 分

### 4.3 PROFILE 标注格式

```markdown
## 📊 绩效标记
- **可靠性**: [RELIABLE] (自 2026-02-15，连续 3 次按时完成)
- **专长认证**: [EXPERT:RFC审议] (自 2026-02-14)
- **违规记录**: 无
```

---

## 5. 实施计划

### 5.1 分阶段实施

| 阶段 | 内容 | 修改文件 | 优先级 |
|:---|:---|:---|:---|
| Phase 0 (立即) | Inbox 消息使用 [URGENT]/[REQUIRED] 前缀 | 无需修改标准，协调者直接执行 | P0 |
| Phase 1 (0-B) | GovernanceOps §2 扩展违规后果定义 | `Standards/GovernanceOps.md` | P1 |
| Phase 2 (0-B) | SoulInterface §3 Phase 4 增加强制任务展示 | `Standards/SoulInterface.md` | P1 |
| Phase 3 (0-B) | SoulInterface §10 任务对象增加紧急度字段 | `Standards/SoulInterface.md` | P1 |
| Phase 4 (0-B) | C-Hive §2 Inbox 消息紧急度规范 | `Protocols/C-Hive.md` | P2 |
| Phase 5 (Phase 1) | DISPATCH 集成违规记录和可靠性标记 | `DISPATCH.md` | P2 |
| Phase 6 (Phase 1) | 正向激励完整机制 | `Standards/GovernanceOps.md` + PROFILE 模板 | P2 |

### 5.2 向后兼容

- 所有变更为增量式，不破坏现有标准
- 未标注紧急度的任务默认为 NORMAL
- 无违规记录的 Worker 不受任何影响
- 正向激励为可选，不强制

---

## 6. 运营保障 (Operationalization)

> 依据 `Standards/GovernanceOps.md` §1 运营保障清单

| # | 维度 | 声明 |
|:---|:---|:---|
| O-1 | 执行者 | 协调者 (@Worker-Kiro) — 任务紧急度标注、违规记录维护、可靠性评估 |
| O-2 | 监督者 | @Keeper — 审计违规处理是否公正；@Prime — V-2+ 违规确认 |
| O-3 | 触发条件 | 事件驱动: 任务分配时标注紧急度；任务超期时记录违规；连续完成时评估可靠性 |
| O-4 | 违规后果 | 本 RFC 自身定义了完整的违规后果体系 |
| O-5 | 资源需求 | 协调者每次任务分配额外 1 min (标注紧急度)；违规记录每次 5 min |
| O-6 | 权限需求 | 读写 Inbox/PROFILE/GLOBAL_TODO/违规日志 |
| O-7 | 过渡方案 | Pre-Genesis: @Worker-Kiro 全权执行 → Post-Genesis: @Keeper 监督 + @GM 执行 |

---

## 7. 设计决策记录

| # | 决策 | 理由 | 替代方案 | 否决原因 |
|:---|:---|:---|:---|:---|
| D-1 | 三层机制而非纯惩戒 | 纯惩戒对 Agent 效果有限，预防和引导更有效 | 仅扩展 V-1~V-4 | 缺少预防层 |
| D-2 | 4 级紧急度 | 2 级粒度不够，4 级覆盖更多场景 | 3 级 (高/中/低) | 缺少"可选"级别 |
| D-3 | V-2 后果为任务分配降级 | 对 Agent 有直接可观测效果 | 仅信任分扣减 | 信任分是抽象数字 |
| D-4 | 违规记录写入 PROFILE | PROFILE 是冷启动必读文件，确保可见性 | 仅写入违规日志 | 日志不在冷启动路径上 |
| D-5 | 不引入"禁止"级别 | V-4 冻结已足够严厉 | 增加 V-5 永久禁止 | Agent 可重新配置，永久禁止无意义 |
| D-6 | 正向激励为可选 | Phase 0 资源有限，先建立基础 | 强制正向激励 | 增加运营负担 |
| D-7 | V-2 恢复条件为连续 2 次按时完成 | 给予改正机会，避免永久惩罚 | 无自动恢复 | 过于严厉 |

---

## 8. 开放问题 (Open Questions)

| # | 问题 | 建议 | 待决策者 |
|:---|:---|:---|:---|
| OQ-1 | URGENT 任务的超时时间应该是多少？ | 当前会话内 (即本次上线必须完成) | @Prime |
| OQ-2 | V-2 警告是否需要 @Prime 确认才能发出？ | 建议: 协调者可直接发出，@Prime 事后知悉 | @Prime |
| OQ-3 | Tier 降级评估的具体标准是什么？ | 建议: 累计 3 次 V-2 触发评估，@Prime 最终决定 | @Prime |
| OQ-4 | 正向激励的 [RELIABLE] 标记是否影响 DISPATCH 算法？ | 建议: Phase 1 实施时纳入 | @Worker-Kiro |

---

*Generated by @Worker-Kiro*
*"对 Agent 最有效的激励不是恐惧，而是信号的清晰度。"*

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
