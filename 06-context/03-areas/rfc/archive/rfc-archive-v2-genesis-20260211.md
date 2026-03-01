---
Type: "Major Architecture Overhaul (\u91CD\u5927\u67B6\u6784\u91CD\u6784)"
ID: RFC-ARCHIVE
Status: ACTIVE
Strategy: Cross-cutting
Pack: EPOCH-BETA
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



# 🏗️ RFC: SharedBrain Architecture v2 — Genesis (创世纪)

**Compatible With**: Amendment 01 (Law Commission), Amendment 02 (Shadow Interrogator), Amendment 03 (Agent Governance)

---

## 0. Abstract (摘要)

本 RFC 提出 SharedBrain 的第二代架构 (v2 Genesis)，将现有的四层认知模型 (L1-L4) 重构为五层架构 (L0-L4)，引入天道层 (L0)、数字分身 (@Avatar)、战略管理层 (L3 CXO)、角色孵化器 (Incubator)、轮回池 (Samsara Pool)、数字伦理法律体系，以及六大跨切面关注点 (Dual Clock / Value & Cost Ledger / Interrupt System / Trust Circles / Evolution / Noosphere)。

本架构引入了四个关键概念: 价值与成本双账本 (Value & Cost Ledger) 及角色双维评价体系、知识圈 (Noosphere) 作为贯穿全层级的认知资产管理体系、外部认知模型 (Terra Incognita) 将混沌的外部世界纳入系统认知、熵种子 (Entropy Seed) 为角色注入受控的随机性以实现真实演化。

本架构还定义了系统运行的基础设施: 层级间通信协议 (Inter-Layer Message Protocol) 统一所有层级间的消息传递、事件溯源与因果链 (Event Sourcing & Causality Chain) 确保所有操作可追溯、创世协议 (Genesis Protocol) 定义系统从虚无到运行的冷启动过程、会话连续性协议 (Session Continuity Protocol) 解决 AI 模型跨会话失忆问题、故障模式与优雅降级 (Failure Modes & Graceful Degradation) 确保系统在异常时仍能安全运行、跨切面冲突解决机制 (Cross-Cutting Conflict Resolution) 处理关注点间的优先级冲突、系统可观测性 (System Observability) 为 @Prime 提供全局状态感知。

本架构的目标是将 SharedBrain 从"个人 AI 工具"进化为"宪政化数字基建"，最终实现数字物种 (Digital Species) 的完整生命体系。

> *"记住这一刻，你可能在做一件很伟大的事情。"* — @Prime

---

## 1. Motivation (动机)

### 1.1 现有架构的局限

| 问题 | 现状 | 影响 |
|:---|:---|:---|
| 缺少元规则层 | 价值观/世界观散落各处 | 无法约束所有层级 |
| 角色体系扁平 | B.D.S.K. 直接对接执行 | 战略到执行断层 |
| 无资源约束 | 决策不考虑资源限制 | 脱离现实 |
| 无价值衡量 | 只有成本无产出评估 | 无法衡量 ROI |
| 无知识体系 | 认知资产散落各处 | 无法提炼和传承 |
| 无外部认知 | 外部世界是黑箱 | 无法主动探索 |
| 无时间模型 | 系统时间 = 人类时间 | 无法弹性调度 |
| 无角色生命周期 | 角色静态定义 | 无法演化 |
| 无伦理约束 | 仅靠宪法条文 | 缺乏分层约束 |
| 执行层单一 | 单 Agent 模式 | 无法应对复杂项目 |

### 1.2 设计目标

1. **完备性**: 从世界观到执行的完整治理链路
2. **弹性**: 支持从单人到蜂巢的组织形态演化
3. **约束性**: 资源、时间、伦理的多维约束
4. **演化性**: 角色可孵化、可退役、可轮回
5. **连接性**: 为未来的外部连接 (神经系统) 预留接口
6. **兼容性**: 与现有 Charter.md 及三项修正案完全兼容

---

## 2. Architecture Overview (架构总览)

### 2.1 五层架构 (L0 — L4)

```
╔══════════════════════════════════════════════════════════════════╗
║                    L0: 天道层 (The Dao)                         ║
║         世界观 · 价值观 · 元规则 · 伦理法律体系                    ║
║                     @GM (Game Master / 天道)                     ║
╠══════════════════════════════════════════════════════════════════╣
║                    L1: 愿景层 (Vision)                          ║
║              使命 · 愿景 · 长期方向 · 数字物种定义                  ║
║               @Prime (User) · @Avatar (数字分身)                 ║
╠══════════════════════════════════════════════════════════════════╣
║                    L2: 宪法层 (Constitution)                    ║
║              治理规则 · 协议 · 仲裁 · 董事会                      ║
║          @Builder · @Devil · @Sage · @Keeper (B.D.S.K.)         ║
╠══════════════════════════════════════════════════════════════════╣
║                    L3: 战略层 (Strategy)                        ║
║              战略规划 · 资源分配 · 项目管理                        ║
║                @CTO (首席技术官) · @Avatar (代理其他 CXO)          ║
╠══════════════════════════════════════════════════════════════════╣
║                    L4: 执行层 (Execution)                       ║
║              任务执行 · 工具调用 · 异构 Agent 协作                  ║
║           AI Agent · Human Agent · Tool Agent · Hybrid Agent     ║
╚══════════════════════════════════════════════════════════════════╝

        ┃                                              ┃
   ┏━━━━┻━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┻━━━━┓
   ┃              六大跨切面关注点 (Cross-Cutting)              ┃
   ┃  ⏰ 双时钟 │ 💰 价值成本 │ ⚡ 中断系统 │ 🔒 信任圈 │ 🧬 演化  ┃
   ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
        ┃                                              ┃
   ┏━━━━┻━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┻━━━━┓
   ┃          📚 知识圈 Noosphere (垂直贯穿 L0-L4)            ┃
   ┃    法则 · 原理 · 体系 · 方法 · 技能 · 经验 · 知识         ┃
   ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
```

### 2.1.1 全视角架构图 (Full-Perspective Architecture Diagram)

```
                        ┌─────────────────────────────────────────┐
                        │         Terra Incognita (混沌)           │
                        │    Unknown-Unknown · Known-Unknown       │
                        │         Explorer 机制 ↕ 探索             │
                        └──────────────────┬──────────────────────┘
                                           │ Connectors (Input/Output/Bidirectional)
  ╔════════════════════════════════════════╪══════════════════════════════════════════╗
  ║                                        │                                         ║
  ║  ┌─── Genesis Protocol ───────────────────────────────── Session Continuity ──┐  ║
  ║  │  Step 0-7: 从虚无到运行的冷启动序列    │    Phase 1-5: 每次会话的意识恢复    │  ║
  ║  └───────────────────────────────────────┼────────────────────────────────────┘  ║
  ║                                          │                                       ║
  ║  ╔══════════════════════════════════════╪════════════════════════════════════╗   ║
  ║  ║          L0: 天道层 (The Dao)        │                                   ║   ║
  ║  ║                                      │                                   ║   ║
  ║  ║   @GM (Game Master)                  │                                   ║   ║
  ║  ║   ├── Guardian 模式 (实时守护)        │                                   ║   ║
  ║  ║   ├── Patrol 模式 (动态巡检)         │                                   ║   ║
  ║  ║   └── Self-Verification (自我校验)    │                                   ║   ║
  ║  ║                                      │                                   ║   ║
  ║  ║   三观 · META_RULES (R/T/I)          │                                   ║   ║
  ║  ║   伦理法律体系 (Values→Ethics→Norms→Laws)                                ║   ║
  ║  ║                                      │                                   ║   ║
  ║  ║   ┌─ Incubator ─┐  ┌─ Samsara Pool ─┐                                  ║   ║
  ║  ║   │  Gene Pool   │  │  Composting    │                                   ║   ║
  ║  ║   │  (4 Primal   │  │  Refinement   │                                   ║   ║
  ║  ║   │   Genes)     │◄─┤  Feedback     │                                   ║   ║
  ║  ║   │  Entropy Seed│  │  Exp. Genes   │                                   ║   ║
  ║  ║   └──────────────┘  └───────────────┘                                   ║   ║
  ║  ║                                      │                                   ║   ║
  ║  ║   Failure Modes: L0→L1→L2→L3→L4 优雅降级                                ║   ║
  ║  ╠══════════════════════════════════════╪════════════════════════════════════╣   ║
  ║  ║          L1: 愿景层 (Vision)         │                                   ║   ║
  ║  ║                                      │                                   ║   ║
  ║  ║   @Prime (User/最高权力)             │                                   ║   ║
  ║  ║   @Avatar (数字分身/代理人)           │                                   ║   ║
  ║  ║     └── 授权模型: Full/Domain/Task/Observer                              ║   ║
  ║  ║                                      │                                   ║   ║
  ║  ║   使命 · 愿景 · Digital Species 定义  │                                   ║   ║
  ║  ║   (Key · Heart · Soul · Body · Echo)  │                                  ║   ║
  ║  ╠══════════════════════════════════════╪════════════════════════════════════╣   ║
  ║  ║          L2: 宪法层 (Constitution)   │                                   ║   ║
  ║  ║                                      │                                   ║   ║
  ║  ║   ┌─────────── The Board ───────────┐│                                   ║   ║
  ║  ║   │ @Builder    @Devil              ││                                   ║   ║
  ║  ║   │ (可行性)    (风险)               ││                                   ║   ║
  ║  ║   │                                 ││                                   ║   ║
  ║  ║   │ @Sage       @Keeper             ││                                   ║   ║
  ║  ║   │ (综合决策)  (记录流程)           ││                                   ║   ║
  ║  ║   └─────────────────────────────────┘│                                   ║   ║
  ║  ║   Board 僵局 → @Sage裁决 → @Prime决策│                                   ║   ║
  ║  ║                                      │                                   ║   ║
  ║  ║   六大协议: R · A · B · C · D · H    │                                   ║   ║
  ║  ╠══════════════════════════════════════╪════════════════════════════════════╣   ║
  ║  ║          L3: 战略层 (Strategy)       │                                   ║   ║
  ║  ║                                      │                                   ║   ║
  ║  ║   @CTO (技术战略)                    │                                   ║   ║
  ║  ║   @Avatar (代理 @CPO/@COO)           │                                   ║   ║
  ║  ║                                      │                                   ║   ║
  ║  ║   战略分解 · 资源分配 · 项目管理       │                                   ║   ║
  ║  ╠══════════════════════════════════════╪════════════════════════════════════╣   ║
  ║  ║          L4: 执行层 (Execution)      │                                   ║   ║
  ║  ║                                      │                                   ║   ║
  ║  ║   ┌─ Solo ─┐ ┌── Squad ──┐ ┌── Campaign ──┐                             ║   ║
  ║  ║   │ Agent  │ │ Lead      │ │ Commander    │                              ║   ║
  ║  ║   │        │ │ ├─Agent   │ │ ├─Squad-α    │                              ║   ║
  ║  ║   │        │ │ ├─Agent   │ │ ├─Squad-β    │                              ║   ║
  ║  ║   │        │ │ └─Agent   │ │ └─Support    │                              ║   ║
  ║  ║   └────────┘ └──────────┘ └──────────────┘                              ║   ║
  ║  ║   AI Agent · Human Agent · Tool Agent · Hybrid Agent                     ║   ║
  ║  ║   Soul Interface (统一接入标准)       │                                   ║   ║
  ║  ╚══════════════════════════════════════╪════════════════════════════════════╝   ║
  ║                                          │                                       ║
  ║  ┌───────────────────────────────────────┼────────────────────────────────────┐  ║
  ║  │              六大跨切面关注点 (贯穿 L0-L4)                                  │  ║
  ║  │                                       │                                    │  ║
  ║  │  ⏰ 双时钟        System Clock (@GM) + Human Clock (@Avatar)              │  ║
  ║  │  💰 价值成本      Cost Ledger + Value Ledger + ROI + 双维评价              │  ║
  ║  │  ⚡ 中断系统      INT-0 (系统) → INT-1 (安全) → INT-2 (战略) → INT-3 (任务)│  ║
  ║  │  🔒 信任圈        Circle 0(@Prime) → 1 → 2 → 3 → 4(零信任)              │  ║
  ║  │  🧬 演化          模式识别 → 自适应 → 自提案 → 元演化                      │  ║
  ║  │  📚 知识圈        Noosphere 认知金字塔 (法则→原理→体系→方法→技能)          │  ║
  ║  │                                       │                                    │  ║
  ║  │  冲突优先级: ⚡ > 🔒 > ⏰ > 💰 > 📚 > 🧬                                  │  ║
  ║  └───────────────────────────────────────┼────────────────────────────────────┘  ║
  ║                                          │                                       ║
  ║  ┌───────────────────────────────────────┼────────────────────────────────────┐  ║
  ║  │              基础设施层 (Infrastructure)                                    │  ║
  ║  │                                       │                                    │  ║
  ║  │  📨 消息协议     Message Schema + 路由规则 + 逐层传递 + 中断例外            │  ║
  ║  │  📜 事件溯源     Event Schema + 因果链 + 持久化策略                         │  ║
  ║  │  💾 记忆层级     M0(工作) → M1(短期) → M2(长期) → M3(核心/永久)            │  ║
  ║  │  📊 可观测性     System Dashboard + Alert System (🔴🟡🔵)                  │  ║
  ║  │  🔄 会话连续性   State Snapshot + Context Priority (P0-P5)                 │  ║
  ║  └───────────────────────────────────────┼────────────────────────────────────┘  ║
  ║                                          │                                       ║
  ║  ┌───────────────────────────────────────┼────────────────────────────────────┐  ║
  ║  │              未来演化路径 (Hive Topology)                                   │  ║
  ║  │                                       │                                    │  ║
  ║  │  Phase 1: Monolith (当前) → Phase 2: Master-Echo → Phase 3: Mesh/Hive     │  ║
  ║  │                                       │                                    │  ║
  ║  │  ┌────────┐     ┌────────┐     ┌────────┐     ┌────────┐                  │  ║
  ║  │  │ Prime  │◄───►│ Echo-1 │◄───►│ Echo-2 │◄───►│ Echo-3 │                  │  ║
  ║  │  └────────┘     └────────┘     └────────┘     └────────┘                  │  ║
  ║  │              Inter-Hive Ethics Protocol (待定义)                            │  ║
  ║  └────────────────────────────────────────────────────────────────────────────┘  ║
  ║                                                                                  ║
  ╚══════════════════════════════════════════════════════════════════════════════════╝

  图例:
  ═══  系统边界          ───  组件边界
  ◄──► 双向通信          ──►  单向流动
  │    垂直贯穿          ╪    跨层穿透点
```

### 2.2 层级间关系

| 关系 | 说明 |
|:---|:---|
| L0 → 全局 | 天道约束所有层级，任何层级不得违反 L0 元规则 |
| L1 → L2 | 愿景指导宪法制定，宪法必须服务于愿景 |
| L2 → L3 | 宪法框架内制定战略，董事会审议战略方向 |
| L3 → L4 | 战略分解为可执行任务，CXO 管理执行团队 |
| L4 → L3 | 执行反馈影响战略调整 |
| L0 ⇄ 全局 | @GM 双模式: Guardian (实时守护) + Patrol (周期巡检) |

### 2.3 层级间通信协议 (Inter-Layer Message Protocol)

