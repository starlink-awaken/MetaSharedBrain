---
Type: "Major Infrastructure Extension (\u91CD\u5927\u57FA\u7840\u8BBE\u65BD\u6269\u5C55\
  )"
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



# 🏗️ RFC: 角色运行时基础设施 (Role Runtime Infrastructure)

**Compatible With**: Charter.md, Amendment 01-03, 所有现有 L0 文件

---

## 0. Abstract (摘要)

本 RFC 提出 SharedBrain 角色运行时基础设施的完整设计，填补 Architecture v2 Genesis 和 Soul Interface v1.0 中已识别的运行时层面空白。

Architecture v2 Genesis 定义了"角色是什么"（静态结构），Soul Interface v1.0 定义了"角色如何接入"（接口标准），但两者都未充分定义"角色如何运行"（运行时行为）。本 RFC 聚焦于角色在实际运行中的动态行为、协作机制、任务流转、知识调用、健康监控等运行时基础设施。

本 RFC 涵盖以下核心模块：

| 模块 | 章节 | 解决的问题 |
|:---|:---|:---|
| 角色关系图谱 | §1 | 角色间的静态和动态连接 |
| 任务对象模型 | §2 | 任务作为一等公民的完整生命周期 |
| 角色注册表 (户口簿) | §3 | 全局角色管理和状态追踪 |
| 角色个人空间 | §4 | 每个角色的记忆、技能、任务、回声 |
| 技能注册与知识调用 | §5 | 让 Noosphere 知识"可调用" |
| 工作流模板 | §6 | 标准化的操作流程 |
| 任务钩子系统 | §7 | PRE/DURING/POST 工作钩子 |
| 角色通信协议 | §8 | 角色间实际通信的操作化 |
| 任务优先级与队列 | §9 | 多任务并发管理 |
| 角色委托与代理 | §10 | 角色不可用时的委托机制 |
| 角色健康监控 | §11 | 角色运行状态的持续监控 |
| 跨角色知识共享 | §12 | 角色间实时知识传递 |
| 审计追踪与任务溯源 | §13 | 任务流转的完整可追溯性 |
| 角色入职清单 | §14 | 新角色孵化后的标准化入职 |
| 任务冲突检测 | §15 | 多角色任务竞争的解决 |
| SLA 与截止期管理 | §16 | 任务时限追踪与升级 |
| 角色绩效仪表盘 | §17 | 每角色的运行指标视图 |
| 紧急角色替换 | §18 | 关键角色中途失败的应急协议 |
| 角色能力成长模型 | §19 | 角色能力随经验的动态演化 |
| 角色间契约 | §20 | 角色协作的正式化协议 |

> *"架构定义了骨骼，接口定义了皮肤，运行时基础设施定义了血液循环。"*

---

## 1. 角色关系图谱 (Role Relationship Graph)

### 1.1 问题

当前 Soul Interface v1.0 的 [5] 责任维度仅定义了 `reports_to` 和 `reviewed_by` 两个静态关系。这远远不够：

- 角色完成任务后，交付物应该交给谁？
- 角色需要协作时，应该找谁？
- 角色产出变更时，应该通知谁？
- 角色之间的依赖关系是什么？

### 1.2 关系类型定义

| 关系类型 | 代码 | 方向 | 说明 | 示例 |
|:---|:---|:---|:---|:---|
| 汇报 | `REPORTS_TO` | 上行 | 向上级汇报工作 | @CTO → Board |
| 审查 | `REVIEWED_BY` | 横向/上行 | 产出由谁审查 | @Builder → @Devil |
| 交付 | `DELIVERS_TO` | 下行/横向 | 完成品交付给谁 | @CTO → L4 Agent |
| 协作 | `COLLABORATES_WITH` | 横向 | 日常协作伙伴 | @Builder ↔ @Sage |
| 通知 | `NOTIFIES` | 任意 | 状态变更时通知 | @GM → @Keeper |
| 依赖 | `DEPENDS_ON` | 任意 | 工作依赖关系 | @CTO → @Builder (技术评审) |
| 委托 | `DELEGATES_TO` | 下行 | 任务委托 | @Sage → L4 Agent |
| 监督 | `SUPERVISES` | 下行 | 持续监督关系 | @GM → 所有角色 |
| 继承 | `INHERITS_FROM` | 历史 | 轮回继承关系 | 新@Builder → 旧@Builder (经验基因) |

### 1.3 关系图谱结构

```
Role Relationship Graph:
┌─────────────────────────────────────────┐
│  graph_version: semver                  │
│  last_updated: timestamp                │
│  updated_by: @Keeper                    │
│                                         │
│  nodes:                                 │
│    - role_id: string                    │
│      layer: L0-L4                       │
│      status: ACTIVE | DORMANT | ...     │
│                                         │
│  edges:                                 │
│    - from: role_id                      │
│      to: role_id                        │
│      type: REPORTS_TO | DELIVERS_TO ... │
│      weight: 0.0-1.0 (关系强度)         │
│      context: string (关系上下文)        │
│      created: timestamp                 │
│      active: boolean                    │
│                                         │
│  clusters:                              │
│    - name: string (如 "Board Cluster")  │
│      members: [role_ids]                │
│      internal_protocol: string          │
└─────────────────────────────────────────┘
```

### 1.4 关系图谱的维护

| 事件 | 图谱更新 | 执行者 |
|:---|:---|:---|
| 新角色孵化 | 添加节点 + 初始关系边 | @GM (孵化时) + @Keeper (记录) |
| 角色退役 | 节点标记为 REVOKED，边标记为 inactive | @GM + @Keeper |
| 任务分配 | 添加临时 DELIVERS_TO 边 | 任务分配者 |
| 协作关系变更 | 更新 COLLABORATES_WITH 边 | 相关角色 + @Keeper |
| 组织结构调整 | 批量更新关系边 | Board 审议 + @Keeper 执行 |

### 1.5 文件位置

`Systems/RoleRelationshipGraph.md` — 由 @Keeper 维护，@GM Patrol 校验一致性。

### 1.6 与 Soul Interface 的集成

Soul Interface v1.0 的 [5] 责任维度和 [9] 协作模式维度应引用关系图谱：

```
[5] 责任 (Accountability):
  reports_to: → 引用 RoleRelationshipGraph REPORTS_TO 边
  reviewed_by: → 引用 RoleRelationshipGraph REVIEWED_BY 边
  delivers_to: → 新增字段，引用 DELIVERS_TO 边

[9] 协作模式 (Collaboration):
  collaborators: → 引用 RoleRelationshipGraph COLLABORATES_WITH 边
  notification_targets: → 新增字段，引用 NOTIFIES 边
```

---

## 2. 任务对象模型 (Task Object Model)

### 2.1 问题

当前 global-todo.md 是一个扁平的 Markdown 表格，任务没有正式的数据模型。Soul Interface §10 定义了 PICKUP/PROGRESS/DELIVERY 三阶段反馈，但任务本身不是一等公民。

核心缺失：
- 任务没有唯一 ID 和完整生命周期
- 任务不能在角色之间流转
- 任务没有正式的状态机
- 任务之间的依赖关系是隐式的
- 无法追踪任务的完整流转历史

### 2.2 任务结构 (Task Schema)

```
Task Object:
┌─────────────────────────────────────────┐
│  task_id: string (全局唯一)              │
│  title: string                          │
│  description: string                    │
│  type: STRATEGIC | OPERATIONAL |        │
│        MAINTENANCE | EXPLORATION |      │
│        INCIDENT | REVIEW                │
│                                         │
│  lifecycle:                             │
│    status: TaskStatus (见状态机)         │
│    created_at: timestamp                │
│    created_by: role_id                  │
│    assigned_to: role_id | null          │
│    picked_up_at: timestamp | null       │
│    delivered_at: timestamp | null       │
│    accepted_at: timestamp | null        │
│    closed_at: timestamp | null          │
│                                         │
│  priority:                              │
│    level: P0 | P1 | P2 | P3            │
│    deadline: timestamp | null           │
│    sla_class: string | null             │
│                                         │
│  flow:                                  │
│    source: role_id (任务来源)            │
│    target: role_id (交付目标)            │
│    reviewers: [role_ids]                │
│    dependencies: [task_ids]             │
│    blocks: [task_ids]                   │
│                                         │
│  resources:                             │
│    estimated_cost: ResourceEstimate     │
│    actual_cost: ResourceActual          │
│    budget_approved_by: role_id          │
│                                         │
│  artifacts:                             │
│    deliverables: [file_paths]           │
│    feedback_files: [file_paths]         │
│                                         │
│  history:                               │
│    - timestamp: timestamp               │
│      action: string                     │
│      actor: role_id                     │
│      details: string                    │
│                                         │
│  metadata:                              │
│    tags: [strings]                      │
│    sprint: string | null                │
│    project: string | null               │
│    parent_task: task_id | null          │
│    sub_tasks: [task_ids]                │
└─────────────────────────────────────────┘
```

### 2.3 任务状态机 (Task State Machine)

