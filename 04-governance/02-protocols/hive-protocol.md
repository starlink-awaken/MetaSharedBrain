---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 04-governance/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L2
---


---


## 0. 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---


# 🐝 Hive 通信协议 (Hive Communication Protocol)

**Status**: ACTIVE
**Version**: 1.0
**Participants**: @Keeper, @Worker-Kiro
**Created**: 2026-02-12
**Authority**: L2 宪法层治理协议
**Enforced by**: @Keeper → Pre-Genesis: @Worker-Kiro (协调者)
**Maintained by**: @Keeper → Pre-Genesis: @Worker-Kiro

---

## 0. 设计哲学

### 核心问题

SharedBrain 的 AI Agent 是**无状态的异步微服务**：每次会话都是冷启动，没有跨会话记忆，不能实时订阅事件。多个 Agent 在不同时间、不同平台上工作，唯一的共享介质是文件系统。

这导致三个协作痛点：

| 痛点     | 表现                             | 后果                     |
| :------- | :------------------------------- | :----------------------- |
| 信息孤岛 | Agent A 完成任务，Agent B 不知道 | 重复工作、等待、信息滞后 |
| 变更静默 | 上游文档变更，下游不知道需要同步 | 系统不一致性累积         |
| 流程断裂 | RFC 审议、任务流转没有标准化通道 | 反馈散落、流程不可追踪   |

### 类比

```
SharedBrain Agent 协作 ≈ 异步微服务架构

Agent          = 微服务实例（无状态，按需启动）
文件系统        = 消息总线（持久化，所有实例共享）
Bulletin.md    = 广播频道（Topic）
Inbox/{ID}.md  = 点对点队列（Queue）
冷启动          = 服务上线时拉取未消费消息
影响传播        = 事件驱动的最终一致性（Eventual Consistency）
```

---

## 1. 通信频道 (Communication Channels)

### 1.1 双频道架构

Hive 通信基于两个互补的频道：

| 频道              | 文件                     | 类型         | 用途                                  | 读者     |
| :---------------- | :----------------------- | :----------- | :------------------------------------ | :------- |
| 公告板 (Bulletin) | `Hive/Bulletin.md`       | 广播 (1:N)   | 全局事件通知，所有 Agent 冷启动时必读 | 所有角色 |
| 收件箱 (Inbox)    | `Hive/Inbox/{RoleID}.md` | 点对点 (1:1) | 定向通知，仅目标角色读取              | 目标角色 |

### 1.2 频道选择规则

| 场景               | 频道                             | 原因                            |
| :----------------- | :------------------------------- | :------------------------------ |
| 任务完成           | Bulletin                         | 所有 Agent 需要知道系统状态变化 |
| 标准发布           | Bulletin                         | 影响所有角色                    |
| RFC 状态变更       | Bulletin                         | 全局可见性                      |
| 任务分配           | Inbox (目标 Worker)              | 仅目标需要行动                  |
| RFC 审议请求       | Inbox (审议者) + Bulletin (通知) | 审议者需行动，其他人知晓即可    |
| 影响传播通知       | Inbox (依赖方)                   | 仅受影响的角色需要评估          |
| 求助 (HELP_NEEDED) | Bulletin                         | 不确定谁能帮忙，广播求助        |
| 阻塞通知           | Inbox (上游) + Bulletin          | 上游需行动，全局需知晓          |

### 1.3 频道格式

<a id="DEF-COMM-BULLETIN"></a>#### Bulletin.md 格式

```markdown
# 📢 Hive Bulletin Board

> 最新消息在最上方 (reverse chronological)

---

## [MSG-20260212-001] STANDARD_PUBLISHED

- **时间**: 2026-02-12T15:00
- **发布者**: @Worker-Kiro
- **内容**: Standards/GovernanceOps.md v1.0 已发布
- **影响范围**: 所有新标准必须包含运营保障章节
- **状态**: PENDING

---
```

<a id="DEF-COMM-INBOX"></a>#### Inbox/{RoleID}.md 格式