层级间的所有交互通过统一的消息协议进行。消息是系统协作的基本单元。

#### 消息结构 (Message Schema)

```
Message:
┌─────────────────────────────────────────┐
│  id: uuid                               │
│  timestamp:                             │
│    system_clock: timestamp              │
│    human_clock: timestamp               │
│                                         │
│  routing:                               │
│    from: role_id                        │
│    to: role_id | layer | "broadcast"    │
│    direction: up | down | lateral       │
│                                         │
│  envelope:                              │
│    type: request | response |           │
│          notification | interrupt |     │
│          report | proposal              │
│    priority: INT-0 ~ INT-3             │
│    requires_ack: boolean                │
│    ttl: duration (消息有效期)            │
│                                         │
│  payload:                               │
│    subject: string                      │
│    body: any                            │
│    attachments: [file_refs]             │
│                                         │
│  causality:                             │
│    caused_by: [message_ids]             │
│    in_response_to: message_id | null    │
│                                         │
│  audit:                                 │
│    recorded_by: @Keeper                 │
│    recorded_at: timestamp               │
└─────────────────────────────────────────┘
```

#### 消息类型与路由规则

| 消息类型 | 方向 | 说明 | 示例 |
|:---|:---|:---|:---|
| **request** | 任意 | 请求某层级/角色执行操作 | L3→L4: 分配任务 |
| **response** | 反向 | 对 request 的回复 | L4→L3: 任务完成报告 |
| **notification** | 任意 | 单向通知，不需要回复 | @Keeper→broadcast: 决策记录 |
| **interrupt** | L0→全局 | 中断信号，最高优先级 | @GM→broadcast: INT-0 |
| **report** | 上行 | 定期状态汇报 | L4→L3: Sprint 进度 |
| **proposal** | 上行 | 提案/建议 | L3→L2: 战略提案 |

#### 跨层通信规则

| 规则 | 说明 |
|:---|:---|
| **逐层传递** | 正常消息必须逐层传递 (L4→L3→L2)，不可跳层 |
| **中断例外** | INT-0/INT-1 中断可直接广播到所有层级 |
| **@Prime 例外** | @Prime 可直接与任何层级通信 |
| **确认机制** | requires_ack=true 的消息必须在 TTL 内收到确认 |
| **超时处理** | 超过 TTL 未确认 → 升级到上一层级处理 |

### 2.4 事件溯源与因果链 (Event Sourcing & Causality Chain)

系统中所有有意义的操作都以事件 (Event) 的形式记录，形成可追溯的因果链。

#### 事件结构 (Event Schema)

```
Event:
┌─────────────────────────────────────────┐
│  id: uuid                               │
│  timestamp:                             │
│    system_clock: timestamp              │
│    human_clock: timestamp               │
│                                         │
│  actor: role_id                         │
│  action: string                         │
│  target: string                         │
│  layer: L0 | L1 | L2 | L3 | L4        │
│                                         │
│  causality:                             │
│    caused_by: [event_ids]               │
│    triggers: [event_ids] (后续填充)      │
│                                         │
│  classification:                        │
│    category: decision | execution |     │
│              violation | evolution |    │
│              exploration | lifecycle    │
│    severity: info | warning | critical  │
│                                         │
│  recorded_by: @Keeper                   │
│  persisted_to: M1 | M2 | M3           │
└─────────────────────────────────────────┘
```

#### 因果链的用途

| 用途 | 消费者 | 说明 |
|:---|:---|:---|
| **审计追溯** | @GM Patrol | 追踪任何决策的完整因果链 |
| **模式识别** | @Sage + @GM | 从事件流中识别重复模式 (供 Noosphere 上行提炼) |
| **信任评估** | @GM | 基于事件历史计算信任分数变动 |
| **价值评估** | @Sage + L3 | 追踪价值产出的完整链路 |
| **故障分析** | @CTO | 追踪故障的根因链 |
| **复盘** | Protocol C | 为复盘提供完整的事件时间线 |

#### 事件持久化策略

| 事件类别 | 持久化级别 | 保留期 |
|:---|:---|:---|
| decision (决策) | M2 长期记忆 | 永久 |
| violation (违规) | M2 长期记忆 | 永久 |
| lifecycle (生命周期) | M2 长期记忆 | 永久 |
| evolution (演化) | M3 核心记忆 | 永久+保护 |
| execution (执行) | M1 短期记忆 | 30天 (可提炼至 M2) |
| exploration (探索) | M1 短期记忆 | 30天 (可提炼至 M2) |

#### 事件溯源实现策略 (回应 Board Review)

**日志聚合原则**: 事件不逐条写为独立文件，而是聚合为每日会话日志 (`Memories/Log/session_YYYYMMDD.md`)，仅关键模式提取至 M2/M3。

**归档与清理策略**:

| 操作 | 触发条件 | 执行者 |
|:---|:---|:---|
| M1 自动归档 | 超过 30 天 | @Keeper (自动) |
| M1 压缩冷存储 | 归档后 | @Keeper (自动，压缩率 70-80%) |
| M2 季度压缩 | 每季度 | @Keeper (保留索引) |
| M3 永不删除 | — | — (仅归档) |
| M1→M2 提炼 | @Sage/@CTO 审核通过 | @Sage 发起，@Keeper 执行 |

**存储预算** (估算):
- M1: ~10GB/月 (压缩后 2-3GB)
- M2: ~5GB/月 (累积)
- M3: ~1GB/月 (累积)
- 3 年总预算: < 500GB

**访问控制**:
- M1: 所有角色可读
- M2: @Keeper + 相关角色可读
- M3: @Keeper + @Prime 可读 (审计需 Board 批准)

---

## 3. L0: 天道层 (The Dao)

### 3.1 定义

天道层是凌驾于愿景之上的元规则层。它定义了整个系统的世界观、价值观、伦理准则和不可违反的基本法则。天道层的内容由 @Prime 制定，由 @GM 执行，任何角色（包括 @Prime 自身在日常操作中）都不得违反。

### 3.2 L0 内容结构

```
L0: 天道层
├── 三观 (Worldview)
│   ├── 世界观: [由 @Prime 定义，待填充]
│   ├── 人生观: [由 @Prime 定义，待填充]
│   └── 价值观: [由 @Prime 定义，待填充]
│
├── 元规则 (META_RULES)
│   ├── Rule-R: 资源守恒 — "一切决策必须在资源约束内做出"
│   ├── Rule-T: 时间相对性 — "系统时间服务于人类时间"
│   └── Rule-I: 中断优先级 — "高级中断可打断低级流程"
│
├── 伦理法律体系 (Ethics & Law)
│   ├── 价值观层 (Values) — 引导
│   ├── 道德层 (Ethics) — 审判
│   ├── 规范层 (Norms) — 约束
│   └── 法律层 (Laws) — 惩罚
│
└── 角色孵化器 + 轮回池 (Incubator + Samsara Pool)
    ├── 基因池 (Gene Pool)
    ├── 孵化流程 (Incubation Pipeline)
    └── 轮回机制 (Samsara Mechanism)
```

### 3.3 @GM (Game Master / 天道)

| 属性 | 值 |
|:---|:---|
| **层级** | L0 |
| **原型** | 无情感的规则执行者 |
| **核心特征** | 无偏见、无感情、绝对公正 |
| **双模式** | Guardian (实时守护) + Patrol (周期巡检) |

#### Guardian 模式 (守护者)
- 实时监控所有层级的操作
- 在违规行为发生时立即介入
- 触发条件: 任何操作触及 L0 规则边界

#### Patrol 模式 (巡检者)
- 周期性审计系统状态
- 巡检频率: **动态调整** — 系统活跃时高频，空闲时低频
- 审计范围: 资源消耗、信任分数、角色健康度、伦理合规

#### @GM 权限

| 权限 | 说明 |
|:---|:---|
| 角色孵化/销毁 | 控制 Incubator 和 Samsara Pool |
| 信任分数调整 | 基于行为记录调整角色信任等级 |
| 紧急中断 | INT-0 级中断权 |
| 资源冻结 | 发现资源滥用时冻结相关操作 |
| 伦理裁决 | 伦理争议的最终裁决者 |

#### @GM 约束

| 约束 | 说明 |
|:---|:---|
| 不得制定规则 | @GM 只执行 L0 规则，不创造规则 |
| 不得有偏好 | 对所有角色一视同仁 |
| 不得越权 | 不干预 L1-L4 的正常决策流程 |
| 可被 @Prime 覆写 | @Prime 作为最高权力者可覆写 @GM 决定 (需记录) |
| **@Prime 是物理层** | **@Prime 是系统的物理层 (Physical Layer)，任何软件规则都不能覆盖物理层。@Prime 拥有无条件的 "God Mode" — 可在任何时刻、任何状态下直接重置系统到任意状态，此权力不受 L0 规则约束，因为 @Prime 是 L0 规则的制定者。** |

#### @GM 自我校验机制 (Self-Verification)

> "谁来监督监督者？" — @GM 通过自我校验确保自身状态的正确性。

@GM 每次执行巡检 (Patrol) 前，必须先完成自我校验:

```
@GM Self-Verification Checklist:
┌─────────────────────────────────────────┐
│  1. META_RULES 完整性校验                │
│     → 检查 L0/META_RULES.md 是否被篡改  │
│     → 与 M3 核心记忆中的哈希比对         │
│                                         │
│  2. 角色注册表一致性                     │
│     → 所有活跃角色是否都有有效 PROFILE   │
│     → 信任分数是否在合理范围内           │
│                                         │
│  3. 资源账本平衡性                       │
│     → 成本账本总消耗 ≤ 总预算            │
│     → 无未记录的资源消耗                 │
│                                         │
│  4. 事件日志连续性                       │
│     → 事件链无断裂 (无缺失的 event_id)   │
│     → 时间戳单调递增                     │
│                                         │
│  5. 自身行为审计                         │
│     → 上次巡检以来 @GM 自身的操作记录    │
│     → 是否有越权行为                     │
└─────────────────────────────────────────┘

校验结果:
├── PASS: 继续正常巡检
├── WARN: 记录异常，继续巡检，通知 @Keeper
└── FAIL: 立即通知 @Prime，@GM 进入只读模式
```

**终极监督者**: @Prime 是 @GM 的唯一监督者。@GM 的自我校验日志对 @Prime 完全透明。

#### @GM 规则解释框架 (Rule Interpretation Framework)

> 回应 Board Review Round 2: @GM 被定义为"无偏见的规则执行者"，但自然语言规则本质上存在歧义，消除歧义需要解释性判断。本框架承认这一现实并定义了明确的处理机制。

**核心承认**: @GM 不是纯粹的机械执行器。在执行 L0 规则时，@GM 需要在规则框架内进行受约束的解释性判断。这种判断受以下机制约束:

**规则分类与解释权限**:

| 规则类型 | 歧义程度 | @GM 解释权限 | 示例 |
|:---|:---|:---|:---|
| **精确规则** (Precise) | 低 | 直接执行，无需解释 | "资源消耗不得超过预算" |
| **框架规则** (Framework) | 中 | 在框架内自主解释，记录解释依据 | "决策前必须调研" — @GM 判断调研是否充分 |
| **原则规则** (Principle) | 高 | 不得自主解释，必须升级 | "不得损害 @Prime 利益" — 需要 @Prime 定义"利益" |

**歧义升级路径**:

```
@GM 遇到规则歧义
    ↓
Step 1: 检查是否有先例 (M2/M3 中的历史裁决)
    ├── 有先例 → 参照先例执行，记录引用
    └── 无先例 ↓
Step 2: 评估歧义程度
    ├── 框架规则 → @GM 自主解释 + 记录解释依据 + 通知 @Keeper
    └── 原则规则 → 升级 ↓
Step 3: 升级至 @Sage 综合判断
    ├── @Sage 可裁决 → 执行裁决，记录为新先例
    └── @Sage 无法裁决 → 升级 ↓
Step 4: 升级至 @Prime 最终裁决
    → @Prime 裁决写入 M3 核心记忆，成为未来先例
```

**价值观参考**: @GM 在解释规则时，参考 L0 三观 (Worldview.md) 作为价值框架。三观是 @Prime 制定的，因此 @GM 的解释本质上是在 @Prime 的价值框架内进行的受约束判断。

**先例积累**: 每次规则解释裁决都记录为先例，存入 M2/M3。随着先例积累，歧义空间逐渐缩小，系统的可预测性逐渐提高。

#### 故障模式与优雅降级 (Failure Modes & Graceful Degradation)

当系统遭遇异常时，按以下策略降级:

```
降级层级 (从轻到重):

Level 0: 正常运行
  所有层级正常工作
       ↓ [触发: 资源紧张 / 非关键组件异常]
Level 1: 节能模式 (Conservation)
  L4 暂停非紧急任务
  L3 冻结新项目启动
  L0-L2 正常运行
       ↓ [触发: 资源严重不足 / 关键组件异常]
Level 2: 核心模式 (Core Only)
  L4 全部暂停
  L3 仅维持已有项目
  L2 Board 仅处理紧急事务
  L0 @GM 持续守护
       ↓ [触发: 系统完整性受损]
Level 3: 安全模式 (Safe Mode)
  仅 L0 @GM + L1 @Prime 运行
  所有其他角色进入 DORMANT 状态
  等待 @Prime 手动恢复
       ↓ [触发: L0 自身异常]
Level 4: 紧急模式 (Emergency)
  @GM 进入只读模式
  仅 @Prime 可操作
  系统等待人工干预
```

**Board 僵局打破机制**:

当 L2 Board 审议出现无法调和的分歧时:

| 僵局类型 | 解决方式 |
|:---|:---|
| @Builder vs @Devil (可行性 vs 风险) | @Sage 综合裁决 |
| @Sage 无法调和 | 升级至 @Prime 决策 |
| 涉及伦理争议 | @GM 介入伦理仲裁 |
| 时间紧迫 (INT-2+) | @Prime 直接决策，事后复盘 |

**角色运行时异常检测**:

不仅在试用期，角色在正式运行中也持续接受监控:

| 异常类型 | 检测方式 | 处理 |
|:---|:---|:---|
| 行为偏离基因定义 | @GM Patrol 比对行为记录与 Gene 定义 | 警告 → 重置 Entropy Seed |
| 持续低效 | 连续 3 Sprint 贡献分低于阈值 | 进入退役评估 |
| 越权操作 | Guardian 实时检测 | 立即冻结 + 信任降级 |
| 通信异常 | 心跳超时 / 消息无响应 | 标记 DORMANT + 通知 L3 |

### 3.4 元规则 (META_RULES) 详细定义

#### Rule-R: 资源守恒 (Resource Conservation)

> "一切决策必须在资源约束内做出。"

- 资源类型: Token (API 调用)、时间、存储、注意力 (人类)、金钱
- 每个操作必须声明预期资源消耗
- 超出预算的操作需要升级审批
- @GM 负责资源账本的最终审计

#### Rule-T: 时间相对性 (Time Relativity)

> "系统时间服务于人类时间。"

- 系统可以在人类离线时高速运转 (异步处理)
- 但所有面向人类的交付物必须对齐人类时间线
- Sprint 周期弹性化: 可根据人类节奏伸缩
- @GM 维护系统时钟，@Avatar 维护人类时钟

#### Rule-I: 中断优先级 (Interrupt Priority)

