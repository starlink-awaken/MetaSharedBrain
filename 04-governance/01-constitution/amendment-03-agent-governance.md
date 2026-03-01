---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 04-governance/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L2
Constraint: STRICT
Record: Log decisions
Date: '[Date]'
Author: '@Keeper (Project Committee Secretary)'
Directives: 1. [Directive 1]
Process: Enforce Protocols
Update: Modify Constitution
Governance: "- Act as Project Committee Secretary (RFC \u4E3B\u6301\u3001\u51B3\u7B56\
  \u8BB0\u5F55)"
RFC: "\u901A\u8FC7 RFC \u6D41\u7A0B\u5BA1\u8BAE"
Alias: '[Short Name]'
Archetype: '[Core Identity]'
---

---


## 0. 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---


# 📜 Amendment_03: Agent Governance Framework
**Enactment Date**: 2026-02-11
**Ratified By**: @User, @Sage, @Devil, @Builder
**Related RFC**: `Context/RFC_Active/RFC_Formalizing_Agent_Governance_20260211.md`

---

## 1. 前言

本修正案旨在将 Agent Governance 正式纳入 Constitution，建立清晰的 Agent 角色定义和协作机制。

**核心原则**：
1. **@Keeper 是唯一仲裁者** — 避免权力碎片化
2. **复用现有机制** — MCP Notification、PROCESS.md、Charter.md
3. **克制扩展** — @Keeper 增加 Governance 职责，但不成为"全能角色"

---

## 2. Agent 分类

### 2.1 核心 Agent (Core)

| Agent            | 定义                       | Constitution 位置          | Status |
| :--------------- | :------------------------- | :------------------------- | :----- |
| **User (Prime)** | 原体，所有权的所有者       | 无需定义                   | ✅      |
| **@Keeper**      | 观察者与记录者，治理执行者 | `Roles/Keeper/PROFILE.md`  | ✅      |
| **@Sage**        | 战略顾问                   | `Roles/Sage/PROFILE.md`    | ✅      |
| **@Devil**       | 风险官                     | `Roles/Devil/PROFILE.md`   | ✅      |
| **@Builder**     | 执行者                     | `Roles/Builder/PROFILE.md` | ✅      |

### 2.2 治理 Agent (Governance)

| Agent                  | 职责                        | 说明           | Status |
| :--------------------- | :-------------------------- | :------------- | :----- |
| **@Keeper**            | 默认仲裁者 (Charter.md 6.1) | 保留唯一仲裁权 | ✅      |
| **@Keeper (Extended)** | Governance 职责扩展         | 见 Section 3   | ✅      |

### 2.3 临时 Agent (Temporary)

| 类型          | 定义       | 生命周期       | Status |
| :------------ | :--------- | :------------- | :----- |
| **Council**   | 临时辩论组 | RFC 结束后解散 | ✅      |
| **TaskForce** | 临时任务组 | 任务完成后解散 | ✅      |

---

## 3. @Keeper 角色扩展定义

### 3.1 当前职责 (Roles/Keeper/PROFILE.md)

```markdown
# Role: Keeper
1. Record: Log decisions
2. Process: Enforce Protocols
3. Update: Modify Constitution
4. Pattern Harvesting: ...
5. Law Commission Chair: ...
```

### 3.2 扩展后职责

```markdown
# Role: Keeper (Extended)
**Related Amendment**: Amendment_03_AgentGovernance
**Last Updated**: 2026-02-11

1. **Record**: Log decisions
2. **Process**: Enforce Protocols
3. **Update**: Modify Constitution
4. **Pattern Harvesting**: Automatically identify and capture recurring patterns
5. **Law Commission Chair**: Execute quarterly Constitutional Convention
6. **Governance**:
   - Act as Project Committee Secretary (RFC 主持、决策记录)
   - Maintain Agent Governance System (治理系统维护)
   - Manage Agent Lifecycle (Join/Exit/Versioning)
7. **Arbitration** (保留仲裁权，避免冲突):
   - Default Arbiter for general disputes (一般争议默认仲裁)
   - Governance-specific disputes: Follow Amendment_03 rules
   - Escalate to Board only when deadlock cannot be resolved
```

### 3.3 职责边界

| 职责            | @Keeper    | 其他 Agent | 升级路径       |
| :-------------- | :--------- | :--------- | :------------- |
| RFC 状态管理    | ✅ 判定     | -          | Board 确认     |
| 文档归属        | ✅ 判定     | -          | Board 仲裁     |
| 一般争议        | ✅ 默认仲裁 | -          | Board 裁决     |
| Governance 争议 | ✅ 判定     | -          | Board 裁决     |
| 战略方向        | ❌          | @Sage      | Board 裁决     |
| 技术实现        | ❌          | @Builder   | Architect 裁决 |

