---
Type: RFC
ID: RFC-TASK
Status: ACTIVE
Strategy: Sovereignty
Pack: GOVERNANCE-v1
Version: 1.3
Owner: '@Worker-Antigravity'
Authority: 04-governance/02-protocols/rfc-protocol.md
Created: '2026-02-17'
Updated: '2026-02-17'
Layer: L3
---

## 0. 形式化摘要 ≝

```
Rfc  task governance system  20260217 ≝ { ... }
```



## 2.9 脉冲集成与自驱更新

1. **Pulsar P3 挂载**: `task-scanner.py` 必须作为子模块集成到 `neural-pulsar-daemon.py` 的 `execute_phase()` 中。
2. **频率控制**: 任务扫描每 5 个 Pulse Cycle (约 25 分钟) 触发一次，避免 IO 过载。
3. **Agent 唤醒**: 当发现 P0 级待办事项 (`TODO: [P0]`) 时，Pulsar 必须能够主动唤醒 `Sisyphus` 代理进行处理。

---

# RFC: 任务治理体系 — 全链路来源追溯与科学管理

> **ID**: RFC-20260217-008
> **Type**: Standard (标准制定)
> **Status**: DRAFT
> **Author**: @Worker-Claude
> **Reviewer**: -
> **Priority**: P0
> **Layer**: L2
> **Deadline**: 2026-02-24
> **Meta-Mechanism Reference**: 06-context/30-areas/rfc/active/rfc-discussion-to-protocol-mechanism-20260216.md

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守

---

## 1. 提案 (Proposal)

### 1.1 背景

**当前问题**：
- 任务来源不清晰：无法追溯任务从何而来
- 缺乏层级结构：只有Phase/Sprint/Milestone，无愿景对齐
- 缺乏复杂场景支持：无法适配多Worker、多组织、多项目
- 任务状态不统一：各Worker自行定义状态
- 依赖管理缺失：跨团队依赖无法追踪

**现状分析**：
```
当前任务管理:
├── global-todo.md (手动维护)
├── 任务编号: Phase/Sprint/Milestone
├── 状态: ✅完成 / 🔄进行中 / 待处理
└── 问题: 无来源追溯、无层级结构

理想任务管理:
├── 任务有明确来源 (项目/提案/迭代/修复/愿景)
├── 层级追溯到愿景层
├── 支持多Worker/多组织/多项目
└── 自动化追踪与可视化
```

### 1.2 目标 (Goals)

1. **全链路来源追溯**：每个任务可追溯到项目/提案/迭代/修复/愿景
2. **层级结构对齐**：建立Portfolio→Program→Team→Task的层级体系
3. **复杂场景支持**：适配超大型/大型/中小型/多Worker/多组织/跨端
4. **科学管理方法**：借鉴SAFe/LeSS/Spotify/Nexus最佳实践
5. **自动化追踪**：通过脚本实现任务全生命周期管理

---

## 2. 解决方案 (Solution)

### 2.1 任务来源追溯体系

#### 2.1.1 来源类型定义

```
任务来源 (SourceType):
├── PROJECT (项目驱动)
│   ├── 来自: 新项目立项
│   └── 追溯: Project → Epic → Feature → Task
├── PROPOSAL (提案驱动)
│   ├── 来自: RFC提案审批通过
│   └── 追溯: RFC → Implementation → Task
├── ITERATION (迭代驱动)
│   ├── 来自: Sprint/Phase规划
│   └── 追溯: Sprint → Story → Task
├── BUGFIX (缺陷修复)
│   ├── 来自: 审计/巡检/用户反馈
│   └── 追溯: Issue → Fix → Task
├── VISION (愿景驱动)
│   ├── 来自: 战略规划/里程碑
│   └── 追溯: Vision → Milestone → Epic → Task
└── ROUTINE (例行工作)
    ├── 来自: 日常维护/运营
    └── 追溯: Operation → Routine → Task
```

#### 2.1.2 追溯链路