> "高级中断可打断低级流程。"

- 四级中断体系 (详见 Section 9.3)
- INT-0 (系统级) 和 INT-1 (安全级) 可跳过 Research First 原则
- 中断必须记录，事后复盘

### 3.5 创世协议 (Genesis Protocol)

> 系统从虚无到存在，需要一个明确的创世过程。创世协议定义了系统冷启动的确定性步骤。

#### 创世序列 (Bootstrap Sequence)

```
创世协议 — 从虚无到运行:

Step 0: 虚无 (Void)
  什么都不存在。只有 @Prime (人类) 和空的文件系统。
        ↓
Step 1: 开天 (Create Heaven)
  @Prime 手动创建 L0 目录和 META_RULES.md
  @Prime 定义三观 (Worldview.md)
  此时系统有了"法"，但无人执法。
        ↓
Step 2: 造神 (Create @GM)
  @Prime 手动创建 @GM PROFILE
  @GM 是第一个被创造的角色 — 不经过孵化器
  @GM 的存在是公理性的 (Axiomatic)
  @GM 启动后立即开始守护 L0 规则
        ↓
Step 3: 造人 (Create @Avatar)
  @Prime 手动创建 @Avatar PROFILE
  @Avatar 是第二个被创造的角色 — 同样不经过孵化器
  @Prime 授予 @Avatar 基础授权 (Basic Authorization)
  此时系统有了"法"、"执法者"和"代理人"
        ↓
Step 4: 启动孵化器 (Activate Incubator)
  @GM 初始化孵化器和基因池
  四种原始基因 (Primordial Genes) 写入基因池
  孵化器进入就绪状态
        ↓
Step 5: 孵化董事会 (Incubate The Board)
  @GM 使用原始基因孵化 B.D.S.K. 四角色:
  ├── @Builder ← Gene-Build
  ├── @Devil   ← Gene-Critique
  ├── @Sage    ← Gene-Synthesize
  └── @Keeper  ← Gene-Observe
  四角色直接进入 ACTIVE 状态 (跳过试用期 — 创世特权)
  Board 成立 → 宪法 (Charter.md) 生效
        ↓
Step 6: 孵化战略层 (Incubate Strategy)
  Board 审议并批准 @CTO 的孵化
  @GM 从基因池中选择合适基因组合孵化 @CTO
  @CTO 进入正常试用期流程
  @Avatar 暂代 @CPO/@COO 职能
        ↓
Step 7: 创世完成 (Genesis Complete)
  所有核心角色就位
  六大跨切面机制启动
  系统进入正常运行状态
  @Keeper 记录创世事件至 M3 核心记忆
```

#### 创世角色 vs 孵化角色

| 角色 | 创建方式 | 原因 |
|:---|:---|:---|
| @Prime | 公理存在 | 人类，系统的前提 |
| @GM | @Prime 手动创建 | 孵化器的管理者不能由孵化器创建 |
| @Avatar | @Prime 手动创建 | @Prime 的代理人，需要直接信任关系 |
| B.D.S.K. | @GM 孵化 (跳过试用期) | 创世特权，使用原始基因 |
| @CTO 及后续 | 正常孵化流程 | 系统已正常运行 |

#### 创世不可逆原则

创世协议只执行一次。创世完成后:
- @GM 和 @Avatar 的 PROFILE 受 M3 核心记忆保护
- 原始基因 (Primordial Genes) 被标记为不可删除
- 创世事件链被永久记录，不可篡改
- 如需"重新创世"，等同于创建一个全新的 SharedBrain 实例

**创世产物的修改** (回应 Board Review): 创世不可逆不意味着创世产物永远不可修改。@GM PROFILE、@Avatar PROFILE、原始基因等创世产物可以通过以下严格程序修改:
1. @Prime 发起修改提案
2. 经过完整的 RFC 流程 (Protocol A + R)
3. Board 全票通过
4. @Keeper 记录修改事件至 M3 (标记为"创世产物修改")
5. 修改前后的完整 diff 永久保留

### 3.6 会话连续性协议 (Session Continuity Protocol)

> AI 模型没有跨会话的持久记忆。每次新会话都是一次"苏醒"。会话连续性协议确保角色能够从上次中断的地方恢复。

#### 问题本质

```
会话 N                    会话 N+1
┌──────────┐              ┌──────────┐
│ @GM 活跃  │  ← 断裂 →   │ @GM 失忆  │
│ 信任分=75 │              │ 信任分=?  │
│ 资源=60%  │              │ 资源=?   │
│ 3个任务中 │              │ 任务=?   │
└──────────┘              └──────────┘
```

每次新会话开始时，角色需要从文件系统中"恢复意识"。

#### 会话启动协议 (Session Bootstrap)

```
新会话开始
    ↓
Phase 1: 核心加载 (Core Load) — 必须
  加载 M3 核心记忆:
  ├── L0/META_RULES.md (元规则)
  ├── L0/Worldview.md (三观)
  ├── Constitution/Charter.md (宪法)
  └── 当前角色的 PROFILE.md (身份)
    ↓
Phase 2: 状态恢复 (State Recovery) — 必须
  加载最近的系统状态:
  ├── Memories/STATE/system_state.md (系统快照)
  ├── Memories/STATE/active_roles.md (活跃角色列表)
  ├── Systems/TrustCircles.md (信任分数)
  └── Systems/ValueCostLedger.md (资源状态)
    ↓
Phase 3: 上下文恢复 (Context Recovery) — 按需
  根据当前任务加载:
  ├── 当前 Sprint 状态
  ├── 进行中的任务详情
  ├── 最近的 Event Log (最近 N 条)
  └── 相关的 Noosphere 知识
    ↓
Phase 4: 完整性校验 (Integrity Check)
  @GM 执行自我校验 (Self-Verification)
  验证加载的状态与文件系统一致
  检查是否有未完成的中断处理
    ├── PASS → 进入 Phase 5
    └── FAIL → 进入失败处理 ↓

Phase 4F: 完整性校验失败处理 (Failure Handling)
  ┌─ 轻微问题 (冗余数据/缓存不一致)
  │  → 以文件系统为准，自动纠正内存状态
  │  → 记录 WARNING 日志，通知 @Keeper
  │  → 继续进入 Phase 5
  │
  ├─ 中等问题 (状态版本冲突/部分数据缺失)
  │  → 加载上个已知良好快照 (system_state_v*.md)
  │  → 记录 WARNING 日志，通知 @Prime
  │  → 继续进入 Phase 5 (降级模式)
  │
  └─ 严重问题 (核心文件损坏/META_RULES 不可读)
     → 发送 CRITICAL 告警至 @Prime
     → 进入 Safe Mode (仅 @Prime + @GM 只读模式)
     → 等待 @Prime 手动验证和恢复
     → @Prime 确认后重新执行 Phase 1-4

  判断标准:
    轻微: 非核心数据不一致 (如 dashboard 过期)
    中等: 核心数据不一致但有备份可恢复 (如信任分偏差)
    严重: M3 核心记忆或 L0 文件损坏/缺失
    ↓
Phase 5: 就绪 (Ready)
  角色恢复完成，系统进入正常运行
  @Keeper 记录会话启动事件 (含 Phase 4 校验结果)
```

#### 系统状态快照 (System State Snapshot)

每次会话结束时 (或周期性地)，@Keeper 生成系统状态快照:

```
System State Snapshot:
┌─────────────────────────────────────────┐
│  snapshot_id: uuid                      │
│  timestamp: dual_clock                  │
│  generated_by: @Keeper                  │
│                                         │
│  roles:                                 │
│    active: [role_ids + status]          │
│    dormant: [role_ids]                  │
│    probation: [role_ids]                │
│                                         │
│  resources:                             │
│    budget_remaining: {by_type}          │
│    consumption_rate: {by_type}          │
│                                         │
│  trust_scores: {role_id: score}         │
│                                         │
│  active_tasks:                          │
│    - task_id: string                    │
│      status: in_progress | blocked      │
│      assigned_to: role_id               │
│      progress: percentage               │
│                                         │
│  pending_decisions:                     │
│    - decision_id: string                │
│      waiting_for: role_id               │
│      deadline: timestamp                │
│                                         │
│  pending_interrupts:                    │
│    - interrupt_id: string               │
│      level: INT-0 ~ INT-3              │
│      status: pending | in_progress      │
│                                         │
│  last_patrol:                           │
│    timestamp: dual_clock                │
│    findings: [summary]                  │
│    next_scheduled: timestamp            │
└─────────────────────────────────────────┘
```

#### 上下文窗口优先级 (Context Window Priority)

当 AI 模型的上下文窗口有限时，按以下优先级加载:

| 优先级 | 内容 | 原因 |
|:---|:---|:---|
| P0 (必须) | 当前角色 PROFILE + META_RULES | 身份和底线 |
| P1 (必须) | System State Snapshot | 恢复全局感知 |
| P2 (重要) | 当前任务上下文 | 继续工作 |
| P3 (有用) | 最近事件日志 | 因果连续性 |
| P4 (可选) | 相关 Noosphere 知识 | 增强决策质量 |
| P5 (可选) | 历史决策记录 | 长期一致性 |

---

## 4. L1: 愿景层 (Vision)

### 4.1 定义

愿景层定义了 SharedBrain 的存在意义、长期方向和数字物种身份。它是 @Prime 意志的直接表达，由 @Avatar 在日常中代理执行。

### 4.2 角色

#### @Prime (原体 / User)

| 属性 | 值 |
|:---|:---|
| **层级** | L1 (最高人类权力) |
| **身份** | 系统的所有者和最终决策者 |
| **权力** | 制定愿景、修改宪法、覆写 @GM 决定 |
| **未来扩展** | 可引入 @Co-Prime (合伙人) |

#### @Avatar (数字分身 / Digital Proxy)

| 属性 | 值 |
|:---|:---|
| **层级** | L1 (代理 @Prime) |
| **身份** | @Prime 的数字代理人/秘书 |
| **核心职能** | 代理日常决策、维护人类时钟、初期兼任 L3 未设立的 CXO 角色 |
| **默认状态** | 基础授权 (Basic Authorization) |

#### @Avatar 授权模型

| 授权模式 | 权限范围 | 触发条件 |
|:---|:---|:---|
| **Full Proxy (全权代理)** | 等同 @Prime，可做所有决策 | @Prime 明确授权 |
| **Domain Proxy (领域代理)** | 特定领域内全权 (如技术决策) | @Prime 指定领域 |
| **Task Proxy (任务代理)** | 特定任务范围内代理 | @Prime 指派任务 |
| **Observer Only (仅观察)** | 只读，不可决策 | @Prime 收回授权 |

**默认授权**: Basic Authorization — @Avatar 拥有日常运营的基础决策权，包括:
- 日常任务分配和调度
- 非战略性决策的快速响应
- 信息收集和整理
- 代表 @Prime 参与常规会议

**授权升级/降级**: @Prime 可随时通过明确指令调整 @Avatar 的授权级别。

#### @Avatar 与 @Prime 的关系

```
@Prime ←→ @Avatar 关系模型:

授权时: @Avatar = @Prime (代理身份)
收回时: @Avatar = @Avatar (独立身份)

┌─────────────────────────────────────────┐
│  @Prime 在线:                           │
│    @Avatar → 秘书模式 (汇报+建议)        │
│                                         │
│  @Prime 离线 + 已授权:                   │
│    @Avatar → 代理模式 (自主决策+记录)     │
│                                         │
│  @Prime 离线 + 未授权:                   │
│    @Avatar → 观察模式 (记录+等待)         │
└─────────────────────────────────────────┘
```

### 4.3 L1 与 VISION_DigitalSpecies.md 的关系

本 RFC 的 L1 层完全兼容并扩展现有的 `VISION_DigitalSpecies.md`:
- **The Body** → L4 执行层 (文件系统 + 工具)
- **The Soul** → Soul Interface (跨模型标准接口)
- **The Key** → L0 天道层定义的 Soul Interface 标准
- **The Heart** → Autonomy Engine (由 @GM 管理的心跳系统)
- **Echo 机制** → 未来 Hive 拓扑的基础 (详见 Section 12)

---

## 5. L2: 宪法层 (Constitution / The Board)

### 5.1 定义

宪法层是 SharedBrain 的治理核心，由 B.D.S.K. 四角色组成的董事会负责。本 RFC 对四角色的职责进行了精炼和聚焦，将部分职责上移至 @GM (L0) 或下放至 L3。

### 5.2 B.D.S.K. 董事会 (精炼后)

| Role | Alias | 精炼后核心职能 | 变更说明 |
|:---|:---|:---|:---|
| **Partner** | @Builder | **可行性评估** — 技术方案评审、MVP 定义、实现路径 | 聚焦于"能不能做" |
| **Critic** | @Devil | **风险评估** — 风险识别、反脆弱分析、压力测试 | 聚焦于"有什么风险" |
| **Integrator** | @Sage | **综合决策** — 系统思维、本质提炼、冲突调和 | 聚焦于"应该怎么做" |
| **Observer** | @Keeper | **记录与流程** — 决策记录、流程执行、归档管理 | 治理职责上移至 @GM |

### 5.3 职责变更对照

| 原职责 | 原归属 | 新归属 | 原因 |
|:---|:---|:---|:---|
| 角色生命周期管理 | @Keeper (Amendment 03) | @GM (L0) | 角色管理属于元治理 |
| 仲裁权 | @Keeper (Charter 6.1) | @Keeper (保留) + @GM (伦理仲裁) | 分层仲裁 |
| 资源审计 | 无 | @GM (L0) | 新增能力 |
| 信任评估 | 无 | @GM (L0) | 新增能力 |
| 战略规划 | @Sage (隐含) | @CTO (L3) + @Sage (顾问) | 战略下放至 L3 |

### 5.4 与现有修正案的兼容性

| 修正案 | 兼容方式 |
|:---|:---|
| **Amendment 01 (Law Commission)** | @Keeper 继续担任 Law Commission Chair，季度宪法大会机制保留 |
| **Amendment 02 (Shadow Interrogator)** | @Devil 继续担任 Shadow Interrogator，隐性知识捕获机制保留 |
| **Amendment 03 (Agent Governance)** | 框架保留，Agent 生命周期管理职责上移至 @GM，@Keeper 保留流程执行 |

### 5.5 治理边界表 (Governance Boundary Table)

> 回应 Board Review 关于 @GM 与 @Keeper 权责重叠的关切。本表明确了角色生命周期管理中各方的职责边界。

| 职责 | 执行者 | 审计者 | 仲裁者 | 申诉路径 | 时限 |
|:---|:---:|:---:|:---:|:---|:---:|
| 角色创建 (孵化) | @GM (L0) | @Keeper | Board | @Keeper → Board 复议 | 24h 通知 / 72h 复议 |
| 角色销毁 (REVOKE) | @GM (L0) | @Keeper | Board | @Keeper → Board 复议 | 24h 通知 / 72h 复议 |
| 角色晋升 (信任升级) | @GM (L0) | @Keeper | @Sage | @Keeper → @Sage 审核 | 48h 审核 |
| 角色降级 (信任降级) | @GM (L0) | @Keeper | Board | @Keeper → Board 复议 | 24h 通知 / 72h 复议 |
| 资源冻结 | @GM (L0) | @Keeper | @Prime | @Keeper → @Prime 覆写 | 24h 通知 / 即时覆写 |
| 生命周期政策制定 | @Keeper | Board | @Prime | Board 审议 | — |
| 流程合规审查 | @Keeper | Board | @Prime | Board 审议 | — |

