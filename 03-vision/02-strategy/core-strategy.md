---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 03-vision/INDEX.md
Updated: '2026-02-14'
Created: 2026-02-15
Layer: L1
Constraint: STRICT
Type: Knowledge
---
## 0. 形式化摘要 ≝

```
Corestrategy ≝ { ... }
```





---


# ⚔️ 战略 (STRATEGY)


---

## 形式化摘要 ≝

```
Strategy : Plan
内涵  ≝ {Approach, Resource, Timeline, Milestone, Risk}
外延  ≝ {s | s ∈ L1 ∧ plans(s, HowToAchieve)}
公理  ≝
    (S1) Strategy ≝ {MemoryDriven, Incremental, UserCentric}
    (S2) ∀p ∈ Plan: alignsTo(p, Vision) ∧ bounded(p, Resource)
    (S3) □(strategy_coherence ∧ strategy_execution)
    (S4) evolves(Strategy) ∧ has_milestone(Strategy) [per MV-1, MV-2]
前置  ⊣ {MISSION, VISION, DIRECTION, Meta-Vision (L-2)}
衍化  ⊢ {ROADMAP, L3: StrategyLayer}
```

---

## 约束层级 🟠 STRICT

> **本文件约束**: 🟠 STRICT — 战略需支撑愿景

---

## 核心战略

### 1.1 三大战略

| 战略         | 描述                     | 关键行动                    |
| :----------- | :----------------------- | :-------------------------- |
| **记忆驱动** | 所有功能围绕记忆系统构建 | Memory First, Markdown 优先 |
| **增量演化** | 小步快跑，持续迭代       | 短周期，频繁交付            |
| **用户中心** | 用户价值驱动所有决策     | 反馈驱动，易用优先          |

### 1.2 资源配置

| 资源类型 | 配置原则                |
| :------- | :---------------------- |
| **时间** | 记忆系统 60%，其他 40%  |
| **计算** | 本地优先，云端按需      |
| **存储** | Markdown 为主，向量为辅 |

### 1.3 风险管理

| 风险类型     | 应对策略             |
| :----------- | :------------------- |
| **技术风险** | 增量验证，快速回滚   |
| **用户风险** | 小范围灰度，持续反馈 |
| **资源风险** | 优先级动态调整       |

---

## L0 映射

### 2.1 Worldview 对齐

| 三观    | 战略映射               |
| :------ | :--------------------- |
| W1 熵寂 | 对抗无序，建立有序     |
| W2 边界 | 认知优先，避免过度扩展 |
| W3 协作 | 人机协同进化           |
| W4 概率 | 迭代验证，降低不确定性 |

### 2.2 META_RULES 对齐

| 元规则 | 战略映射             |
| :----- | :------------------- |
| Rule-R | 资源守恒，谨慎投入   |
| Rule-T | 时间对齐用户节奏     |
| Rule-I | 中断优先处理         |
| R6     | 记忆持久化是战略核心 |

---

## Vision/NorthStar 对齐

### 3.1 Primary Metrics 战略

| 北极星指标   | 战略策略            |
| :----------- | :------------------ |
| 注意力回收率 | 智能过滤 + 主动交付 |
| 记忆留存率   | 持久化 + 跨设备同步 |
| 自主完成率   | 自动化 + 决策支持   |

### 3.2 竞争策略

| 维度       | 策略                       |
| :--------- | :------------------------- |
| **差异化** | 记忆永生，其他 AI 无此功能 |
| **聚焦**   | 专注知识工作者场景         |
| **生态**   | 开放接口，可扩展           |

---

## L-1 Theory 对齐

### 4.1 记忆系统战略

> per L-1_Philosophy/Theory/memory_system.md

| 阶段        | 战略              | 目标     |
| :---------- | :---------------- | :------- |
| **Phase 0** | Markdown 本地存储 | 基础可用 |
| **Phase 1** | 向量索引          | 语义检索 |
| **Phase 2** | 混合搜索          | 精准记忆 |
| **Phase 3** | LLM 摘要          | 记忆压缩 |

### 4.2 流程战略

```
Watch → Index → Search → Compact
  ↑                          ↓
  └──────── Feedback ─────────┘
```

---

## 实施路径

### 5.1 技术战略

| 层级       | 战略                |
| :--------- | :------------------ |
| **存储层** | Markdown + 向量混合 |
| **检索层** | 70% 向量 + 30% BM25 |
| **同步层** | iCloud + 本地优先   |
| **接口层** | MCP + CLI           |

### 5.2 产品战略

| 阶段     | 产品     | 核心价值    |
| :------- | :------- | :---------- |
| **MVP**  | 基础记忆 | 存储 + 检索 |
| **V1.0** | 智能记忆 | 语义搜索    |
| **V2.0** | 增强记忆 | 摘要 + 洞察 |
| **V3.0** | 永生记忆 | 完整迁移    |

---

*最后更新: 2026-02-14*
*批准者: @Prime*