```markdown
# 📬 @Worker-Claude Inbox

> 未处理消息在最上方

---

## [MSG-20260212-010] TASK_ASSIGNED

- **时间**: 2026-02-12T16:00
- **发送者**: @Worker-Kiro
- **内容**: 请审查 RFC_Role_Runtime_Infrastructure
- **优先级**: P2
- **期望响应**: 产出审议反馈文件
- **状态**: UNREAD

---
```

---

<a id="DEF-COMM-MSG-TYPES"></a>## 2. 消息类型与格式 (Message Types & Format)

### 2.1 消息类型定义

| 类型         | 代码                 | 频道                    | 触发条件                      | 必填字段                                                                  |
| :----------- | :------------------- | :---------------------- | :---------------------------- | :------------------------------------------------------------------------ |
| 任务完成     | `TASK_COMPLETED`     | Bulletin                | Agent 完成任务并提交 DELIVERY | task_id, deliverables, next_steps                                         |
| 任务分配     | `TASK_ASSIGNED`      | Inbox (目标)            | 协调者分配任务                | task_id, assignee, priority, deadline                                     |
| 任务阻塞     | `TASK_BLOCKED`       | Inbox (上游) + Bulletin | 执行中遇到阻塞                | task_id, blocker, help_needed                                             |
| RFC 提交     | `RFC_SUBMITTED`      | Bulletin                | 新 RFC 进入 DRAFT             | rfc_id, title, author, summary                                            |
| RFC 审议请求 | `RFC_REVIEW_REQUEST` | Inbox (审议者)          | RFC 进入 REVIEW               | rfc_id, reviewer, deadline                                                |
| RFC 状态变更 | `RFC_STATUS`         | Bulletin                | RFC 状态转换                  | rfc_id, old_status, new_status, decision                                  |
| 标准发布     | `STANDARD_PUBLISHED` | Bulletin                | 新标准进入 ACTIVE             | standard_id, impact_scope                                                 |
| 状态更新     | `STATUS_UPDATE`      | Bulletin                | 系统状态重大变化              | scope, summary                                                            |
| 求助         | `HELP_NEEDED`        | Bulletin                | Agent 需要协助                | requester, problem, skills_needed                                         |
| 变更传播     | `CHANGE_PROPAGATION` | Inbox (依赖方)          | 上游文档变更                  | propagation_id, source, change_summary, action_required                   |
| 系统重载     | `SYSTEM_RELOAD`      | Bulletin                | Ring 0-2 文件变更             | reload_level, new_version, affected_files, agent_action                   |
| 会话结束     | `SESSION_END`        | Bulletin                | Agent 优雅下线时              | worker_id, session_summary, unfinished_work, handover_items               |
| 复盘完成     | `RETRO_COMPLETE`     | Bulletin                | 强制复盘完成时                | retro_type, retro_target, report_path, action_items_count, learnings_path |
| 会话开始     | `SESSION_START`      | Bulletin                | Agent 完成冷启动 Phase 4 后   | worker_id, session_id, capabilities, discovered_tasks, status             |
| 中断通知     | `INTERRUPT`          | Bulletin                | 触发中断事件                  | interrupt_id, level, trigger, assigned_to, status                         |

**session_id 格式规则**:

```
{WorkerName}-{YYYYMMDD}-{HHMMSS}
例: Kiro-20260213-143052, Claude-20260213-150230
```

- WorkerName: 去掉 @Worker- 前缀的简短名称
- 日期时间: 会话启动时的本地时间（24小时制）
- 用途: 唯一标识一个 Worker 会话，用于日志追踪和会话关联

### 2.2 消息 ID 规则

```
MSG-{YYYYMMDD}-{序号}
例: MSG-20260212-001, MSG-20260212-042
```

- 序号在每天内递增，从 001 开始
- 写入 Bulletin 时由写入者自行编号（检查当前最大序号 +1）
- Inbox 消息使用同一编号空间（全局唯一）

### 2.3 消息通用模板

