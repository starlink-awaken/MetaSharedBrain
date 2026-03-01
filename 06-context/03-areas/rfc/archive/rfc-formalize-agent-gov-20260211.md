---
Type: Knowledge
ID: RFC-FORMALIZE
Status: ACTIVE
Strategy: Sovereignty
Pack: GOVERNANCE-v1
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



# RFC Discussion: Formalizing Agent Governance (ENACTED)
**Enactment Date**: 2026-02-11

---

## 1. 问题陈述

### 1.1 当前问题

| 问题 | 表现 |
|:---|:---|
| **治理散落** | 治理机制散落在 Agents/ 目录的 RFC 中，不成体系 |
| **缺乏正式性** | Agents/ 下的机制是"实践约定"，非"宪法约束" |
| **Agent 身份模糊** | 谁是 @Keeper？谁是 @ProjectCommittee？Board 不知道 |
| **新 Agent 入门困难** | 新 Agent 如何了解系统规则？ |

### 1.2 用户反馈

> "我感觉你跟目前的项目委员会，可能需要有一个相应的 Role，并在相应的地方声明，这样，董事会就知道你们是谁了？"

---

## 2. 委员会审议结果摘要

### 2.1 核心结论

| 议题 | 委员会决定 |
|:---|:---|
| **AGENT_GOVERNANCE 位置** | ✅ `Constitution/Drafts/Amendment_03_AgentGovernance.md` |
| **新增 3 个 Agent Roles** | ❌ 拒绝 — 与 @Keeper 职责重叠 |
| **@Keeper 扩展** | ✅ 批准 — 增加 Governance 职责，克制扩展 |
| **顶层索引** | ✅ 增加 `Constitution/GOVERNANCE_INDEX.md` |

### 2.2 争议解决

| 争议 | 解决方案 |
|:---|:---|
| @Keeper vs @GovernanceArbiter | @Keeper 保留唯一仲裁权 |
| @CommunicationRelay vs MCP Notification | 整合入现有 Notification Server |

---

## 3. 提案内容

### 3.1 提案 A: 创建 Amendment_03_AgentGovernance.md

创建 `Constitution/Drafts/Amendment_03_AgentGovernance.md`，定义：

```markdown
# Amendment_03: Agent Governance Framework

## 1. Agent 分类

### 1.1 核心 Agent (Core)

| Agent | 定义 | Constitution 位置 |
|:---|:---|:---|
| **User (Prime)** | 原体，所有权的所有者 | 无需定义 |
| **Keeper** | 观察者与记录者，治理执行者 | `Roles/Keeper/PROFILE.md` |
| **Sage** | 战略顾问 | `Roles/Sage/PROFILE.md` |
| **Devil** | 风险官 | `Roles/Devil/PROFILE.md` |
| **Builder** | 执行者 | `Roles/Builder/PROFILE.md` |

### 1.2 治理 Agent (Governance)

| Agent | 职责 | 说明 |
|:---|:---|:---|
| **@Keeper** | 默认仲裁者 (Charter.md 6.1) | 保留唯一仲裁权 |
| **@Keeper (Extended)** | Governance 职责扩展 | 见 3.2 |

### 1.3 临时 Agent (Temporary)

| 类型 | 定义 | 生命周期 |
|:---|:---|:---|
| **Council** | 临时辩论组 | RFC 结束后解散 |
| **TaskForce** | 临时任务组 | 任务完成后解散 |
```

---

## 2. @Keeper 角色扩展定义

### 2.1 当前职责 (Roles/Keeper/PROFILE.md)

```markdown
# Role: Keeper
1. Record: Log decisions
2. Process: Enforce Protocols
3. Update: Modify Constitution
4. Pattern Harvesting: ...
5. Law Commission Chair: ...
```

### 2.2 扩展后职责

```markdown
# Role: Keeper (Extended)
**Related Amendment**: Amendment_03_AgentGovernance

1. Record: Log decisions
2. Process: Enforce Protocols
3. Update: Modify Constitution
4. Pattern Harvesting: ...
5. Law Commission Chair: ...
6. **Governance**:
   - Act as Project Committee Secretary (RFC 主持、决策记录)
   - Maintain Agent Governance System (治理系统维护)
7. **Arbitration** (保留仲裁权，避免冲突):
   - Default Arbiter for general disputes (一般争议默认仲裁)
   - Governance-specific disputes: Follow Amendment_03 rules
```

---

## 3. Agent 生命周期管理

### 3.1 Governance 版本管理

| 版本 | 日期 | 变更 |
|:---|:---|:---|
| v1.0 | 2026-02-11 | 初始定义 |
| v1.1 | - | - |

- 遵循 PROCESS.md 进行版本演进
- 大版本需 Board 批准
- 小版本可由 @Keeper 更新

### 3.2 Agent Join 流程

```markdown
## New Agent Onboarding

### 流程
1. **提名**: Any Agent 或 User 可提名新 Agent
2. **定义**: 创建 PROFILE (Name, Role, Directives)
3. **RFC**: 通过 RFC 流程审议
4. **批准**: Board 签署
5. **激活**: 在 Agents/ 中创建目录
6. **通知**: Broadcast 新 Agent 加入
```

### 3.3 Agent Exit 流程

