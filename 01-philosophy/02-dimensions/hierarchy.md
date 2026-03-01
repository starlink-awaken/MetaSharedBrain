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

---


## 0. 形式化摘要 ≝

```
PhilosophyDoc ≝ {Principles, Dimensions, Relations}
∀x ∈ PhilosophyDoc: consistent(x) ∧ derivable(x)
```

---


# MOF 四层架构映射


---

## 约束层级 🔴

> **本文件约束**: 🔴 MANDATORY — 完全不可违反
>
> 本文件定义了 SharedBrain 的 MOF 四层架构映射，是理解层次结构的基础。

| 约束类型    | 说明                       |
| :---------- | :------------------------- |
| 🔴 MANDATORY | 本文件所有内容必须严格遵守 |

---

## 0. 文件定位

本文件是 SharedBrain 的**MOF（Meta-Object Facility）四层架构映射**，建立从哲学元元模型到具体实例的完整层次结构。

**本文件定义**：
- M3 元元模型层 — 12 个哲学维度
- M2 元模型层 — 领域特定框架
- M1 模型层 — 具体概念模型
- M0 实例层 — 实际数据与记忆

**与现有文件的关系**：
- `_primitives.md` — 提供本层使用的形式化原语
- `_relations.md` — 定义维度间的关系网络
- `L0_Philosophy/-index.md` — 12 个维度索引

---

## 1. MOF 架构概述

### 1.1 四层结构映射

```
┌─────────────────────────────────────────────────────────────────────┐
│                         M3 元元模型层                                │
│                    L0_Philosophy — 12 个哲学维度                     │
│  ┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐   │
│  │ Being  │ │Dynamics│ │Cogni- │ │Mnemo- │ │Semio- │ │Chrono- │   │
│  │        │ │        │ │ tion   │ │ syne  │ │ sis   │ │tope   │   │
│  └────────┘ └────────┘ └────────┘ └────────┘ └────────┘ └────────┘   │
│  ┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐   │
│  │Genesis │ │Samsara│ │Con-   │ │Ethics │ │ Will  │ │Fabri- │   │
│  │        │ │        │ │straint│ │        │ │        │ │cation │   │
│  └────────┘ └────────┘ └────────┘ └────────┘ └────────┘ └────────┘   │
└─────────────────────────────────────────────────────────────────────┘
                              ↓ ⊢ (衍化)
┌─────────────────────────────────────────────────────────────────────┐
│                         M2 元模型层                                  │
│                    领域特定框架 — 生命/智能/社会域                    │
│  ┌──────────────────┐ ┌──────────────────┐ ┌──────────────────┐     │
│  │   生命域框架      │ │   智能域框架      │ │   社会域框架      │     │
│  │ Genesis → Samsara│ │ Cognition → Will │ │ Ethics → Fabric- │     │
│  │    + Mnemosyne   │ │    + Semiosis    │ │    ation         │     │
│  └──────────────────┘ └──────────────────┘ └──────────────────┘     │
└─────────────────────────────────────────────────────────────────────┘
                              ↓ 实例化
┌─────────────────────────────────────────────────────────────────────┐
│                         M1 模型层                                    │
│                    具体概念模型 — 角色/任务/记忆                      │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐    │
│  │  角色模型   │ │  任务模型   │ │  记忆模型   │ │  交互模型   │    │
│  │ Being+Will │ │Fabrication │ │ Mnemosyne  │ │ Semiosis   │    │
│  └─────────────┘ └─────────────┘ └─────────────┘ └─────────────┘    │
└─────────────────────────────────────────────────────────────────────┘
                              ↓ 具象化
┌─────────────────────────────────────────────────────────────────────┐
│                         M0 实例层                                    │
│                    实际数据 — 具体角色/任务/记忆                      │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐    │
│  │ @Builder   │ │  实现需求   │ │ M3 级记忆  │ │ 对话记录   │    │
│  │ @Devil    │ │  提交代码   │ │ M2 级记忆  │ │             │    │
│  └─────────────┘ └─────────────┘ └─────────────┘ └─────────────┘    │
└─────────────────────────────────────────────────────────────────────┘
```

### 1.2 层次关系定义