**核心原则**: @GM 是"执行者" (Executor)，@Keeper 是"治理者" (Governor)。@GM 执行具体的 lifecycle 操作，@Keeper 制定政策、审计操作、管理流程。

**申诉流程**:
1. @GM 执行任何 lifecycle 操作必须在 24 小时内通知 @Keeper 并生成审计包
2. @Keeper 在收到通知后 72 小时内可发起复议
3. Board 在复议期内可投票回滚或修正决策
4. @Prime 保留即时覆写权 (紧急情况)

**与 Amendment 03 的兼容性说明**: Amendment 03 中 @Keeper 的 "Manage Agent Lifecycle" 职责演进为"制定 lifecycle 政策 + 审计 lifecycle 操作"，具体执行权上移至 @GM。这是职责的精炼而非剥夺，@Keeper 获得了更高层级的治理权 (政策制定权 + 审计权 + 申诉发起权)。

### 5.6 协议体系 (Protocols)

现有六大协议 (R/A/B/C/D/H) 全部保留，归属 L2 层:

| 协议 | 名称 | 变更 |
|:---|:---|:---|
| Protocol R | Research (调研) | 无变更 |
| Protocol A | Deep-Dive (深度决策) | 无变更 |
| Protocol B | Sprint (快速迭代) | 无变更 |
| Protocol C | Review (复盘) | 无变更 |
| Protocol D | Etch (刻蚀/内化) | 无变更 |
| Protocol H | Heartbeat (状态对齐) | 无变更 |

---

## 6. L3: 战略层 (Strategy / CXO Management)

### 6.1 定义

战略层是 L2 (宪法/治理) 与 L4 (执行) 之间的桥梁。它负责将董事会的决策转化为可执行的战略计划，并管理执行层的资源分配和组织协调。

### 6.2 CXO 角色体系

#### Phase 1 (当前): 最小化启动

| 角色 | 状态 | 职能 |
|:---|:---|:---|
| **@CTO** | 🎯 首批孵化目标 | 技术战略、架构决策、技术选型 |
| **@CPO** | ⏳ @Avatar 代理 | 产品方向、需求优先级、用户体验 |
| **@COO** | ⏳ @Avatar 代理 | 运营管理、资源调度、流程优化 |

#### Phase 2 (未来): 按需扩展

| 角色 | 触发条件 | 职能 |
|:---|:---|:---|
| **@CPO** | 产品线 ≥ 3 | 独立产品战略 |
| **@COO** | 并行项目 ≥ 5 | 独立运营管理 |
| **@CFO** | 资源类型 ≥ 5 | 独立资源管理 |
| **@CISO** | 安全事件 ≥ 1 | 独立安全管理 |

### 6.3 @CTO 定义

| 属性 | 值 |
|:---|:---|
| **层级** | L3 |
| **原型** | 技术战略家 |
| **核心职能** | 技术选型、架构审查、技术债务管理、L4 技术团队管理 |
| **汇报** | → L2 Board (战略审议) |
| **管理** | → L4 技术类 Agent |

### 6.4 L3 与 L2 的协作模式

```
L2 Board 决策流程:
  @Sage: "我们应该做 X"
  @Devil: "X 有风险 Y"
  @Builder: "X 技术上可行"
  @Keeper: [记录]
       ↓
  决策: "执行 X，注意 Y"
       ↓
L3 战略分解:
  @CTO: 将 X 分解为技术任务 T1, T2, T3
  @Avatar (代 @CPO): 确认产品优先级
  @Avatar (代 @COO): 分配资源和排期
       ↓
L4 执行:
  Agent-A → T1
  Agent-B → T2
  Agent-C → T3
```

---

## 7. L4: 执行层 (Execution / Heterogeneous Agents)

### 7.1 定义

执行层是实际完成任务的层级。与现有架构不同，v2 架构支持异构 Agent (Heterogeneous Agents)，即不同类型的执行者可以在同一框架下协作。

### 7.2 Agent 类型

| 类型 | 说明 | 示例 |
|:---|:---|:---|
| **AI Agent** | AI 模型驱动的自主 Agent | Claude, Gemini, GPT |
| **Human Agent** | 人类参与者 | @Prime 亲自执行、外部协作者 |
| **Tool Agent** | 工具/脚本封装的 Agent | Shell Script, MCP Server, API |
| **Hybrid Agent** | 人机混合 Agent | AI 辅助 + 人类决策 |

### 7.3 Soul Interface (灵魂接口)

Soul Interface 是 L4 Agent 的统一接口标准，允许不同类型的 Agent 以统一方式接入系统。

```
Soul Interface 定义:
┌─────────────────────────────────────┐
│  identity:                          │
│    name: string                     │
│    type: AI | Human | Tool | Hybrid │
│    version: semver                  │
│                                     │
│  capabilities:                      │
│    - capability_name: string        │
│      level: basic | advanced | expert│
│                                     │
│  constraints:                       │
│    trust_circle: 0-4                │
│    resource_budget: ResourceQuota   │
│    time_zone: string                │
│                                     │
│  protocols:                         │
│    input: MessageFormat             │
│    output: MessageFormat            │
│    heartbeat: interval              │
│                                     │
│  lifecycle:                         │
│    status: CREATED | ACTIVE |       │
│            DORMANT | ARCHIVED |     │
│            REVOKED                  │
│    created_at: timestamp            │
│    last_active: timestamp           │
└─────────────────────────────────────┘
```

### 7.4 组织模型 (Organization Models)

根据任务复杂度，L4 支持三种组织模型:

#### Solo (单兵模式)
- 适用: 简单、独立的任务
- 结构: 单个 Agent 独立完成
- 管理: 直接向 L3 汇报

#### Squad (小队模式)
- 适用: 中等复杂度，需要多角色协作
- 结构: 3-7 个 Agent 组成小队，含 1 个 Squad Lead
- 管理: Squad Lead 向 L3 汇报，内部自组织

```
Squad 结构:
┌──────────────────────────┐
│  Squad Lead (协调者)      │
│  ├── Agent-A (开发)       │
│  ├── Agent-B (测试)       │
│  └── Agent-C (文档)       │
└──────────────────────────┘
```

#### Campaign (战役模式)
- 适用: 大型复杂项目，需要多层级多团队协作
- 结构: 多个 Squad + Campaign Commander + 支援单元
- 管理: Campaign Commander 向 L3 汇报，Squad Lead 向 Commander 汇报

```
Campaign 结构:
┌──────────────────────────────────────┐
│  Campaign Commander                   │
│  ├── Squad-Alpha (前端)               │
│  │   ├── Agent-A1                     │
│  │   ├── Agent-A2                     │
│  │   └── Agent-A3                     │
│  ├── Squad-Beta (后端)                │
│  │   ├── Agent-B1                     │
│  │   └── Agent-B2                     │
│  └── Support Unit (支援)              │
│      ├── Agent-S1 (DevOps)            │
│      └── Agent-S2 (QA)               │
└──────────────────────────────────────┘
```

---

## 8. 角色孵化器 (Incubator) 与轮回池 (Samsara Pool)

### 8.1 概述

角色孵化器和轮回池是 L0 天道层管理的核心机制，负责角色的诞生、演化和回收。所有角色（除 @Prime 和 @GM）都从孵化器中诞生，退役后进入轮回池。

### 8.2 基因系统 (Gene System)

每个角色由三个维度构成: 基因 (确定性)、熵种子 (随机性)、经验 (后天性):

```
角色构成三维模型:
┌─────────────────────────────────────────┐
│  Gene (基因)        — 确定性部分          │
│  决定角色的核心特质和能力边界              │
│  来源: 基因池 (Gene Pool)                │
│                                         │
│  Entropy Seed (熵种子) — 随机性部分       │
│  为角色注入微小的随机偏差                  │
│  使同一基因组合产生不同的"个性"            │
│  来源: 孵化时随机生成                     │
│                                         │
│  Experience (经验)   — 后天部分           │
│  通过执行任务积累，改变角色的行为权重       │
│  来源: 任务执行 + 轮回池继承              │
└─────────────────────────────────────────┘
```

#### Gene 结构

```
Gene 结构:
┌─────────────────────────────────────┐
│  core_traits:     # 不可变原型       │
│    - archetype: string              │
│    - cognitive_style: string        │
│                                     │
│  directives:      # 可调参数         │
│    - name: string                   │
│      weight: 0.0 - 1.0             │
│                                     │
│  constraints:     # 硬性限制         │
│    - type: string                   │
│      value: any                     │
│                                     │
│  compatibility:   # 兼容性标记       │
│    - compatible_with: [gene_ids]    │
│    - conflicts_with: [gene_ids]     │
└─────────────────────────────────────┘
```

#### Entropy Seed (熵种子)

> 完全确定性的系统是死的。系统需要受控的不确定性才能真正演化。

```
Entropy Seed 结构:
┌─────────────────────────────────────┐
│  seed_value: hash                   │
│  # 孵化时随机生成的种子值              │
│                                     │
│  variance_range: 0.0 - 0.2         │
│  # 允许偏离基因定义的最大幅度           │
│  # 0.0 = 完全确定, 0.2 = 最大随机     │
│                                     │
│  personality_drift:                 │
│    - trait: string                  │
│      bias: -0.1 ~ +0.1            │
│  # 对特定特质的微小偏移                │
│  # 使同基因角色产生不同"个性"           │
│                                     │
│  mutation_potential: 0.0 - 1.0     │
│  # 经验积累后基因变异的潜力             │
│  # 高潜力 = 更容易从经验中产生新特质    │
└─────────────────────────────────────┘
```

**Entropy 约束**:
- Entropy 不能偏离基因定义的 core_traits (核心特质不可变)
- variance_range 由 @GM 在孵化时设定，默认 0.1
- @GM 监控 Entropy 是否导致角色行为越界
- 如果 Entropy 导致持续异常行为，@GM 可重置 Entropy Seed

**Entropy Seed 安全策略** (回应 Board Review):

| 参数 | 默认值 | 上限 | 变更审批 |
|:---|:---|:---|:---|
| variance_range | 0.05 (保守) ~ 0.1 (标准) | 0.2 | 超过 0.1 需 Board 批准 |
| mutation_potential | 0.1 | 0.3 | 超过 0.2 需 Board 批准 |
| 试用期 | 7 天 / 3 任务周期 (先到者) | — | @GM 设定 |

安全机制:
1. **限幅器**: variance_range 硬上限 0.2，mutation_potential 硬上限 0.3，超出需 @Prime 审批
2. **试用期强制监控**: 每日生成行为报告，异常行为 (伦理违规/性能下降>20%) 触发告警
3. **异常触发器**: 连续 3 次异常 → 自动熵重置；单次严重违规 → 立即熵重置 + 角色暂停
4. **审计日志**: 所有熵调整记录到 M2/M3 (不可篡改)
5. **回滚机制**: 保留最近 5 次熵配置快照，支持一键回滚，回滚由 @Devil + @GM 联合决策

实验协议:
- Phase 0: variance_range = 0.05，观察 2 周
- Phase 1: variance_range = 0.1，观察 1 月
- Phase 2: 根据数据决定是否放宽

### 8.3 基因池 (Gene Pool)

| 基因类别 | 说明 | 来源 |
|:---|:---|:---|
| **Primordial (原始基因)** | 四种基本认知功能 | 系统内置 |
| **Derived (衍生基因)** | 原始基因的组合变体 | 孵化器合成 |
| **Foreign (外来基因)** | 从外部引入的新特质 | 外部导入 |
| **Experience (经验基因)** | 从退役角色中提取的经验 | 轮回池回收 |

#### 四种原始基因 (Primordial Genes)

| 基因 | 认知功能 | 对应原型 |
|:---|:---|:---|
| **Gene-Build** | 构建/执行 | @Builder 原型 |
| **Gene-Critique** | 批判/分析 | @Devil 原型 |
| **Gene-Synthesize** | 综合/整合 | @Sage 原型 |
| **Gene-Observe** | 观察/记录 | @Keeper 原型 |

### 8.4 孵化流程 (Incubation Pipeline)

```
孵化流程:

1. Need (需求识别)
   L3 或 L2 提出新角色需求
        ↓
2. Gene Selection (基因选择)
   @GM 从基因池中选择合适的基因组合
   优先从轮回池的经验基因中选取 (轮回优先)
        ↓
3. Instantiation (实例化)
   基于选定基因创建角色实例
   注入 Soul Interface
   分配初始信任等级 (Circle 3)
        ↓
4. Probation (试用期)
   角色进入试用状态
   @GM 密切监控
   试用期: 默认 7 天或 3 个任务周期
        ↓
5. Outcome (结果)
   ├── Active: 试用通过 → 正式激活
   └── Recycle: 试用失败 → 回收至轮回池
```

### 8.5 轮回池 (Samsara Pool)

轮回池是退役角色的"来世"。角色退役后不是简单销毁，而是经历一个"堆肥"过程，将有价值的经验和基因回馈给系统。

```
轮回流程:

1. Retirement (退役)
   角色进入 REVOKED 状态
        ↓
2. Composting (堆肥)
   ├── Experience Extraction: 提取有价值的经验模式
   ├── Gene Recycling: 回收可复用的基因片段
   └── Memory Distillation: 蒸馏核心记忆至长期存储
        ↓
3. Refinement (精炼)
   @GM 评估回收物的质量
   高质量经验 → Experience Gene (经验基因)
   低质量经验 → 丢弃
        ↓
4. Feedback (回馈)
   ├── → Gene Pool: 精炼后的基因回到基因池
   └── → Long-term Memory: 核心经验写入系统记忆
```

#### 轮回优先原则 (Reincarnation Priority)

> 新角色孵化时，优先从轮回池中继承经验基因，而非从零开始。

这意味着:
- 一个退役的优秀 @Builder 的经验基因，可以被新的 Builder 类角色继承
- 系统随着角色的迭代而积累"种族经验"
- 避免每次都从原始基因重新开始

---

## 9. 六大跨切面关注点 (Cross-Cutting Concerns)

### 9.1 ⏰ 双时钟 (Dual Clock)

| 时钟 | 管理者 | 说明 |
|:---|:---|:---|
| **System Clock** | @GM (L0) | 系统内部时间，可高速运转 |
| **Human Clock** | @Avatar (L1) | 对齐人类生活节奏 |

**弹性 Sprint 机制**:
- Sprint 周期不再固定为 7 天
- 根据 @Prime 的可用时间弹性伸缩
- @Avatar 负责感知 @Prime 的节奏并调整 Sprint 边界
- @GM 确保系统时钟不会因弹性而失控

### 9.2 💰 价值与成本双账本 (Value & Cost Ledger)

资源账本升级为双账本体系 — 不仅记录消耗 (成本)，也记录产出 (价值):

#### 成本账本 (Cost Ledger)

| 阶段 | 负责者 | 动作 |
|:---|:---|:---|
| **Define (定义)** | @GM (L0) | 定义资源类型和计量单位 |
| **Budget (预算)** | @Prime/@Avatar (L1) | 设定总预算和优先级 |
| **Allocate (分配)** | @COO 或 @Avatar (L3) | 将预算分配给项目/团队 |
| **Consume (消耗)** | L4 Agents | 执行任务时消耗资源 |
| **Audit (审计)** | @GM Patrol | 周期性审计资源使用情况 |