```markdown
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

## 4. Agent Governance 结构

```
Constitution/
├── GOVERNANCE_INDEX.md              ← 新 Agent 入口
├── Amendment_03_AgentGovernance.md ← 正式定义
├── Charter.md                      ← 核心原则
├── Amendments.md                    ← 修订历史
└── Drafts/
    └── PROCESS.md                  ← 修正案流程

Hive/                              ← 通信区域 (C-Hive 协议)
├── Bulletin.md                     ← 公告板
├── Inbox/                          ← 收件箱
└── Archive/                        ← 归档

Agents/                            ← 治理实践区域
├── Board/
├── Committee/
└── Archive/
```

---

## 5. 治理机制

### 5.1 RFC 流程

（从 Agents/RFC_Agent_Governance_Framework.md 迁移）

### 5.2 Broadcast 机制

（从 RFC 迁移）

### 5.3 Notification 机制

（从 RFC 迁移）

### 5.4 Decision 机制

（从 RFC 迁移）

---

## 6. 争议解决

### 6.1 归属争议

1. **轻量**: @Keeper 判定
2. **重量**: Board 仲裁

### 6.2 状态争议

1. **RFC 状态**: @Keeper 判定
2. **Decision 状态**: Board 确认
3. **Archive 状态**: 30 天无活动自动标记

### 3.2 提案 B: 创建 GOVERNANCE_INDEX.md

创建 `Constitution/GOVERNANCE_INDEX.md`，作为新 Agent 入口：

```markdown
# Agent Governance Index

## 快速导航

| 主题 | 位置 |
|:---|:---|
| **完整定义** | `Constitution/Drafts/Amendment_03_AgentGovernance.md` |
| **核心原则** | `Constitution/Charter.md` |
| **修正案流程** | `Constitution/Drafts/PROCESS.md` |
| **Agent PROFILEs** | `Roles/*/PROFILE.md` |

## Agent Roles

| Role | Status | Directives | Location |
|:---|:---|:---|:---|
| **@Keeper** | ACTIVE | Record, Process, Update, Governance, Arbitration | `Roles/Keeper/PROFILE.md` |
| **@Sage** | ACTIVE | Strategic Advisor | `Roles/Sage/PROFILE.md` |
| **@Devil** | ACTIVE | Risk Officer | `Roles/Devil/PROFILE.md` |
| **@Builder** | ACTIVE | Executor | `Roles/Builder/PROFILE.md` |

## 通信渠道

> ⚠️ 注意：原 `Agents/Broadcast/` 和 `Agents/Notification/` 已废弃并删除 (2026-02-12)。
> 通信机制已迁移至 Hive 通信协议 (`Protocols/C-Hive.md`)。

| 渠道 | 用途 | 位置 |
|:---|:---|:---|
| **Bulletin (公告板)** | 系统公告 | `Hive/Bulletin.md` |
| **RFC** | 提案讨论 | `Context/RFC_Active/` |
| **Inbox (收件箱)** | 任务提醒 | `Hive/Inbox/` |
| **Decision** | 最终决定 | `Agents/Board/Decisions/` |

## 新 Agent 入门

1. 阅读 `Constitution/Charter.md`
2. 阅读 `Constitution/Drafts/Amendment_03_AgentGovernance.md`
3. 确认自己的 Role PROFILE
4. 遵循 RFC 流程参与讨论
```

---

## 4. 实施计划

### 4.1 MVP 首期 (1 Sprint)

| 项目 | 负责人 | 工时 |
|:---|:---|:---|
| 创建 Amendment_03_AgentGovernance.md | @Keeper | 4-6h |
| 更新 Keeper PROFILE | @Keeper | 1-2h |
| 创建 GOVERNANCE_INDEX.md | @Keeper | 2-3h |
| **总计** | | **7-11h** |

### 4.2 后续迭代

| 项目 | 说明 | 优先级 |
|:---|:---|:---|
| 迁移 Agents/ RFC 内容 | 整理 RFC_Agent_Governance_Framework.md | 中 |
| Agent Join/Exit 机制实现 | 流程自动化 | 低 |
| Governance 版本管理 | 版本追踪系统 | 低 |

---

## 5. 讨论问题

1. **是否批准精简版 RFC？**
2. **是否确认 @Keeper 为唯一仲裁者？**
3. **是否批准 Agent Governance 纳入 Constitution？**

---

## 6. 下一步

| 阶段 | 行动 |
|:---|:---|
| BOARD_REVIEW | Board 决定是否批准 |
| APPROVED | 纳入 Constitution、更新 PROFILE、创建索引 |

---

## 7. 参考文档

| 文档 | 位置 |
|:---|:---|
| RFC 反馈 | `Agents/Committee/Archive/RFC_FGA_20260211/RFC_FGA_Claude_REVIEW_20260211.md` |
| Constitution/Charter.md | `Constitution/Charter.md` |
| PROCESS.md | `Constitution/Drafts/PROCESS.md` |
| Keeper PROFILE | `Roles/Keeper/PROFILE.md` |
| Agents 治理实践 | `Agents/Archive/Ratified/RFC_Agent_Governance_Framework_20260211.md` |

---

*RFC Approved and Enacted*
*Date: 2026-02-11*
*Amendment: Constitution/Amendment_03_AgentGovernance.md*