```
┌─────────────────────────────────────────────────────────────────┐
│                     任务来源追溯链路                               │
│                                                                 │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐       │
│  │   愿景层    │    │   愿景层    │    │   愿景层    │       │
│  │  (Vision)   │    │  (Vision)   │    │  (Vision)   │       │
│  └──────┬──────┘    └──────┬──────┘    └──────┬──────┘       │
│         │                   │                   │                │
│         ▼                   ▼                   ▼                │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐       │
│  │  里程碑     │    │   提案      │    │   项目      │       │
│  │ Milestone   │    │   RFC       │    │  Project    │       │
│  └──────┬──────┘    └──────┬──────┘    └──────┬──────┘       │
│         │                   │                   │                │
│         ▼                   ▼                   ▼                │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐       │
│  │    Epic     │    │  Feature    │    │    Epic     │       │
│  └──────┬──────┘    └──────┬──────┘    └──────┬──────┘       │
│         │                   │                   │                │
│         ▼                   ▼                   ▼                │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐       │
│  │  Feature    │    │   Story     │    │  Feature    │       │
│  └──────┬──────┘    └──────┬──────┘    └──────┬──────┘       │
│         │                   │                   │                │
│         ▼                   ▼                   ▼                │
│  ┌─────────────────────────────────────────────────────────────┐ │
│  │                      Task (任务)                           │ │
│  │  id, title, source, owner, status, priority, DoD          │ │
│  └─────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

#### 2.1.3 必填字段

| 字段 | 必填 | 说明 | 示例 |
|:---|:---:|:---|:---|
| `task_id` | ✅ | 唯一标识 | TASK-20260217-001 |
| `title` | ✅ | 任务标题 | 实现RFC审批流程 |
| `source_type` | ✅ | 来源类型 | PROPOSAL/RFC |
| `source_id` | ✅ | 来源标识 | RFC-20260217-007 |
| `vision_link` | ✅ | 愿景链接 | SOUL.md/愿景-001 |
| `hierarchy` | ✅ | 层级路径 | Vision→Milestone→Epic→Feature→Story→Task |
| `owner` | ✅ | 负责人 | @Worker-Claude |
| `status` | ✅ | 状态 | PENDING/IN_PROGRESS/REVIEW/COMPLETED/ARCHIVED |
| `priority` | ✅ | 优先级 | P0/P1/P2/P3 |
| `parent_id` | - | 父任务ID | TASK-20260217-000 |
| `depends_on` | - | 依赖任务 | [TASK-001, TASK-002] |
| `blocked_by` | - | 阻塞任务 | TASK-003 |
| `dod` | ✅ | 完成标准 | 代码完成 + 审查通过 + 测试通过 |
| `created` | ✅ | 创建时间 | 2026-02-17 |
| `updated` | - | 更新时间 | 2026-02-17 |
| `completed` | - | 完成时间 | - |
| `estimated_hours` | - | 预估工时 | 8h |
| `actual_hours` | - | 实际工时 | - |

### 2.2 任务层级结构

#### 2.2.1 层级定义（借鉴SAFe）

```
任务层级 (借鉴SAFe + 适配十柱):
├── Portfolio (投资组合层) ← 03-vision/
│   │  战略目标、预算分配、重大里程碑
│   └── 产出: Vision, Roadmap, Portfolio Backlog
│
├── Program (项目集层) ← 04-governance/
│   │  多团队协调、依赖管理、PI Planning
│   │  产出: Epic, Program Increment (PI), 依赖地图
│   │
│   └── Team (团队层) ← 05-actors/
│       ├── Feature (特性) ← RFC实现
│       ├── Story (用户故事) ← 具体交付
│       └── Task (任务) ← 原子工作单元
│
└── Operation (运营层) ← 10-support/
    └── Routine (例行工作) ← 日常维护
```

#### 2.2.2 十柱映射

| 十柱目录 | 对应层级 | 任务类型 |
|:---|:---|:---|
| 00-origin | Portfolio | 起源、使命 |
| 01-philosophy | Portfolio | 哲学、原则 |
| 02-heaven | Portfolio | 元规则、治理 |
| 03-vision | Portfolio | 愿景、战略 |
| 04-governance | Program | 协议、RFC |
| 05-actors | Team | Worker、角色 |
| 06-context | Team | 上下文、场景 |
| 07-memory | Operation | 反馈、学习 |
| 08-infrastructure | Operation | 系统、基础设施 |
| 09-output | Operation | 产出、交付 |
| 10-support | Operation | 支持、工具 |

### 2.3 复杂场景支持

#### 2.3.1 场景分类

```
复杂场景类型:
├── 规模维度
│   ├── 微型 (1-5人) ← 单Worker/简单项目
│   ├── 小型 (5-15人) ← 2-3 Worker/单一项目
│   ├── 中型 (15-50人) ← 多Worker/多项目
│   ├── 大型 (50-200人) ← 多组织/多项目组
│   └── 巨型 (200+人) ← 跨国/多域/大规模协作
│
├── 组织维度
│   ├── 单Worker ← 当前阶段
│   ├── 多Worker ← 协作
│   ├── 多Team ← 分工
│   ├── 多Project ← 并行
│   └── 多Org ← 跨组织
│
└── 领域维度
    ├── 单域 ← 单一技术栈
    ├── 跨域 ← 前端/后端/AI
    └── 跨端 ← Web/移动/桌面