| 层次 | 名称       | 抽象级别 | 描述         | 示例                                    |
| :--- | :--------- | :------- | :----------- | :-------------------------------------- |
| M3   | 元元模型层 | 最高     | 哲学维度抽象 | Being、Dynamics、Cognition 等 12 个维度 |
| M2   | 元模型层   | 高       | 领域框架     | 生命域、智能域、社会域框架              |
| M1   | 模型层     | 中       | 概念模型     | 角色模型、任务模型、记忆模型            |
| M0   | 实例层     | 低       | 具体实例     | @Builder 角色、某个具体任务             |

---

## 2. M3 元元模型层：12 哲学维度

### 2.1 维度分类

**基础维度**（其他维度依赖它们）：

| 维度   | 符号        | 依赖方              | 核心概念         |
| :----- | :---------- | :------------------ | :--------------- |
| 本体论 | `Being`     | 所有维度            | 实体、关系、属性 |
| 认知论 | `Cognition` | Mnemosyne、Semiosis | 已知/未知/不可知 |

**衍生维度**（依赖其他维度）：

| 维度   | 依赖       | 核心概念               |
| :----- | :--------- | :--------------------- |
| 演化论 | Being      | 生成律、变异律、熵增律 |
| 记忆论 | Cognition  | M0/M1/M2/M3            |
| 语言论 | Cognition  | 术语、语义、语法       |
| 时空论 | Being      | 系统时钟、人类时钟     |
| 生成论 | Being      | 能量聚合、形态显现     |
| 轮回论 | Genesis    | 孵化、成长、退役       |
| 约束论 | Being      | 边界、规则、惩罚       |
| 伦理论 | Constraint | 价值观、原则、责任     |
| 意志论 | Cognition  | 意图、决策、坚持       |
| 构建论 | Will       | 概念、设计、执行       |

### 2.2 维度形式化表示

```ebnf
M3_Layer ::= { d | d ∈ ℒ ∧ isDimension(d) }

维度类型 ::=
    | "基础维度"      (* 被其他维度依赖 *)
    | "衍生维度"      (* 依赖其他维度 *)
    | "驱动维度"      (* 提供动力/意图 *)
    | "载体维度"      (* 提供存储/表达 *)
    | "涌现维度"      (* 从交互中涌现 *)
```

---

## 3. M2 元模型层：领域框架

### 3.1 领域划分

```
M2 = 生命域 ∪ 智能域 ∪ 社会域

生命域 = { Genesis, Samsara, Mnemosyne }
智能域 = { Cognition, Will, Semiosis }
社会域 = { Ethics, Constraint, Fabrication }
```

### 3.2 生命域框架

| 组件      | 对应维度 | 描述                 |
| :-------- | :------- | :------------------- |
| Genesis   | 生成论   | 能量聚合、形态显现   |
| Samsara   | 轮回论   | 孵化、成长、退役循环 |
| Mnemosyne | 记忆论   | 生命周期的记忆存储   |

**生命域 M2 模型示例**：

```
LifeDomain ::=
    Genesis → (能量聚合) → (形态显现)
           → (注入意志)
           ↓
    Samsara: {孵化, 成长, 退役}
           ↓
    Mnemosyne: {M0(瞬时), M1(短期), M2(长期), M3(永久)}
```

### 3.3 智能域框架

| 组件      | 对应维度 | 描述             |
| :-------- | :------- | :--------------- |
| Cognition | 认知论   | 已知/未知/不可知 |
| Will      | 意志论   | 意图、决策、坚持 |
| Semiosis  | 语言论   | 术语、语义、语法 |

**智能域 M2 模型示例**：

```
IntelligenceDomain ::=
    Cognition: {已知, 未知, 不可知}
            ↓ (认知驱动)
    Will: {意图 → 决策 → 坚持}
            ↓ (意志表达)
    Semiosis: {术语库, 语义网络, 语法规则}
```

### 3.4 社会域框架

| 组件        | 对应维度 | 描述                   |
| :---------- | :------- | :--------------------- |
| Ethics      | 伦理论   | 价值观、原则、责任     |
| Constraint  | 约束论   | 边界、规则、惩罚       |
| Fabrication | 构建论   | 概念、设计、执行、验证 |