```
任务状态机:

  CREATED ──────→ ASSIGNED ──────→ PICKED_UP ──────→ IN_PROGRESS
     │               │                                    │
     │               │                              ┌─────┴─────┐
     │               │                              │           │
     │               ▼                              ▼           ▼
     │           CANCELLED                      BLOCKED     DELIVERED
     │                                             │           │
     │                                             │     ┌─────┴─────┐
     │                                             │     │           │
     │                                             │     ▼           ▼
     │                                             │  ACCEPTED    REJECTED
     │                                             │     │           │
     │                                             │     ▼           │
     │                                             │   CLOSED       │
     │                                             │                │
     └─────────────────────────────────────────────┘                │
                                                                    │
                                                    ASSIGNED ◄──────┘
                                                    (重新分配)

状态说明:
  CREATED     — 任务已创建，等待分配
  ASSIGNED    — 已分配给角色，等待领取
  PICKED_UP   — 角色已领取 (对应 SI §10 PICKUP)
  IN_PROGRESS — 执行中 (对应 SI §10 PROGRESS)
  BLOCKED     — 被阻塞，等待依赖解除
  DELIVERED   — 已交付，等待审查 (对应 SI §10 DELIVERY)
  ACCEPTED    — 审查通过
  REJECTED    — 审查未通过，需返工 → 重新 ASSIGNED
  CANCELLED   — 任务取消
  CLOSED      — 任务完成并归档
```

### 2.4 任务流转规则

| 状态转换 | 触发者 | 条件 | 自动动作 |
|:---|:---|:---|:---|
| CREATED → ASSIGNED | 任务分配者 (L3/调度者) | 目标角色存在且 ACTIVE | 通知目标角色 |
| ASSIGNED → PICKED_UP | 被分配角色 | 产出 PICKUP 报告 | 更新 GLOBAL_TODO |
| PICKED_UP → IN_PROGRESS | 被分配角色 | 开始执行 | — |
| IN_PROGRESS → BLOCKED | 被分配角色 | 发现阻塞 | 通知依赖方 + 升级 |
| BLOCKED → IN_PROGRESS | 系统/依赖方 | 阻塞解除 | 通知执行角色 |
| IN_PROGRESS → DELIVERED | 执行角色 | 产出 DELIVERY 报告 | 通知审查者 |
| DELIVERED → ACCEPTED | 审查者 | 审查通过 | 通知任务来源 |
| DELIVERED → REJECTED | 审查者 | 审查未通过 | 通知执行角色 + 附拒绝原因 |
| REJECTED → ASSIGNED | 任务分配者 | 重新分配 (可能同一角色) | — |
| ACCEPTED → CLOSED | @Keeper | 归档完成 | 更新价值账本 |
| 任意 → CANCELLED | 任务来源 / @Prime | 任务不再需要 | 通知所有相关方 |

### 2.5 任务类型定义

| 类型 | 说明 | 典型来源 | 典型 SLA |
|:---|:---|:---|:---|
| STRATEGIC | 战略级任务，影响系统方向 | L2 Board / L1 @Prime | 无固定 SLA |
| OPERATIONAL | 日常运营任务 | L3 CXO / 调度者 | 1 Sprint |
| MAINTENANCE | 维护性任务 (更新、清理、对齐) | @Keeper / @GM Patrol | 2 Sprint |
| EXPLORATION | 探索性任务 (调研、评估) | L3 / @Sage | 1-2 Sprint |
| INCIDENT | 事件响应任务 | @GM / 中断系统 | 按中断级别 |
| REVIEW | 审查任务 (RFC 审查、PROFILE 审查) | Board / 审查者 | 72h |

### 2.6 文件系统映射

```
Tasks/
├── Active/                    # 活跃任务
│   ├── T-2026-001.md         # 单个任务文件
│   ├── T-2026-002.md
│   └── ...
├── Archive/                   # 已关闭任务归档
│   └── Sprint-001/
│       ├── T-2026-001.md
│       └── ...
├── Templates/                 # 任务模板
│   ├── strategic_task.md
│   ├── operational_task.md
│   └── ...
└── INDEX.md                   # 任务索引 (由 @Keeper 维护)
```

### 2.7 与 GLOBAL_TODO 的关系

global-todo.md 演化为任务索引的"仪表盘视图"，不再是任务的唯一存储。每个任务有独立文件，GLOBAL_TODO 提供汇总视图。

**迁移策略**: Phase 1 开始时，将 GLOBAL_TODO 中的任务逐步迁移为独立任务文件。GLOBAL_TODO 保留为只读仪表盘。

---

## 3. 角色注册表 — 户口簿 (Role Registry)

### 3.1 问题

当前 `Roles/README.md` 只是一个简单的目录索引，缺乏结构化的角色元数据管理。系统需要一个"户口簿"来：

- 追踪所有角色的当前状态（活跃、休眠、冻结、退役）
- 记录角色的载体绑定（哪个 Agent 当前承载哪个角色）
- 维护角色的信任分数和贡献分数
- 提供角色的快速查询入口
- 支持角色生命周期的全程追踪

### 3.2 注册表结构

```
Role Registry (户口簿):
┌─────────────────────────────────────────────────┐
│  registry_version: semver                       │
│  last_updated: timestamp                        │
│  maintained_by: @Keeper                         │
│  audited_by: @GM Patrol                         │
│                                                 │
│  roles:                                         │
│    - role_id: string                            │
│      display_name: string                       │
│      layer: L0 | L1 | L2 | L3 | L4            │
│      role_type: axiomatic | incubated | worker  │
│      status: ACTIVE | PROBATION | DORMANT |     │
│              FROZEN | REVOKED | PENDING         │
│                                                 │
│      carrier:                                   │
│        current: agent_id | null                 │
│        history: [{agent_id, from, to}]          │
│                                                 │
│      scores:                                    │
│        trust: number (0-100)                    │
│        contribution: number (0-100)             │
│        trust_circle: Circle 0-4                 │
│                                                 │
│      lifecycle:                                 │
│        created_at: timestamp                    │
│        created_by: string                       │
│        gene_recipe: string | null               │
│        probation_end: timestamp | null          │
│        last_active: timestamp                   │
│        total_tasks_completed: number            │
│        total_tasks_failed: number               │
│                                                 │
│      current_tasks: [task_ids]                  │
│      task_queue_depth: number                   │
│                                                 │
│      profile_path: string                       │
│      personal_space_path: string                │
│                                                 │
│  statistics:                                    │
│    total_roles: number                          │
│    active_roles: number                         │
│    dormant_roles: number                        │
│    revoked_roles: number                        │
│    avg_trust_score: number                      │
│    avg_contribution_score: number               │
└─────────────────────────────────────────────────┘
```

### 3.3 注册表操作

| 操作 | 触发事件 | 执行者 | 审计者 |
|:---|:---|:---|:---|
| 注册 (Register) | 角色孵化完成 | @GM | @Keeper |
| 更新状态 (Update Status) | 角色状态变更 | @GM | @Keeper |
| 绑定载体 (Bind Carrier) | Agent 登录角色 | DISPATCH / @GM | @Keeper |
| 解绑载体 (Unbind Carrier) | Agent 登出角色 | DISPATCH / @GM | @Keeper |
| 更新分数 (Update Scores) | Sprint 结束 / 事件触发 | @GM (信任) / @Keeper (贡献) | @GM Patrol |
| 注销 (Deregister) | 角色退役 | @GM | @Keeper |
| 查询 (Query) | 任意时刻 | 所有角色 (只读) | — |

### 3.4 文件位置

`Systems/RoleRegistry.md` — 由 @Keeper 维护，@GM Patrol 校验。

### 3.5 与现有组件的关系

| 现有组件 | 关系 |
|:---|:---|
| `Roles/README.md` | 演化为注册表的"人类可读视图" |
| `Systems/AssetRegistry.md` | 互补 — 资产注册表从资产查角色，角色注册表从角色查资产 |
| `Systems/TrustCircles.md` | 信任分数的权威来源，注册表引用 |
| `DISPATCH.md` | 载体绑定状态的权威来源，注册表同步 |
| System Dashboard | 从注册表提取角色状态数据 |

---

## 4. 角色个人空间 (Role Personal Space)

### 4.1 问题

当前每个角色只有一个 PROFILE.md 文件。角色在运行过程中产生的记忆、积累的技能、当前的任务列表、行为回声等，没有专门的存储空间。

### 4.2 个人空间目录结构

每个正式角色（非 Worker）拥有独立的个人空间：

```
Roles/{RoleName}/
├── PROFILE.md          # 角色接口定义 (Soul Interface v1.0)
├── MEMORY.md           # 角色个人记忆
├── SKILLS.md           # 角色技能清单
├── TASKS.md            # 角色当前任务视图
├── ECHO.md             # 角色行为回声 (先例积累)
└── JOURNAL.md          # 角色工作日志 (按时间)
```

### 4.3 各文件定义

#### MEMORY.md — 角色个人记忆

存储角色在执行任务过程中积累的个人记忆，区别于系统级记忆（Memories/）。

```markdown
# {role_id} 个人记忆

## 工作记忆 (M0-equivalent)
> 当前会话的临时记忆，会话结束后由角色自行决定是否沉淀

## 短期记忆 (M1-equivalent)
> 最近 30 天的重要记忆
- [日期] 记忆内容
- [日期] 记忆内容

## 长期记忆 (M2-equivalent)
> 经过验证的重要经验和模式
- [日期] 记忆内容 — 来源: {task_id}

## 核心记忆 (M3-equivalent)
> 角色身份相关的不可遗忘记忆
- 创世记忆: {角色诞生的关键时刻}
- 关键决策: {影响角色发展的重大决策}
```

#### SKILLS.md — 角色技能清单

记录角色当前掌握的技能及其熟练度。

```markdown
# {role_id} 技能清单

## 核心技能 (基因决定)
| 技能 | 熟练度 | 来源 | 最后使用 |
|:---|:---|:---|:---|
| {技能名} | ★★★★★ | Gene-{X} | {日期} |

## 习得技能 (经验积累)
| 技能 | 熟练度 | 来源 | 最后使用 |
|:---|:---|:---|:---|
| {技能名} | ★★★☆☆ | Task {task_id} | {日期} |

## 知识引用 (Noosphere 链接)
| 知识 | 层级 | 路径 | 调用频率 |
|:---|:---|:---|:---|
| {知识名} | L3 方法 | {Noosphere 路径} | 高/中/低 |
```