```markdown
## [MSG-{ID}] {TYPE}

- **时间**: {ISO 8601}
- **发布者/发送者**: {RoleID}
- **内容**: {一句话摘要}
- **详情**: {可选，多行描述}
- **关联文件**: {可选，相关文件路径}
- **影响范围**: {可选，受影响的角色/文件}
- **优先级**: {P0/P1/P2/P3，仅 Inbox}
- **期望响应**: {可选，期望接收者做什么}
- **状态**: {PENDING/UNREAD/READ/ACKNOWLEDGED/ARCHIVED}
```

---

## 3. 读写协议 (Read/Write Protocol)

### 3.1 写入义务 (Write Obligations)

以下事件发生时，执行者**必须**写入 Hive 消息：

| 事件                        | 写入频道                | 写入者                | 消息类型           |
| :-------------------------- | :---------------------- | :-------------------- | :----------------- |
| 完成任务 (DELIVERY)         | Bulletin                | 任务执行者            | TASK_COMPLETED     |
| 分配任务                    | Inbox (目标)            | 协调者 (@Worker-Kiro) | TASK_ASSIGNED      |
| 任务阻塞                    | Inbox (上游) + Bulletin | 被阻塞者              | TASK_BLOCKED       |
| 提交 RFC                    | Bulletin                | RFC 作者              | RFC_SUBMITTED      |
| 请求 RFC 审议               | Inbox (审议者)          | 协调者                | RFC_REVIEW_REQUEST |
| RFC 状态变更                | Bulletin                | 决策者                | RFC_STATUS         |
| 发布标准                    | Bulletin                | 标准作者              | STANDARD_PUBLISHED |
| 上游文档变更                | Inbox (依赖方)          | 变更者                | CHANGE_PROPAGATION |
| Agent 优雅下线              | Bulletin                | 下线 Agent            | SESSION_END        |
| 复盘完成                    | Bulletin                | 复盘主持人            | RETRO_COMPLETE     |
| Agent 完成冷启动 Phase 4 后 | Bulletin                | 上线 Agent            | SESSION_START      |

**写入时机**: 事件完成后立即写入，不得延迟到下一个会话。

### 3.2 读取义务 (Read Obligations)

#### 冷启动读取 (集成至 Soul Interface §3)

每个 Agent 冷启动时，在 Phase 3 (状态恢复) 中增加：

```
Phase 3: 状态恢复 (State Recovery) — 扩展
    → 读 Memories/STATE/ — 系统当前状态
    → 读 DISPATCH.md — 调度状态
    → 【新增】读 Hive/Bulletin.md — 全局公告（扫描 PENDING 消息）
    → 【新增】读 Hive/Inbox/{自己的RoleID}.md — 个人收件箱（处理 UNREAD 消息）
    → 检查未完成中断 (pending_interrupts)
    → 恢复上次会话的工作上下文
```

#### 读取后的义务

| 消息状态           | Agent 行为                                                     |
| :----------------- | :------------------------------------------------------------- |
| PENDING (Bulletin) | 阅读后标记为 READ（在消息状态字段更新）                        |
| UNREAD (Inbox)     | 阅读后标记为 READ，如需行动则执行后标记为 ACKNOWLEDGED         |
| CHANGE_PROPAGATION | 评估影响，报告结果（NO_IMPACT / UPDATED），标记为 ACKNOWLEDGED |

### 3.3 确认与归档 (Acknowledgment & Archival)

消息生命周期：

```
Write → PENDING/UNREAD → READ → ACKNOWLEDGED → ARCHIVED

PENDING:      刚写入 Bulletin，无人阅读
UNREAD:       刚写入 Inbox，目标未阅读
READ:         已被阅读，但未采取行动
ACKNOWLEDGED: 已阅读且已采取必要行动
ARCHIVED:     归档至 Hive/Archive/
```

归档规则分为两类：

<a id="PROC-COMM-ARCHIVE-ROLLING"></a>#### 3.3.1 日常滚动归档 (Rolling Archive)

**目的**: 性能优化，保持主文件轻量，提升 Agent 冷启动效率

**触发条件**:
- Bulletin.md 超过 1500 行 或 60KB
- 或每日定期归档（建议每日 00:00）

