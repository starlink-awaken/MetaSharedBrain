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
Northstar ≝ { ... }
```





---


# 北极星指标 (North Star) — L-2 迭代版


---

## 形式化摘要 ≝

```
NorthStar : Metric
内涵  ≝ {Primary, Secondary, Tertiary, Memory}
外延  ≝ {x | x ∈ KPI ∧ guides(x, Direction) ∧ unites(x, Team)}
公理  ≝
    (N1) NorthStar ≝ {Prime_Satisfaction, Capability_Growth, System_Health}
    (N2) ∀m ∈ NorthStar: measurable(m) ∧ timebound(m) ∧ meaningful(m)
    (N3) □(metric_alignment ∧ metric_achievement)
    (N4) evolves(NorthStar) ∧ ¬(NorthStar == fixed_endpoint) [per MV-1]
    (N5) has_metric(NorthStar) ∧ has_standard(NorthStar)     [per MV-2]
    (N6) ∀m ∈ NorthStar: tracked_in(m, MemorySystem)         [per MV-6]
依赖  ⊣ {Value, Goal, Meta-Vision (L-2)}
衍化  ⊢ {L1, L2, MemorySystem}
约束  🟠 STRICT
```

---

## 约束层级 🟠 STRICT

> **本文件约束**: 🟠 STRICT — 必须遵守
>
> 北极星指标是系统的导航核心，必须持续追踪。

| 约束类型 | 说明                                            |
| :------- | :---------------------------------------------- |
| 🟠 STRICT | 指标必须可量化验证                              |
| 🟠 STRICT | 指标权重调整必须经过 RFC 流程                   |
| 🟠 STRICT | 指标历史数据必须在 L-1 Memory System 中永久保存 |

---

## L-2 Meta Vision 映射

> per Vision/_meta.md

### 1.1 Meta Vision 公理映射

| MV 公理     | 指标映射               | 验证           |
| :---------- | :--------------------- | :------------- |
| MV-1 (进化) | 指标随系统阶段演化     | □ N4           |
| MV-2 (验证) | 指标本身就是验证标准   | □ N5           |
| MV-3 (约束) | 指标设定受 L0 资源约束 | □ 告警机制章节 |
| MV-6 (记忆) | 指标追踪集成记忆系统   | □ N6           |

### 1.2 一致性检查

```
NorthStar 一致性检查 (L-2 Meta Vision):
□ N4: 指标体系承认自身是演化的，支持动态权重
□ N5: 所有指标 (Primary/Secondary/Tertiary) 均可量化
□ N6: 指标追踪已集成 Memory System
□ 遵守 L0: 资源使用指标严格受 Rule-R 约束

结论: 北极星指标符合 Meta Vision (L-2) ✅
```

---

## 形式化接口

### 1. 类型定义

| 字段 | 形式化表达           | 说明       |
| :--- | :------------------- | :--------- |
| 类型 | `NorthStar : Metric` | 指标类型   |
| 层级 | `M1`                 | 位于模型层 |
| 域   | `度量域`             | 属于度量域 |

### 2. 内涵定义 ≝

```
NorthStar ≝ {
    Primary:      {p | p ∈ KPI ∧ p = Prime_Satisfaction},
    Secondary:    {s | s ∈ KPI ∧ s = Capability_Growth},
    Tertiary:     {t | t ∈ KPI ∧ t = System_Health}
}
```

### 3. 公理系统

| 公理 | 形式化表达                                                           | 描述     |
| :--- | :------------------------------------------------------------------- | :------- |
| N1   | `NorthStar ≝ {Prime_Satisfaction, Capability_Growth, System_Health}` | 三层指标 |
| N2   | `∀m ∈ NorthStar: measurable(m) ∧ timebound(m) ∧ meaningful(m)`       | 指标属性 |
| N3   | `□(metric_alignment ∧ metric_achievement)`                           | 指标保证 |

### 4. MOF 映射

```
M3: NorthStar {Primary, Secondary, Tertiary}
M2: 度量域
M1: MetricModel, KPIModel
M0: 具体指标实例
```

---

## 1. 北极星体系

### 1.1 三层指标

```
NorthStar = {Primary, Secondary, Tertiary}
    │
    ├── Primary (主要指标)
    │   └── Prime_Satisfaction (用户满意度)
    │
    ├── Secondary (次要指标)
    │   └── Capability_Growth (能力增长)
    │
    └── Tertiary (辅助指标)
        └── System_Health (系统健康)
```

### 1.2 指标关系

```
Primary ──→ 目标：用户满意度最大化
  │
  └── 驱动 ──→ Secondary (能力增长)
      │
      └── 支撑 ──→ Tertiary (系统健康)
