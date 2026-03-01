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
Strategicdirection ≝ { ... }
```





---


# 🧭 方向 (DIRECTION)


---

## 形式化摘要 ≝

```
Direction : Guidance
内涵  ≝ {FocusArea, Priority, Principle, Constraint}
外延  ≝ {d | d ∈ L1 ∧ directs(d, WhatToDoNext)}
公理  ≝
    (D1) Direction ≝ {MemoryFirst, AttentionRecovery, HumanCentered}
    (D2) ∀a ∈ Action: follows(a, Direction) ∨ rejected(a)
    (D3) □(direction_clarity ∧ direction_consistency)
    (D4) evolves(Direction) ∧ ¬(Direction == fixed_endpoint)    [per MV-1]
前置  ⊣ {MISSION, VISION, Meta-Vision (L-2)}
衍化  ⊢ {STRATEGY, ROADMAP}
```

---

## 约束层级 🟠 STRICT

> **本文件约束**: 🟠 STRICT — 方向必须一致

---

## 核心方向

### 1.1 三大方向

| 方向                                | 描述                       | 优先级 |
| :---------------------------------- | :------------------------- | :----- |
| **记忆优先 (Memory First)**         | 所有功能以记忆系统为基础   | P0     |
| **注意力回收 (Attention Recovery)** | 所有设计以回收注意力为目标 | P0     |
| **用户中心 (Human Centered)**       | 所有决策以用户价值为准     | P0     |

### 1.2 优先级排序

```
1. 记忆系统构建
    ↓
2. 注意力回收机制
    ↓
3. 人机协作增强
    ↓
4. 智能化提升
    ↓
5. 生态扩展
```

### 1.3 核心原则

| 原则              | 描述                 | 约束 |
| :---------------- | :------------------- | :--- |
| **Markdown 优先** | 存储以 Markdown 为准 | 🔴    |
| **混合搜索**      | 检索用向量+BM25      | 🟠    |
| **增量演化**      | 系统逐步迭代         | 🟢    |
| **本地优先**      | 数据存储在本地       | 🟠    |

---

## L0 映射

### 2.1 Worldview 对齐

| 三观        | 方向映射             |
| :---------- | :------------------- |
| W3 人机协作 | 用户主导，AI 辅助    |
| W4 概率思维 | 接受不完美，持续改进 |
| W5 记忆不灭 | 记忆优先             |

### 2.2 META_RULES 对齐

| 元规则 | 方向映射           |
| :----- | :----------------- |
| Rule-R | 资源配置向记忆倾斜 |
| Rule-T | 交付节奏按用户时钟 |
| R6     | 记忆持久化是核心   |

---

## Vision/NorthStar 对齐

### 3.1 Primary Metrics 方向

| 北极星指标   | 方向策略             |
| :----------- | :------------------- |
| 注意力回收率 | 设计驱动的注意力回收 |
| 记忆留存率   | Memory First 驱动    |
| 自主完成率   | 自动化增强           |

### 3.2 质量原则

| 原则            | 描述                  |
| :-------------- | :-------------------- |
| **质量 > 效率** | Per V2 (质量优于效率) |
| **长期 > 短期** | Per V3 (长期主义)     |
| **用户 > 系统** | Per V1 (责任)         |

---

## L-1 Theory 对齐

### 4.1 记忆系统方向

> per L-1_Philosophy/Theory/memory_system.md

| 流程        | 方向           |
| :---------- | :------------- |
| **Watch**   | 监听关键交互点 |
| **Index**   | 智能索引构建   |
| **Search**  | 混合搜索优先   |
| **Compact** | LLM 摘要生成   |

### 4.2 技术方向

| 技术 | 方向              |
| :--- | :---------------- |
| 存储 | Markdown 本地优先 |
| 检索 | 70%向量+30%BM25   |
| 同步 | iCloud 跨设备     |
| 摘要 | LLM 压缩          |

---

## 禁止方向

### 5.1 绝对禁止

| 禁止         | 原因               |
| :----------- | :----------------- |
| 云端封闭存储 | 违背本地优先       |
| 纯向量存储   | 违背 Markdown 优先 |
| 闭源索引     | 违背可解释性       |

### 5.2 审慎对待

| 审慎       | 原因         |
| :--------- | :----------- |
| 过度自动化 | 剥夺用户控制 |
| 注意力劫持 | 违背回收初衷 |
| 记忆商用   | 违背用户隐私 |

---

*最后更新: 2026-02-14*
*批准者: @Prime*