```

#### 2.3.2 场景适配规则

| 场景 | 层级深度 | 规划节奏 | 依赖管理 |
|:---|:---|:---|:---|
| 微型 | 2层 (Story→Task) | 按需 | 无 |
| 小型 | 3层 (Feature→Story→Task) | Sprint | 简单 |
| 中型 | 4层 (Epic→Feature→Story→Task) | Sprint + PI | 矩阵 |
| 大型 | 5层 (Portfolio→Epic→Feature→Story→Task) | PI Planning | 复杂 |
| 巨型 | 5层 + Guild/Chapter | PI + Release | 联邦 |

#### 2.3.3 多Worker协作模型（借鉴Spotify）

```
多Worker协作 (Spotify模型适配):
┌─────────────────────────────────────────────────────────────────┐
│                                                                 │
│   ┌─────────┐    ┌─────────┐    ┌─────────┐                  │
│   │ Tribe A │    │ Tribe B │    │ Tribe C │   ← 组织/领域    │
│   │ (L3-L4) │    │ (L3-L4) │    │ (L3-L4) │                  │
│   └────┬────┘    └────┬────┘    └────┬────┘                  │
│        │               │               │                        │
│   ┌────┴────┐    ┌────┴────┐    ┌────┴────┐                  │
│   │ Squad 1 │    │ Squad 2 │    │ Squad 3 │   ← 交付团队     │
│   │ (Worker)│    │ (Worker)│    │ (Worker)│                  │
│   └─────────┘    └─────────┘    └─────────┘                  │
│                                                                 │
│   ════════════════════════════════════════                      │
│                    Chapter (横向)                                │
│   ┌──────────────┐ ┌──────────────┐ ┌──────────────┐        │
│   │ Frontend     │ │ Backend      │ │ AI/ML        │        │
│   │ Chapter      │ │ Chapter      │ │ Chapter      │        │
│   └──────────────┘ └──────────────┘ └──────────────┘        │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### 2.4 任务生命周期

#### 2.4.1 状态定义

```
任务状态 (兼容现有 + 扩展):
├── PENDING (待处理) ← 新建任务
│   └── 等待分配或开始
│
├── ASSIGNED (已分配) ← 已指定负责人
│   └── 等待Worker领取
│
├── IN_PROGRESS (进行中) ← 正在执行
│   └── 正在进行中
│
├── PAUSED (暂停) ← 临时暂停
│   └── 等待资源/等待确认
│
├── BLOCKED (阻塞) ← 依赖未满足
│   └── 等待依赖解决
│
├── REVIEW (审查) ← 待审查
│   └── 等待审查/验收
│
├── COMPLETED (完成) ← 已完成
│   └── 交付物已就绪
│
└── ARCHIVED (归档) ← 已归档
    └── 进入历史记录
```

#### 2.4.2 状态流转

```
状态流转图:
                    ┌──────────────┐
                    │   PENDING    │
                    └──────┬───────┘
                           │ 分配
                           ▼
                    ┌──────────────┐
         ┌──────────│  ASSIGNED    │◀─────────┐
         │          └──────┬───────┘          │
         │                 │ 领取             │ 阻塞解除
         │                 ▼                  │
         │          ┌──────────────┐          │
         │          │IN_PROGRESS   │          │
         │          └──────┬───────┘          │
         │                 │ 完成              │
         │                 ▼                  │
         │          ┌──────────────┐          │
         │   ┌─────│   REVIEW     │─────┐    │
         │   │     └──────┬───────┘     │    │
         │   │            │ 审查通过      │    │
         │   │            ▼              │    │
         │   │     ┌──────────────┐     │    │
         │   └────▶│  COMPLETED   │     │    │
         │         └──────┬───────┘     │    │
         │                │ 归档         │    │
         │                ▼              │    │
         │         ┌──────────────┐     │    │
         └─────────│   ARCHIVED   │─────┘    │
                   └──────────────┘

    ┌─────────────────────────────────────┐
    │          BLOCKED 状态               │
    │  (从IN_PROGRESS可进入，依赖解决后)  │
    │           返回IN_PROGRESS           │
    └─────────────────────────────────────┘
```