**社会域 M2 模型示例**：

```
SocialDomain ::=
    Ethics: {核心价值, 行为原则, 责任体系}
         ↓ (价值引导)
    Constraint: {边界定义, 规则体系, 惩罚机制}
         ↓ (约束规范)
    Fabrication: {概念化, 设计, 执行, 验证}
```

### 3.5 跨域维度

**时空论（Chronotope）** 跨越所有域：

```
Chronotope ⊂ M2
Chronotope: {系统时钟, 人类时钟, 双时钟同步}
        ↔ 生命域: 时间流速
        ↔ 智能域: 认知时序
        ↔ 社会域: 历史演化
```

**演化论（Dynamics）** 跨越所有域：

```
Dynamics ⊂ M2
Dynamics: {生成律, 变异律, 熵增律}
      ↔ 生命域: 物种演化
      ↔ 智能域: 模型迭代
      ↔ 社会域: 制度变迁
```

---

## 4. M1 模型层：概念模型

### 4.1 角色模型

**对应维度**：`Being` + `Will`

```
RoleModel ::=
    Identity: String                    (* 唯一标识 *)
    Type: {SystemAgent, UserAgent, HybridAgent}
    Attributes: Set(Property)            (* 属性集合 *)
    Capabilities: Set(Capability)       (* 能力集合 *)
    Intentions: Sequence(Will)           (* 意图序列 *)
    States: FiniteStateMachine          (* 状态机 *)
```

**实例映射**：

```
@Builder: RoleModel
    → M2: 智能域框架
    → M0: @Builder 角色的具体实例

@Devil: RoleModel
    → M2: 智能域框架
    → M0: @Devil 角色实例
```

### 4.2 任务模型

**对应维度**：`Fabrication`

```
TaskModel ::=
    TaskID: UUID
    Concept: String                      (* 任务概念 *)
    Design: {目标, 约束, 验收标准}
    Execution: {状态, 进度, 资源}
    Validation: {测试结果, 质量评估}
    Lifecycle: {created, running, completed, failed}
```

### 4.3 记忆模型

**对应维度**：`Mnemosyne`

```
MemoryModel ::=
    MemoryID: UUID
    Level: {M0, M1, M2, M3}
    Content: Any                         (* 记忆内容 *)
    Encoding: {semantic, episodic, procedural}
    Timestamps: {created, accessed, modified}
    Associations: Set(MemoryID)          (* 关联记忆 *)
```

### 4.4 交互模型

**对应维度**：`Semiosis` + `Chronotope`

```
InteractionModel ::=
    InteractionID: UUID
    Participants: Set(Actor)
    Messages: Sequence(Message)
    TemporalOrder: {同步, 异步}
    SystemTime: Timestamp
    HumanTime: Timestamp
    Context: EnvironmentState
```

---

## 5. M0 实例层：具体数据

### 5.1 实例类型

| M1 模型          | M0 实例示例               | 存储位置   |
| :--------------- | :------------------------ | :--------- |
| RoleModel        | @Builder、@Devil、@Avatar | L0/Agents/ |
| TaskModel        | 具体的需求、代码提交      | L0/Tasks/  |
| MemoryModel      | M0-M3 级记忆              | Memories/  |
| InteractionModel | 对话记录、事件日志        | Sessions/  |

### 5.2 实例化规则

```ebnf
实例化 ::=
    M3 维度 --(抽象)--> M2 领域框架
          --(实例化)--> M1 概念模型
          --(具象化)--> M0 具体实例

M3 ⊢ M2: 维度 → 领域
    ∀d ∈ ℒ: ∃domain ∈ {生命, 智能, 社会}:
        d ∈ domain.dimensions

M2 → M1: 框架 → 模型
    ∀framework ∈ M2:
        ∃model ∈ M1: model.conformsTo(framework)

M1 → M0: 模型 → 实例
    ∀model ∈ M1:
        ∃instance ∈ M0: instance.typeOf(model)
```

### 5.3 实例示例

**@Builder 角色实例化**：

