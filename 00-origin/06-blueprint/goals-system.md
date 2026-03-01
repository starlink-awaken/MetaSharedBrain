---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 00-origin/INDEX.md
Updated: '2026-02-14'
Created: 2026-02-15
Layer: L-2
Constraint: GENESIS-LOCKED
Type: Knowledge
---
## 0. 形式化摘要 ≝

```
Goalssystem ≝ { ... }
```





---


# 目标体系 (Goals) — L-2 迭代版


---

## 形式化摘要 ≝

```
Goal : Intent
内涵  ≝ {ShortTerm, MidTerm, LongTerm, Ultimate, Memory}
外延  ≝ {x | x ∈ Objective ∧ achievable(x) ∧ measurable(x)}
公理  ≝
    (G1) Goal ≝ {Immediate, Sprint, Quarter, Year, Lifetime}
    (G2) ∀g ∈ Goal: measurable(g) ∧ timebound(g) ∧ aligned(g, Vision)
    (G3) □(goal_progression ∧ milestone_achievement)
    (G4) evolves(Goal) ∧ ¬(Goal == fixed_endpoint)        [per MV-1]
    (G5) has_metric(Goal) ∧ has_standard(Goal)            [per MV-2]
    (G6) ∀g ∈ Goal: recorded_in(g, MemorySystem)          [per MV-6]
依赖  ⊣ {Blueprint, Vision, Meta-Vision (L-2)}
衍化  ⊢ {L1, L2, L3, MemorySystem}
约束  🟠 STRICT
```

---

## 约束层级 🟠 STRICT

> **本文件约束**: 🟠 STRICT — 必须遵守
>
> 目标是行动的方向，必须与愿景和蓝图保持一致。

| 约束类型 | 说明                                 |
| :------- | :----------------------------------- |
| 🟠 STRICT | 目标必须可量化验证                   |
| 🟠 STRICT | 目标调整必须记录原因                 |
| 🟠 STRICT | 目标达成必须同步至 L-1 Memory System |

---

## L-2 Meta Vision 映射

> per Vision/_meta.md

### 1.1 Meta Vision 公理映射

| MV 公理     | 目标映射                  | 验证           |
| :---------- | :------------------------ | :------------- |
| MV-1 (进化) | 目标随 Sprint 评审而演化  | □ G4           |
| MV-2 (验证) | 每个目标都有明确的 Metric | □ G5           |
| MV-3 (约束) | 目标设定受 L0 资源约束    | □ 目标管理章节 |
| MV-6 (记忆) | 目标状态实时持久化        | □ G6           |

### 1.2 一致性检查

```
Goals 一致性检查 (L-2 Meta Vision):
□ G4: 目标体系承认自身是演化的，支持动态调整
□ G5: 引入 OKR 框架，确保目标 100% 可验证
□ G6: 目标达成记录已集成 Memory System
□ 遵守 L0: 目标设定严格受 Rule-R (资源守恒) 约束

结论: 目标体系符合 Meta Vision (L-2) ✅
```

---

## 形式化接口

### 1. 类型定义

| 字段 | 形式化表达      | 说明       |
| :--- | :-------------- | :--------- |
| 类型 | `Goal : Intent` | 目标类型   |
| 层级 | `M1`            | 位于模型层 |
| 域   | `意图域`        | 属于意图域 |

### 2. 内涵定义 ≝

```
Goal ≝ {
    ShortTerm:   {g | g ∈ Objective ∧ duration(g) ≤ 1_week},
    MidTerm:     {g | g ∈ Objective ∧ duration(g) ≤ 1_quarter},
    LongTerm:    {g | g ∈ Objective ∧ duration(g) ≤ 1_year},
    Ultimate:    {g | g ∈ Objective ∧ purpose(g) = Life_Long}
}
```

### 3. 公理系统

| 公理 | 形式化表达                                                     | 描述     |
| :--- | :------------------------------------------------------------- | :------- |
| G1   | `Goal ≝ {Immediate, Sprint, Quarter, Year, Lifetime}`          | 目标层级 |
| G2   | `∀g ∈ Goal: measurable(g) ∧ timebound(g) ∧ aligned(g, Vision)` | 目标属性 |
| G3   | `□(goal_progression ∧ milestone_achievement)`                  | 目标保证 |

