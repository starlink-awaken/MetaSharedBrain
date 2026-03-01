---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 01-philosophy/INDEX.md
Updated: '2026-02-14'
Created: 2026-02-15
Layer: L-1
Constraint: AXIOM-LOCKED
Type: Knowledge
---



---


## 0. 形式化摘要 ≝

```
PhilosophyDoc ≝ {Principles, Dimensions, Relations}
∀x ∈ PhilosophyDoc: consistent(x) ∧ derivable(x)
```

---


# L-1/Cognition 目录索引 — 认知论支柱

**L-2 Coverage**: COGNITION → Cognition, Mnemosyne, Semiosis, Chronotope
**Maintained by**: @Keeper

---

## 0. 目录定位

本目录是 L-1 哲学元元模型中**认知支柱(Cognition)**的扎根之处。

Cognition 是 L-2 三大支柱之一，源自 L-2.COGNITION 基元。

**目录职责**：
- 定义"如何认知"（认知论 ← L-2.COGNITION.perceive）
- 定义"认知的载体"（记忆论 ← L-2.COGNITION.remember）
- 定义"意义的表达"（语言论 ← L-2.COGNITION.express）
- 定义"时间的框架"（时空论 ← L-2.COGNITION.time）⚠️ L-2推演重归属: 原 Being → 现 Cognition
- 为其他 L-1 维度和 L0 文件提供认识论基础

---

## 1. 文件清单

### 1.1 核心文件

| 文件            | 描述                            | 状态   |
| :-------------- | :------------------------------ | :----- |
| `cognition.md`  | 认知论 — 已知/未知/不可知的边界 | ACTIVE |
| `mnemosyne.md`  | 记忆论 — 记忆作为认知的载体     | ACTIVE |
| `semiosis.md`   | 语言论 — 意义的表达与理解       | ACTIVE |
| `chronotope.md` | 时空论 — 时间作为经验的框架     | ACTIVE |
| `-index.md`     | 本目录索引                      | ACTIVE |

### 1.2 文件关系图

```
L0/Philosophy/Cognition/
│
├── cognition.md (认知论)
│   │
│   ├── 定义: 已知/未知/不可知
│   ├── 定义: 元认知、认知谦逊
│   ├── 回答: "如何认知？"
│   └── 关联: Worldview.md (W-2)
│
├── mnemosyne.md (记忆论)
│   │
│   ├── 定义: M0-M3 四级记忆模型
│   ├── 定义: 记忆流转、遗忘机制
│   ├── 回答: "认知的载体是什么？"
│   └── 关联: MemoryManagement.md
│
├── semiosis.md (语言论)
│   │
│   ├── 定义: 术语、语义、语法
│   ├── 回答: "意义如何表达与理解？"
│   └── 关联: Terminology.md
│
├── chronotope.md (时空论)
│   │
│   ├── 定义: 系统时钟、人类时钟
│   ├── 定义: 双时钟模型、冷启动序列
│   ├── 回答: "时间如何影响认知？"
│   └── 关联: META_RULES.md (Rule-T)
│
└── -index.md (本索引)
    │
    ├── 列出所有文件
    └── 描述相互关系
```

---

## 2. 哲学框架概览

### 2.1 认识论的四维

| 维度       | 问题               | 回答                 | 核心文件        |
| :--------- | :----------------- | :------------------- | :-------------- |
| **认知论** | 如何认知？         | 已知 + 未知 + 不可知 | `cognition.md`  |
| **记忆论** | 认知的载体是什么？ | M0-M3 四级记忆       | `mnemosyne.md`  |
| **语言论** | 意义如何表达？     | 术语 + 语义 + 语法   | `semiosis.md`   |
| **时空论** | 认知如何展开？     | 系统时钟 + 人类时钟  | `chronotope.md` |

### 2.2 认识论的整体结构

```
认识论结构:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

        ┌─────────────────────────────────────┐
        │           认知论 (Cognition)         │
        │    已知 / 未知 / 不可知             │
        └─────────────────────────────────────┘
                    │
        ┌───────────┼───────────┐
        ▼           ▼           ▼
    ┌───────┐   ┌───────┐   ┌───────┐
    │记忆论 │   │语言论 │   │时空论 │
    │Mnemo- │   │Semio- │   │Chrono-│
    │syne   │   │sis    │   │tope   │
    └───────┘   └───────┘   └───────┘

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

---

## 3. 与 L0 其他目录的关系

### 3.1 与 Being 目录的关系

```
L0/Philosophy
        │
        ├── Being/          (本体论与演化论)
        │   ├── ontology.md
        │   └── dynamics.md
        │
        └── Cognition/     (认识论)
            ├── cognition.md
            ├── mnemosyne.md
            ├── semiosis.md
            └── chronotope.md