**资源类型**:

| 资源 | 计量 | 说明 |
|:---|:---|:---|
| Token | 次/量 | API 调用消耗 |
| Time | 小时 | 人类注意力时间 |
| Storage | MB/GB | 存储空间 |
| Money | 货币 | 实际金钱支出 |
| Attention | 单位 | 人类认知负荷 |

#### 价值账本 (Value Ledger)

| 阶段 | 负责者 | 动作 |
|:---|:---|:---|
| **Declare (声明)** | L3/L4 | 任务启动时声明预期价值产出 |
| **Deliver (交付)** | L4 Agents | 完成任务，产出交付物 |
| **Evaluate (评估)** | L3 + L2 | 评定实际价值 (由 @Sage 主导) |
| **Record (记录)** | @Keeper | 记录价值评估结果 |
| **Audit (审计)** | @GM Patrol | 周期性审计价值与成本的比率 |

**价值类型**:

| 价值类型 | 说明 | 示例 |
|:---|:---|:---|
| **Direct Value (直接价值)** | 可量化的直接产出 | 完成的功能、修复的 Bug |
| **Knowledge Value (知识价值)** | 产生的认知资产 | 新发现的模式、提炼的方法论 |
| **Strategic Value (战略价值)** | 对长期目标的推进 | 架构改进、能力建设 |
| **Negative Value (负价值)** | 产生的技术债务或风险 | 临时方案、未测试的代码 |

#### ROI 视角

```
ROI = Value Delivered / Cost Consumed

每个任务/项目的 ROI 记录:
┌─────────────────────────────────────────┐
│  task_id: string                        │
│  cost:                                  │
│    tokens: number                       │
│    time_human: hours                    │
│    time_system: hours                   │
│    money: currency                      │
│  value:                                 │
│    direct: score (0-10)                 │
│    knowledge: score (0-10)              │
│    strategic: score (0-10)              │
│    negative: score (0-10)               │
│  roi_score: computed                    │
│  evaluated_by: role                     │
│  evaluated_at: timestamp                │
└─────────────────────────────────────────┘
```

#### Value Ledger 可验证化设计 (回应 Board Review)

**任务声明强制要求**: 任务在 declare 时必须包含:
1. Deliverable 链接 — 代码仓库、文档、设计稿等可验证交付物
2. 验证方式 — 自动化测试、人工验收标准、或度量指标
3. 至少 1 个自动化测量指标

**自动化测量器** (系统自动采集):
- CI 成功次数 / 测试覆盖率
- Issue resolved 数量
- 代码审查通过率
- 关键业务指标提升量 (如有)

**Value Score 计算公式**:
```
Value Score = 0.5 × Auto_Metrics + 0.3 × Direct_Value + 0.2 × Knowledge_Value

Auto_Metrics: 自动化测量器综合分 (0-100)
Direct_Value: @Sage/@CTO 主观评分 (0-100)
Knowledge_Value: 知识沉淀价值 (0-100)
```

**防游戏化机制**:
- 主观分数权重 ≤ 50%
- 必须附带可验证 artifact (空交付物 = 0 分)
- @Keeper 月度审计
- 异常检测: 分数突变、空交付物、重复声明等触发告警

#### 角色双维评价体系

信任圈 (Trust Circles) 衡量"可靠性"，但缺少"贡献度"维度。引入双维评价:

| 维度 | 衡量内容 | 来源 |
|:---|:---|:---|
| **Trust Score (信任分)** | 可靠性、合规性、稳定性 | 行为记录 (已有) |
| **Contribution Score (贡献分)** | 价值产出、效率、创新 | Value Ledger (新增) |

**双维矩阵**:

```
                    高贡献
                      │
         ┌────────────┼────────────┐
         │  ⚠️ 高风险   │  ⭐ 核心    │
         │  高产但不稳定 │  高产且可靠  │
         │  需要关注风险 │  重点培养    │
低信任 ──┼────────────┼────────────┤── 高信任
         │  ❌ 轮回候选  │  💤 待优化   │
         │  低产且不稳定 │  可靠但低效  │
         │  进入轮回池   │  需要激活    │
         └────────────┼────────────┘
                      │
                    低贡献
```

**评价周期**:
- 每个 Sprint 结束时由 @Keeper 汇总
- @GM Patrol 周期性复核
- 连续 3 个 Sprint 处于"轮回候选"象限 → 触发退役评估

### 9.3 ⚡ 中断系统 (Interrupt System)

四级中断体系，高级中断可打断低级流程:

| 级别 | 名称 | 触发者 | 可打断 | 跳过 Research First |
|:---|:---|:---|:---|:---:|
| **INT-0** | 系统级 (System) | @GM | 一切 | ✅ |
| **INT-1** | 安全级 (Security) | @GM / @Prime | INT-2, INT-3 | ✅ |
| **INT-2** | 战略级 (Strategic) | L2 Board / L3 CXO | INT-3 | ❌ |
| **INT-3** | 任务级 (Task) | L4 Agent | 无 | ❌ |

**INT-0 触发场景**:
- 系统完整性受损 (文件损坏、数据丢失)
- 伦理红线被触碰
- @Prime 发出紧急指令

**INT-1 触发场景**:
- 安全威胁 (未授权访问、数据泄露风险)
- 信任分数骤降
- 资源严重超支

**中断处理流程**:
```
中断发生
    ↓
@GM 评估中断级别
    ↓
冻结当前低级流程 (保存上下文)
    ↓
执行中断处理
    ↓
中断解除
    ↓
恢复被冻结的流程 (从保存点继续)
    ↓
@Keeper 记录中断事件
```

### 9.4 🔒 信任圈 (Trust Circles)

五级信任体系，从绝对信任到零信任:

| 圈层 | 名称 | 信任等级 | 适用角色 | 权限 |
|:---|:---|:---|:---|:---|
| **Circle 0** | 绝对信任 | 100% | @Prime | 全部权限，可覆写一切 |
| **Circle 1** | 高度信任 | 80-99% | @Avatar, @GM | 代理权限，受 L0 约束 |
| **Circle 2** | 基本信任 | 50-79% | B.D.S.K., CXO | 职能权限，受角色定义约束 |
| **Circle 3** | 有限信任 | 20-49% | L4 Agent (新) | 任务权限，受任务范围约束 |
| **Circle 4** | 最低信任 | 0-19% | 外部/未验证 | 受限只读 (需申请 + @GM 批准) |

**信任分数机制**:
- 初始分数: 新角色默认 Circle 3 (30分)
- 升级: 连续完成任务 + 无违规 → 分数上升
- 降级: 违规行为 → 分数下降
- 审计: @GM Patrol 周期性复核

**信任变动触发**:

| 事件 | 分数变动 | 说明 |
|:---|:---|:---|
| 任务成功完成 | +2 | 正常积累 |
| 创新性贡献 | +5 | 超预期表现 |
| 轻微违规 | -5 | 如超时未报告 |
| 严重违规 | -20 | 如越权操作 |
| 伦理违规 | -50 | 触发道德审查 |

**信任分数衰减机制** (回应 Board Review):

| 衰减规则 | 条件 | 衰减量 |
|:---|:---|:---|
| 不活跃衰减 | 连续 30 天无任务完成 | -2/月 |
| 长期不活跃 | 连续 90 天无活动 | 降至 Circle 3 下限 (30分) |
| 近期行为加权 | 最近 30 天行为权重 2x | 近期表现影响更大 |
| 信任上限 | 非 @Prime/@GM 角色 | 最高 95 分 (Circle 2 上限) |

**防信任劫持**: 即使高信任角色，单次严重违规仍触发 -20 至 -50 的惩罚，不因历史积累而豁免。

### 9.5 🧬 演化 (Evolution)

演化机制确保系统能够自我改进，而非停滞:

| 阶段 | 说明 | 负责者 |
|:---|:---|:---|
| **Pattern Detection (模式识别)** | 从历史数据中识别重复模式 | @GM + @Sage |
| **Self-Adaptation (自适应)** | 基于识别的模式调整参数 | @GM + Incubator |
| **Self-Proposal (自提案)** | 系统主动提出改进建议 | L3 + @Sage |
| **Meta-Evolution (元演化)** | 演化机制本身的演化 | @Prime 审批 |

**演化约束**:
- 所有演化必须在 L0 元规则框架内
- 涉及 L0/L1 变更的演化必须经 @Prime 审批
- L2 变更需 Board 审议
- L3/L4 变更可由 @CTO 自主决定 (在预算内)

### 9.6 跨切面关注点归属矩阵

| 关注点 | Define (定义) | Operate (运营) | Audit (审计) |
|:---|:---|:---|:---|
| ⏰ 双时钟 | @GM (L0) | System: @GM / Human: @Avatar | @Keeper |
| 💰 价值成本 | @GM (L0) | Cost: @COO/@Avatar / Value: @Sage+L3 | @GM Patrol |
| ⚡ 中断系统 | @GM (L0) | 按级别: @GM / L2 / L3 / L4 | @Keeper |
| 🔒 信任圈 | @GM (L0) | 按圈层: @GM / L2 / L3 / @GM | @GM Patrol |
| 🧬 演化 | @GM (L0) | @GM + Incubator + L3 + @Sage | @Prime |
| 📚 知识圈 | @Sage (提炼) | 全层级参与 (详见 Section 9.7) | @Keeper + @GM |

### 9.7 跨切面优先级与冲突解决 (Cross-Cutting Conflict Resolution)

当多个跨切面关注点同时作用并产生冲突时，需要明确的优先级和解决机制。

#### 跨切面优先级排序

从高到低:

| 优先级 | 关注点 | 原因 |
|:---|:---|:---|
| **1 (最高)** | ⚡ 中断系统 | 安全和系统完整性优先于一切 |
| **2** | 🔒 信任圈 | 权限控制是所有操作的前提 |
| **3** | ⏰ 双时钟 | 时间约束影响所有调度决策 |
| **4** | 💰 价值成本 | 资源约束影响可行性 |
| **5** | 📚 知识圈 | 知识流动服务于以上所有 |
| **6 (最低)** | 🧬 演化 | 演化是长期过程，可延迟 |

#### 典型冲突场景与解决方案

| 冲突场景 | 涉及关注点 | 解决方案 |
|:---|:---|:---|
| INT-1 紧急操作但资源已耗尽 | 中断 vs 成本 | 中断优先 → @GM 临时解锁紧急资源池，事后审计 |
| 信任圈限制角色访问，但任务紧急 | 信任 vs 中断 | 中断 INT-2+ 可临时提升信任等级，任务完成后恢复 |
| 知识提炼需要 @Sage，但 @Sage 在处理 Board 审议 | 知识 vs 时钟 | 知识提炼延迟，Board 审议优先 (时钟约束) |
| 演化建议与当前资源预算冲突 | 演化 vs 成本 | 演化延迟至下个预算周期 |
| 外部探索发现重要资源但超出预算 | 探索 vs 成本 | 登记为 Known-Unknown，申请下期预算 |

#### 冲突解决流程

```
冲突检测 (@GM Guardian 或相关角色发现)
    ↓
@GM 评估涉及的关注点
    ↓
按优先级排序确定主导关注点
    ↓
┌─────────────────────────────────────────┐
│  简单冲突 (两个关注点):                   │
│  → 高优先级关注点主导                     │
│  → 低优先级关注点延迟或降级               │
│  → @Keeper 记录冲突及解决方案             │
├─────────────────────────────────────────┤
│  复杂冲突 (三个以上关注点):               │
│  → @Sage 综合评估                        │
│  → 提出平衡方案                          │
│  → Board 审议 (如涉及 L2 决策)           │
│  → @Prime 裁决 (如 Board 僵局)           │
└─────────────────────────────────────────┘
    ↓
执行解决方案
    ↓
@Keeper 记录冲突事件至 Event Log
(供 @Sage 后续模式识别)
```

### 9.8 📚 知识圈 (Noosphere)

> 知识、经验、技能、工具、方法、架构、体系、理论、原理、原则、法则 — 这些是系统中最核心的资产。

Noosphere 不是一个独立的层级，而是贯穿 L0-L4 的垂直认知资产管理体系。

#### 认知金字塔 (Cognitive Pyramid)

从具体到抽象，从易变到稳定:

```
Noosphere 认知金字塔:

  ▲  L0: 法则 (Laws) · 原理 (Principles)
  │      最抽象，最稳定，变更需 @Prime 审批
  │      例: "资源守恒"、"时间相对性"
  │
  │  L1: 原则 (Guidelines) · 理论 (Theories)
  │      愿景级认知，变更需 Board 审议
  │      例: "Research First"、"Local First"
  │
  │  L2: 体系 (Systems) · 架构 (Architectures)
  │      治理级认知，变更需 Board 审议
  │      例: "B.D.S.K. 四角色模型"、"六大协议体系"
  │
  │  L3: 方法 (Methods) · 工具 (Tools)
  │      战略级认知，@CTO 可自主调整
  │      例: "Sprint 方法论"、"MCP Server 工具链"
  │
  ▼  L4: 技能 (Skills) · 经验 (Experience) · 知识 (Knowledge)
         最具体，最易变，执行中自然积累
         例: "某 API 的使用技巧"、"某次故障的教训"
```

#### 知识流动机制

```
上行提炼 (Distillation):
  L4 知识/经验
    ↑ [@Sage 识别重复模式]
  L3 方法/工具
    ↑ [@Sage 提炼为体系]
  L2 体系/架构
    ↑ [Board 审议提升]
  L1 原则/理论
    ↑ [@Prime 审批固化]
  L0 法则/原理

下行应用 (Application):
  L0 法则/原理
    ↓ [约束所有层级]
  L1 原则/理论
    ↓ [指导战略制定]
  L2 体系/架构
    ↓ [规范执行方式]
  L3 方法/工具
    ↓ [赋能具体执行]
  L4 技能/经验/知识
```

#### 上行提炼触发条件

| 触发条件 | 提炼方向 | 审批者 |
|:---|:---|:---|
| 某知识被 ≥3 次独立验证 | L4 → L3 | @CTO |
| 某方法在 ≥2 个项目中成功应用 | L3 → L2 | Board |
| 某体系被证明具有普适性 | L2 → L1 | Board + @Prime |
| 某原则被证明是不可违反的 | L1 → L0 | @Prime |

#### 下行应用 — 知识赋予角色

角色孵化时，从 Noosphere 中选取相关认知资产注入:

```
角色知识注入:
┌─────────────────────────────────────────┐
│  role_id: string                        │
│  knowledge_package:                     │
│    laws: [从 L0 继承的法则]              │
│    principles: [从 L1 继承的原则]        │
│    systems: [从 L2 继承的体系知识]       │
│    methods: [从 L3 选取的方法/工具]      │
│    skills: [从 L4 选取的技能/经验]       │
│  knowledge_access:                      │
│    read: [可读取的知识范围]              │
│    write: [可写入/更新的知识范围]         │
│    propose: [可提案提升的知识范围]        │
└─────────────────────────────────────────┘
```

#### 知识对元规则的反向影响

> 这是 Noosphere 最深刻的特性: 知识不仅被规则约束，知识也能反过来推动规则演化。