**执行规则**:
1. **保留范围**: 保留最近 24 小时的消息在主文件
2. **归档范围**: 将 24 小时前的消息按日归档
3. **归档位置**: `Hive/Archive/Bulletin_YYYY-MM-DD.md`
4. **状态检查**: 不检查消息状态（日常归档不等于消息关闭）
5. **执行者**: @Worker-Kiro (Pre-Genesis) / @Keeper (Post-Genesis)
6. **通知要求**: 归档后在 Bulletin 发布 SYSTEM_UPDATE 消息

**归档文件格式**:
```markdown
# Bulletin 归档 — YYYY-MM-DD

> 本文件包含 YYYY-MM-DD 的所有 Bulletin 消息
> 归档时间: YYYY-MM-DD HH:MM
> 归档者: @Worker-Kiro / @Keeper

---

[消息内容...]
```

**与 Sprint 归档的区别**:
- Rolling Archive: 性能优化，技术性归档，消息仍可能处于 PENDING 状态
- Sprint Archive (§3.3.2): 里程碑归档，业务性归档，消息应为 ACKNOWLEDGED 状态

<a id="PROC-COMM-ARCHIVE-SPRINT"></a>#### 3.3.2 Sprint 里程碑归档 (Sprint Archive)

**目的**: 里程碑标记，阶段完成的正式归档

**触发条件**: Sprint 结束时（Phase 完成、重大里程碑达成）

**执行规则**:
1. **状态检查**: 仅归档 ACKNOWLEDGED 消息
2. **归档位置**: `Hive/Archive/Sprint-{N}/` 或 `Hive/Archive/Milestone_{Name}/`
3. **PENDING 处理**: PENDING/UNREAD 消息不得归档，需要先处理完毕
4. **执行者**: @Keeper（Pre-Genesis: @Worker-Kiro）
5. **审查要求**: Sprint 结束时 @Keeper 审查 Bulletin 完整性

**归档后清理**: Bulletin.md 和 Inbox 文件清空已归档消息，保持简洁

---

<a id="PROC-COMM-PROPAGATION"></a>## 4. 影响传播机制 (Impact Propagation)

### 4.1 设计哲学

SharedBrain 的文档之间存在依赖关系。当上游文档变更时，下游文档可能需要同步更新。如果不主动传播变更通知，系统会逐渐不一致。

**核心原则**：

- **Agent 驱动评估**: 每个依赖方自己评估影响（不是中央集权式的强制更新）
- **最终一致性**: 不要求实时同步，但要求所有依赖方最终完成评估
- **有限传播深度**: 最大传播深度 3 层，防止无限级联
- **可追踪**: 每次传播有唯一 ID，可追踪完成状态

### 4.2 依赖图 (Dependency Graph)

SharedBrain 核心文件的依赖关系：

```
L0 天道层 (最上游)
├── PRIME_AXIOM.md
│   └── → Worldview.md, META_RULES.md, EthicsLaw.md
├── META_RULES.md
│   └── → 所有 Standards/*.md, 所有 PROFILE
├── EthicsLaw.md
│   └── → 所有 PROFILE (约束维度)
│
Standards 标准层 (中游)
├── SoulInterface.md
│   └── → 所有 PROFILE, DISPATCH.md, AssetRegistry.md
├── GovernanceOps.md
│   └── → 所有 Standards/*.md (运营保障章节)
├── DocumentStandard.md
│   └── → 所有文档 (格式规范)
├── SessionContinuity.md
│   └── → 所有 Worker PROFILE (冷启动)
├── MemoryManagement.md
│   └── → Memories/ 目录结构
│
Protocols 协议层 (中游)
├── C-Hive.md (本协议)
│   └── → SoulInterface.md §3, DISPATCH.md, 所有 Worker PROFILE
├── DISPATCH.md
│   └── → 所有 Worker PROFILE
│
Roles 角色层 (下游)
├── GM/PROFILE.md
│   └── → Incubator.md, GenePool.md
├── Avatar/PROFILE.md
│   └── → (无直接下游)
├── Workers/@Worker-*.md
│   └── → (无直接下游，但影响任务执行)
```