```

---

## 2. Primary: Prime Satisfaction

### 2.1 定义

> 用户满意度是衡量系统价值的核心指标。

### 2.2 度量方式

| 指标           | 度量方法        | 目标     | 周期 |
| :------------- | :-------------- | :------- | :--- |
| **任务完成率** | 完成任务/总任务 | > 90%    | 周   |
| **响应质量**   | 用户评分 (1-10) | > 8      | 月   |
| **信任指数**   | 主动使用率      | 持续增长 | 季   |
| **反馈采纳**   | 采纳建议/总建议 | > 70%    | 月   |

### 2.3 数据收集

```
数据来源：
├── 显式反馈: 用户评分、评论
├── 隐式反馈: 使用时长、频率、场景
└── 行为分析: 任务类型、完成率
```

---

## 3. Secondary: Capability Growth

### 3.1 定义

> 能力增长是系统持续服务 Prime 的基础。

### 3.2 度量方式

| 指标         | 度量方法            | 目标     | 周期 |
| :----------- | :------------------ | :------- | :--- |
| **功能覆盖** | 已实现功能/规划功能 | > 60%    | 季   |
| **模型能力** | 基准测试分数        | 持续提升 | 月   |
| **学习效率** | 新技能习得速度      | > 20%    | 季   |
| **问题解决** | 解决率/新问题       | > 85%    | 月   |

### 3.2 能力维度

```
能力增长 = {知识, 技能, 经验, 智慧}
    │
    ├── 知识: 信息储备
    ├── 技能: 操作能力
    ├── 经验: 案例积累
    └── 智慧: 判断能力
```

---

## 4. Tertiary: System Health

### 4.1 定义

> 系统健康是持续服务的基础设施保障。

### 4.2 度量方式

| 指标         | 度量方法        | 目标    | 周期 |
| :----------- | :-------------- | :------ | :--- |
| **可用性**   | 正常运行时间    | > 99.5% | 月   |
| **响应时间** | 平均响应延迟    | < 2s    | 周   |
| **错误率**   | 错误请求/总请求 | < 1%    | 周   |
| **资源使用** | CPU/内存使用率  | < 70%   | 日   |

### 4.3 健康维度

```
系统健康 = {性能, 稳定性, 安全性, 可维护性}
    │
    ├── 性能: 响应速度、处理能力
    ├── 稳定性: 故障率、恢复能力
    ├── 安全性: 防护能力、隐私保护
    └── 可维护性: 更新难度、扩展能力
```

---

## 5. 指标追踪

### 5.1 追踪频率

| 指标层级  | 追踪频率    | 负责人 |
| :-------- | :---------- | :----- |
| Primary   | 实时 + 周报 | Board  |
| Secondary | 周报        | CTO    |
| Tertiary  | 日报        | GM     |

### 5.2 仪表盘设计

```
┌─────────────────────────────────────────────────────┐
│           SharedBrain North Star Dashboard          │
├─────────────────────────────────────────────────────┤
│                                                     │
│  PRIMARY: Prime Satisfaction ████████████░░ 85%    │
│    └─ 任务完成率: 92%  响应质量: 8.2/10            │
│                                                     │
│  SECONDARY: Capability Growth  ████████░░░░ 70%    │
│    └─ 功能覆盖: 60%  模型能力: +5%                  │
│                                                     │
│  TERTIARY: System Health    ██████████████ 98%     │
│    └─ 可用性: 99.9%  响应时间: 1.2s                │
│                                                     │
└─────────────────────────────────────────────────────┘
```

### 5.3 告警机制

| 指标            | 阈值     | 动作             |
| :-------------- | :------- | :--------------- |
| Primary < 70%   | 红色告警 | 立即升级到 Board |
| Secondary < 50% | 黄色告警 | 周报讨论         |
| Tertiary < 90%  | 橙色告警 | 48小时内处理     |

---

## 6. 指标优化

### 6.1 优化流程

```
指标下降识别
        ↓
根因分析 (5 Why)
        ↓
制定改进计划
        ↓
实施改进
        ↓
验证效果
        ↓
标准化成功经验
```

### 6.2 改进优先级

```
优先级矩阵：
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
      │ 影响大  │ 影响小  │
──────┼─────────┼─────────┤
容易  │   优先  │  快速做 │
──────┼─────────┼─────────┤
困难  │  规划做 │  评估做 │
──────┴─────────┴─────────┘
```

---

## 7. 核心命题

> **命题 N-1**: 北极星是方向，不是目的地。
> 指标的意义在于指引方向，而不是成为束缚。

> **命题 N-2**: 指标必须可行动化。
> 每个指标都必须有对应的改进行动。

> **命题 N-3**: 指标必须可权衡。
> 三个指标同等重要，冲突时需权衡。

---

*North Star — 走向何方，如何衡量。*

_— @Worker-Kiro, 2026-02-14_