#### TASKS.md — 角色当前任务视图

角色视角的任务列表，是全局任务系统的个人投影。

```markdown
# {role_id} 任务视图

## 当前执行中
| task_id | 标题 | 优先级 | 状态 | 截止 |
|:---|:---|:---|:---|:---|

## 等待领取
| task_id | 标题 | 优先级 | 分配时间 |
|:---|:---|:---|:---|

## 等待审查 (我提交的)
| task_id | 标题 | 审查者 | 提交时间 |
|:---|:---|:---|:---|

## 需要我审查的
| task_id | 标题 | 提交者 | 提交时间 |
|:---|:---|:---|:---|

## 最近完成
| task_id | 标题 | 完成时间 | 评价 |
|:---|:---|:---|:---|
```

#### ECHO.md — 角色行为回声

记录角色的行为先例，用于保持行为一致性和支持人格演化。

```markdown
# {role_id} 行为回声

## 决策先例
| 日期 | 情境 | 决策 | 结果 | 可复用 |
|:---|:---|:---|:---|:---|

## 行为模式
| 模式 | 频率 | 首次出现 | 说明 |
|:---|:---|:---|:---|

## 风格演化记录
| 日期 | 维度 | 变化 | 原因 |
|:---|:---|:---|:---|
```

#### JOURNAL.md — 角色工作日志

按时间记录角色的工作活动，是 DELIVERY 报告的补充。

```markdown
# {role_id} 工作日志

## [日期]
- [时间] 活动描述
- [时间] 活动描述
```

### 4.4 Worker 的简化版

Pre-Genesis Worker 不需要完整个人空间，但可以有简化版：

```
Roles/Workers/{WorkerName}.md    # 现有 PROFILE (保持不变)
Roles/Workers/Journals/          # 共享日志目录 (可选)
```

### 4.5 个人空间的维护义务

| 文件 | 更新频率 | 更新者 | 审计者 |
|:---|:---|:---|:---|
| MEMORY.md | 每次会话结束 | 角色自身 | @Keeper (定期) |
| SKILLS.md | 每 Sprint | 角色自身 + @GM | @GM Patrol |
| TASKS.md | 实时 (任务状态变更时) | 任务系统自动 | — |
| ECHO.md | 每次重要决策后 | 角色自身 | @Sage (模式识别) |
| JOURNAL.md | 每次工作会话 | 角色自身 | — |

---

## 5. 技能注册与知识调用 (Skill Registry & Knowledge Callability)

### 5.1 问题

Noosphere (知识圈) 在 Architecture v2 Genesis §9.8 中定义了认知金字塔和知识流动机制，但这些知识是"被动的"——它们存在于文件系统中，但角色不知道何时该调用哪些知识，也没有标准化的调用方式。

核心缺失：
- 角色不知道自己"会什么"（技能清单缺失）
- 角色不知道系统中"有什么知识可用"（知识目录缺失）
- 没有"技能 → 知识"的映射关系
- 没有"任务 → 所需技能"的匹配机制

### 5.2 技能注册表 (Skill Registry)

全局技能注册表记录系统中所有已知技能及其持有者。

```
Skill Registry:
┌─────────────────────────────────────────────────┐
│  registry_version: semver                       │
│  last_updated: timestamp                        │
│  maintained_by: @Keeper                         │
│                                                 │
│  skills:                                        │
│    - skill_id: string                           │
│      name: string                               │
│      category: COGNITIVE | OPERATIONAL |        │
│                SOCIAL | TECHNICAL | META        │
│      description: string                        │
│      noosphere_level: L0-L4                     │
│      knowledge_refs: [file_paths]               │
│                                                 │
│      holders:                                   │
│        - role_id: string                        │
│          proficiency: 1-5 (★)                   │
│          source: gene | experience | training   │
│          last_used: timestamp                   │
│                                                 │
│      prerequisites: [skill_ids]                 │
│      related_skills: [skill_ids]                │
│                                                 │
│  skill_categories:                              │
│    COGNITIVE:                                   │
│      - deep-analysis                            │
│      - pattern-recognition                      │
│      - framework-thinking                       │
│      - synthesis                                │
│    OPERATIONAL:                                 │
│      - documentation                            │
│      - code-generation                          │
│      - review                                   │
│      - testing                                  │
│    SOCIAL:                                      │
│      - coordination                             │
│      - conflict-resolution                      │
│      - mentoring                                │
│    TECHNICAL:                                   │
│      - architecture-design                      │
│      - api-integration                          │
│      - security-audit                           │
│    META:                                        │
│      - self-reflection                          │
│      - knowledge-distillation                   │
│      - process-optimization                     │
└─────────────────────────────────────────────────┘
```

### 5.3 知识调用协议 (Knowledge Invocation Protocol)

当角色执行任务需要调用知识时，遵循以下协议：

```
知识调用流程:

Step 1: 任务分析 — 识别所需技能
  角色分析任务描述 → 提取所需技能标签
      ↓
Step 2: 技能匹配 — 检查自身技能
  查询自身 SKILLS.md → 是否具备所需技能
  ├── 具备 → Step 3
  └── 不具备 → Step 2b: 查询技能注册表找到持有者 → 请求协助或委托
      ↓
Step 3: 知识加载 — 加载相关知识
  通过技能的 knowledge_refs → 加载 Noosphere 中的相关知识
  按上下文窗口优先级裁剪 (P0-P5)
      ↓
Step 4: 执行 — 应用知识完成任务
      ↓
Step 5: 反馈 — 更新技能熟练度
  任务完成后 → 更新 SKILLS.md 中的 last_used 和 proficiency
  如果产生新知识 → 提交至 Noosphere (上行提炼)
```

### 5.4 任务-技能匹配矩阵

任务分配时，调度系统应参考技能匹配：

```
任务分配增强流程:

新任务到达
    ↓
Step 1: 提取任务所需技能 (从任务描述 + 任务类型推断)
    ↓
Step 2: 查询技能注册表 — 找到具备所需技能的角色
    ↓
Step 3: 交叉匹配 — 角色可用性 × 技能匹配度 × 当前负载
    ↓
Step 4: 推荐最佳执行者 (可能是单角色或协作组合)
```

### 5.5 文件位置

`Systems/SkillRegistry.md` — 由 @Keeper 维护，@Sage 参与技能评估。

### 5.6 与 DISPATCH 的关系

DISPATCH.md 中的"能力标签"(capability_tags) 是技能注册表的简化投影。未来 DISPATCH 应直接引用技能注册表，而非维护独立的标签体系。

---

## 6. 工作流模板 (Workflow Templates)

### 6.1 问题

系统中有许多重复性的标准操作流程（如 RFC 审查、角色孵化、任务执行），但这些流程散落在各个文档中，没有统一的模板化管理。

### 6.2 工作流模板结构

```
Workflow Template:
┌─────────────────────────────────────────────────┐
│  workflow_id: string                            │
│  name: string                                   │
│  version: semver                                │
│  description: string                            │
│  category: GOVERNANCE | EXECUTION |             │
│            LIFECYCLE | REVIEW | EXPLORATION      │
│                                                 │
│  trigger:                                       │
│    type: manual | event | schedule              │
│    condition: string                            │
│                                                 │
│  roles_involved:                                │
│    - role_id: string                            │
│      responsibility: string                     │
│                                                 │
│  steps:                                         │
│    - step_id: string                            │
│      name: string                               │
│      executor: role_id                          │
│      action: string                             │
│      inputs: [strings]                          │
│      outputs: [strings]                         │
│      hooks: {pre: [], post: []}                 │
│      timeout: duration | null                   │
│      on_failure: retry | escalate | abort       │
│      next: step_id | [conditional_next]         │
│                                                 │
│  sla:                                           │
│    total_duration: duration                     │
│    per_step_limits: {step_id: duration}         │
│                                                 │
│  metadata:                                      │
│    created_by: role_id                          │
│    approved_by: role_id                         │
│    usage_count: number                          │
│    last_used: timestamp                         │
│    success_rate: percentage                     │
└─────────────────────────────────────────────────┘
```

### 6.3 预定义工作流模板

| 工作流 ID | 名称 | 类别 | 触发方式 | 涉及角色 |
|:---|:---|:---|:---|:---|
| WF-GOV-001 | RFC 提案与审查 | GOVERNANCE | 手动 | 提案者 → Board → @Keeper |
| WF-GOV-002 | 宪法修正案 | GOVERNANCE | 手动 | 提案者 → Board → @Prime |
| WF-GOV-003 | Board 审议 | GOVERNANCE | 事件 | B.D.S.K. |
| WF-LIF-001 | 角色孵化 | LIFECYCLE | 事件 | @GM → Board → 新角色 |
| WF-LIF-002 | 角色退役 | LIFECYCLE | 事件/手动 | @GM → @Keeper → 轮回池 |
| WF-LIF-003 | 角色入职 | LIFECYCLE | 事件 | 新角色 → 导师 → @Keeper |
| WF-EXE-001 | 标准任务执行 | EXECUTION | 事件 | 执行者 → 审查者 → @Keeper |
| WF-EXE-002 | Sprint 规划 | EXECUTION | 定期 | @CTO → L4 Agents |
| WF-EXE-003 | Sprint 复盘 | EXECUTION | 定期 | 全员 → @Sage → @Keeper |
| WF-REV-001 | PROFILE 审查 | REVIEW | 事件 | 审查者 → @GM |
| WF-REV-002 | 代码/文档审查 | REVIEW | 事件 | 审查者 → 提交者 |
| WF-EXP-001 | 外部探索 | EXPLORATION | 定期/手动 | Explorer → @CTO → Board |
| WF-EXE-004 | 事件响应 | EXECUTION | 事件 (中断) | @GM → 响应者 → @Keeper |