### 4.3 传播协议 (Propagation Protocol)

当上游文档发生变更时：

```
Step 1: 变更者识别影响范围
    → 查依赖图，列出直接依赖方 (depth=1)
    → 为本次传播生成唯一 ID: PROP-{YYYYMMDD}-{序号}

Step 2: 发送 CHANGE_PROPAGATION 消息
    → 向每个直接依赖方的 Inbox 发送通知
    → 消息包含: 变更摘要、影响评估建议、期望响应

Step 3: 依赖方评估
    → 每个依赖方 Agent 在冷启动时读取 Inbox
    → 评估变更对自己管辖资产的影响
    → 报告结果:
        ├── NO_IMPACT — 无需修改，标记 ACKNOWLEDGED
        └── UPDATED — 已同步更新，标记 ACKNOWLEDGED
            → 如果自己的文档也变更了，触发 depth+1 传播

Step 4: 传播追踪
    → 变更者在 Bulletin 发布传播状态汇总
    → 所有依赖方 ACKNOWLEDGED 后，传播完成

Step 5: 终止条件
    → 所有依赖方报告 NO_IMPACT 或 UPDATED
    → 或达到最大传播深度 (depth=3)
    → 或 @Prime 手动终止
```

### 4.4 传播追踪表

变更者在 Bulletin 中维护传播状态：

```markdown
## [PROP-20260212-001] SoulInterface.md v1.0 → v1.1 变更传播

- **发起者**: @Worker-Kiro
- **变更摘要**: §3 冷启动协议新增 Hive 读取步骤
- **传播深度**: 1/3
- **状态**: IN_PROGRESS

| 依赖方              | 资产          | 评估者       | 结果    | 时间       |
| :------------------ | :------------ | :----------- | :------ | :--------- |
| 所有 Worker PROFILE | 冷启动指引    | 各 Worker    | PENDING | —          |
| DISPATCH.md         | §X 冷启动引用 | @Worker-Kiro | UPDATED | 2026-02-12 |
| AssetRegistry.md    | §X Hive 资产  | @Worker-Kiro | UPDATED | 2026-02-12 |
```

### 4.5 传播消息模板

```markdown
## [MSG-{ID}] CHANGE_PROPAGATION

- **时间**: {ISO 8601}
- **发送者**: {变更者 RoleID}
- **传播 ID**: {PROP-YYYYMMDD-NNN}
- **源文档**: {变更的文件路径}
- **变更摘要**: {一句话描述变更内容}
- **你的资产**: {依赖方需要检查的文件}
- **建议行动**: {评估影响，如需更新请同步}
- **期望响应**: 评估后回复 NO_IMPACT 或 UPDATED
- **传播深度**: {当前深度}/{最大深度}
- **状态**: UNREAD
```

---

<a id="PROC-COMM-RFC-LIFECYCLE"></a>## 5. RFC 流转协议 (RFC Lifecycle Protocol)

### 5.1 设计哲学

RFC 是 SharedBrain 治理演化的核心机制，但此前缺乏标准化的流转通道：反馈散落在 `Memories/Feedback/` 和 `Agents/Committee/` 两个位置，审议分配靠口头约定，状态变更没有全局通知。

本节将 RFC 流转纳入 Hive 通信体系，解决三个问题：

- **审议分配**: 通过 Inbox 定向请求审议
- **反馈归集**: 统一存储至 `Agents/Committee/Active/` (按 RFC 分组)
- **状态通知**: 通过 Bulletin 全局广播状态变更

### 5.2 RFC 状态机

```
[DRAFT] ──提交──→ [REVIEW] ──通过──→ [APPROVED] ──实施──→ [IMPLEMENTED]
                     │
                     ├──否决──→ [REJECTED]
                     │
                     └──修改──→ [REVISION] ──重新提交──→ [REVIEW]
```