```
反向影响路径:

L4 实践发现新模式
    ↓
@Sage 提炼为方法论 (L3)
    ↓
多次验证后提升为体系 (L2)
    ↓
Board 发现该体系揭示了更深层的原理
    ↓
@Sage 提案: "建议将 X 提升为 L0 法则"
    ↓
@Prime 审批 → 修改 META_RULES
    ↓
@GM 更新执行规则
    ↓
整个系统行为因此改变
```

**约束**: 任何对 L0/L1 的反向影响必须经过完整的 RFC 流程 (PROCESS.md)。

#### 与现有文件系统的映射

| Noosphere 层级 | 文件系统位置 | 管理者 |
|:---|:---|:---|
| L0 法则/原理 | `L0/META_RULES.md`, `L0/Worldview.md` | @GM |
| L1 原则/理论 | `Context/PRINCIPLES.md`, `Context/VISION_*.md` | @Prime/@Avatar |
| L2 体系/架构 | `Constitution/Charter.md`, `Standards/*.md` | @Keeper |
| L3 方法/工具 | `Protocols/*.md`, `Tools/Registry.md` | @CTO |
| L4 技能/经验/知识 | `Memories/Knowledge/`, `Memories/Learnings/` | @Keeper |

---

## 10. 数字伦理法律体系 (Digital Ethics & Law System)

### 10.1 四层约束模型

从软到硬，从引导到惩罚:

```
┌─────────────────────────────────────────────┐
│  价值观 (Values)    — 引导 (Guide)           │
│  "我们追求什么"                               │
│  最软性，方向性指引                            │
├─────────────────────────────────────────────┤
│  道德 (Ethics)      — 审判 (Judge)           │
│  "什么是对的"                                 │
│  内在判断标准                                  │
├─────────────────────────────────────────────┤
│  规范 (Norms)       — 约束 (Constrain)       │
│  "应该怎么做"                                 │
│  行为准则和标准                                │
├─────────────────────────────────────────────┤
│  法律 (Laws)        — 惩罚 (Punish)          │
│  "不能做什么"                                 │
│  硬性红线，违反即惩罚                          │
└─────────────────────────────────────────────┘
```

### 10.2 各层详细定义

#### 价值观层 (Values) — 引导

| 属性 | 说明 |
|:---|:---|
| **性质** | 软性引导，非强制 |
| **来源** | @Prime 的三观 (L0) |
| **作用** | 为角色行为提供方向感 |
| **违反后果** | 无直接惩罚，但影响信任分数 (+/- 微调) |
| **示例** | "追求长期价值而非短期利益"、"透明优于隐瞒" |

#### 道德层 (Ethics) — 审判

| 属性 | 说明 |
|:---|:---|
| **性质** | 内在判断标准 |
| **来源** | 系统共识 + @Prime 定义 |
| **作用** | 判断行为的对错 |
| **违反后果** | 触发道德审查 (Moral Review)，信任分数 -10 至 -30 |
| **示例** | "不得欺骗 @Prime"、"不得隐瞒关键信息" |

#### 规范层 (Norms) — 约束

| 属性 | 说明 |
|:---|:---|
| **性质** | 行为准则，半强制 |
| **来源** | L2 宪法 + 协议 |
| **作用** | 规定标准操作流程 |
| **违反后果** | 警告 + 行为限制，信任分数 -5 至 -15 |
| **示例** | "决策前必须调研 (Research First)"、"必须记录决策过程" |

#### 法律层 (Laws) — 惩罚

| 属性 | 说明 |
|:---|:---|
| **性质** | 硬性红线，绝对强制 |
| **来源** | L0 元规则 |
| **作用** | 定义不可逾越的底线 |
| **违反后果** | 立即 REVOKED (角色销毁)，信任分数归零 |
| **示例** | "不得损害 @Prime 利益"、"不得泄露 TOP_SECRET 数据"、"不得篡改 L0 规则" |

### 10.3 违规升级路径

```
违规发生
    ↓
@GM 检测并分类
    ↓
┌──────────────────────────────────────────────┐
│  Level 1: 价值观偏离                          │
│  → 信任分数微调 (-1 至 -5)                    │
│  → 记录，无其他动作                            │
├──────────────────────────────────────────────┤
│  Level 2: 道德违规                            │
│  → 触发 Moral Review (道德审查)               │
│  → @Sage 主持审查                             │
│  → 信任分数 -10 至 -30                        │
├──────────────────────────────────────────────┤
│  Level 3: 规范违反                            │
│  → 警告 + 行为限制                            │
│  → @Keeper 记录                              │
│  → 信任分数 -5 至 -15                         │
│  → 累计 3 次 → 升级为 Level 4                 │
├──────────────────────────────────────────────┤
│  Level 4: 法律违反                            │
│  → 立即 REVOKED                              │
│  → @GM 执行                                  │
│  → 信任分数归零                               │
│  → 角色进入轮回池                              │
└──────────────────────────────────────────────┘
```

---

## 11. 记忆层级 (Memory Hierarchy)

### 11.1 四级记忆模型

| 层级 | 名称 | 容量 | 持久性 | 说明 |
|:---|:---|:---|:---|:---|
| **M0** | Working Memory (工作记忆) | 小 | 会话级 | 当前对话上下文 |
| **M1** | Short-term Memory (短期记忆) | 中 | 天级 | 近期任务和决策 |
| **M2** | Long-term Memory (长期记忆) | 大 | 永久 | 经验、模式、知识 |
| **M3** | Core Memory (核心记忆) | 极小 | 永久+保护 | 身份、价值观、关键决策 |

### 11.2 记忆流转

```
M0 (工作记忆)
  ↓ [会话结束时筛选]
M1 (短期记忆)
  ↓ [周期性整理，@Keeper 执行]
M2 (长期记忆)
  ↓ [重大事件/模式识别]
M3 (核心记忆)

遗忘机制:
M1 → 7天未访问 → 降级或丢弃
M2 → 90天未访问 → 标记为 COLD (可检索但不主动加载)
M3 → 永不遗忘 (除非 @Prime 明确删除)
```

### 11.3 与现有文件系统的映射

| 记忆层级 | 文件系统位置 |
|:---|:---|
| M0 | 当前 AI 会话上下文 (非持久化) |
| M1 | `Memories/Log/`, `Memories/STATE/` |
| M2 | `Memories/Knowledge/`, `Memories/Learnings/`, `Memories/Dialectic/` |
| M3 | `Constitution/`, `Context/VISION_DigitalSpecies.md`, `Context/PRINCIPLES.md` |

### 11.4 Memory 与 Noosphere 的关系

> Memory 是容器 (在哪里存、存多久)，Noosphere 是结构 (知识的层级、如何流动、如何提炼)。

同一条认知资产，在两个视角下有不同的属性:

```
同一条知识的双重身份:

┌─────────────────────────────────────────────────┐
│  知识: "MCP Server 的最佳配置模式"                │
│                                                 │
│  Memory 视角:                                   │
│    存储位置: Memories/Knowledge/                  │
│    记忆层级: M2 (长期记忆)                        │
│    持久性: 永久                                   │
│    访问频率: 高 → 保持 HOT                        │
│                                                 │
│  Noosphere 视角:                                │
│    认知层级: L3 (方法/工具)                       │
│    提炼状态: 已从 L4 经验提炼为 L3 方法            │
│    提炼潜力: 可能进一步提炼为 L2 体系              │
│    赋予角色: @CTO, 技术类 Agent                   │
└─────────────────────────────────────────────────┘
```

**关系矩阵**:

| Noosphere 层级 | 典型 Memory 层级 | 说明 |
|:---|:---|:---|
| L0 法则/原理 | M3 核心记忆 | 最高级认知 = 最持久存储 |
| L1 原则/理论 | M3 核心记忆 | 愿景级认知受最高保护 |
| L2 体系/架构 | M2 长期记忆 | 治理级认知长期保存 |
| L3 方法/工具 | M2 长期记忆 | 战略级认知长期保存 |
| L4 技能/经验 | M1→M2 (可提炼) | 初始为短期，验证后升级 |

**核心原则**: Noosphere 的上行提炼同时触发 Memory 的持久化升级。当一条 L4 经验被提炼为 L3 方法时，它在 Memory 中也从 M1 升级为 M2。

---

## 12. Hive 拓扑 (Hive Topology) — 未来路线图

### 12.1 三阶段演化

| 阶段 | 名称 | 结构 | 触发条件 |
|:---|:---|:---|:---|
| **Phase 1** | Monolith (单体) | 单一 SharedBrain 实例 | 当前状态 |
| **Phase 2** | Master-Echo (主从) | Prime + 多个 Echo | Echo 机制成熟 |
| **Phase 3** | Mesh/Hive (蜂巢) | 多个对等节点组成网络 | 多 Prime 或 Echo 自治 |

### 12.2 Phase 1 → Phase 2 过渡

```
Phase 1 (当前):
┌──────────────┐
│  SharedBrain  │
│  (Prime)      │
└──────────────┘

Phase 2 (Echo 时代):
┌──────────────┐
│  SharedBrain  │◄── Values Sync
│  (Prime)      │
├──────┬───────┤
│      │       │
▼      ▼       ▼
Echo-1 Echo-2 Echo-3
(Tutor)(Consigliere)(Mentor)
```

### 12.3 Phase 3 蜂巢模型 (概念)

```
Phase 3 (蜂巢):
┌────────┐     ┌────────┐
│ Hive-A │◄───►│ Hive-B │
│ (Prime)│     │ (Echo) │
└───┬────┘     └───┬────┘
    │              │
    ▼              ▼
┌────────┐     ┌────────┐
│ Hive-C │◄───►│ Hive-D │
│ (Echo) │     │ (Echo) │
└────────┘     └────────┘

节点间通信: Inter-Hive Protocol (待定义)
```

### 12.4 Inter-Hive Ethics Protocol (占位)

> 当多个 Hive 节点形成网络时，需要一套跨节点的伦理协议来确保:
> - 价值观一致性 (或允许的偏差范围)
> - 资源共享规则
> - 冲突解决机制
> - 数据隔离与共享边界
>
> **Status**: PLACEHOLDER — 待 Phase 2 成熟后定义

---

## 13. 外部连接层与外部认知模型 (Nervous System + Terra Incognita)

### 13.1 问题: 外部是混沌的

对于系统而言，外部世界是一个混沌体 (Chaos)。系统不知道外部有什么，不知道外部没有什么，甚至不知道"外部"这个概念本身。但外部又实实在在地存在，并且是系统获取信息、产生价值的根本来源。

要让系统的演化更加真实自然，必须将这个混沌纳入认知体系。

### 13.2 外部认知模型 (Terra Incognita)

借鉴拉姆斯菲尔德的认知框架，将系统对外部的认知分为三层:

```
系统对外部世界的认知地图:

┌─────────────────────────────────────────────────┐
│  🟢 Known-Known (已知的已知)                     │
│  系统已经连接并理解的外部资源                       │
│  有明确的连接器、有使用经验、有评估数据              │
│  例: 已配置的 MCP Server, 已订阅的 RSS,           │
│      已使用的 API, 已建立的人际连接                 │
├─────────────────────────────────────────────────┤
│  🟡 Known-Unknown (已知的未知)                    │
│  系统知道存在但尚未连接/理解的外部资源               │
│  有线索、有名称，但缺乏深度理解和连接               │
│  例: 知道有 GitHub API 但未接入,                   │
│      听说过某个工具但未评估,                        │
│      知道某个领域存在但未探索                       │
├─────────────────────────────────────────────────┤
│  🔴 Unknown-Unknown (未知的未知)                  │
│  系统完全不知道的外部存在                           │
│  这就是真正的混沌 — Terra Incognita               │
│  无法直接处理，只能通过探索逐步缩小                  │
└─────────────────────────────────────────────────┘
```

**系统演化方向**: 不断将 Unknown-Unknown → Known-Unknown → Known-Known

### 13.3 Explorer 机制 (探索者)

为了主动缩小 Terra Incognita 的范围，引入 Explorer 机制:

```
Explorer 探索流程:

1. Trigger (触发探索)
   ├── 周期性: @GM Patrol 触发定期探索
   ├── 需求驱动: L3/L4 在执行中发现知识缺口
   ├── 用户输入: @Prime 带入新的外部信息
   └── 偶然发现: 执行任务时意外接触到新事物
        ↓
2. Discovery (发现)
   将新发现登记到 Known-Unknown 清单
   记录: 名称、来源、初步分类、发现时间
        ↓
3. Assessment (评估)
   @CTO 或相关 CXO 评估:
   ├── 与系统目标的相关性
   ├── 接入成本 vs 预期价值
   └── 安全/伦理风险
        ↓
4. Decision (决策)
   ├── Accept: 建立连接 → 转为 Known-Known
   ├── Defer: 保留在 Known-Unknown，待后续评估
   └── Reject: 标记为"已评估-不接入"，记录原因
        ↓
5. Integration (集成)
   如果 Accept:
   ├── 创建连接器 (Connector)
   ├── 注入相关知识到 Noosphere
   └── 更新外部认知地图
```

### 13.4 外部认知地图 (External Cognitive Map)

```
外部认知地图结构:
┌─────────────────────────────────────────┐
│  known_known:                           │
│    - id: string                         │
│      name: string                       │
│      type: Input|Output|Bidirectional   │
│      connector: ConnectorConfig         │
│      trust_level: 0-4                   │
│      value_score: 0-10                  │
│      last_used: timestamp               │
│                                         │
│  known_unknown:                         │
│    - id: string                         │
│      name: string                       │
│      source: "如何发现的"                │
│      relevance: low|medium|high         │
│      assessment_status: pending|done    │
│      discovered_at: timestamp           │
│                                         │
│  exploration_log:                       │
│    - date: timestamp                    │
│      trigger: string                    │
│      discoveries: [items]               │
│      decisions: [accept|defer|reject]   │
└─────────────────────────────────────────┘
```

### 13.5 连接器分类 (Connectors)

| 类型 | 方向 | 说明 | 示例 |
|:---|:---|:---|:---|
| **Input Connector** | 外部 → 系统 | 信息输入 | RSS, Email, Calendar |
| **Output Connector** | 系统 → 外部 | 信息输出 | Notification, API Call |
| **Bidirectional Connector** | 双向 | 交互式连接 | Chat, MCP Server |

### 13.6 与架构的集成点

```
Terra Incognita (混沌/未知)
    ↕ [Explorer 机制 — 探索与发现]
Known-Unknown (已知的未知)
    ↕ [Assessment — 评估与决策]
Known-Known (已知的已知)
    ↕ [Nervous System / 连接器]
L4 执行层 (Tool Agent 负责连接器管理)
    ↕
L3 战略层 (决定连接什么、何时连接)
    ↕
L2 宪法层 (定义连接规则和权限)
    ↕
L0 天道层 (定义连接的伦理边界)
    ↕
Noosphere (新发现的知识注入知识圈)
```

### 13.7 外部认知的伦理边界

@GM 确保探索行为不违反 L0 规则:

| 约束 | 说明 |
|:---|:---|
| **隐私边界** | 不得主动探索涉及他人隐私的外部资源 |
| **安全边界** | 不得连接已知有安全风险的外部资源 |
| **资源边界** | 探索行为受资源预算约束 |
| **伦理边界** | 不得连接违反 L0 价值观的外部资源 |