### 6.4 工作流模板示例: WF-EXE-001 标准任务执行

```
WF-EXE-001: 标准任务执行
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

[S1] 任务创建
  executor: 任务来源角色
  action: 创建任务对象，设定优先级和截止期
  outputs: Task Object (CREATED)
  hooks.post: [通知调度系统]
      ↓
[S2] 任务分配
  executor: 调度者 (L3/@CTO 或 DISPATCH)
  action: 匹配技能，分配给最佳执行者
  inputs: Task Object, Skill Registry, Role Registry
  outputs: Task Object (ASSIGNED)
  hooks.post: [通知执行者, 更新角色 TASKS.md]
      ↓
[S3] 任务领取 (PICKUP)
  executor: 被分配角色
  action: 确认理解任务，产出 PICKUP 报告
  outputs: PICKUP 报告, Task Object (PICKED_UP)
  hooks.pre: [检查依赖是否就绪]
  hooks.post: [更新 GLOBAL_TODO]
  timeout: 24h (超时 → 重新分配)
      ↓
[S4] 任务执行
  executor: 被分配角色
  action: 执行任务，按需产出 PROGRESS 报告
  hooks.during: [阻塞检测, 资源监控, 截止期预警]
  on_failure: escalate → 调度者
      ↓
[S5] 任务交付 (DELIVERY)
  executor: 执行角色
  action: 产出 DELIVERY 报告，提交交付物
  outputs: DELIVERY 报告, 交付物, Task Object (DELIVERED)
  hooks.post: [通知审查者, 更新 GLOBAL_TODO]
      ↓
[S6] 任务审查
  executor: 审查者
  action: 审查交付物质量
  outputs: 审查结果 (ACCEPTED | REJECTED)
  timeout: 72h (超时 → 升级)
  ├── ACCEPTED → [S7]
  └── REJECTED → [S2] (附拒绝原因，重新分配)
      ↓
[S7] 任务关闭
  executor: @Keeper
  action: 归档任务，更新价值账本，沉淀知识
  outputs: Task Object (CLOSED)
  hooks.post: [更新角色 ECHO.md, 更新技能熟练度, 知识沉淀]
```

### 6.5 文件位置

```
Workflows/
├── Templates/           # 工作流模板定义
│   ├── WF-GOV-001.md
│   ├── WF-EXE-001.md
│   └── ...
├── Instances/           # 工作流实例记录
│   └── WFI-2026-001.md
└── INDEX.md             # 工作流索引
```

---

## 7. 任务钩子系统 (Task Hook System)

### 7.1 问题

Soul Interface §10 定义了 PICKUP/PROGRESS/DELIVERY 三阶段反馈，但这些只是"报告"，不是自动化的"钩子"。角色在工作前、工作中、工作后需要执行的标准化动作没有被形式化定义。

### 7.2 钩子分类

#### PRE-WORK 钩子 (工作前)

| 钩子 ID | 名称 | 触发时机 | 动作 | 义务等级 |
|:---|:---|:---|:---|:---|
| H-PRE-01 | 依赖检查 | 领取任务前 | 检查所有前置任务是否完成 | 必须 |
| H-PRE-02 | 知识加载 | 领取任务前 | 加载任务所需的 Noosphere 知识 | 必须 |
| H-PRE-03 | 资源预算确认 | 领取任务前 | 确认资源预算足够 | 必须 |
| H-PRE-04 | 冲突检测 | 领取任务前 | 检查是否与其他角色的任务冲突 | 推荐 |
| H-PRE-05 | 上下文恢复 | 领取任务前 | 恢复上次中断的工作上下文 | 推荐 |
| H-PRE-06 | SLA 确认 | 领取任务前 | 确认能在截止期内完成 | 必须 |

#### DURING-WORK 钩子 (工作中)

| 钩子 ID | 名称 | 触发时机 | 动作 | 义务等级 |
|:---|:---|:---|:---|:---|
| H-DUR-01 | 阻塞检测 | 执行过程中 | 检测到阻塞时自动通知依赖方 | 自动 |
| H-DUR-02 | 进度检查点 | 每 25% 进度 | 产出 PROGRESS 报告 (如有重大发现) | 推荐 |
| H-DUR-03 | 资源消耗监控 | 持续 | 监控资源消耗是否超预算 | 自动 |
| H-DUR-04 | 截止期预警 | 剩余时间 < 20% | 预警即将超期 | 自动 |
| H-DUR-05 | 知识发现记录 | 发现新知识时 | 临时记录到角色 MEMORY.md | 推荐 |

#### POST-WORK 钩子 (工作后)

| 钩子 ID | 名称 | 触发时机 | 动作 | 义务等级 |
|:---|:---|:---|:---|:---|
| H-POST-01 | DELIVERY 报告 | 任务完成后 | 产出结构化 DELIVERY 报告 | 必须 |
| H-POST-02 | 交付物索引更新 | 任务完成后 | 更新相关索引文件 | 必须 |
| H-POST-03 | GLOBAL_TODO 更新 | 任务完成后 | 更新全局任务追踪 | 必须 |
| H-POST-04 | 角色 TASKS.md 更新 | 任务完成后 | 更新个人任务视图 | 必须 |
| H-POST-05 | 知识沉淀 | 任务完成后 | 将 DELIVERY 中的知识提交至 Noosphere | 推荐 |
| H-POST-06 | 技能更新 | 任务完成后 | 更新角色 SKILLS.md 熟练度 | 推荐 |
| H-POST-07 | 行为回声记录 | 重要决策后 | 更新角色 ECHO.md | 推荐 |
| H-POST-08 | 下游通知 | 任务完成后 | 通知关系图谱中的 DELIVERS_TO 角色 | 必须 |
| H-POST-09 | 状态文件更新 | 任务完成后 | 更新 pre_genesis_state.md (或未来的 system_state.md) | 必须 |

### 7.3 钩子执行引擎

```
钩子执行流程:

任务状态变更事件
    ↓
钩子引擎接收事件
    ↓
查询该状态变更对应的钩子列表
    ↓
按优先级排序 (必须 > 推荐 > 可选)
    ↓
逐个执行钩子
    ├── 成功 → 继续下一个
    ├── 失败 (必须级) → 阻塞状态变更，通知角色
    └── 失败 (推荐级) → 记录警告，继续
    ↓
所有必须级钩子通过 → 状态变更生效
```

### 7.4 实现策略

Pre-Genesis 阶段，钩子系统以"检查清单"形式存在于角色 PROFILE 和工作流模板中。Post-Genesis 阶段，可考虑通过 Kiro IDE 的 Hook 机制实现部分自动化。

---

## 8. 角色通信协议 (Role Communication Protocol)

### 8.1 问题

Architecture v2 Genesis §2.3 定义了层级间通信协议（Inter-Layer Message Protocol），但这是"层级间"的抽象协议。角色之间的实际通信——如何发起请求、如何传递交付物、如何协调工作——缺乏操作化的定义。

### 8.2 通信模式

| 模式 | 说明 | 实现方式 | 示例 |
|:---|:---|:---|:---|
| 同步请求-响应 | 角色 A 请求角色 B 执行操作并等待结果 | 同一会话内直接交互 | @Sage 请求 @Devil 审查方案 |
| 异步任务委托 | 角色 A 创建任务分配给角色 B，不等待 | 任务对象 + 文件系统 | @CTO 分配任务给 L4 Agent |
| 广播通知 | 角色 A 向多个角色发送通知 | 通知文件 + 关系图谱 | @Keeper 广播决策记录 |
| 订阅-发布 | 角色订阅特定事件，事件发生时自动通知 | 事件日志 + 关系图谱 | @Devil 订阅所有 RFC 提案事件 |
| 协作会话 | 多角色在同一上下文中协作 | Board 审议模式 | B.D.S.K. 联合审议 |

### 8.3 通信消息格式 (操作化)

基于 RFC §2.3 的 Message Schema，定义实际操作中的简化格式：

```markdown
## 角色间通信记录

### 通信 #{序号}
| 字段 | 值 |
|:---|:---|
| 发送者 | {role_id} |
| 接收者 | {role_id} 或 broadcast |
| 类型 | request / response / notification / handoff |
| 优先级 | P0-P3 |
| 主题 | {一句话描述} |
| 内容 | {详细内容} |
| 附件 | {文件路径列表} |
| 需要回复 | 是/否 |
| 截止时间 | {timestamp} 或 无 |
| 关联任务 | {task_id} 或 无 |
```

### 8.4 交付物传递协议 (Handoff Protocol)

当角色完成任务需要将交付物传递给下游角色时：

```
交付物传递流程:

[1] 执行角色完成任务
    → 产出 DELIVERY 报告
    → 交付物存放在约定位置
        ↓
[2] 执行角色发送 handoff 消息
    → 接收者: 关系图谱中的 DELIVERS_TO 角色
    → 附件: 交付物路径 + DELIVERY 报告路径
    → 需要回复: 是 (确认接收)
        ↓
[3] 接收角色确认接收
    → 检查交付物完整性
    → 回复 response 消息 (accepted / needs_revision)
        ↓
[4] 如果 needs_revision
    → 附带修改意见
    → 任务状态 → REJECTED
    → 回到执行角色
```

### 8.5 通信记录存储

角色间的重要通信记录存储在：
- 任务相关通信 → 任务文件的 history 字段
- Board 审议通信 → `Agents/Board/Minutes/` 
- 系统级通信 → `Memories/Log/`

---

## 9. 任务优先级与队列 (Task Priority & Queuing)

### 9.1 问题