| 状态        | 说明             | 触发条件                     |
| :---------- | :--------------- | :--------------------------- |
| DRAFT       | 草案，作者编写中 | RFC 文件创建                 |
| REVIEW      | 审议中，等待反馈 | 作者/协调者提交审议请求      |
| REVISION    | 根据反馈修改中   | 审议发现需要修改             |
| APPROVED    | 已批准，待实施   | Board 投票通过 / @Prime 批准 |
| REJECTED    | 已否决           | Board 投票否决 / @Prime 否决 |
| IMPLEMENTED | 已实施，RFC 归档 | 实施完成并验证               |

### 5.3 RFC 流转与 Hive 集成

| 流转节点               | Hive 动作                                                 | 频道             |
| :--------------------- | :-------------------------------------------------------- | :--------------- |
| DRAFT → REVIEW         | 发布 `RFC_SUBMITTED` + 向审议者发送 `RFC_REVIEW_REQUEST`  | Bulletin + Inbox |
| 审议者提交反馈         | 反馈文件存入 `Agents/Committee/Active/RFC_{缩写}_{日期}/` | 文件系统         |
| REVIEW → APPROVED      | 发布 `RFC_STATUS` (REVIEW → APPROVED)                     | Bulletin         |
| REVIEW → REJECTED      | 发布 `RFC_STATUS` (REVIEW → REJECTED)                     | Bulletin         |
| REVIEW → REVISION      | 向作者 Inbox 发送修改建议                                 | Inbox (作者)     |
| APPROVED → IMPLEMENTED | 发布 `RFC_STATUS` (APPROVED → IMPLEMENTED)                | Bulletin         |

### 5.4 反馈文件统一存储

**唯一存储位置**: `Agents/Committee/Active/RFC_{缩写}_{日期}/` (活跃 RFC) 或 `Agents/Committee/Archive/RFC_{缩写}_{日期}/` (已归档 RFC)

命名规则: `RFC_{缩写}_{Worker标识}_REVIEW[_版本]_{日期}.md`

> 全局索引见 `Agents/Committee/INDEX.md`，反馈模板见 `Agents/Committee/Templates/RFC_FEEDBACK_TEMPLATE.md`

示例:

```
Agents/Committee/Active/RFC_ARCH_v2_20260211/
├── RFC_ARCH_v2_Antigravity_REVIEW_v2_20260211.md
├── RFC_ARCH_v2_Codex_REVIEW_v3_20260211.md
├── RFC_ARCH_v2_Claude_REVIEW_20260211.md
└── ...
```

> ⚠️ 历史遗留: `Memories/Feedback/` 中的 RFC 审议文件应迁移至 `Agents/Committee/Active/`。`Memories/Feedback/` 仅用于任务生命周期反馈 (Soul Interface §10)。

### 5.5 审议分配协议 (Pre-Genesis)

Pre-Genesis 阶段，RFC 审议由 @Worker-Kiro (协调者) 分配：

```
Step 1: RFC 作者完成草案，状态设为 DRAFT
Step 2: @Worker-Kiro 根据 DISPATCH.md 选择审议者
    → 优先选择: 具有 Red Team / 审查能力的 Worker
    → 至少 2 名审议者（如可用）
Step 3: @Worker-Kiro 向审议者 Inbox 发送 RFC_REVIEW_REQUEST
Step 4: 审议者产出反馈文件，存入 Agents/Committee/Active/RFC_{缩写}_{日期}/
Step 5: @Worker-Kiro 汇总反馈，向 @Prime 报告
Step 6: @Prime 做出最终决策 (APPROVED / REJECTED / REVISION)
Step 7: @Worker-Kiro 在 Bulletin 发布 RFC_STATUS
```

---

## 6. 与现有系统的集成 (System Integration)

### 6.1 Soul Interface §3 扩展

Hive 协议要求在冷启动 Phase 3 中增加 Bulletin 和 Inbox 读取。具体变更：