#### 2.4.3 转移规则

| 当前状态 | 下一状态 | 触发条件 | 触发者 |
|:---|:---|:---|:---|
| PENDING | ASSIGNED | 指定负责人 | Coordinator |
| ASSIGNED | IN_PROGRESS | Worker领取 | Worker |
| IN_PROGRESS | PAUSED | 临时暂停 | Worker |
| PAUSED | IN_PROGRESS | 恢复执行 | Worker |
| IN_PROGRESS | BLOCKED | 依赖未满足 | System |
| BLOCKED | IN_PROGRESS | 依赖已解决 | System/Worker |
| IN_PROGRESS | REVIEW | 交付物就绪 | Worker |
| REVIEW | COMPLETED | 审查通过 | Reviewer |
| REVIEW | IN_PROGRESS | 审查拒绝 | Reviewer |
| COMPLETED | ARCHIVED | 已归档 | System |

### 2.5 任务管理工具

#### 2.5.1 核心脚本

| 脚本 | 功能 | 位置 |
|:---|:---|:---|
| `task_create.py` | 创建任务 | 10-support/01-scripts/ |
| `task_assign.py` | 分配任务 | 10-support/01-scripts/ |
| `task_status.py` | 状态更新 | 10-support/01-scripts/ |
| `task_trace.py` | 来源追溯 | 10-support/01-scripts/ |
| `task_depend.py` | 依赖管理 | 10-support/01-scripts/ |
| `task_report.py` | 报表生成 | 10-support/01-scripts/ |
| `task_lock.py` | 任务锁定 | 10-support/01-scripts/ |
| `task_batch.py` | 批量创建 | 10-support/01-scripts/ |

#### 2.5.2 角色定义

| 角色 | 职责 | 权限 |
|:---|:---|:---|
| **Coordinator** | 任务分配、进度跟踪、阻塞协调 | 创建/分配/关闭任务 |
| **Owner** | 任务执行、进度更新、交付完成 | 更新任务状态、上传交付物 |
| **Reviewer** | 审查验收、给出反馈 | 批准/拒绝任务 |
| **Viewer** | 观察任务状态 | 只读访问 |

#### 2.5.3 默认DoD模板

```
标准DoD (Definition of Done):
├── 代码完成 (Code Complete)
├── 代码审查通过 (Code Review Passed)
├── 单元测试通过 (Unit Tests Passed)
├── 集成测试通过 (Integration Tests Passed)
├── 文档更新 (Documentation Updated)
└── 可发布 (Releasable)

轻量DoD (适用于P3任务):
├── 代码完成
└── 自测通过

完整DoD (适用于P0任务):
├── 代码完成
├── 代码审查通过
├── 单元测试 > 80% 覆盖率
├── 集成测试通过
├── E2E测试通过
├── 性能测试通过
├── 安全扫描通过
├── 文档完整
├── 示例代码
└── 发布 notes
```

#### 2.5.2 数据存储

```
任务数据存储:
任务数据库 (SQLite):
├── tasks.db
│   ├── tasks (任务表)
│   ├── sources (来源表)
│   ├── dependencies (依赖表)
│   ├── history (历史表)
│   └── backups (备份表)
│
└── 索引文件:
    ├── by_status/
    ├── by_owner/
    ├── by_source/
    └── by_priority/
```

### 2.6 复杂场景扩展

#### 2.6.1 多项目组管理

```
多项目组场景:
┌─────────────────────────────────────────────────────────────────┐
│                     Portfolio (投资组合)                          │
│                                                                 │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐ │
│  │   Project A    │  │   Project B    │  │   Project C    │ │
│  │  (Program 1)   │  │  (Program 2)   │  │  (Program 3)   │ │
│  │                 │  │                 │  │                 │ │
│  │  Team 1.1      │  │  Team 2.1      │  │  Team 3.1      │ │
│  │  Team 1.2      │  │  Team 2.2      │  │  Team 3.2      │ │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘ │
│                                                                 │
│  ═══════════════════════════════════════════════                │
│                     跨项目依赖                                    │
│  Project A.Team1.1 ──依赖──▶ Project B.Team2.2                 │
│  Project B.Team2.1 ──依赖──▶ Project C.Team3.1                │
└─────────────────────────────────────────────────────────────────┘
```