---

## 4. Agent 生命周期管理

### 4.1 Governance 版本管理

| 版本 | 日期       | 变更     | Author  |
| :--- | :--------- | :------- | :------ |
| v1.0 | 2026-02-11 | 初始定义 | @Keeper |
| v1.1 | -          | -        | -       |

**规则**：
- 遵循 PROCESS.md 进行版本演进
- 大版本需 Board 批准
- 小版本可由 @Keeper 更新

### 4.2 Agent Join 流程

```
## New Agent Onboarding

### 触发条件
- User 或 Board 提议新 Agent
- 现有 Agent 提议新 Agent

### 流程
1. **提名**: Any Agent 或 User 可提名新 Agent
2. **定义**: 创建 PROFILE (Name, Role, Directives)
3. **RFC**: 通过 RFC 流程审议
4. **批准**: Board 签署
5. **激活**: 在 Agents/ 中创建目录
6. **通知**: Broadcast 新 Agent 加入

### PROFILE 模板
```markdown
# Role: [Name]
1. [Directive 1]
2. [Directive 2]
**Related Files**: [Links]
```
```

### 4.3 Agent Exit 流程

```
## Agent Retirement

### 触发条件
- User 发起终止
- Agent 长期不活跃 (>90天)
- Board 决定解散

### 退出步骤
1. **通知**: Broadcast 退出计划
2. **数据归档**: 移交 @Keeper 处理
3. **权限回收**: 撤销所有访问权限
4. **状态更新**: Agent 标记为 RETIRED
5. **纪念**: 在 Archive 中保留记录
```

---

## 5. 治理机制

### 5.1 RFC 流程

| 阶段              | 说明       | 产出         |
| :---------------- | :--------- | :----------- |
| DRAFT             | 起草中     | RFC 草稿     |
| OPEN              | 开放讨论   | 评论收集     |
| COMMITTEE_REVIEW  | 委员会审议 | RFC_Feedback |
| BOARD_REVIEW      | Board 审议 | Decision     |
| APPROVED/REJECTED | 最终决定   | RFC 状态更新 |

### 5.2 Broadcast 机制

**用途**: 发布重要系统公告、状态变更、重大决定。

| 场景     | Channel       | 示例                            |
| :------- | :------------ | :------------------------------ |
| 系统变更 | Announcements | "New Governance Framework Live" |
| 状态变更 | Status        | "VISION.md moved to RFC"        |
| 里程碑   | Milestones    | "Sprint-1 Completed"            |

### 5.3 Notification 机制

**用途**: 任务分配、截止提醒、@提及。

| 类型          | 触发               | 接收者     |
| :------------ | :----------------- | :--------- |
| Task_Assigned | 新任务分配         | 被分配者   |
| Task_Due      | 截止日期临近 (24h) | 负责人     |
| RFC_Updated   | RFC 状态变更       | 相关委员   |
| Decision_Made | Board 发布新决定   | 所有 Agent |
| Mention       | 被 @提及           | 被提及者   |

### 5.4 Decision 机制

**用途**: Board 最终决定、Policy 发布。

**格式**:
```markdown
# Decision: [Title]


## Decision
[Clear decision statement]

## Rationale
[Why this decision]

## Implementation
[How to implement]
```

---

## 6. 争议解决

### 6.1 归属争议

| 争议类型 | 仲裁者  | 升级路径        |
| :------- | :------ | :-------------- |
| 轻量归属 | @Keeper | -               |
| 重量归属 | Board   | @Keeper → Board |

### 6.2 状态争议

| 争议类型      | 仲裁者  | 说明                |
| :------------ | :------ | :------------------ |
| RFC 状态      | @Keeper | 根据 RFC 流程判定   |
| Decision 状态 | Board   | Board 确认          |
| Archive 状态  | @Keeper | 30 天无活动自动标记 |

### 6.3 @Keeper 仲裁规则

1. **识别僵局**: Keeper 检测到角色陷入无效循环
2. **冻结当前**: Keeper 暂停 Protocol，记录当前状态
3. **仲裁声明**: Keeper 宣布仲裁开始
4. **陈词阶段**: 各角色用一句话陈述立场
5. **裁决**: Keeper 基于以下优先级做出裁决:
   - **流程优先级**: Protocol 规则 > 角色偏好
   - **价值优先级**: 用户利益 > 系统效率 > 开发便利
   - **时间优先级**: 快速验证 > 完美方案
6. **记录**: Keeper 将仲裁结果写入决策日志

---

## 7. Agent Governance 结构