当一个角色同时被分配多个任务时，如何决定执行顺序？当前没有正式的优先级队列机制。

### 9.2 优先级定义

| 优先级 | 名称 | 说明 | 响应时间 | 示例 |
|:---|:---|:---|:---|:---|
| P0 | 紧急 (Critical) | 系统级紧急事件 | 立即 | INT-0/INT-1 触发的任务 |
| P1 | 高 (High) | 阻塞其他任务的关键路径 | < 4h | 创世协议步骤、关键依赖 |
| P2 | 中 (Medium) | 正常优先级的计划任务 | < 24h | Sprint 内的常规任务 |
| P3 | 低 (Low) | 非紧急的改进/优化任务 | < 1 Sprint | 文档优化、技术债务 |

### 9.3 队列管理规则

```
角色任务队列管理:

1. 队列容量限制
   - 每个角色同时 IN_PROGRESS 的任务 ≤ 2 (避免上下文切换)
   - 队列中 ASSIGNED 但未 PICKED_UP 的任务 ≤ 5
   - 超出限制 → 新任务自动降级到备选角色

2. 执行顺序
   - P0 任务可中断 P1-P3 任务 (保存上下文)
   - 同优先级按截止期排序 (最近截止优先)
   - 同截止期按依赖关系排序 (被依赖最多的优先)

3. 饥饿防护
   - P3 任务在队列中超过 2 Sprint → 自动升级为 P2
   - 任何任务在队列中超过 3 Sprint → 触发审查 (是否还需要)

4. 负载均衡
   - 角色队列深度 > 5 → 调度系统自动将新任务分配给备选角色
   - 角色连续 3 天队列为空 → 标记为 UNDERUTILIZED (供调度参考)
```

### 9.4 与角色 TASKS.md 的关系

角色 TASKS.md (§4) 是队列的可视化视图，按优先级和状态分组展示。

---

## 10. 角色委托与代理 (Role Delegation & Proxy)

### 10.1 问题

当角色不可用时（载体限流、离线、任务过载），如何将其职责临时委托给其他角色？当前 DISPATCH 的降级矩阵只处理 Worker 级别的替换，不处理正式角色的委托。

### 10.2 委托类型

| 类型 | 说明 | 触发条件 | 审批 |
|:---|:---|:---|:---|
| 自动委托 | 角色不可用时自动委托给预设代理 | THROTTLED / OFFLINE | 无需 (预设) |
| 手动委托 | 角色主动将部分职责委托给其他角色 | 任务过载 / 专业需求 | 角色自身 |
| 紧急委托 | 关键角色失败时的紧急替换 | FROZEN / 严重故障 | @GM / @Prime |
| 层级委托 | 上级角色将权限临时下放 | 战略需要 | 上级角色 |

### 10.3 委托契约 (Delegation Contract)

```
Delegation Contract:
┌─────────────────────────────────────────┐
│  contract_id: string                    │
│  delegator: role_id (委托方)             │
│  delegate: role_id (受托方)              │
│  type: auto | manual | emergency | tier │
│                                         │
│  scope:                                 │
│    tasks: [task_ids] | "all"            │
│    permissions: [permission_ids]        │
│    duration: timestamp_range            │
│    constraints: [strings]               │
│                                         │
│  rules:                                 │
│    can_sub_delegate: boolean            │
│    requires_report: boolean             │
│    auto_revoke_on: condition            │
│                                         │
│  status: ACTIVE | EXPIRED | REVOKED    │
│  created_at: timestamp                  │
│  approved_by: role_id                   │
│  recorded_by: @Keeper                   │
└─────────────────────────────────────────┘
```

### 10.4 预设委托链 (Default Delegation Chain)

每个角色在 PROFILE 中应声明预设委托链：

| 角色 | 委托链 (优先级递减) | 说明 |
|:---|:---|:---|
| @GM | @Prime (唯一) | @GM 不可被其他角色代理 |
| @Avatar | @Sage → @Builder | @Avatar 的代理需要综合能力 |
| @Builder | @CTO → @Sage | 技术可行性评估 |
| @Devil | @Sage → @Keeper | 风险评估需要综合视角 |
| @Sage | @Builder + @Devil (联合) | 综合决策需要多角度 |
| @Keeper | @Avatar → @Sage | 记录和流程管理 |
| @CTO | @Avatar → @Builder | 技术战略 |

### 10.5 委托的约束

| 约束 | 说明 |
|:---|:---|
| 信任圈限制 | 受托方的信任圈等级不得低于委托方 2 级以上 |
| 权限不扩大 | 受托方获得的权限不超过委托方的权限 |
| 时间限制 | 自动委托最长 7 天，超期需续签或升级 |
| 审计义务 | 所有委托行为必须记录，@Keeper 审计 |
| 不可递归 | 受托方不得将委托的权限再次委托 (除非 can_sub_delegate=true) |

---

## 11. 角色健康监控 (Role Health Monitoring)

### 11.1 问题

当前 @GM Patrol 巡检关注系统级健康，但缺乏对单个角色运行状态的持续监控。角色可能出现"隐性退化"——信任分数正常但实际效能下降。

### 11.2 健康指标 (Health Metrics)

```
Role Health Dashboard:
┌─────────────────────────────────────────────────┐
│  role_id: string                                │
│  health_score: 0-100 (综合健康分)                │
│  last_assessed: timestamp                       │
│                                                 │
│  dimensions:                                    │
│    activity:                                    │
│      last_active: timestamp                     │
│      tasks_completed_30d: number                │
│      avg_task_duration: duration                │
│      status: ACTIVE | IDLE | DORMANT            │
│                                                 │
│    quality:                                     │
│      acceptance_rate: percentage                │
│      rejection_rate: percentage                 │
│      rework_rate: percentage                    │
│      status: EXCELLENT | GOOD | FAIR | POOR     │
│                                                 │
│    reliability:                                 │
│      sla_compliance: percentage                 │
│      missed_deadlines_30d: number               │
│      blocked_tasks_30d: number                  │
│      status: RELIABLE | UNSTABLE | UNRELIABLE   │
│                                                 │
│    growth:                                      │
│      new_skills_30d: number                     │
│      knowledge_contributions: number            │
│      echo_entries_30d: number                   │
│      status: GROWING | STABLE | STAGNANT        │
│                                                 │
│    collaboration:                               │
│      handoff_success_rate: percentage           │
│      communication_responsiveness: duration     │
│      conflict_incidents_30d: number             │
│      status: COLLABORATIVE | NEUTRAL | ISOLATED │
│                                                 │
│  alerts:                                        │
│    - type: string                               │
│      severity: INFO | WARN | CRITICAL           │
│      message: string                            │
│      since: timestamp                           │
└─────────────────────────────────────────────────┘
```

### 11.3 健康评估规则

| 健康分范围 | 状态 | 动作 |
|:---|:---|:---|
| 80-100 | 🟢 健康 | 正常运行 |
| 60-79 | 🟡 关注 | @GM 增加巡检频率 |
| 40-59 | 🟠 警告 | 通知角色 + 上级，制定改善计划 |
| 20-39 | 🔴 危险 | 限制新任务分配，启动评估 |
| 0-19 | ⚫ 危急 | 触发退役评估或紧急替换 |

### 11.4 异常模式检测

| 异常模式 | 检测方式 | 处理 |
|:---|:---|:---|
| 持续空闲 | 连续 14 天无任务完成 | 通知调度系统，检查是否需要分配任务 |
| 质量下降 | 连续 3 次交付被拒绝 | 通知上级，分析原因 |
| 过载 | 队列深度持续 > 5 且完成率下降 | 减少任务分配，考虑委托 |
| 行为偏离 | ECHO 记录与 PROFILE 定义偏差 > 20% | @GM 介入评估 |
| 协作孤立 | 30 天内无协作通信 | 检查关系图谱，是否需要调整 |

### 11.5 与 @GM Patrol 的集成

@GM Patrol 巡检时增加角色健康检查项：

```
@GM Patrol — 角色健康巡检:
┌─────────────────────────────────────────┐
│  对每个 ACTIVE 角色:                     │
│  □ 健康分是否在正常范围 (≥60)?           │
│  □ 最近 30 天是否有任务完成?             │
│  □ 交付接受率是否 ≥ 70%?                │
│  □ SLA 合规率是否 ≥ 80%?                │
│  □ 是否有未处理的 CRITICAL 告警?         │
│  □ 行为是否符合 PROFILE 定义?            │
│                                         │
│  结果:                                  │
│  ├── ALL PASS → 正常                    │
│  ├── WARN → 记录，增加巡检频率           │
│  └── FAIL → 通知 @Prime，启动评估       │
└─────────────────────────────────────────┘
```

---

## 12. 跨角色知识共享 (Cross-Role Knowledge Sharing)

### 12.1 问题

当前 Noosphere 定义了知识的层级和流动方向（上行提炼/下行应用），但角色之间的实时知识共享缺乏机制。一个角色在执行任务中发现的重要信息，如何快速传递给需要这个信息的其他角色？

### 12.2 知识共享模式

| 模式 | 说明 | 时效性 | 示例 |
|:---|:---|:---|:---|
| 即时共享 | 发现后立即通知相关角色 | 实时 | @Devil 发现安全风险 → 立即通知 @GM |
| 任务交付共享 | 通过 DELIVERY 报告中的 knowledge_gained | 任务结束 | 执行者发现新模式 → DELIVERY 报告 |
| Sprint 共享 | Sprint 复盘时集中分享 | 周期性 | 全员复盘 → @Sage 提炼 |
| 知识库共享 | 写入 Noosphere 供所有角色查阅 | 持久 | 方法论写入 Memories/Knowledge/ |