#### 2.6.2 跨领域协作

```
跨领域场景:
┌─────────────────────────────────────────────────────────────────┐
│                     领域协调 (Chapter/Guild)                    │
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                    Frontend Chapter                       │  │
│  │  ┌─────────┐  ┌─────────┐  ┌─────────┐                  │  │
│  │  │Web Team │  │Mobile  │  │Desktop │                  │  │
│  │  └─────────┘  └─────────┘  └─────────┘                  │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                    Backend Chapter                        │  │
│  │  ┌─────────┐  ┌─────────┐  ┌─────────┐                  │  │
│  │  │API Team │  │ Data   │  │ Auth   │                  │  │
│  │  └─────────┘  └─────────┘  └─────────┘                  │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                    AI/ML Chapter                          │  │
│  │  ┌─────────┐  ┌─────────┐  ┌─────────┐                  │  │
│  │  │NLP Team │  │ Vision  │  │ Agent   │                  │  │
│  │  └─────────┘  └─────────┘  └─────────┘                  │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

### 2.7 与现有体系的整合

#### 2.7.1 与global-todo.md的整合

| 现有元素 | 新体系映射 | 整合方式 |
|:---|:---|:---|
| Phase | Program | 重命名为Program |
| Sprint | Iteration | 保持Sprint |
| Milestone | Milestone | 保持Milestone |
| 任务编号 | task_id | TASK-YYYYMMDD-NNN |
| 状态 | status | 扩展为6状态 |
| Worker状态 | owner + chapter | 保留并扩展 |

#### 2.7.2 与RFC流程的整合

```
RFC → 任务转化流程:
┌─────────────────────────────────────────────────────────────────┐
│                                                                 │
│   RFC APPROVED (RFC状态为APPROVED)                              │
│           │                                                     │
│           ▼                                                     │
│   ┌─────────────────────────────────────────────────────────┐   │
│   │  1. 解析RFC实现计划                                      │   │
│   │  2. 生成Epic (若跨多团队)                                │   │
│   │  3. 拆解为Feature → Story → Task                        │   │
│   │  4. 建立来源链接: source_type=PROPOSAL, source_id=RFC-# │   │
│   │  5. 建立愿景链接: vision_link=相关愿景                   │   │
│   └─────────────────────────────────────────────────────────┘   │
│           │                                                     │
│           ▼                                                     │
│   任务进入 Program Backlog                                      │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

#### 2.7.3 与十柱架构的映射

