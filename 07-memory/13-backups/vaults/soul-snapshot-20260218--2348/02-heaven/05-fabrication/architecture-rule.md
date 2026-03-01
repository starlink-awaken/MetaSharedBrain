---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 02-heaven/INDEX.md
Updated: '2026-02-15'
00-origin: "\u7CFB\u7EDF\u8D77\u6E90\u4E0E\u5317\u6781\u661F\u6307\u6807\u3002"
02-heaven: "\u5929\u9053\u5C42\uFF08\u516C\u7406/\u5143\u89C4\u5219\uFF09\u3002"
03-vision: "\u613F\u666F\u5C42\u3002"
01-philosophy: "\u54F2\u5B66\u5143\u5143\u5C42\u3002"
04-governance: "\u6CBB\u7406\u4E0E\u534F\u8BAE\u5C42\u3002"
05-actors: "\u5206\u914D\u4E0E\u89D2\u8272\u5C42\uFF08Worker \u914D\u7F6E\u6587\u4EF6\
  \uFF09\u3002"
06-context: "\u4E0A\u4E0B\u6587\u4E0E\u73AF\u5883\u3002"
07-memory: "\u8BB0\u5FC6\u7CFB\u7EDF\uFF08M0-M4\uFF09\u3002"
08-infrastructure: "\u57FA\u7840\u8BBE\u65BD\uFF08Hive/Inbox/Bulletin\uFF09\u3002"
09-output: "\u4EA4\u4ED8\u7269\u4E0E\u4EA7\u54C1\u3002"
10-support: "\u811A\u672C\u3001\u6A21\u677F\u4E0E\u5DE5\u5177\u3002"
Created: 2026-02-15
Layer: L4
Constraint: SEALED
Type: Knowledge
---
## 0. 形式化摘要 ≝

```
Architecturerule ≝ { ... }
```





---


# 架构治理规则 (Architecture Rule) — L0 天道层

**L-1 映射**: ArchitectureConstraint

---

## 形式化摘要 ≝

```
ArchitectureRule : Rule ⊂ Constraint
内涵  ≝ {TenPillar, Tiering, Derivation, Decoupling}
外延  ≝ {a | a ∈ Architecture ∧ universal(a)}
公理  ≝
    (A1) ∀p ∈ Pillars: index(p) ∈ {00, 01, ..., 10}
    (A2) ∀p ∈ Pillars: tier(p) ∈ {Tier1, Tier2, Tier3}
    (A3) □(Tier(n) → dependsOn(Tier(n-1)))
    (A4) evolution(L_n, L_(n+1)) ≝ ⊢_type
前置  ⊣ {01-philosophy/02-dimensions/hierarchy.md}
衍化  ⊢ {L1: ArchitectureStandard, L2: Protocol-T}
```

---

## 约束层级 ⛔ ABSOLUTE

> **本规则约束**: ⛔ ABSOLUTE — 必须强制执行
>
> 架构秩序是维持系统熵减的唯一手段。

---

## 1. 十柱演化架构 (Ten-Pillar Architecture) ⛔

系统按照层级化、递归化的十柱结构组织，索引为 00 至 10。

### 1.1 核心层级 (Tier-1: 🔴 MANDATORY)
这些层级是系统的灵魂和公理，任何变更必须通过最高审议。
- **00-origin**: 系统起源与北极星指标。
- **02-heaven**: 天道层（公理/元规则）。
- **03-vision**: 愿景层。

### 1.2 支撑层级 (Tier-2: 🟠 STRICT)
这些层级定义了系统的运行模式。
- **01-philosophy**: 哲学元元层。
- **04-governance**: 治理与协议层。
- **05-actors**: 分配与角色层（Worker 配置文件）。

### 1.3 实施层级 (Tier-3: ⚠️ REQUIRED)
这些层级负责具体的环境、记忆和交付。
- **06-context**: 上下文与环境。
- **07-memory**: 记忆系统（M0-M4）。
- **08-infrastructure**: 基础设施（Hive/Inbox/Bulletin）。
- **09-output**: 交付物与产品。
- **10-support**: 脚本、模板与工具。

---

## 2. 演化公理 (Derivation Axiom) ⛔

所有的知识流转必须遵循 **$⊢$ 演化算子**，禁止跨越式生成或无本之木。

| 演化类型   | 描述                 | 方向            | 符号  |
| :--------- | :------------------- | :-------------- | :---: |
| **抽象化** | 愿景/实践 → 哲学理论 | L3/Vision → L-1 | $⊢_1$ |
| **形式化** | 哲学理论 → 天道公理  | L-1 → L0        | $⊢_2$ |
| **规范化** | 天道公理 → 接口标准  | L0 → L1         | $⊢_3$ |
| **协议化** | 接口标准 → 执行协议  | L1 → L2         | $⊢_4$ |
| **具象化** | 执行协议 → 最终产出  | L2 → L3         | $⊢_5$ |

---

## 3. 依赖隔离公理 (Decoupling Axiom) 🔴

- **低熵依赖**: 高层级（低编号）严禁依赖低层级（高编号）的具体实现。
- **正交性**: 十柱之间应保持语义正交，重叠部分通过 `_relations.md` 明确。
- **单一真理来源 (SSOT)**: 任何逻辑在系统中应只有唯一的定义点，引用点必须溯源。

---

## 4. 违规处理

- **架构环路 (Circular Dependency)**: 立即阻断。
- **层级穿透 (Layer Penetration)**: 标记为架构债务，需在下个 Sprint 修复。

---

*Architecture Rule — 层级即秩序。*
*基于 Protocol-T (十柱覆盖协议) 理论基座推演。*

_— @Worker-Antigravity 推演执行, 2026-02-15_