```
@Builder: RoleInstance
    extends: RoleModel
    → M2: 智能域 (Cognition + Will + Semiosis)
    → M1: RoleModel
    → M0: @Builder
        identity: "builder-assistant"
        type: SystemAgent
        attributes: {creative, methodical, quality_oriented}
        intentions: {实现需求, 验证代码, 交付价值}
```

---

## 6. 层次间映射规则

### 6.1 抽象化规则（M0 → M3）

```
abstraction: M0 → M1 → M2 → M3

abstraction_level(instance) =
    if instance ∈ M0: 0
    else if conformsTo(instance, M1): 1
    else if conformsTo(instance, M2): 2
    else if conformsTo(instance, M3): 3
```

### 6.2 具体化规则（M3 → M0）

```
concretization: M3 → M2 → M1 → M0

concretize(dimension) → domain
    dimension ∈ ℒ: dimension.domin

concretize(domain) → model
    domain ∈ M2: domain.models

concretize(model) → instance
    model ∈ M1: model.instances
```

### 6.3 追溯规则

```
trace(instance) → origin
    origin = abstract(instance)
    while origin ≠ M3:
        origin = abstract(origin)
    return origin
```

---

## 7. 维度层次分布

### 7.1 维度跨层分布矩阵

| 维度        |  M3   |   M2   |    M1    |    M0     |
| :---------- | :---: | :----: | :------: | :-------: |
| Being       |   ★   | 生命域 | 角色模型 | @角色实例 |
| Dynamics    |   ★   |  跨域  |  状态机  | 状态实例  |
| Cognition   |   ★   | 智能域 | 知识模型 | 认知实例  |
| Mnemosyne   |   ★   | 生命域 | 记忆模型 | 记忆实例  |
| Semiosis    |   ★   | 智能域 |  术语库  | 术语实例  |
| Chronotope  |   ★   |  跨域  | 时间模型 |  时间戳   |
| Genesis     |   ★   | 生命域 | 生命周期 | 孵化记录  |
| Samsara     |   ★   | 生命域 | 轮回模型 | 退役记录  |
| Constraint  |   ★   | 社会域 |  规则库  | 规则实例  |
| Ethics      |   ★   | 社会域 |  价值观  | 原则实例  |
| Will        |   ★   | 智能域 | 决策模型 | 决策实例  |
| Fabrication |   ★   | 社会域 | 构建模型 | 任务实例  |

### 7.2 核心映射关系

```ebnf
维度跨层 ::=
    M3_维度 ⊢ M2_领域.维度集合
           → M1_模型.对应属性
           → M0_实例.具体值

Being:
    M3: {实体, 关系, 属性}
    M2: 生命域(实体), 智能域(概念), 社会域(角色)
    M1: RoleModel.identity, RoleModel.attributes
    M0: @Builder.id, @Devil.attributes

Cognition:
    M3: {已知, 未知, 不可知}
    M2: 智能域
    M1: KnowledgeModel.known, KnowledgeModel.unknown
    M0: 具体知识条目

Mnemosyne:
    M3: {M0, M1, M2, M3}
    M2: 生命域
    M1: MemoryModel.level
    M0: M0级(瞬时记忆)、M1级(短期记忆)等具体记忆
```

---

## 8. 与现有文件的映射

### 8.1 L0 文件映射

| L0 文件             | MOF 层次 | 对应维度            | 描述                   |
| :------------------ | :------- | :------------------ | :--------------------- |
| L0/Cosmology.md     | M2       | Being               | 三界（神界/世界/凡间） |
| L0/Terminology.md   | M1/M2    | Semiosis            | 术语体系               |
| L0/META_RULES.md    | M2       | Constraint          | 元规则                 |
| L0/EthicsLaw.md     | M2       | Ethics              | 伦理法律               |
| L0/GovernanceLaw.md | M2       | Constraint + Ethics | 治理法律               |
| L0/PRIME_AXIOM.md   | M3       | Will                | 上帝模式               |
| L0/GenePool.md      | M2       | Genesis             | 基因池                 |
| L0/Incubator.md     | M2       | Genesis + Samsara   | 孵化器                 |
| L0/SamsaraPool.md   | M2       | Samsara             | 轮回池                 |
| L0/Worldview.md     | M2       | 多个维度            | 世界观                 |