### 4. MOF 映射

```
M3: Goal {ShortTerm, MidTerm, LongTerm, Ultimate}
M2: 意图域
M1: GoalModel, MilestoneModel
M0: 具体目标实例
```

---

## 1. 目标层级

### 1.1 目标金字塔

```
                    [Ultimate]
                   /          \
            [LongTerm]        [LongTerm]
              /    \           /    \
         [MidTerm]  [MidTerm]  [MidTerm]
            / \      / \       / \
       [ShortTerm] ...    [ShortTerm]
         /  \
    [Immediate]
```

### 1.2 时间跨度

| 层级          | 时间范围 | 典型目标     |
| :------------ | :------- | :----------- |
| **Immediate** | < 1 天   | 当前任务完成 |
| **Sprint**    | 1-4 周   | Sprint 目标  |
| **Quarter**   | 3-6 月   | 季度里程碑   |
| **Year**      | 1 年     | 年度目标     |
| **Lifetime**  | 长期     | 终极愿景     |

---

## 2. 当前目标

### 2.1 Immediate (本周)

| 目标                 | 状态     | 优先级 |
| :------------------- | :------- | :----- |
| 完成 Vision 体系构建 | 🔄 进行中 | P0     |
| 完善 L-1 Philosophy  | 🔄 进行中 | P0     |
| 优化 Agent 协作协议  | ⏳ 待开始 | P1     |

### 2.2 Sprint (当前迭代)

| 目标            | 状态     | 截止日期   |
| :-------------- | :------- | :--------- |
| Vision 目录创建 | 🔄 进行中 | 2026-02-14 |
| L-1 维度完善    | ⏳ 待开始 | 2026-02-21 |
| L0 文件补充     | ⏳ 待开始 | 2026-02-28 |

### 2.3 Quarter (Q1 2026)

| 目标         | 状态     | 里程碑 |
| :----------- | :------- | :----- |
| 系统架构完善 | 🔄 进行中 | M0.5   |
| 核心功能实现 | ⏳ 规划中 | M1.x   |
| 文档体系完整 | 🔄 进行中 | 持续   |

---

## 3. 目标管理

### 3.1 OKR 框架

```
Objective: 实现 SharedBrain 核心架构
────────────────────────────────────────────
Key Result 1: 完成 Vision 体系建设      [70%]
Key Result 2: 完善 L-1 Philosophy      [60%]
Key Result 3: 补充 L0 文件              [50%]
Key Result 4: 建立 Agent 协作协议       [40%]
```

### 3.2 目标设定原则

| 原则       | 描述       | 示例                 |
| :--------- | :--------- | :------------------- |
| **SMART**  | 具体可衡量 | "完成 Vision 目录"   |
| **时间盒** | 有明确截止 | "本周完成"           |
| **可验证** | 有验收标准 | "文件存在且格式正确" |
| **对齐**   | 与上层一致 | "服务 Vision 目标"   |

### 3.3 目标评审

```
评审周期：
├── 每日: 站会同步
├── 每周: Sprint Review
├── 每月: 季度审视
└── 每季: 战略调整
```

---

## 4. 目标与任务

### 4.1 目标分解

```
Vision (WHY)
    ↓
Blueprint (WHAT + WHEN)
    ↓
Goal (MILESTONE)
    ↓
Task (HOW)
    ↓
Action (DO)
```

### 4.2 任务映射

| 目标层级  | 任务类型 | 执行者  |
| :-------- | :------- | :------ |
| Vision    | 战略决策 | Board   |
| Blueprint | 架构设计 | CTO     |
| Goal      | 项目管理 | PM      |
| Task      | 具体实现 | Workers |

---

## 5. 核心命题

> **命题 G-1**: 目标是意义的来源。
> 没有目标的存在只是生存，不是生活。

> **命题 G-2**: 目标必须可分解。
> 大的目标必须能够分解为可执行的小目标。

> **命题 G-3**: 目标必须可调整。
> 好的目标既能坚持方向，又能适应变化。

---

*Goals — 要做什么，做到什么程度。*

_— @Worker-Kiro, 2026-02-14_