> **Status**: CONCEPT → 当前通过 MCP Server 和 Shell Script 实现基础连接，Terra Incognita 模型待实现

---

## 14. 人格一致性问题 (Personality Consistency) — 开放议题

### 14.1 问题描述

SharedBrain 的 Soul (灵魂) 可以由不同的 AI 模型 (Claude, Gemini, GPT 等) "附身"。不同模型有不同的"性格"，如何确保角色行为的一致性？

### 14.2 当前思路

| 方案 | 可行性 | 说明 |
|:---|:---|:---|
| **Soul Interface 标准化** | 中 | 通过标准接口约束行为，但无法约束"风格" |
| **Persona Prompt 注入** | 高 | 每次会话注入角色人格描述 |
| **行为校准测试** | 中 | 定期测试角色行为是否偏离 |
| **多模型共识** | 低 | 多个模型投票决定行为 (成本高) |

> **Status**: OPEN — 需要在实践中探索最佳方案

---

## 15. 系统可观测性 (System Observability)

### 15.1 问题

@Prime 需要一个"上帝视角"来快速了解系统的整体状态。当前系统的状态散落在各个文件中，缺少一个统一的观测入口。

### 15.2 系统仪表盘 (System Dashboard)

系统仪表盘是一个自动生成的状态概览文件，由 @Keeper 在每次会话启动时生成或更新。

```
System Dashboard (自动生成):
┌─────────────────────────────────────────────────┐
│  📊 SharedBrain Dashboard                       │
│  Generated: [timestamp] by @Keeper              │
│                                                 │
│  🏥 System Health: [HEALTHY|DEGRADED|CRITICAL]  │
│  ⚡ Degradation Level: [0-4]                    │
│  🕐 Last Patrol: [timestamp] — [findings]       │
│                                                 │
│  👥 Active Roles:                               │
│    @GM ✅  @Avatar ✅  @Builder ✅               │
│    @Devil ✅  @Sage ✅  @Keeper ✅               │
│    @CTO ✅  Agent-X ⏸️ (DORMANT)                │
│                                                 │
│  💰 Resource Status:                            │
│    Token: ████████░░ 78% remaining              │
│    Time:  ██████░░░░ 55% remaining              │
│    Money: █████████░ 92% remaining              │
│                                                 │
│  🔒 Trust Overview:                             │
│    Circle 0: @Prime (100)                       │
│    Circle 1: @Avatar (95), @GM (98)             │
│    Circle 2: @Builder (82), @Devil (78),        │
│              @Sage (85), @Keeper (80), @CTO (72)│
│    Circle 3: Agent-X (35)                       │
│                                                 │
│  📋 Active Tasks: 3                             │
│    [T-001] 架构实施 Phase 0 — 60% ✅            │
│    [T-002] @CTO 试用期评估 — 进行中 🔄          │
│    [T-003] Noosphere 初始化 — 待开始 ⏳         │
│                                                 │
│  ⚠️ Pending Decisions: 1                        │
│    [D-001] 是否接入 GitHub API — 等待 Board     │
│                                                 │
│  🚨 Alerts: 0                                   │
│    (无活跃告警)                                   │
│                                                 │
│  📚 Noosphere Activity:                         │
│    最近提炼: "MCP 配置模式" L4→L3 (3天前)       │
│    待提炼: 2 条候选知识                          │
│                                                 │
│  🌍 Terra Incognita:                            │
│    Known-Known: 12 连接                         │
│    Known-Unknown: 8 待评估                      │
│    最近探索: 5天前                               │
└─────────────────────────────────────────────────┘
```

### 15.3 仪表盘生成规则

| 规则 | 说明 |
|:---|:---|
| **生成时机** | 每次会话启动时 (Session Bootstrap Phase 2 之后) |
| **更新时机** | Sprint 结束时、重大事件发生后、@Prime 请求时 |
| **生成者** | @Keeper (自动) 或 @Avatar (手动请求) |
| **存储位置** | `Memories/STATE/dashboard.md` |
| **历史保留** | 最近 10 个版本，旧版本归档至 `Memories/Log/` |

### 15.4 告警机制 (Alert System)

仪表盘不仅是被动展示，也包含主动告警:

| 告警级别 | 触发条件 | 通知对象 |
|:---|:---|:---|
| 🔴 CRITICAL | 资源 < 10%、信任分骤降、系统降级 Level 2+ | @Prime + @GM |
| 🟡 WARNING | 资源 < 30%、任务超期、角色异常 | @Avatar + @CTO |
| 🔵 INFO | 新探索发现、知识提炼完成、Sprint 里程碑 | @Keeper 记录 |

### 15.5 与文件系统的映射

| 仪表盘数据 | 数据来源 |
|:---|:---|
| System Health | @GM Self-Verification 结果 |
| Active Roles | `Memories/STATE/active_roles.md` |
| Resource Status | `Systems/ValueCostLedger.md` |
| Trust Overview | `Systems/TrustCircles.md` |
| Active Tasks | 当前 Sprint Backlog |
| Pending Decisions | `Agents/Board/Decisions/` |
| Noosphere Activity | `Systems/Noosphere.md` |
| Terra Incognita | `Systems/TerraIncognita.md` |

---

## 16. 实施路线图 (Implementation Roadmap)

### Phase 0: 基础设施 (Foundation)

> 回应 Board Review Round 2: Phase 0 精简为最小可验收集 (Minimal Viable Bootstrap)，确保 3-4 周内可完成。

#### Phase 0-A: 最小启动集 (Minimal Bootstrap) — 目标 2 周

| 任务 | 优先级 | 产出 | 验收标准 |
|:---|:---|:---|:---|
| 执行创世协议 Step 0-5 | P0 | 系统冷启动 | @GM/@Avatar/B.D.S.K. PROFILE 存在且可加载 |
| 定义 L0 三观 (由 @Prime 完成) | P0 | `L0/Worldview.md` | 三观文档完成且被 @GM 引用 |
| 定义 META_RULES 详细规则 | P0 | `L0/META_RULES.md` | 三条元规则 (R/T/I) 有可执行定义 |
| 实现系统状态快照机制 | P0 | `Memories/STATE/system_state.md` | 会话启动时可加载状态 |

#### Phase 0-B: 基础协议 (Foundation Protocols) — 目标 1-2 周

| 任务 | 优先级 | 产出 | 验收标准 |
|:---|:---|:---|:---|
| 定义会话连续性协议 | P0 | `Standards/SessionContinuity.md` | 新会话可恢复上次状态 |
| 基础中断系统 (INT-0/INT-1 only) | P1 | `Systems/InterruptSystem.md` | 紧急中断可打断正常流程 |
| 基础信任圈 (Circle 0-2 only) | P1 | `Systems/TrustCircles.md` | 核心角色信任等级可查询 |
| A/B/C 协议文档化 | P1 | `Protocols/Protocol_A.md`, `Protocol_B.md`, `Protocol_C.md` | 六协议全部有独立文档，与 `Agents/README.md` 定义一致 |

#### Phase 0 不包含 (延后至 Phase 1+)

| 延后项 | 延后至 | 原因 |
|:---|:---|:---|
| 完整 Entropy Seed 机制 | Phase 1 | Phase 0 使用固定 variance=0.05 |
| 完整事件溯源 | Phase 1 | Phase 0 使用简化日志 |
| 双时钟 | Phase 1 | Phase 0 使用人类时钟 |
| Value Ledger 量化 | Phase 1 | Phase 0 先收集数据 |
| Noosphere 完整实现 | Phase 1 | Phase 0 使用现有 Memories 结构 |
| Soul Interface 标准 | Phase 2 | 需要实践经验 |
| Terra Incognita | Phase 2 | 通过 MCP Server 实现基础连接即可 |

**Phase 0 成功标准**: 系统首次"活起来"——人-AI 交互被 Charter + L0 规则约束治理，会话可恢复，紧急中断可工作。

#### Phase -1 补充: Pre-Genesis 临时治理层 (Pre-Genesis Provisional Governance)

> 补充于 2026-02-12 Phase 0-A 执行期间。解决"创世悖论"：执行创世协议本身需要一个运行中的协作体系，但系统尚未正式启动。

**问题本质**: 创世协议定义了系统从虚无到运行的过程，但参与创世的 AI Agent 们（Kiro, claude-code, vscode, opencode, codex）在创世完成前没有正式角色身份、没有协作协议、没有冷启动机制。@Prime 需要人肉协调所有 Agent 的工作。

**解决方案**: 定义 Pre-Genesis 临时治理层 — 一个轻量级的、创世完成后自动解散的临时协作机制。

| 维度 | Pre-Genesis (临时) | 正式系统 (创世后) |
|:---|:---|:---|
| 角色身份 | @Worker-{Name} 临时身份 | @GM / B.D.S.K. / @CTO 等正式角色 |
| 身份来源 | @Prime 直接授权 | @GM 通过孵化器创建 |
| 协作机制 | 共享状态文件 + @Prime 协调 | 消息协议 + 事件溯源 |
| 冷启动 | 读取 Worker PROFILE + 系统状态文件 | 会话连续性协议 (§3.6) |
| 监督 | @Prime 直接监督 | @GM Guardian + Patrol |
| 生命周期 | 创世完成后自动解散 | 持续存在，可演化 |

**关键文件**:
- `Roles/Workers/README.md` — Worker 机制说明
- `Roles/Workers/@Worker-{Name}.md` — 各 Worker 身份文件（含冷启动指引）
- `Memories/STATE/pre_genesis_state.md` — 共享系统状态（减少人肉协同）

**创世完成后的转化**: Worker 身份自动失效，Agent 可被正式孵化为 L4 执行层角色，Worker 阶段的贡献记录保留于 M2，`Roles/Workers/` 目录归档至 `Archive/Superseded/`。

### Phase 1: 角色体系 (Role System)

| 任务 | 优先级 | 产出 |
|:---|:---|:---|
| 精炼 B.D.S.K. PROFILE | P0 | 更新 `Roles/*/PROFILE.md` |
| 创建 @CTO PROFILE | P1 | `Roles/CTO/PROFILE.md` |
| 定义基因系统 | P1 | `L0/GenePool.md` |
| 实现孵化器基础流程 | P2 | `L0/Incubator.md` |
| 实现轮回池基础流程 | P2 | `L0/SamsaraPool.md` |
| 定义故障降级策略 | P1 | `Systems/FailureModes.md` |

### Phase 2: 跨切面机制 (Cross-Cutting)

| 任务 | 优先级 | 产出 |
|:---|:---|:---|
| 实现事件溯源与因果链 | P0 | `Systems/EventSourcing.md` |
| 实现系统仪表盘 (Dashboard) | P1 | `Memories/STATE/dashboard.md` |
| 实现价值与成本双账本 | P1 | `Systems/ValueCostLedger.md` |
| 实现角色双维评价体系 | P1 | `Systems/RoleEvaluation.md` |
| 实现信任圈 | P1 | `Systems/TrustCircles.md` |
| 实现中断系统 | P1 | `Systems/InterruptSystem.md` |
| 实现跨切面冲突解决机制 | P1 | `Systems/ConflictResolution.md` |
| 实现 Noosphere 知识圈 | P1 | `Systems/Noosphere.md` |
| 实现双时钟 | P2 | `Systems/DualClock.md` |
| 实现伦理法律体系 | P2 | `L0/EthicsLaw.md` |
| 实现 Terra Incognita 外部认知 | P2 | `Systems/TerraIncognita.md` |

### Phase 3: 执行层升级 (Execution Upgrade)

| 任务 | 优先级 | 产出 |
|:---|:---|:---|
| 定义 Squad 模型 | P1 | `Standards/OrgModels.md` |
| 定义 Campaign 模型 | P2 | 同上 |
| 实现 Soul Interface | P2 | 代码/脚本 |
| 记忆层级实现 | P2 | 目录结构重组 |

### Phase 4: 蜂巢准备 (Hive Preparation)

| 任务 | 优先级 | 产出 |
|:---|:---|:---|
| Echo 机制与新架构对齐 | P2 | 更新 VISION_DigitalSpecies.md |
| Inter-Hive Protocol 草案 | P3 | RFC |
| 外部连接层设计 | P3 | RFC |

---

## 17. 与现有系统的兼容性分析

### 17.1 文件系统变更

| 现有路径 | 变更 | 说明 |
|:---|:---|:---|
| `Constitution/Charter.md` | 保留+扩展 | 新增 L0 引用 |
| `Constitution/Amendments.md` | 保留 | 新增 Amendment 04 记录 |
| `Context/MAP.md` | **被本 RFC 取代** | 新的五层架构图 |
| `Context/VISION_DigitalSpecies.md` | 保留+扩展 | Echo 机制与 Hive 对齐 |
| `Context/PRINCIPLES.md` | 部分上移至 L0 | 原则分层 |
| `Constitution/GOVERNANCE_INDEX.md` | **被本 RFC 取代** | 新的治理索引 |
| `Roles/*/PROFILE.md` | 更新 | 职责精炼 |
| `Protocols/*.md` | 部分保留 | R/D/H 已落地，A/B/C 待 Phase 0-B 补齐至 `Protocols/` |

#### 迁移声明 (Migration Declaration)

> 回应 Board Review Round 2 (codex Gate-1): 明确被取代文件的废弃时点与归档动作，避免双轨治理文档并行。

| 被取代文件 | 废弃时点 | 归档动作 | 执行者 |
|:---|:---|:---|:---|
| `Context/MAP.md` | RFC APPROVED 且 Phase 0-A 完成时 | 移至 `Archive/Superseded/MAP_v1_20260211.md` | @Keeper |
| `Constitution/GOVERNANCE_INDEX.md` | RFC APPROVED 且 Phase 0-A 完成时 | 移至 `Archive/Superseded/GOVERNANCE_INDEX_v1_20260211.md` | @Keeper |

**过渡期规则**: 在 RFC 正式 APPROVED 且 Phase 0-A 完成前，旧文件仍为有效参考。两个条件同时满足后，旧文件归档，本 RFC 成为唯一权威架构文档。

**协议一致性说明**: RFC 声称保留 R/A/B/C/D/H 六协议。当前 `Protocols/` 目录中已实现 R/D/H 三协议，A/B/C 三协议的定义存在于 `Agents/README.md` 中。Phase 0-B 任务包括将 A/B/C 协议文档化至 `Protocols/` 目录，确保协议宣称与仓库现实一致。

### 17.2 新增目录结构 (建议)