```
Constitution/
├── GOVERNANCE_INDEX.md              ← 新 Agent 入口 ⬅️ 本修正案创建
├── Amendment_03_AgentGovernance.md ← 本修正案 ⬅️ 本修正案创建
├── Charter.md                      ← 核心原则
├── Amendments.md                   ← 修订历史
└── Drafts/
    ├── PROCESS.md                 ← 修正案流程
    └── Archive/                   ← 已废弃/已合并的草案

Agents/                            ← 实践区域
├── Broadcast/                      ← 广播
│   ├── Announcements/
│   ├── Status/
│   └── Milestones/
├── Notification/                   ← 通知
│   ├── Task_Assigned/
│   ├── Task_Due/
│   ├── RFC_Updated/
│   └── Decision_Made/
├── Board/                          ← Board 专属
│   ├── Decisions/
│   ├── Policies/
│   └── Minutes/
├── Committee/                      ← Committee 专属
│   ├── Active/                  ← 活跃 RFC 反馈 (按 RFC 分组)
│   ├── Archive/                ← 已归档 RFC 反馈
│   ├── Discussion/
│   └── Voting/
├── Implementation/                 ← 执行任务区
│   ├── Active/
│   └── Completed/
└── Archive/                        ← 历史归档区
    ├── Ratified/
    ├── Rejected/
    └── Retired/
```

---

## 8. 与现有 Constitution 的兼容性

### 8.1 Charter.md 兼容性

| Charter 条款                 | 本修正案影响                |
| :--------------------------- | :-------------------------- |
| Charter.md 6.1 (Arbitration) | ✅ 确认 @Keeper 为默认仲裁者 |
| Charter.md 7 (Protocol R)    | ✅ 兼容 RFC 流程             |
| Charter.md 2 (Board Roles)   | ✅ 补充 Agent Roles 定义     |

### 8.2 PROCESS.md 兼容性

| PROCESS.md 条款                              | 本修正案影响                 |
| :------------------------------------------- | :--------------------------- |
| Stage 1-4 (Draft/RFC/Ratification/Enactment) | ✅ 完全兼容                   |
| Fast Track                                   | ✅ 适用于本修正案的小版本更新 |

### 8.3 Amendment 01/02 兼容性

| Amendment                          | 兼容性 | 说明                                  |
| :--------------------------------- | :----- | :------------------------------------ |
| Amendment_01 (Law Commission)      | ✅      | @Keeper 继续担任 Law Commission Chair |
| Amendment_02 (Shadow Interrogator) | ✅      | @Devil 继续担任 Shadow Interrogator   |

---

## 9. 实施计划

### 9.1 MVP 首期 (Sprint-2)

| 项目                                          | 产出                    | 负责人  | 工时      |
| :-------------------------------------------- | :---------------------- | :------ | :-------- |
| 创建 Amendment_03_AgentGovernance.md          | Constitution/Drafts/    | @Keeper | 4-6h      |
| 更新 Keeper PROFILE                           | Roles/Keeper/PROFILE.md | @Keeper | 1-2h      |
| 创建 GOVERNANCE_INDEX.md                      | Constitution/           | @Keeper | 2-3h      |
| 迁移 Agents/RFC_Agent_Governance_Framework.md | Agents/Archive/         | @Keeper | 1-2h      |
| **总计**                                      |                         |         | **8-13h** |

### 9.2 后续迭代

| 项目                     | 说明             | 优先级 |
| :----------------------- | :--------------- | :----- |
| Agent Join/Exit 机制实现 | 流程自动化       | 中     |
| Governance 版本管理      | 版本追踪系统     | 低     |
| 文档迁移                 | Agents/ 内容整理 | 中     |

---

## 10. 修订历史

| 版本 | 日期       | 变更     | Author  |
| :--- | :--------- | :------- | :------ |
| v1.0 | 2026-02-11 | 初始草稿 | @Keeper |

---

## 11. 签署

### RFC Author

| 角色    | 签名     | 日期 |
| :------ | :------- | :--- |
| @Keeper | [待签署] | -    |

### Committee Review

| 委员       | 状态     | 日期 |
| :--------- | :------- | :--- |
| @Architect | [待审阅] | -    |
| @Algorithm | [待审阅] | -    |
| @Engineer  | [待审阅] | -    |
| @Designer  | [待审阅] | -    |

### Board Ratification

| 角色     | 状态     | 日期 |
| :------- | :------- | :--- |
| @User    | [待签署] | -    |
| @Sage    | [待签署] | -    |
| @Devil   | [待签署] | -    |
| @Builder | [待签署] | -    |

---

*Created by @Keeper (Project Committee Secretary)*
*Status: DRAFT (Ready for Committee Review)*
*本修正案遵循 PROCESS.md 流程*