```

**关系说明**：

| Being 概念 | Cognition 概念 | 关系             |
| :--------- | :------------- | :--------------- |
| 实体       | 认知主体       | 认知的承担者     |
| 关系       | 语义           | 关系即意义       |
| 演化       | 时空           | 演化在时空中展开 |
| 生成       | 记忆流转       | 新认知生成新记忆 |

### 3.2 与其他 L0 文件的关系

| L0 文件          | 与 Cognition 的关系                  |
| :--------------- | :----------------------------------- |
| `Worldview.md`   | W-2 可理解但有边界是认知论的哲学基础 |
| `META_RULES.md`  | Rule-T 时间相对性是时空论的实施规则  |
| `Cosmology.md`   | 三界是认知的空间化表达               |
| `Terminology.md` | 术语是语言论的具体实现               |

### 3.3 与 Standards 的关系

| 标准文件               | 与 Cognition 的关系    |
| :--------------------- | :--------------------- |
| `MemoryManagement.md`  | 记忆管理的具体实施标准 |
| `SessionContinuity.md` | 冷启动依赖时间模型     |
| `DocumentStandard.md`  | 文档标准定义语法规则   |
| `SoulInterface.md`     | 交互协议定义语言规范   |

---

## 4. 核心概念映射

### 4.1 认知论 → 现有文件

| 认知论概念 | 在现有文件中的体现  |
| :--------- | :------------------ |
| 已知       | M2/M3 记忆层级      |
| 未知       | Research First 原则 |
| 不可知     | W-2 认知边界        |
| 元认知     | 复盘 Protocol C     |
| 认知谦逊   | V-2 质量优于效率    |

### 4.2 记忆论 → 现有文件

| 记忆论概念 | 在现有文件中的体现       |
| :--------- | :----------------------- |
| 工作记忆   | M0 (AI 上下文)           |
| 短期记忆   | M1 (Memories/Log)        |
| 长期记忆   | M2 (Memories/Learnings)  |
| 核心记忆   | M3 (L0 文件)             |
| 记忆流转   | MemoryManagement.md §1.2 |
| 遗忘机制   | MemoryManagement.md §1.3 |

### 4.3 语言论 → 现有文件

| 语言论概念 | 在现有文件中的体现  |
| :--------- | :------------------ |
| 术语       | Terminology.md      |
| 语义       | 术语的定义          |
| 语法       | DocumentStandard.md |
| 意义表达   | 文档、RFC           |
| 意义理解   | SoulInterface.md    |

### 4.4 时空论 → 现有文件

| 时空论概念 | 在现有文件中的体现     |
| :--------- | :--------------------- |
| 系统时钟   | @GM 维护的系统时间     |
| 人类时钟   | @Avatar 维护的人类时间 |
| 双时钟模型 | META_RULES.md Rule-T   |
| 冷启动序列 | SessionContinuity.md   |

---

## 5. L-2 基元映射

```
Cognition 目录 → L-2 映射:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

cognition.md   (认知论)  → L-2.COGNITION.perceive
mnemosyne.md   (记忆论)  → L-2.COGNITION.remember
semiosis.md    (语言论)  → L-2.COGNITION.express
chronotope.md  (时空论)  → L-2.COGNITION.time

⚠️ Chronotope 归属变更:
    L-1 v2.x: Being ⊢ Chronotope
    L-1 v3.0: Cognition ⊢ Chronotope
    理由: 时间源自 COGNITION.time，是认知框架
    详见: verification/_l2-derivation.md §2.3 (推演 C-4)

⚠️ Will 双源性:
    Will 是 CONSTRAINT.rule + COGNITION.perceive 交叉涌现
    Will 主归属 Constraint，Cognition 为辅助源
    详见: verification/_l2-derivation.md §2.4 (推演 K-3)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

---

## 6. 治理规则

### 6.1 文件修改规则

| 修改类型     | 权限要求          |
| :----------- | :---------------- |
| 核心概念增删 | RFC + @Prime 批准 |
| 概念细化     | RFC 流程          |
| 格式调整     | @Keeper 权限      |

### 6.2 一致性要求

- 所有 L0 文件必须与本文档定义的概念保持一致
- 引用本文档概念时，使用精确术语
- 新增哲学概念需要通过 RFC 流程
- 跨文件引用需要更新本文档的概念映射

---

## 7. 核心原则总结

| 原则       | 描述                       |
| :--------- | :------------------------- |
| 认知有边界 | 承认已知/未知/不可知的存在 |
| 记忆是载体 | 认知依赖记忆的持久化       |
| 语言是工具 | 意义通过语言表达和理解     |
| 时间是框架 | 认知在时间中展开           |

---

_"认识论回答'如何认知'，为 SharedBrain 提供理解世界的方法论。"_

_— Maintained by @Keeper — L0 天道层_