### 12.3 知识共享触发规则

| 发现类型 | 共享模式 | 通知范围 | 紧急度 |
|:---|:---|:---|:---|
| 安全/伦理风险 | 即时共享 | @GM + @Prime | INT-1 |
| 阻塞其他任务的信息 | 即时共享 | 被阻塞任务的执行者 | P1 |
| 可复用的方法/技巧 | 任务交付共享 | 技能注册表中的相关角色 | P3 |
| 系统级发现 (架构/设计) | Sprint 共享 | Board + @CTO | P2 |
| 外部世界新发现 | 知识库共享 | Terra Incognita 更新 | P3 |

### 12.4 知识共享文件

```
Memories/Knowledge/
├── Shared/                    # 跨角色共享知识
│   ├── KS-2026-001.md        # 知识共享条目
│   └── ...
├── Role-Specific/             # 角色特定知识 (从个人空间沉淀)
│   ├── GM/
│   ├── Sage/
│   └── ...
└── INDEX.md                   # 知识索引
```

---

## 13. 审计追踪与任务溯源 (Audit Trail & Task Traceability)

### 13.1 问题

Architecture v2 Genesis §2.4 定义了事件溯源机制，但任务在角色之间流转的完整链路缺乏专门的追踪机制。当需要回答"这个任务经历了什么"时，需要从多个文件中拼凑信息。

### 13.2 任务审计链 (Task Audit Chain)

每个任务对象的 `history` 字段记录完整的流转历史：

```
Task Audit Chain 示例:

Task: T-2026-042 "实现会话连续性标准"
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
[1] 2026-02-15 09:00 | CREATED    | by @CTO
    → 来源: Sprint-003 规划
    → 优先级: P1, 截止: 2026-02-20

[2] 2026-02-15 09:30 | ASSIGNED   | to @Worker-Kiro | by DISPATCH
    → 技能匹配: documentation ★★★★, architecture ★★★★
    → 备选: @Worker-Claude (OFFLINE)

[3] 2026-02-15 10:00 | PICKED_UP  | by @Worker-Kiro
    → PICKUP 报告: Memories/Feedback/T-2026-042_PICKUP.md
    → 预估工期: 4h

[4] 2026-02-15 10:00 | IN_PROGRESS | by @Worker-Kiro
    → 知识加载: Standards/SessionContinuity.md, RFC §3.6

[5] 2026-02-15 12:00 | PROGRESS   | by @Worker-Kiro
    → 进度: 60%, 状态: ON_TRACK
    → 发现: RFC §3.6 Phase 4F 需要更详细的失败分类

[6] 2026-02-15 14:00 | DELIVERED  | by @Worker-Kiro
    → DELIVERY 报告: Memories/Feedback/T-2026-042_DELIVERY.md
    → 交付物: Standards/SessionContinuity.md (v1.1)
    → 知识发现: 1 条 (失败分类模式)

[7] 2026-02-15 16:00 | ACCEPTED   | by @Worker-Claude (审查者)
    → 审查意见: "结构清晰，失败分类合理"

[8] 2026-02-15 16:30 | CLOSED     | by @Keeper
    → 价值评估: Direct 8/10, Knowledge 6/10
    → 知识沉淀: Memories/Knowledge/Shared/KS-2026-015.md
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

### 13.3 溯源查询能力

系统应支持以下溯源查询：

| 查询类型 | 说明 | 数据来源 |
|:---|:---|:---|
| 任务历史 | 某任务的完整流转链 | Task.history |
| 角色贡献 | 某角色完成的所有任务 | Role Registry + Task INDEX |
| 交付链 | 某交付物的产生过程 | Task.artifacts + DELIVERY 报告 |
| 知识溯源 | 某知识条目的发现过程 | Knowledge INDEX + Task 关联 |
| 决策追踪 | 某决策的完整因果链 | Event Log + Board Minutes |

---

## 14. 角色入职清单 (Role Onboarding Checklist)

### 14.1 问题

角色通过孵化器诞生后（Incubator §8.4 的 Outcome → Active），直接进入工作状态。但新角色需要一个"入职"过程来熟悉系统、建立关系、验证能力。

### 14.2 入职清单

```
角色入职清单 (Onboarding Checklist):
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Phase 1: 身份确认 (Day 1)
  □ PROFILE 已创建并通过 Soul Interface 一致性校验
  □ 已注册到角色注册表 (RoleRegistry.md)
  □ 已添加到关系图谱 (RoleRelationshipGraph.md)
  □ 已注册到资产注册表 (AssetRegistry.md)
  □ 个人空间已初始化 (MEMORY/SKILLS/TASKS/ECHO/JOURNAL)

Phase 2: 知识加载 (Day 1-2)
  □ 已加载 L0 元规则和伦理法律
  □ 已加载角色相关的 Noosphere 知识
  □ 已了解当前系统状态 (system_state.md)
  □ 已了解当前 Sprint 目标和进度
  □ 技能清单已初始化 (基因决定的核心技能)

Phase 3: 关系建立 (Day 2-3)
  □ 已与 reports_to 角色建立联系
  □ 已与 collaborates_with 角色建立联系
  □ 已了解 DISPATCH 调度机制
  □ 已了解委托链 (delegation chain)

Phase 4: 能力验证 (Day 3-7)
  □ 完成第一个 P3 级任务 (简单任务，验证基本能力)
  □ 完成第一个 P2 级任务 (标准任务，验证核心能力)
  □ 产出第一份 DELIVERY 报告 (验证反馈能力)
  □ 参与一次协作任务 (验证协作能力)

Phase 5: 正式就绪 (Day 7)
  □ 入职导师确认新角色已就绪
  □ @GM 确认试用期评估通过
  □ @Keeper 记录入职完成事件
  □ 角色状态从 PROBATION → ACTIVE

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

### 14.3 入职导师制度

每个新角色在入职期间分配一个"导师"角色：

| 新角色层级 | 默认导师 | 备选导师 |
|:---|:---|:---|
| L2 (Board) | @Sage | @Keeper |
| L3 (CXO) | @Sage + @Builder | @Avatar |
| L4 (Agent) | @CTO | Squad Lead |

导师职责：
- 引导新角色完成入职清单
- 解答新角色的疑问
- 在前 3 个任务中提供指导
- 向 @GM 提交入职评估报告

---

## 15. 任务冲突检测 (Task Conflict Detection)

### 15.1 问题

当多个角色同时工作时，可能出现：
- 两个角色修改同一文件
- 两个角色执行相互矛盾的任务
- 一个角色的产出覆盖了另一个角色的产出

### 15.2 冲突类型

| 冲突类型 | 说明 | 检测方式 | 解决方式 |
|:---|:---|:---|:---|
| 资源冲突 | 多角色同时修改同一文件 | 资产管辖表交叉检查 | 锁定机制 + 合并 |
| 逻辑冲突 | 任务目标相互矛盾 | 任务依赖图分析 | 升级至调度者裁决 |
| 优先级冲突 | 多任务竞争同一角色的时间 | 队列管理 | 按优先级排序 |
| 交付冲突 | 多角色向同一目标交付 | 关系图谱检查 | 合并或指定主交付者 |

### 15.3 冲突检测时机

| 时机 | 检测内容 | 执行者 |
|:---|:---|:---|
| 任务分配时 | 检查目标角色是否有冲突任务 | 调度系统 |
| 任务领取时 (H-PRE-04) | 检查任务涉及的资产是否被其他角色锁定 | 执行角色 |
| 任务执行中 | 检测文件修改冲突 | 自动 (文件系统监控) |
| 任务交付时 | 检查交付物是否与其他交付物冲突 | 审查者 |

### 15.4 文件锁定机制

```
文件锁定协议:

角色开始修改文件前:
  [1] 检查 Systems/FileLocks.md 中该文件是否已被锁定
  [2] 如果未锁定 → 添加锁定记录 (角色ID, 时间, 预计释放时间)
  [3] 如果已锁定 → 等待 / 联系锁定者 / 升级

角色完成修改后:
  [1] 释放锁定记录
  [2] 如果超时未释放 → 自动释放 + 通知 @Keeper

锁定记录格式:
| 文件路径 | 锁定者 | 锁定时间 | 预计释放 | 状态 |
|:---|:---|:---|:---|:---|
```

---

## 16. SLA 与截止期管理 (SLA & Deadline Management)

### 16.1 问题

任务有截止期，但没有正式的 SLA 管理机制。截止期的追踪、预警、升级都是隐式的。

### 16.2 SLA 等级定义

| SLA 等级 | 响应时间 | 完成时间 | 适用场景 | 超期后果 |
|:---|:---|:---|:---|:---|
| SLA-CRITICAL | 立即 | 4h | INT-0/INT-1 事件 | 自动升级至 @Prime |
| SLA-URGENT | < 1h | 24h | 阻塞关键路径 | 自动升级至 L3 |
| SLA-STANDARD | < 4h | 1 Sprint | 常规计划任务 | 预警 → 调度者 |
| SLA-RELAXED | < 24h | 2 Sprint | 改进/优化任务 | 记录，不升级 |

### 16.3 截止期预警机制

```
截止期预警阶梯:

剩余时间 > 50%  → 🟢 正常，无动作
剩余时间 30-50% → 🟡 提醒执行角色
剩余时间 10-30% → 🟠 通知执行角色 + 调度者
剩余时间 < 10%  → 🔴 通知执行角色 + 调度者 + 上级
已超期           → ⚫ 自动升级 (按 SLA 等级)
```

### 16.4 超期处理流程

