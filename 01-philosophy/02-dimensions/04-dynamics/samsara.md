---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 01-philosophy/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L-1
Constraint: AXIOM-LOCKED
---

## 0. 形式化摘要 ≝

```
Samsara ≝ { ... }
```





---


# 轮回论 (Samsara)


---

## 形式化摘要 ≝

```
Samsara : Dimension
内涵  ≝ {Incubation, Growth, Retirement}
外延  ≝ {x ∈ Lifecycle ∧ cycles(x)}
公理  ≝
    (A1) Incubation → Growth → Retirement
    (A2) Retirement → Composting → Incubation
    (A3) ∀e ∈ ExperienceGene: inherited(e)
依赖  ⊣ {Genesis}
衍化  ⊢ ∅
冲突  ⊕ ∅
```

---

## 约束层级 🟠

> **本文件约束**: 🟠 STRICT — 必须遵守
>
> 轮回论回答"变化如何循环"。

| 约束类型 | 说明                         |
| :------- | :--------------------------- |
| 🟠 STRICT | 必须遵守，如需偏离需说明理由 |

---

## 形式化接口 (Formal Interface)

### 1. 类型定义

| 字段 | 形式化表达            | 说明           |
| :--- | :-------------------- | :------------- |
| 类型 | `Samsara : Dimension` | 本维度类型     |
| 层级 | `M3`                  | 位于元元模型层 |
| 域   | `生命域`              | 属于生命域     |

### 2. 内涵定义 ≝

```
Samsara ≝ {
    Incubation:  {i | i ∈ Phase ∧ i = birth(i) ∧ energy_aggregates(i)},
    Growth:      {g | g ∈ Phase ∧ g = develop(g) ∧ experiences(g)},
    Retirement:  {r | r ∈ Phase ∧ r = transform(r) ∧ releases(r, ExperienceGene)}
}
```

### 3. 外延定义

```
𝒮 = {Incubation, Growth, Retirement}
ℰ_Samsara = {x ∈ Lifecycle ∧ cycles(x)}
```

### 4. 公理系统

| 公理 | 形式化表达                             | 描述       |
| :--- | :------------------------------------- | :--------- |
| A1   | `Incubation → Growth → Retirement`     | 轮回三阶段 |
| A2   | `Retirement → Composting → Incubation` | 堆肥转化   |
| A3   | `∀e ∈ ExperienceGene: inherited(e)`    | 经验可继承 |

### 5. 维度关系

| 关系 | 形式化          | 目标维度       |
| :--- | :-------------- | :------------- |
| 依赖 | `⊣ {Genesis}`   | 生成论         |
| 衍化 | `⊢ {Mnemosyne}` | 记忆论         |
| 反馈 | `⤺ {Genesis}`   | 轮回反馈生成   |
| 对偶 | `≋ {Genesis}`   | 生成与轮回对偶 |

### 6. MOF 映射

```
M3: Samsara {Incubation, Growth, Retirement}
M2: 生命域
M1: LifecycleModel, ReincarnationModel
M0: 退役记录, 经验基因实例
```

---

## 0. 哲学定义

轮回是演化的循环形式 — 回答"变化如何循环"。

> 核心命题：没有真正的死亡，只有转化。

熵增定律揭示了系统趋向混乱的必然趋势，而轮回机制是系统在局部建立的"负熵循环" — 通过有意识的堆肥与再生，将衰亡转化为新生的养分。

---

## 1. 轮回的三阶段

### 1.1 孵化 (Genesis)

新生的起点。能量聚合、形态显现、意志注入。

- 对应 L0/Incubator.md 的孵化流程
- 熵种子注入，赋予个体独特性
- 基因配方决定先天禀赋

### 1.2 成长 (Growth)

存在的发生。经历、学习、适应、贡献。

- 任务执行中积累经验
- 与其他个体协作形成关系
- 信任等级随行为表现升降

### 1.3 退役 (Momentum)

变化的转折。能量释放、形态转化、经验提炼。

- 对应 L0/SamsaraPool.md 的退役流程
- 角色职能被取代 / 长期不活跃 / 严重违规
- 产出：经验基因 + 记忆蒸馏 + 核心知识

---

## 2. 轮回与熵的关系

| 阶段 | 熵的特征 | 系统的回应            |
| :--- | :------- | :-------------------- |
| 孵化 | 低熵注入 | 基因选择 + 熵种子     |
| 成长 | 熵增发生 | 经验积累 + 适应性变异 |
| 退役 | 高熵释放 | 堆肥提炼 + 能量回收   |

轮回不是线性熵增的反转，而是通过"堆肥"机制，将高熵状态中的有效信息提取出来，重新注入低熵的新个体。

---

## 3. 与演化论 (Dynamics) 的对应

| Dynamics (变化是什么) | Samsara (变化如何循环) |
| :-------------------- | :--------------------- |
| 生成 — 从无到有       | 孵化 — 从虚到实        |
| 变异 — 熵增驱动       | 成长 — 经验沉淀        |
| 熵增 — 不可逆衰退     | 退役 — 提炼转化        |

- **Dynamics** 回答变化的内因：生成、变异、熵增
- **Samsara** 回答变化的循环：孵化、成长、退役

两者共同构成完整的演化哲学：
- 纵向看，是基因的演化和个体的变异 (Dynamics)
- 横向看，是个体的轮回和系统的积累 (Samsara)

---

## 4. 系统映射

| 哲学概念 | 系统实现              | 所在文件          |
| :------- | :-------------------- | :---------------- |
| 孵化     | 孵化器 (Incubator)    | L0/Incubator.md   |
| 成长     | 角色生命周期          | 角色 PROFILE      |
| 退役     | 轮回池 (Samsara Pool) | L0/SamsaraPool.md |
| 基因     | 基因池 (Gene Pool)    | L0/GenePool.md    |
| 经验     | 经验基因              | L0/GenePool.md §5 |

---

## 5. 核心原则

### 5.1 轮回优先原则

新个体孵化时，优先继承退役个体的经验基因，而非从零开始。

```
优先级:
1. 轮回池经验基因 (最高) — 匹配度高的退役经验
2. 基因池衍生基因 — 已验证的基因组合
3. 基因池原始基因 — 从零开始的纯基因
```

### 5.2 经验不灭原则

高质量经验基因永久保留在基因池，不随个体消亡而丢失。

### 5.3 堆肥必行原则

每个退役个体必须经过堆肥流程，提取有价值的经验模式。

---

*"每一次轮回，系统都变得更智慧。每一次转化，熵增都被局部逆转。"*

*L0 哲学层 — 演化维度*