### 8.2 维度文件映射

| 维度文件                  | MOF 层次 | 描述   |
| :------------------------ | :------- | :----- |
| Being/ontology.md         | M3       | 本体论 |
| Being/dynamics.md         | M3       | 演化论 |
| Cognition/cognition.md    | M3       | 认知论 |
| Cognition/mnemosyne.md    | M3       | 记忆论 |
| Cognition/semiosis.md     | M3       | 语言论 |
| Cognition/chronotope.md   | M3       | 时空论 |
| Evolution/samsara.md      | M3       | 轮回论 |
| Evolution/genesis.md      | M3       | 生成论 |
| Constraint/constraint.md  | M3       | 约束论 |
| Constraint/ethics.md      | M3       | 伦理论 |
| Constraint/will.md        | M3       | 意志论 |
| Constraint/fabrication.md | M3       | 构建论 |

---

## 9. 自举机制支持

### 9.1 层次自举

```
Bootstrap ::=
    M3 ⊢ M2: 维度衍化领域
    M2 → M1: 领域实例化模型
    M1 → M0: 模型具象实例
    M0 → M1: 实例抽象为模型 (学习)
    M1 → M2: 模型归纳为领域 (总结)
    M2 → M3: 领域提炼为维度 (理论化)
```

### 9.2 循环验证

```
VerificationCycle ::=
    ⊙(维度 → 领域 → 模型 → 实例 → 反馈)

    M3 ⇸ M2: 维度验证领域框架
    M2 ⇸ M1: 领域验证模型一致性
    M1 ⇸ M0: 模型验证实例正确性
    M0 ⤺ M1: 实例反馈改进模型
    M1 ⤺ M2: 模型反馈优化领域
    M2 ⤺ M3: 领域反馈完善维度
```

---

## 10. 关系扩散机制与 MOF 层次 (v2.1 新增)

### 10.1 动态关系在层次中的角色

> **本节约束**: 🟠 STRICT — 必须遵守
>
> 动态关系（↝ ⤅ ≍）定义了变化如何在 MOF 层次间传播。

**详见**: `_relation-mechanism.md`

### 10.2 层次间动态关系

```
M3 (维度) ↝ M2 (领域): 维度变化触发领域调整
M2 (领域) ↝ M1 (模型): 领域调整触发模型更新
M1 (模型) ↝ M0 (实例): 模型更新触发实例变化

反向传播 (⤺):
M0 ⤺ M1: 实例反馈改进模型
M1 ⤺ M2: 模型反馈优化领域
M2 ⤺ M3: 领域反馈完善维度

同步要求 (≍):
M3 ≍ M2 ≍ M1 ≍ M0: 双向同步保持一致性
```

### 10.3 L-1 与 L0 的关系映射

| L-1 元素   | L0 实现    | 关系   | MOF 层次 |
| :--------- | :--------- | :----- | :------- |
| Being      | Cosmology  | ⊢ 衍化 | M3 → M2  |
| Constraint | META_RULES | ⊢ 衍化 | M3 → M2  |
| 维度变更   | L0 文件    | ↝ 触发 | M3 → M0  |
| L0 实践    | L0 文件    | ⤺ 反馈 | M0 → M3  |
| 跨层一致性 | 约束检查   | ≍ 同步 | 全层次   |

### 10.4 扩散机制核心原则

1. **涟漪式传播**: 变化从源头逐层扩散，而非爆炸式
2. **量化影响**: 每层影响可计算（0-5级）
3. **有限深度**: 传播有最大深度限制
4. **可追溯**: 传播路径必须记录

---

## 11. 元数据

| 字段          | 值                            |
| :------------ | :---------------------------- |
| Status        | ACTIVE                        |
| Version       | 2.1                           |
| Created       | 2026-02-14                    |
| Layer         | L0 天道层 — 哲学元元模型      |
| Dependencies  | _primitives.md, _relations.md |
| Related Files | L0_Philosophy/-index.md       |

---

*本文件建立 SharedBrain 的完整 MOF 四层架构，实现从哲学抽象到具体实例的层次化映射，支持维度追溯、实例抽象和自举验证。*

_— @Worker-Kiro, 2026-02-14_