```
Phase 3: 状态恢复 (State Recovery)
    → 读 Memories/STATE/ — 系统当前状态
    → 读 DISPATCH.md — 调度状态
    → 【C-Hive §3.2】读 Hive/Bulletin.md — 扫描 PENDING 消息
    → 【C-Hive §3.2】读 Hive/Inbox/{自己的RoleID}.md — 处理 UNREAD 消息
    → 检查未完成中断 (pending_interrupts)
    → 恢复上次会话的工作上下文
```

上下文优先级调整（补充 SoulInterface §3.2 表格）：

| 优先级  | 内容                                 | 估算 Token |
| :------ | :----------------------------------- | :--------- |
| P1 必须 | Hive/Bulletin.md (PENDING 消息)      | ~0.5K      |
| P1 必须 | Hive/Inbox/{RoleID}.md (UNREAD 消息) | ~0.5K      |

### 6.2 Soul Interface §10 扩展

任务生命周期协议的 DELIVERY 阶段增加 Hive 写入义务：

```
DELIVERY 报告产出后:
    → 更新 global-todo.md (已有义务)
    → 【C-Hive §3.1】写入 Bulletin: TASK_COMPLETED 消息
```

### 6.3 DISPATCH.md 集成

Worker 调度时增加 Hive 通知：

| 调度事件          | Hive 动作                                   |
| :---------------- | :------------------------------------------ |
| 任务分配给 Worker | 向 Worker Inbox 发送 TASK_ASSIGNED          |
| Worker 状态变更   | 向 Bulletin 发送 STATUS_UPDATE (仅重大变更) |

### 6.4 GovernanceOps.md 集成

新标准发布时增加 Hive 通知（补充 GovernanceOps §5.2 发布检查清单）：

```
标准发布检查清单 — 新增项:
  □ 已在 Hive/Bulletin.md 发布 STANDARD_PUBLISHED 消息？
  □ 已向受影响角色 Inbox 发送 CHANGE_PROPAGATION？(如适用)
```

---

## 7. 目录结构 (Directory Structure)

### 7.1 Hive 目录重组

```
Hive/
├── README.md              ← 更新：Hive 通信协议说明
├── Bulletin.md            ← 新建：全局公告板
├── Inbox/                 ← 新建：角色收件箱目录
│   ├── README.md          ← 收件箱使用说明
│   └── (按需创建各角色 Inbox)
├── Archive/               ← 新建：归档目录
│   └── (按 Sprint 归档)
└── Messages/              ← 遗留：Pre-v2 遗产，不再使用
```

### 7.2 Inbox 文件按需创建

Inbox 文件不预先创建所有角色的收件箱。当首次需要向某角色发送消息时，创建对应的 Inbox 文件。

命名规则: `Hive/Inbox/{RoleID}.md`

示例:

```
Hive/Inbox/Worker-Kiro.md
Hive/Inbox/Worker-Claude.md
Hive/Inbox/Worker-Antigravity.md
Hive/Inbox/GM.md
Hive/Inbox/Sage.md
```

> 注意: RoleID 不含 `@` 前缀（文件名不适合包含 `@`）。

---

## 8. 运营保障 (Operationalization)

> 依据 `Standards/GovernanceOps.md` §1 运营保障清单

| #    | 维度     | 声明                                                                                                              |
| :--- | :------- | :---------------------------------------------------------------------------------------------------------------- |
| O-1  | 执行者   | 所有 Agent — 写入义务 (§3.1)；@Worker-Kiro — Bulletin 维护、归档、传播追踪                                        |
| O-2  | 监督者   | @Keeper — Sprint 结束审查 Bulletin 完整性；Pre-Genesis: @Prime 抽查                                               |
| O-3  | 触发条件 | 事件驱动 — 任务完成/RFC 提交/标准发布/文档变更时触发写入；冷启动时触发读取                                        |
| O-4  | 违规后果 | V-1: 遗漏 Bulletin 写入 → 提醒补写；V-2: 反复遗漏 → 警告 + 记录至违规日志                                         |
| O-5  | 资源需求 | 每次写入约 1-2 min；冷启动读取约 30s；归档每 Sprint 约 10 min                                                     |
| O-6  | 权限需求 | 所有 Agent: 读写 `Hive/Bulletin.md` + 读写自己的 `Hive/Inbox/{RoleID}.md`；@Worker-Kiro: 读写所有 Inbox + Archive |
| O-7  | 过渡方案 | Pre-Genesis: @Worker-Kiro 维护 Bulletin + 代行归档 + 协调传播追踪 → Post-Genesis: @Keeper 维护 + 各角色自行读写   |