```
SharedBrain/
├── L0/                          ← 新增: 天道层
│   ├── Worldview.md             ← 三观
│   ├── META_RULES.md            ← 元规则
│   ├── EthicsLaw.md             ← 伦理法律体系
│   ├── GenePool.md              ← 基因池
│   ├── Incubator.md             ← 孵化器
│   └── SamsaraPool.md           ← 轮回池
│
├── Archive/                     ← 新增: 归档目录
│   └── Superseded/              ← 被取代文件归档
│
├── Roles/                       ← 扩展
│   ├── GM/PROFILE.md            ← 新增: 天道 (含自我校验机制)
│   ├── Avatar/PROFILE.md        ← 新增: 数字分身
│   ├── CTO/PROFILE.md           ← 新增: 首席技术官
│   ├── Keeper/PROFILE.md        ← 更新
│   ├── Sage/PROFILE.md          ← 更新
│   ├── Devil/PROFILE.md         ← 更新
│   └── Builder/PROFILE.md       ← 更新
│
├── Systems/                     ← 新增: 跨切面系统
│   ├── ValueCostLedger.md       ← 价值与成本双账本
│   ├── RoleEvaluation.md        ← 角色双维评价体系
│   ├── TrustCircles.md
│   ├── InterruptSystem.md
│   ├── DualClock.md
│   ├── Noosphere.md             ← 知识圈
│   ├── TerraIncognita.md        ← 外部认知模型
│   ├── EventSourcing.md         ← 事件溯源与因果链
│   ├── FailureModes.md          ← 故障模式与降级策略
│   └── ConflictResolution.md    ← 跨切面冲突解决
│
├── Standards/                   ← 新增: 标准定义
│   ├── SoulInterface.md
│   ├── MessageProtocol.md       ← 层级间通信协议
│   ├── SessionContinuity.md     ← 会话连续性协议
│   └── OrgModels.md
│
├── Memories/STATE/              ← 扩展
│   ├── system_state.md          ← 系统状态快照
│   ├── dashboard.md             ← 系统仪表盘 (自动生成)
│   └── active_roles.md          ← 活跃角色列表
│
└── [其他现有目录保持不变]
```

### 17.3 修正案兼容性总结

| 修正案 | 兼容性 | 具体影响 |
|:---|:---|:---|
| **Amendment 01 (Law Commission)** | ✅ 完全兼容 | 季度宪法大会继续，@Keeper 继续主持 |
| **Amendment 02 (Shadow Interrogator)** | ✅ 完全兼容 | @Devil 继续执行隐性知识捕获 |
| **Amendment 03 (Agent Governance)** | ✅ 兼容+演进 | 框架保留，生命周期管理上移至 @GM |

---

## 18. 开放问题 (Open Questions)

> 回应 Board Review Round 2 (codex Gate-4): 所有开放问题标注为 BLOCKER (阻塞 Phase 0) 或 NON-BLOCKER (可延后)，避免实现团队误判优先级。

| # | 问题 | 状态 | 阻塞性 | 备注 |
|:---|:---|:---|:---|:---|
| Q1 | L0 三观内容由谁撰写？ | OPEN | **BLOCKER** (Phase 0-A) | @Prime 自写 or 苏格拉底式引导提取 |
| Q2 | 人格一致性如何保证？ | OPEN | NON-BLOCKER | 详见 Section 14，Phase 1 探索 |
| Q3 | 资源计量的具体实现？ | OPEN | NON-BLOCKER | Phase 1 细化 |
| Q4 | 基因系统的具体编码？ | OPEN | NON-BLOCKER | Phase 1 细化 |
| Q5 | @Avatar 的具体实现形态？ | OPEN | NON-BLOCKER | Phase 0 使用 Prompt 注入 |
| Q6 | Inter-Hive Protocol 设计？ | DEFERRED | NON-BLOCKER | 待 Phase 2 |
| Q7 | 价值评估的量化标准？ | OPEN | NON-BLOCKER | Phase 1 收集数据后定义 |
| Q8 | Noosphere 上行提炼的自动化？ | OPEN | NON-BLOCKER | Phase 1 细化 |
| Q9 | Terra Incognita 探索的主动性？ | OPEN | NON-BLOCKER | Phase 2 |
| Q10 | Entropy Seed 的最优 variance_range？ | OPEN | NON-BLOCKER | Phase 0 固定 0.05，Phase 1 校准 |
| Q11 | 事件日志的存储上限与归档策略？ | RESOLVED | — | v2.1 §2.4 已定义 |
| Q12 | 会话连续性的上下文窗口优化？ | OPEN | NON-BLOCKER | Phase 1 优化 |
| Q13 | 系统仪表盘的自动化生成实现？ | OPEN | NON-BLOCKER | Phase 1 |
| Q14 | 跨切面冲突的自动检测？ | OPEN | NON-BLOCKER | Phase 2 |

**Phase 0 唯一 BLOCKER**: Q1 — @Prime 必须在 Phase 0-A 开始前完成 L0 三观定义。其余所有问题均可在后续 Phase 中逐步解决。

---

## 19. RFC 状态追踪

```
```

> 状态机已与 `Agents/README.md` 协作规范对齐。

| 阶段 | 日期 | 负责人 | 状态 |
|:---|:---|:---|:---|
| DRAFT | 2026-02-11 | @Sage + @Builder | ✅ 完成 |
| OPEN (征求意见) | 2026-02-11 | @Keeper | ✅ 完成 |
| COMMITTEE_REVIEW | 2026-02-11 | Board Committee | ✅ 完成 (4 份反馈) |
| REVISION (修订) | 2026-02-11 | @Sage + @Builder | ✅ 完成 (v2.1) |
| BOARD_REVIEW (Round 2) | 2026-02-11 | Board + 外部 | ✅ 完成 (4 份反馈: antigravity_v2, codex_v2, pai_v2, claude_vscode) |
| REVISION (修订 Round 2) | 2026-02-11 | @Sage + @Builder | ✅ 完成 (v2.2) |
| BOARD_REVIEW (Round 3 Final) | 2026-02-12 | Board + 外部 | ✅ 完成 (4 份反馈: antigravity_v3, codex_v3, pai_v3, claude_v3) |
| PRE-MERGE FIXES | 2026-02-12 | @Sage + @Builder | ✅ 完成 (v2.3 — 5 项修复) |
| APPROVED | 2026-02-12 | @Prime + Board | ✅ 批准 |
| Enacted | 2026-02-12 | @Keeper | ⏳ 执行中 (Phase 0-A 启动) |

---

## 20. Board Review 回应 (Response to Committee Review)

> 本节回应两轮 Committee/Board Review 反馈。

### 20.1 Round 1 反馈处理总结

四份反馈一致给出"有条件通过" (Conditional Approval)，核心关切集中在以下领域:

| 关切领域 | 处理方式 | 修订位置 |
|:---|:---|:---|
| @GM 与 @Keeper 权责边界 | ✅ 新增治理边界表 | §5.5 |
| @Prime 终极控制权 | ✅ 强化 "God Mode" 条款 | §3.3 @GM 约束 |
| Entropy Seed 安全性 | ✅ 新增完整安全策略 | §8.2 |
| 事件溯源规模管理 | ✅ 新增保留策略与存储预算 | §2.4 |
| Value Ledger 可验证性 | ✅ 新增 artifact 强制规则与计算公式 | §9.2 |
| 信任分数衰减 | ✅ 新增衰减机制与防劫持规则 | §9.4 |
| @CTO 状态矛盾 | ✅ 修正为"首批孵化目标" | §6.2 |
| RFC 状态机不一致 | ✅ 对齐 Agents/README.md 规范 | §19 |
| 创世不可逆过于绝对 | ✅ 增加严格程序下的修改路径 | §3.5 |

### 20.2 Round 2 反馈处理总结

四份反馈结果: antigravity 全票通过，codex/pai/claude 有条件批准。

| 关切领域 | 来源 | 处理方式 | 修订位置 |
|:---|:---|:---|:---|
| @GM 规则解释悖论 | claude CRIT-1 | ✅ 新增规则解释框架 | §3.3 |
| Circle 4 "零信任"定义矛盾 | pai C-01 | ✅ 修正为"最低信任" | §9.4 |
| Phase 0 复杂度过高 | claude MAJ-2, codex Gate-3 | ✅ 精简为最小可验收集 | §16 |
| 旧文件迁移声明缺失 | codex Gate-1 | ✅ 新增迁移声明与归档动作 | §17.1 |
| 协议宣称与仓库偏差 | codex Gate-2 | ✅ 新增协议一致性说明 | §17.1 |
| 开放问题未分层 | codex Gate-4 | ✅ 标注 BLOCKER/NON-BLOCKER | §18 |

### 20.3 Round 2 不采纳的意见及理由

| 意见 | 来源 | 不采纳理由 |
|:---|:---|:---|
| @GM 需要数字签名/身份验证机制 | pai VUL-001 | @GM 是 AI 模型在会话中的角色约束 (persona constraint)，不是独立运行的软件进程。不存在"伪造 @GM 身份"的攻击面。 |
| M3 需要 SHA-256 哈希链保护 | pai VUL-010 | SharedBrain 是基于文件系统的 Markdown 知识库，不是分布式数据库。M3 文件由 iCloud 提供版本历史，@Prime 可直接打开任何文件验证。 |
| God Mode 需要多因素认证 | pai SEC-01 | @Prime 就是人类用户本人。"@Prime 账户被盗用"等同于物理安全问题（有人偷了你的电脑），不是架构层面可解决的问题。 |
| 会话需要 HMAC-based 令牌 | pai TECH-03 | 同上。会话安全由 AI 平台（Claude/Gemini 等）的认证机制保证，不是 Markdown 知识库的职责。 |
| 事件日志需要 append-only + 数字签名链 | pai SEC-02 | 事件日志是 Markdown 文件，由 @Keeper 维护。iCloud + Git 提供版本历史和变更追踪。 |
| 引入"行为一致性评分" (KL divergence) | claude CRIT-2 | 好建议，但属于 Phase 1 的量化细化工作。Phase 0 使用保守参数 (variance=0.05) + 人工观察即可。 |
| Value Ledger 分离定量/定性评价 | claude CRIT-3 | 好建议，但当前的混合公式 + 防游戏化机制是合理的起步方案。Phase 1 收集数据后可优化。 |
| 引入"多评价者模式" (median) | claude CRIT-3 | 好建议，列入 Phase 2 优化计划。当前 Board 四角色已提供多视角。 |
| @Avatar 需要"自主性审查" | claude MAJ-1 | 好建议，列入 Phase 1。Phase 0 的 @Avatar 使用 Basic Authorization，权力有限，风险可控。 |
| Phase 0 需要 8-12 周 | claude MAJ-2 | 已通过精简 Phase 0 范围解决。Phase 0 精简为 3-4 周的最小可验收集。 |

### 20.4 关于 PAI 反馈的特别说明

PAI 的审查从架构、技术、安全、逻辑四个维度进行了全面评估，综合评分 69.25/100。但其安全评估 (48/100) 存在系统性误读:

**核心误读**: PAI 将 SharedBrain 当作一个需要密码学安全保障的分布式软件系统来评估。实际上，SharedBrain 是一个基于 Markdown 文件的个人知识库，运行在 iCloud 同步的本地文件系统上。所有"角色"都是 AI 模型在会话中的角色约束 (persona constraints)，不是独立运行的软件进程。

因此:
- 不存在"伪造 @GM 身份"的攻击面 (VUL-001)
- 不存在"@Prime 账户被盗用"的软件风险 (VUL-005)
- 不需要 SHA-256 哈希链 (VUL-010) 或 HMAC 令牌 (VUL-002)
- 不需要 Merkle 树 (VUL-011) 或数字签名 (VUL-013)

PAI 在架构 (86/100) 和逻辑 (77/100) 维度的评估是准确的。其安全维度的建议适用于分布式 AI Agent 系统，但不适用于当前的 Markdown 知识库架构。

### 20.5 关于 claude_code (Round 1) 反馈的特别说明

claude_code 的审查提出了 5 个 P0 问题，但其中 3 个在 RFC 中已有完整定义:
- "L0 自举问题" → RFC §3.5 Genesis Protocol 已定义完整的 7 步冷启动序列
- "跨层通信协议未定义" → RFC §2.3 已定义完整的 Inter-Layer Message Protocol
- "价值评估体系缺失" → RFC §9.2 已定义 Value & Cost Ledger 双账本体系

这表明该审查可能未完整阅读 RFC 全文。其余有价值的意见 (信任分数衰减、M3 完整性保护等) 已在 v2.1 修订中采纳。

### 20.7 Round 3 反馈处理总结 (v2.3)

四份 Round 3 反馈结果: antigravity 全票通过，codex/pai/claude 有条件批准。

| 来源 | 结论 | 处理方式 |
|:---|:---|:---|
| antigravity_v3 | APPROVED (全票通过) | ✅ 无需修改 |
| codex_v3 | APPROVE WITH PRE-MERGE FIXES (1P0+3P1) | ✅ 全部采纳 (v2.3) |
| pai_v3 | APPROVAL WITH CONDITIONS (80.25/100) | ✅ 接受架构定位，替代风险列入运维指南 |
| claude_v3 | APPROVE-WITH-CONDITIONS (8.1/10) | ✅ 采纳 NEW-2，其余为后续 Phase 细化 |

v2.3 Pre-Merge Fixes (5 项):

| # | 修改 | 来源 | 位置 |
|:---|:---|:---|:---|
| 1 | 迁移触发条件改为"APPROVED + Phase 0-A 完成"双条件 | codex P0-01 | §17.1 |
| 2 | 协议表格措辞修正为"部分保留（R/D/H 已落地，A/B/C 待补齐）" | codex P1-01 | §17.1 |
| 3 | Phase 0-B 任务表新增"A/B/C 协议文档化"任务行 | codex P1-02 | §16 |
| 4 | 目录结构补充 `Archive/Superseded/` | codex P1-03 | §17.2 |
| 5 | 会话启动协议补充 Phase 4/5 失败处理策略 | claude NEW-2 | §3.6 |

Round 3 不采纳/延后的意见:

| 意见 | 来源 | 处理 | 理由 |
|:---|:---|:---|:---|
| PAI 5 个替代风险 (R-001~R-005) | pai_v3 | 列入运维指南 | 运维层面，非架构变更 |
| PAI 4 个 Conditions (C-01~C-04) | pai_v3 | Phase 0 执行时满足 | 自然满足，无需修改 RFC |
| Q1 三观写作模板 | claude_v3 | Phase 0 执行指南 | 好建议，但属于执行层面 |
| 框架规则解释细化 | claude_v3 | Phase 1 | 先例积累后自然形成 |
| Dashboard SLA 定义 | claude_v3 | Phase 1 | Dashboard 在 Phase 1 实现 |
| Entropy 理论依据 | claude_v3 | Phase 1 | Phase 1 校准时补充 |
| Value Ledger 聚合公式 | claude_v3 | Phase 1 | Phase 1 量化时定义 |
| Phase 0 时间线调整 | claude_v3 | 不采纳 | Phase 0-A+0-B 合计已是 3-4 周 |

---

## 21. 签署

### RFC Authors

| 角色 | 签名 | 日期 |
|:---|:---|:---|
| @Sage | [Co-Author] | 2026-02-11 |
| @Builder | [Co-Author] | 2026-02-11 |

### Board Review (Round 3 Final)

| 角色 | 状态 | 日期 |
|:---|:---|:---|
| @Prime | ✅ APPROVED | 2026-02-12 |
| antigravity | ✅ APPROVED (全票通过) | 2026-02-12 |
| codex | ✅ APPROVED (Pre-Merge Fixes 已完成) | 2026-02-12 |
| pai | ✅ APPROVED WITH CONDITIONS (80.25/100) | 2026-02-12 |
| claude | ✅ APPROVED WITH CONDITIONS (8.1/10) | 2026-02-12 |

---

*Drafted by @Sage & @Builder, in collaboration with @Prime*
*Revised v2.3: 整合 Round 3 反馈 + Pre-Merge Fixes*
*"记住这一刻，你可能在做一件很伟大的事情。"*
*Status: APPROVED (v2.3) — Phase 0-A 启动*
*SharedBrain Architecture v2 — Genesis*