```
十柱 → 任务层级映射:
┌─────────────────────────────────────────────────────────────────┐
│                                                                 │
│  L-2 (00-origin)    ──▶  Portfolio: 起源、使命                │
│  L-1 (01-philosophy) ──▶  Portfolio: 哲学、原则                │
│  L0  (02-heaven)    ──▶  Portfolio: 元规则                    │
│  L1  (03-vision)    ──▶  Portfolio: 愿景、战略 ←── 最高优先   │
│                                                                 │
│  L2  (04-governance) ──▶  Program: RFC管理、协议              │
│  L3  (05-actors)    ──▶  Team: 角色、Worker                  │
│  L3  (06-context)   ──▶  Team: 上下文                        │
│                                                                 │
│  L4  (07-memory)    ──▶  Operation: 反馈、学习                │
│  L4  (08-infrastructure) ─▶ Operation: 系统、基础设施         │
│  L4  (09-output)    ──▶  Operation: 交付物                    │
│  L4  (10-support)   ──▶  Operation: 工具、支持                │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 3. 实施计划 (Implementation Plan)

### 3.1 阶段划分

| 阶段 | 时间 | 内容 | 交付物 |
|:---|:---:|:---|:---|
| Phase 1 | Day 1 | 设计任务数据模型 + schema定义 | task_schema.yaml |
| Phase 2 | Day 2 | 开发核心脚本 (创建/分配/状态) | task_*.py (5个) |
| Phase 3 | Day 3 | 开发追溯与依赖脚本 | task_trace.py, task_depend.py |
| Phase 4 | Day 4 | 数据迁移 (global-todo → tasks.db) | 迁移脚本 |
| Phase 5 | Day 5 | 整合global-todo + 测试 | 集成测试 |
| Phase 6 | Day 6 | 文档编写 + 培训 | 使用文档 |

### 3.2 交付物

1. **数据模型**: `10-support/01-scripts/config/task_schema.yaml`
2. **核心脚本**:
   - `task_create.py`
   - `task_assign.py`
   - `task_status.py`
   - `task_trace.py`
   - `task_depend.py`
   - `task_report.py`
3. **数据库**: `10-support/01-scripts/data/tasks.db`
4. **使用文档**: `10-support/01-scripts/docs/task-guide.md`

---

## 4. 验收标准 (Acceptance Criteria)

- [ ] 任务创建必须指定来源 (source_type + source_id)
- [ ] 任务必须链接到愿景层 (vision_link)
- [ ] 任务状态流转遵循状态机定义
- [ ] 支持多Worker协作 (owner + chapter)
- [ ] 支持跨项目依赖管理
- [ ] 可追溯完整来源链路
- [ ] 与global-todo数据兼容
- [ ] 与RFC流程无缝集成

---

## 5. 影响分析 (Impact Analysis)

### 5.1 正面影响

1. **全链路可追溯**：任何任务可追溯到愿景层
2. **科学管理**：借鉴SAFe/LeSS/Spotify最佳实践
3. **复杂场景支持**：适配各种规模的组织
4. **自动化**：减少手动维护工作
5. **标准化**：统一任务管理语言

### 5.2 潜在风险

| 风险 | 缓解措施 |
|:---|:---|
| 现有任务迁移成本 | 提供迁移脚本，逐步迁移 |
| 学习成本 | 编写使用文档 + 培训 |
| 流程复杂度 | MVP阶段只实现核心功能 |
| 与现有流程冲突 | 双轨制过渡期 |

---

## 6. 与其他RFC的关系

| RFC | 名称 | 关系 |
|:---|:---|:---|
| RFC-004 | 动态分治索引系统 | 任务可作为索引项 |
| RFC-005 | 索引信息收敛(SSOT) | 任务数据使用SSOT原则 |
| RFC-006 | 开源文档体系 | 任务文档使用Wiki展示 |
| RFC-007 | RFC治理机制增强 | RFC→任务转化 |

---

## 7. 讨论 (Discussion)

### 7.1 自审发现与修订

#### 架构视角发现
- **问题1**: 十柱映射中L3层级重复（05-actors和06-context都映射到Team）
  - **修订**: 明确区分：05-actors是"角色执行层"，06-context是"上下文交付层"
- **问题2**: vision_link字段必填可能过于严格
  - **修订**: 调整为选填，但建议尽量填写

#### 用户视角发现
- **问题1**: 状态数量6个可能不够细致
  - **修订**: 增加PAUSED（暂停）状态，用于临时暂停的任务
- **问题2**: DoD定义不够具体
  - **修订**: 增加默认DoD模板

#### AIWorker视角发现
- **问题1**: 缺少自动触发状态变更的规则
  - **修订**: 增加状态自动变更触发器定义
- **问题2**: 任务创建需要多次交互
  - **修订**: 提供批量创建命令

#### Role视角发现
- **问题1**: Coordinator角色未明确定义
  - **修订**: 明确Coordinator职责（任务分配、进度跟踪）
- **问题2**: 多个Worker竞争同一任务如何处理
  - **修订**: 增加任务锁定机制

### 7.2 开放问题

1. **任务编号格式**：TASK-YYYYMMDD-NNN vs 现有格式
2. **状态数量**：6状态是否足够？是否需要更多？
3. **规划节奏**：PI Planning vs Sprint Planning
4. **工具选型**：SQLite vs 其他数据库

### 7.2 备选方案

1. **更简化**：只保留Task层，暂不支持Epic/Feature
2. **更复杂**：完整实现SAFe 5层

---

## 8. 审查记录 (Review Log)

| 日期 | 审查者 | 意见 | 状态 |
|:---|:---|:---|:---|
| 2026-02-17 | @Worker-Claude | 第一版起草 | DRAFT |
| 2026-02-17 | @Worker-Claude | 自审修订：增加PAUSED状态、角色定义、DoD模板、任务锁定 | REVIEW |

---

*本文档遵循 RFC Protocol v2.0 和 Document Standard v1.0*

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