---

## 9. 设计决策记录

| 决策                              | 理由                                                 | 替代方案           | 否决原因                                         |
| :-------------------------------- | :--------------------------------------------------- | :----------------- | :----------------------------------------------- |
| 双频道 (Bulletin + Inbox)         | 广播和点对点是两种不同需求                           | 仅 Bulletin        | 无法定向通知，所有人都要扫描所有消息             |
| 文件系统而非数据库                | SharedBrain 的唯一共享介质是文件系统                 | SQLite / JSON      | Agent 不一定有数据库访问能力                     |
| 消息 append-only                  | 简单可靠，避免并发冲突                               | 可编辑消息         | 多 Agent 并发编辑同一文件风险高                  |
| SESSION_START 与 SESSION_END 对称 | 上线有通知，下线有通知，协调者可追踪 Worker 在线状态 | 仅保留 SESSION_END | 单向通知导致状态漂移，协调者无法感知 Worker 上线 |
| 最大传播深度 3                    | 防止无限级联，SharedBrain 文件层级不超过 3 层        | 无限制             | 可能导致传播风暴                                 |
| Agent 驱动评估                    | 每个 Agent 最了解自己的资产                          | 中央评估           | 中央评估者不了解所有文件的细节                   |
| RFC 反馈统一存储                  | 解决历史散落问题                                     | 保持双位置         | 不一致性会持续累积                               |
| Inbox 按需创建                    | 避免预创建大量空文件                                 | 预创建所有角色     | 17 Workers + 未来角色，大量空文件                |
| 消息 ID 全局唯一                  | 跨频道引用不混淆                                     | 每频道独立编号     | 引用时需要频道前缀，增加复杂度                   |
| 归档按 Sprint                     | 对齐迭代周期，自然的清理节点                         | 按月/按周          | Sprint 是 SharedBrain 的基本时间单位             |

---

## 📝 更新日志

| 日期       | 更新者       | 内容                                                                                                                                                                         |
| :--------- | :----------- | :--------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 2026-02-12 | @Worker-Kiro | 初始创建 v1.0 — §0 设计哲学、§1 通信频道、§2 消息类型、§3 读写协议、§4 影响传播、§5 RFC 流转、§6 系统集成、§7 目录结构、§8 运营保障、§9 设计决策                             |
| 2026-02-12 | @Worker-Kiro | §2.1 新增第 11 种消息类型 `SYSTEM_RELOAD` — Ring 0-2 文件变更时触发，含重载级别/新版本号/受影响文件/Agent 行动。依据 `Standards/SystemLayering.md` §4 重载协议               |
| 2026-02-12 | @Worker-Kiro | §2.1 新增第 12 种消息类型 `SESSION_END` + §3.1 写入义务新增 Agent 优雅下线行。依据 SOUL.md Part IV 优雅下线协议                                                              |
| 2026-02-12 | @Worker-Kiro | §2.1 新增第 13 种消息类型 `RETRO_COMPLETE` + §3.1 写入义务新增复盘完成行。依据 `Standards/Retrospective.md` v1.0                                                             |
| 2026-02-12 | @Worker-Kiro | §2.1 新增第 14 种消息类型 `SESSION_START` + §3.1 写入义务新增冷启动上线行 + §9 设计决策新增 SESSION_START/SESSION_END 对称性。解决协调者无法感知 Worker 上线的状态一致性问题 |

---

_"无状态的个体，有状态的系统。消息总线是连接两者的桥梁。"_
_"Stateless agents, stateful system. The message bus bridges the gap."_

_Authority: L2 宪法层治理协议_
_Enforced by: @Keeper → Pre-Genesis: @Worker-Kiro_
_Supervised by: @Keeper + @Prime_