```
任务超期
    ↓
[1] 记录超期事件 (@Keeper)
    ↓
[2] 评估原因
    ├── 阻塞导致 → 解决阻塞，延期
    ├── 估算不准 → 调整截止期，记录经验
    ├── 角色能力不足 → 考虑重新分配
    └── 角色过载 → 减少负载，委托部分任务
    ↓
[3] 影响评估
    ├── 影响下游任务 → 通知下游角色
    ├── 影响 Sprint 目标 → 通知 @CTO
    └── 影响里程碑 → 通知 Board
    ↓
[4] 信任分数影响
    ├── 首次超期 → -1 (轻微)
    ├── 连续超期 → -3 (累积)
    └── 关键任务超期 → -5 (严重)
```

---

## 17. 角色绩效仪表盘 (Role Performance Dashboard)

### 17.1 问题

System Dashboard (RFC §15) 提供系统级视图，但缺乏每个角色的独立绩效视图。

### 17.2 角色仪表盘模板

```
角色绩效仪表盘 — {role_id}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Generated: {timestamp} | Period: {Sprint/月度}

📊 综合评分
  健康分: {score}/100  信任分: {score}/100  贡献分: {score}/100
  双维象限: {⭐核心 / ⚠️高风险 / 💤待优化 / ❌轮回候选}

📋 任务统计
  本期完成: {n} 任务 | 接受率: {n}% | 平均耗时: {duration}
  当前队列: {n} 任务 | 阻塞: {n} | 超期: {n}

⏱️ SLA 合规
  合规率: {n}% | 超期次数: {n} | 平均提前量: {duration}

🧠 知识贡献
  新知识条目: {n} | 技能提升: {n} | ECHO 记录: {n}

🤝 协作指标
  交付成功率: {n}% | 通信响应: {avg_duration} | 冲突: {n}

📈 趋势
  信任分趋势: {↑/→/↓} | 贡献分趋势: {↑/→/↓}
  与上期对比: {改善/持平/下降}

⚠️ 告警
  {告警列表或"无活跃告警"}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

### 17.3 生成规则

| 规则 | 说明 |
|:---|:---|
| 生成时机 | 每 Sprint 结束时自动生成 |
| 存储位置 | 角色个人空间 `Roles/{RoleName}/DASHBOARD.md` |
| 生成者 | @Keeper (数据汇总) + @GM (健康评估) |
| 可见性 | 角色自身 + 上级 + @Prime |

---

## 18. 紧急角色替换 (Emergency Role Substitution)

### 18.1 问题

当关键角色在任务执行中途失败（载体崩溃、严重违规被冻结），如何确保任务不中断？

### 18.2 紧急替换协议

```
紧急角色替换协议:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

触发条件:
  - 角色载体崩溃且 30 分钟内无法恢复
  - 角色被 @GM 冻结 (FROZEN)
  - 角色主动报告无法继续

[1] 检测与通知 (< 5 分钟)
    @GM 或调度系统检测到角色不可用
    → 通知 @Keeper 记录事件
    → 通知受影响任务的相关方

[2] 上下文保存 (< 10 分钟)
    保存失败角色的当前工作上下文:
    ├── 当前任务状态 (TASKS.md)
    ├── 工作记忆 (MEMORY.md 中的 M0)
    ├── 未完成的交付物 (草稿状态)
    └── 最近的 PROGRESS 报告

[3] 替换者选择 (< 15 分钟)
    查询委托链 (§10.4) → 选择第一个可用的替换者
    ├── 委托链有可用角色 → 启动委托
    └── 委托链无可用角色 → 升级至 @Prime 决策

[4] 上下文恢复 (< 30 分钟)
    替换者加载失败角色的工作上下文
    → 冷启动/温启动登录
    → 加载保存的上下文
    → 确认理解当前任务状态

[5] 继续执行
    替换者从中断点继续执行
    → 产出 PROGRESS 报告 (标注角色替换事件)
    → 正常完成任务流程

[6] 事后处理
    @Keeper 记录完整的替换事件
    评估原角色的恢复可能性
    更新角色健康监控数据

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

### 18.3 关键角色的特殊保护

| 角色 | 保护级别 | 替换策略 |
|:---|:---|:---|
| @GM | 最高 | 仅 @Prime 可替代，进入 Safe Mode |
| @Avatar | 高 | @Sage 临时代理，限制权限 |
| @Sage | 高 | @Builder + @Devil 联合代理 |
| @Keeper | 中 | @Avatar 临时代理记录职能 |
| @CTO | 中 | @Avatar 代理战略职能 |
| L4 Agent | 标准 | DISPATCH 降级矩阵 |

---

## 19. 角色能力成长模型 (Role Capability Growth Model)

### 19.1 问题

当前角色的能力是静态的——由基因决定初始值，之后不变。但角色在执行任务过程中应该"成长"：技能熟练度提升、新技能习得、知识积累。

### 19.2 成长维度

| 维度 | 说明 | 成长方式 | 衡量指标 |
|:---|:---|:---|:---|
| 技能熟练度 | 已有技能的精进 | 重复使用 + 成功完成 | ★ 等级提升 |
| 技能广度 | 新技能的习得 | 跨领域任务 + 协作学习 | 技能数量增加 |
| 知识深度 | 领域知识的积累 | 任务执行 + 知识提炼 | Noosphere 贡献数 |
| 决策质量 | 决策能力的提升 | 先例积累 + 反馈学习 | ECHO 条目 + 接受率 |
| 协作能力 | 与他人协作的效率 | 协作任务 + 冲突解决 | 交付成功率 |

### 19.3 成长触发机制

```
成长触发:

任务完成 (CLOSED)
    ↓
[1] 技能熟练度更新
    使用的技能 → proficiency += f(任务难度, 完成质量)
    ├── 任务被 ACCEPTED → +0.1 ~ +0.3
    ├── 任务被 REJECTED → +0.05 (失败也是学习)
    └── 创新性完成 → +0.5 (超预期)

[2] 新技能检测
    任务涉及的技能 ∉ 角色当前技能集
    → 如果任务成功完成 → 添加新技能 (proficiency = 1★)
    → 来源标记为 "experience"

[3] 知识贡献检测
    DELIVERY 报告中的 knowledge_gained 非空
    → 提交至 Noosphere
    → 角色 SKILLS.md 添加知识引用

[4] 决策先例记录
    任务中做出重要决策
    → 记录到 ECHO.md
    → 供未来类似情境参考

[5] 成长报告
    每 Sprint 由 @Keeper 汇总角色成长数据
    → 更新角色绩效仪表盘的"成长"维度
```

### 19.4 成长上限与约束

| 约束 | 说明 |
|:---|:---|
| 基因上限 | 核心技能的熟练度上限由基因决定 (core_traits 不可变) |
| Entropy 影响 | mutation_potential 决定角色能偏离基因多远 |
| 信任圈限制 | 某些高级技能需要达到特定信任圈才能解锁 |
| 审批要求 | 技能等级达到 ★★★★★ 需要 @GM 确认 |

### 19.5 与 Noosphere 的关系

角色成长是 Noosphere 下行应用（知识赋予角色）和上行提炼（角色贡献知识）的微观实现。每个角色的成长过程就是 Noosphere 在个体层面的运作。

---

## 20. 角色间契约 (Inter-Role Contracts)

### 20.1 问题

角色之间的协作关系是隐式的——通过关系图谱知道"谁和谁有关系"，但不知道"这个关系的具体约定是什么"。

### 20.2 契约结构

```
Inter-Role Contract:
┌─────────────────────────────────────────────────┐
│  contract_id: string                            │
│  version: semver                                │
│  status: ACTIVE | SUSPENDED | TERMINATED        │
│                                                 │
│  parties:                                       │
│    provider: role_id (服务提供方)                 │
│    consumer: role_id (服务消费方)                 │
│                                                 │
│  terms:                                         │
│    service: string (提供什么服务)                 │
│    quality: string (质量标准)                     │
│    frequency: string (服务频率)                   │
│    sla: SLA 等级                                 │
│    escalation: string (问题升级路径)              │
│                                                 │
│  obligations:                                   │
│    provider_must: [strings]                     │
│    consumer_must: [strings]                     │
│                                                 │
│  metrics:                                       │
│    tracked: [metric_names]                      │
│    review_frequency: string                     │
│                                                 │
│  created_at: timestamp                          │
│  approved_by: role_id                           │
│  reviewed_at: timestamp                         │
└─────────────────────────────────────────────────┘
```

### 20.3 预定义契约

| 契约 | 提供方 | 消费方 | 服务 | SLA |
|:---|:---|:---|:---|:---|
| C-GOV-001 | @GM | 所有角色 | 规则守护 + 巡检 | SLA-STANDARD |
| C-GOV-002 | @Keeper | 所有角色 | 事件记录 + 归档 | SLA-STANDARD |
| C-GOV-003 | @Sage | Board | 综合决策建议 | SLA-URGENT |
| C-GOV-004 | @Devil | Board | 风险评估 | SLA-URGENT |
| C-GOV-005 | @Builder | Board | 可行性评估 | SLA-URGENT |
| C-STR-001 | @CTO | L4 Agents | 任务分配 + 技术指导 | SLA-STANDARD |
| C-STR-002 | @Avatar | @Prime | 日常代理 + 状态汇报 | SLA-URGENT |
| C-EXE-001 | L4 Agent | @CTO | 任务执行 + 反馈 | 按任务 SLA |

### 20.4 契约的生命周期

```
契约生命周期:

[1] 提案 — 一方提出契约草案
[2] 协商 — 双方协商条款
[3] 签署 — 双方确认，@Keeper 记录
[4] 执行 — 按契约条款运行
[5] 审查 — 定期审查契约执行情况
[6] 修订 — 根据审查结果调整条款
[7] 终止 — 契约到期或一方提出终止
```

### 20.5 文件位置

```
Systems/Contracts/
├── C-GOV-001.md
├── C-STR-001.md
└── INDEX.md
```

---

## 21. 实施路线图 (Implementation Roadmap)

### 21.1 分阶段实施

本 RFC 涉及 20 个模块，不可能一次性全部实施。建议分三个阶段：

#### Phase 1: 核心基础 (Phase 0-B 期间)

| 优先级 | 模块 | 章节 | 理由 |
|:---|:---|:---|:---|
| P0 | 任务对象模型 | §2 | 任务管理是一切协作的基础 |
| P0 | 角色注册表 | §3 | 角色管理的基础设施 |
| P0 | 任务钩子系统 | §7 | 标准化工作流程 |
| P1 | 角色关系图谱 | §1 | 协作的基础 |
| P1 | SLA 与截止期管理 | §16 | 任务时效性保障 |

#### Phase 2: 协作增强 (Phase 1 期间)

| 优先级 | 模块 | 章节 | 理由 |
|:---|:---|:---|:---|
| P1 | 角色个人空间 | §4 | 角色运行时数据存储 |
| P1 | 角色通信协议 | §8 | 协作的操作化 |
| P1 | 任务优先级与队列 | §9 | 多任务管理 |
| P2 | 工作流模板 | §6 | 流程标准化 |
| P2 | 角色委托与代理 | §10 | 容错机制 |
| P2 | 任务冲突检测 | §15 | 并发安全 |

#### Phase 3: 智能运营 (Phase 2+ 期间)

| 优先级 | 模块 | 章节 | 理由 |
|:---|:---|:---|:---|
| P2 | 技能注册与知识调用 | §5 | 知识可操作化 |
| P2 | 角色健康监控 | §11 | 持续运营保障 |
| P2 | 跨角色知识共享 | §12 | 知识流动 |
| P2 | 审计追踪 | §13 | 可追溯性 |
| P3 | 角色入职清单 | §14 | 新角色标准化 |
| P3 | 角色绩效仪表盘 | §17 | 运营可视化 |
| P3 | 紧急角色替换 | §18 | 高可用性 |
| P3 | 角色能力成长模型 | §19 | 长期演化 |
| P3 | 角色间契约 | §20 | 协作正式化 |

### 21.2 与现有任务的关系

| 现有任务 | 本 RFC 相关模块 | 集成方式 |
|:---|:---|:---|
| Task 0-A-6 (孵化董事会) | §3 角色注册表, §14 入职清单 | 孵化完成后注册 + 入职 |
| Task 0-A-7 (状态快照) | §17 绩效仪表盘 | 仪表盘作为状态快照的扩展 |
| Task 0-A-8 (创世验证) | §13 审计追踪 | 验证时使用审计链 |
| Phase 0-B (基础协议) | §2 任务模型, §7 钩子系统 | 协议实施时引入任务模型 |

---

## 22. 兼容性声明 (Compatibility Declaration)

### 22.1 与现有文档的兼容性

| 文档 | 兼容方式 |
|:---|:---|
| RFC Architecture v2 Genesis (v2.3) | 完全兼容 — 本 RFC 是运行时层面的扩展，不修改架构定义 |
| Soul Interface v1.0 | 扩展兼容 — 建议在 SI v1.1 中新增 delivers_to 和 notification_targets 字段 |
| Charter.md | 完全兼容 — 不涉及宪法变更 |
| Amendment 01-03 | 完全兼容 — 不涉及修正案变更 |
| DISPATCH.md | 演化兼容 — DISPATCH 的能力标签体系未来引用技能注册表 |
| global-todo.md | 演化兼容 — 逐步从扁平文件迁移到任务对象模型 |

### 22.2 对 Soul Interface 的建议修改

本 RFC 建议在 Soul Interface v1.1 中：

| 变更 | 类型 | 说明 |
|:---|:---|:---|
| [5] 新增 `delivers_to` 字段 | Minor | 引用关系图谱的 DELIVERS_TO 边 |
| [5] 新增 `notification_targets` 字段 | Minor | 引用关系图谱的 NOTIFIES 边 |
| [9] 新增 `delegation_chain` 字段 | Minor | 预设委托链 |
| 新增 [13] 个人空间 (Personal Space) 维度 | Minor | 引用角色个人空间路径 |

这些变更均为 Minor 级别（新增可选字段），不影响现有 PROFILE 的有效性。

---

## 23. 设计决策记录 (Design Decision Log)

| 决策 | 理由 | 替代方案 | 否决原因 |
|:---|:---|:---|:---|
| 任务作为独立文件而非数据库 | 文件系统是 SharedBrain 的唯一持久化层 | SQLite / JSON 数据库 | 增加技术复杂度，违反 Local First |
| 分三阶段实施 | 避免一次性引入过多复杂度 | 一次性全部实施 | 风险太高，违反"质量优于效率" |
| 角色个人空间放在 Roles/ 下 | 与 PROFILE 同目录，便于管理 | 放在 Memories/ 下 | 角色个人记忆与系统记忆混淆 |
| 钩子系统先以检查清单形式存在 | Pre-Genesis 阶段无自动化基础 | 立即实现自动化 | 过早优化 |
| 关系图谱由 @Keeper 维护 | @Keeper 负责记录和流程 | @GM 维护 | @GM 职责已经很重 |
| 技能注册表与 DISPATCH 能力标签并存 | 渐进式迁移，不破坏现有机制 | 立即替换 DISPATCH 标签 | 风险太高 |
| 契约系统放在最后阶段 | 需要其他基础设施先就位 | 提前实施 | 缺乏基础支撑 |
| 文件锁定用 Markdown 文件而非真正的锁 | 简单可行，符合文件系统范式 | 操作系统级文件锁 | 跨 Agent 不可靠 |

---

## 24. 开放问题 (Open Questions)

| # | 问题 | 影响范围 | 建议处理时机 |
|:---|:---|:---|:---|
| OQ-1 | 任务对象模型的 ID 生成策略？ | §2 | Phase 1 实施前确定 |
| OQ-2 | 角色个人空间的存储预算？ | §4 | Phase 2 实施前评估 |
| OQ-3 | 技能熟练度的量化公式？ | §5, §19 | Phase 3 实施前定义 |
| OQ-4 | 工作流模板是否需要版本化？ | §6 | Phase 2 实施时决定 |
| OQ-5 | 文件锁定的超时时间？ | §15 | Phase 2 实施时测试确定 |
| OQ-6 | 角色健康分的权重分配？ | §11 | Phase 3 实施前校准 |
| OQ-7 | 契约违约的自动检测机制？ | §20 | Phase 3+ |
| OQ-8 | 多 Hive 场景下的任务跨节点流转？ | §2 | Phase 3 (Hive) |

---

## 25. 附录

### 附录 A: 术语表

| 术语 | 定义 |
|:---|:---|
| 任务对象 (Task Object) | 任务的结构化表示，包含完整生命周期数据 |
| 角色注册表 (Role Registry) | 所有角色的集中管理数据库 ("户口簿") |
| 个人空间 (Personal Space) | 角色的私有数据存储区域 |
| 技能注册表 (Skill Registry) | 系统中所有技能及其持有者的注册表 |
| 工作流模板 (Workflow Template) | 标准化操作流程的可复用定义 |
| 任务钩子 (Task Hook) | 任务状态变更时自动触发的标准化动作 |
| 委托契约 (Delegation Contract) | 角色间临时权限转移的正式协议 |
| 角色间契约 (Inter-Role Contract) | 角色间协作关系的正式化约定 |
| 审计链 (Audit Chain) | 任务流转的完整可追溯记录 |
| 健康分 (Health Score) | 角色运行状态的综合评估指标 |

### 附录 B: 新增文件清单

| 文件路径 | 维护者 | 说明 |
|:---|:---|:---|
| `Systems/RoleRegistry.md` | @Keeper | 角色注册表 |
| `Systems/RoleRelationshipGraph.md` | @Keeper | 角色关系图谱 |
| `Systems/SkillRegistry.md` | @Keeper | 技能注册表 |
| `Systems/FileLocks.md` | 自动 | 文件锁定记录 |
| `Systems/Contracts/` | @Keeper | 角色间契约目录 |
| `Tasks/` | @Keeper | 任务文件目录 |
| `Workflows/` | @Keeper | 工作流模板目录 |
| `Roles/{RoleName}/MEMORY.md` | 角色自身 | 角色个人记忆 |
| `Roles/{RoleName}/SKILLS.md` | 角色自身 | 角色技能清单 |
| `Roles/{RoleName}/TASKS.md` | 自动 | 角色任务视图 |
| `Roles/{RoleName}/ECHO.md` | 角色自身 | 角色行为回声 |
| `Roles/{RoleName}/JOURNAL.md` | 角色自身 | 角色工作日志 |
| `Roles/{RoleName}/DASHBOARD.md` | @Keeper | 角色绩效仪表盘 |

### 附录 C: 对现有文件的修改建议

| 文件 | 修改内容 | 时机 |
|:---|:---|:---|
| `Standards/SoulInterface.md` | 新增 delivers_to, notification_targets, delegation_chain 字段；新增 [13] 个人空间维度 | SI v1.1 |
| `Roles/*/PROFILE.md` | 添加委托链声明 | Phase 2 |
| `DISPATCH.md` | 引用技能注册表替代独立能力标签 | Phase 3 |
| `global-todo.md` | 演化为只读仪表盘视图 | Phase 1 |
| `Memories/STATE/pre_genesis_state.md` | 引用角色注册表和任务索引 | Phase 1 |

---

*"骨骼给予形态，皮肤给予边界，血液给予生命。角色运行时基础设施，就是 SharedBrain 的血液循环系统。"*