---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 00-origin/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L-2
Constraint: GENESIS-LOCKED
---

## 0. 形式化摘要 ≝

```
Primitives ≝ { ... }
```


# 元基元定义 (Meta-Primitives)

> **层级**: L-2 元元元层
> **类型**: 核心定义文件
> **版本**: 1.0.0
> **创建**: 2026-02-14
> **依赖**: `-index.md`

---

## 形式化摘要

### 类型定义

```
MetaPrimitive ::= {
    symbol: Identifier,
    connotation: Set<Concept>,      // 内涵集
    extension: Set<Entity>,          // 外延集
    axioms: Set<Axiom>,              // 公理集
    mappings: Map<Domain, Interpretation>
}
```

### 内涵定义符号

```
≝  : 定义为 (definitional equivalence)
∈  : 属于 (membership)
⊆  : 包含于 (subset)
∀  : 对于所有 (universal quantifier)
∃  : 存在 (existential quantifier)
↦  : 映射到 (maps to)
∧  : 逻辑与 (logical AND)
∨  : 逻辑或 (logical OR)
⇒  : 蕴含 (implication)
⟺  : 当且仅当 (iff)
⊢  : 可推导 (derivable)
⊥  : 矛盾/不可满足 (contradiction)
```

### 外延定义模式

```
Extension(P) ≝ { x | φ(x) }
// P的外延是所有满足条件φ的实体x的集合
```

### 公理系统结构

```
AxiomSystem ::= {
    name: String,
    formula: LogicalFormula,
    justification: String,
    priority: Priority
}
```

---

## P1: EXISTENCE (存在元)

### 符号表示

```
Symbol: ∃̇  (带点的存在量词，表示元存在)
```

### 类型定义

```
EXISTENCE : MetaPrimitive
```

### 内涵定义

```
⟦EXISTENCE⟧ ≝ { entity, relation, property, state }
```

存在元的内涵包含四个核心概念:

- **entity** (实体): 具有独立身份的存在物
- **relation** (关系): 实体之间的连接
- **property** (属性): 实体的特征描述
- **state** (状态): 实体在特定时刻的属性值集合

### 外延定义

```
⟪EXISTENCE⟫ ≝ { x | has_identity(x) ∧ can_be_described(x) }

其中:
- has_identity(x) ≝ ∃id: identity(x) = id ∧ unique(id)
- can_be_described(x) ≝ ∃p, v: describe(x, p, v) is_well_formed
```

### 公理系统

```
(E1) 同一性公理
    ∀e ∈ Entity: has_identity(e)
    ⟹ 每个实体具有唯一的身份标识

(E2) 关系结构公理
    ∀r ∈ Relation: r ⊆ Entity × Entity
    ⟹ 所有关系都是实体对之间的连接

(E3) 属性依附公理
    ∀p ∈ Property: ∃e: e ↦ p
    ⟹ 属性必须依附于实体存在

(E4) 状态映射公理
    state: Entity × Time → PropertyValue
    ⟹ 状态是实体在时间上的属性值映射

(E5) 存在闭包公理
    ∃̇x ⟹ ¬(∃̇¬x)
    ⟹ 存在与非存在互斥
```

### 本质解释

存在元是所有本体论的基础，回答"有什么"的问题。它是最基本的元范畴，其他所有基元都必须预设存在元。

存在元的三个层次:

1. **自在存在** (Being-in-itself): 不依赖意识的客观存在
2. **自为存在** (Being-for-itself): 依赖意识的主体存在
3. **共在存在** (Being-with-others): 关系网络中的互联存在

### 与其他基元的关系

```
EXISTENCE ──[presupposed by]──> COGNITION
    │                                    │
    │                                    │
    │         [constrains]               │
    └────────────────────────────────────┘
                    │
                    ▼
              CONSTRAINT
                    │
                    ▼
                 CYCLE
                    │
                    ▼
               EVOLUTION
```

- **预设关系**: COGNITION 的认知对象必须是 EXISTENCE 中的实体
- **约束关系**: CONSTRAINT 限制 EXISTENCE 的可能状态空间
- **循环关系**: CYCLE 描述 EXISTENCE 中实体的周期性变化
- **演化关系**: EVOLUTION 描述 EXISTENCE 的历史性变迁

### 跨领域映射

| 领域       | EXISTENCE 的解释  | 核心实体         |
| :--------- | :---------------- | :--------------- |
| 物理学     | 物质/能量/时空    | 粒子、场、波     |
| 生物学     | 生命体/生态位     | 细胞、个体、种群 |
| 社会学     | 社会存在/社会事实 | 个人、群体、制度 |
| 计算机科学 | 数据/对象/进程    | 变量、对象、线程 |
| 哲学       | 本体/存在者       | 实体、偶性、本质 |

---

## P2: COGNITION (认知元)

### 符号表示

```
Symbol: ℂ̇  (带圈的C，表示元认知)
```

### 类型定义

```
COGNITION : MetaPrimitive
```

### 内涵定义

```
⟦COGNITION⟧ ≝ { subject, object, representation, process }
```

认知元的内涵包含四个核心概念:

- **subject** (主体): 执行认知动作的存在
- **object** (客体): 被认知的存在
- **representation** (表征): 客体在主体中的映射
- **process** (过程): 认知活动的动态流程

### 外延定义

```
⟪COGNITION⟫ ≝ { c | has_subject(c) ∧ has_object(c) ∧ represents(c, object) }

其中:
- has_subject(c) ≝ ∃s: agent(s) ∧ performs(s, c)
- has_object(c) ≝ ∃o: exists(o) ∧ about(c, o)
- represents(c, o) ≝ ∃r: content(r) ∧ mapping(c, o, r)
```

### 公理系统

```
(C1) 主客体公理
    ∀c ∈ Cognition: has_subject(c) ∧ has_object(c)
    ⟹ 认知必须同时具有主体和客体

(C2) 表征公理
    ∀c ∈ Cognition: ∃r: representation(r) ∧ accuracy(r) ∈ [0, 1]
    ⟹ 认知产生表征，表征有准确度

(C3) 意向性公理
    ∀c ∈ Cognition: about(c, something)
    ⟹ 认知总是"关于某物"的（布伦塔诺意向性）

(C4) 递归公理
    ∀c ∈ Cognition: can_be_object(c')
    其中 c' = cognition(subject, c)
    ⟹ 认知可以认知自身（元认知）

(C5) 视角公理
    ∀s₁, s₂ ∈ Subject: c₁ = cognize(s₁, o) ∧ c₂ = cognize(s₂, o)
    ⟹ c₁ ≠ c₂ (一般情况下)
    ⟹ 不同主体对同一客体的认知不同

(C6) 有限性公理
    ∀c ∈ Cognition: bounded(c)
    ⟹ 认知能力有界（计算有限性、信息有限性）
```

### 本质解释

认知元解决"如何知道"的问题，是认识论的基础。它描述了主体与客体之间的认识关系，以及这种关系如何建立、维持和改进。

认知元的三个层次:

1. **感知层** (Perception): 感官对直接刺激的响应
2. **理解层** (Understanding): 概念框架对信息的组织
3. **反思层** (Reflection): 对认知本身的认知（元认知）

### 认知循环

```
        ┌─────────────────────────────────────┐
        │                                     │
        ▼                                     │
    ┌───────┐                             ┌───────┐
    │ 感知  │ ──────────────────────────> │ 理解  │
    └───────┘                             └───────┘
        │                                     │
        │                                     │
        │           ┌───────┐                 │
        └─────────> │ 反思  │ <───────────────┘
                    └───────┘
                        │
                        │ (调整感知策略、理解框架)
                        ▼
                  [改进的认知循环]
```

### 与其他基元的关系

```
COGNITION 依赖 EXISTENCE (认知对象必须存在)
COGNITION 受到 CONSTRAINT (认知能力有限制)
COGNITION 参与 CYCLE (认知是循环过程)
COGNITION 驱动 EVOLUTION (认知推动演化)
```

### 跨领域映射

| 领域       | COGNITION 的解释 | 认知机制             |
| :--------- | :--------------- | :------------------- |
| 物理学     | 观测/测量        | 测量仪器、观测效应   |
| 生物学     | 感知/学习        | 神经系统、感觉器官   |
| 社会学     | 社会认知/共识    | 文化、语言、意识形态 |
| 计算机科学 | 计算/推理        | 算法、模型、机器学习 |
| 哲学       | 认识/理解        | 感性、知性、理性     |

---

## P3: CONSTRAINT (约束元)

### 符号表示

```
Symbol: ℛ̇  (带圈的R，表示元规则/约束)
```

### 类型定义

```
CONSTRAINT : MetaPrimitive
```

### 内涵定义

```
⟦CONSTRAINT⟧ ≝ { rule, boundary, limitation, condition }
```

约束元的内涵包含四个核心概念:

- **rule** (规则): 规定行为的规范
- **boundary** (边界): 可能性的空间界限
- **limitation** (限制): 能力的上限
- **condition** (条件): 事物成立的必要前提

### 外延定义

```
⟪CONSTRAINT⟫ ≝ { c | restricts(c, something) ∧ is_necessary(c) }

其中:
- restricts(c, x) ≝ possible_without(x) ⊃ possible_with(x, c)
- is_necessary(c) ≝ ¬arbitrary(c) ∧ grounded(c)
```

### 公理系统

```
(R1) 限制性公理
    ∀c ∈ Constraint: ∃x: ¬possible(x, under(c))
    ⟹ 约束排除某些可能性

(R2) 普适性公理
    ∀e ∈ Existence: ∃c ∈ Constraint: applies(c, e)
    ⟹ 每个存在都受某些约束

(R3) 层级公理
    ∀c₁, c₂ ∈ Constraint: can_subsume(c₁, c₂) ∨ independent(c₁, c₂)
    ⟹ 约束之间存在层级或独立关系

(R4) 可变性公理
    ∀c ∈ Constraint: is_derived(c) ⟹ can_change(c)
    ⟹ 非根本约束可以改变

(R5) 冲突公理
    ∃c₁, c₂: conflicts(c₁, c₂) ⟹ requires_resolution([c₁, c₂])
    ⟹ 约束之间可能冲突，需要解决

(R6) 硬软公理
    Constraint = HardConstraint ∪ SoftConstraint
    HardConstraint ∩ SoftConstraint = ∅
    ⟹ 约束分为硬约束（不可违反）和软约束（可权衡）
```

### 本质解释

约束元回答"什么是不可能的"问题，定义了存在的可能性空间边界。约束不是外在的限制，而是事物内在的规定性。

约束元的三个层次:

1. **逻辑约束** (Logical): 同一律、矛盾律、排中律
2. **物理约束** (Physical): 能量守恒、光速上限
3. **规范约束** (Normative): 道德法则、社会规则

### 约束空间模型

```
                    可能性空间
          ┌─────────────────────────┐
          │                         │
          │    ┌─────────────┐      │
          │    │   可行区域  │      │
          │    │             │      │
          │    │   ┌───┐     │      │
          │    │   │最优│    │      │
          │    │   └───┘     │      │
          │    └─────────────┘      │
          │                         │
          └─────────────────────────┘
                    │
                    │ 约束边界
                    ▼
              不可能区域
```

### 与其他基元的关系

```
CONSTRAINT 限定 EXISTENCE (存在受约束)
CONSTRAINT 规范 COGNITION (认知有限制)
CONSTRAINT 被循环 CYCLE (约束在循环中调整)
CONSTRAINT 被 EVOLUTION 改变 (演化改变约束)
```

### 跨领域映射

| 领域       | CONSTRAINT 的解释 | 核心约束                  |
| :--------- | :---------------- | :------------------------ |
| 物理学     | 物理定律/常数     | c, h, G, 热力学定律       |
| 生物学     | 生理限制/适应     | 代谢率、寿命、环境适应    |
| 社会学     | 制度/规范/法律    | 法律、道德、习俗          |
| 计算机科学 | 计算复杂度/资源   | 时间/空间限制、不可计算性 |
| 哲学       | 逻辑法则/先验条件 | 同一律、因果律、范畴      |

---

## P4: CYCLE (循环元)

### 符号表示

```
Symbol: ⊙̇  (带点的圆，表示元循环)
```

### 类型定义

```
CYCLE : MetaPrimitive
```

### 内涵定义

```
⟦CYCLE⟧ ≝ { period, phase, rhythm, recurrence }
```

循环元的内涵包含四个核心概念:

- **period** (周期): 循环的时间长度
- **phase** (相位): 循环中的特定阶段
- **rhythm** (节奏): 循环的模式特征
- **recurrence** (重现): 相似状态的重复出现

### 外延定义

```
⟪CYCLE⟫ ≝ { y | has_period(y) ∧ has_states(y) ∧ returns(y) }

其中:
- has_period(y) ≝ ∃T > 0: ∀t: state(y, t) ≈ state(y, t+T)
- has_states(y) ≝ ∃S₁, S₂, ..., Sₙ: sequence([S₁,...,Sₙ], y)
- returns(y) ≝ initial_state(y) ≈ final_state(y)
```

### 公理系统

```
(Y1) 周期性公理
    ∀y ∈ Cycle: ∃T > 0: periodic(y, T)
    ⟹ 循环具有正周期

(Y2) 相位公理
    ∀y ∈ Cycle: ∃φ ∈ [0, T): phase(y) = φ
    ⟹ 循环在任何时刻处于特定相位

(Y3) 连续性公理
    ∀y ∈ Cycle: continuous_transition(y, Sᵢ, Sⱼ)
    ⟹ 循环的状态转换是连续的

(Y4) 稳定性公理
    ∀y ∈ Cycle: small_perturbation(y) ⟹ returns_to_cycle(y)
    ⟹ 稳定循环对小扰动有恢复能力

(Y5) 嵌套公理
    ∀y ∈ Cycle: can_contain(y, y') ∨ can_be_contained(y, y')
    ⟹ 循环可以嵌套（大循环包含小循环）

(Y6) 非理想公理
    ∀y ∈ Cycle: ∃ε: |state(y, t) - state(y, t+T)| < ε
    ⟹ 现实循环不完美，但有容差
```

### 本质解释

循环元描述"事物如何重复"的问题，是时间性和过程性的基础。循环不是简单的重复，而是螺旋式上升中的周期性。

循环元的三个层次:

1. **机械循环** (Mechanical): 精确重复的运动
2. **有机循环** (Organic): 生长中的周期性
3. **辩证循环** (Dialectical): 否定之否定的螺旋上升

### 循环动态模型

```
        相位空间视图

              S₃
              /\
             /  \
            /    \
           /      \
        S₂ ──────── S₄
           \      /
            \    /
             \  /
              \/
              S₁

        (极限环: Limit Cycle)

        时间序列视图

    S│    ╱╲      ╱╲      ╱╲
      │   ╱  ╲    ╱  ╲    ╱  ╲
      │  ╱    ╲  ╱    ╲  ╱    ╲
      │ ╱      ╲╱      ╲╱      ╲
      └─────────────────────────→ t
        │← T →│← T →│← T →│
```

### 与其他基元的关系

```
CYCLE 作用于 EXISTENCE (存在的周期性)
CYCLE 调节 COGNITION (认知循环)
CYCLE 执行 CONSTRAINT (约束的周期性检查)
CYCLE 构成 EVOLUTION (演化中的循环模式)
```

### 跨领域映射

| 领域       | CYCLE 的解释 | 典型循环                     |
| :--------- | :----------- | :--------------------------- |
| 物理学     | 振动/波/轨道 | 谐振子、行星轨道、波函数     |
| 生物学     | 生命节律     | 细胞周期、昼夜节律、生命周期 |
| 社会学     | 社会周期     | 经济周期、代际循环、历史周期 |
| 计算机科学 | 迭代/递归    | 循环结构、事件循环、递归调用 |
| 哲学       | 辩证运动     | 正-反-合、轮回、永恒回归     |

---

## P5: EVOLUTION (演化元)

### 符号表示

```
Symbol: ε̇  (带点的ε，表示元演化)
```

### 类型定义

```
EVOLUTION : MetaPrimitive
```

### 内涵定义

```
⟦EVOLUTION⟧ ≝ { variation, selection, retention, direction }
```

演化元的内涵包含四个核心概念:

- **variation** (变异): 新性状/形式的产生
- **selection** (选择): 环境对性状的筛选
- **retention** (保留): 有利性状的遗传/保持
- **direction** (方向): 演化的整体趋势

### 外延定义

```
⟪EVOLUTION⟫ ≝ { e | has_history(e) ∧ changes(e) ∧ irreversible(e) }

其中:
- has_history(e) ≝ ∃h: time_series(h) ∧ describes(h, e)
- changes(e) ≝ ∃t₁, t₂: state(e, t₁) ≠ state(e, t₂)
- irreversible(e) ≝ ¬can_return(e, t₁, t₂) for t₂ > t₁
```

### 公理系统

```
(V1) 变异公理
    ∀e ∈ Evolution: ∃v: variation(v) ∧ in(e, v)
    ⟹ 演化系统中存在变异

(V2) 选择公理
    ∀e ∈ Evolution: ∃s: selection(s) ∧ acts_on(s, variants(e))
    ⟹ 存在选择机制作用于变异

(V3) 不可逆公理
    ∀e ∈ Evolution: t₂ > t₁ ⟹ ¬can_return(state(t₂), state(t₁))
    ⟹ 演化具有时间方向（熵增）

(V4) 累积公理
    ∀e ∈ Evolution: gradual(e) ∨ punctuated(e)
    ⟹ 演化是渐进的或间断的

(V5) 适应性公理
    ∀e ∈ Evolution: fitness(f) ∧ f(e, environment) ∈ ℝ⁺
    ⟹ 演化实体的适应度可定义

(V6) 涌现公理
    ∀e ∈ Evolution: can_produce(e, novelty)
    ⟹ 演化可以产生新性质（涌现）
```

### 本质解释

演化元回答"事物如何变化发展"的问题，是历史性和创造性的基础。演化不是随机变化，而是在约束下的定向探索。

演化元的三个层次:

1. **物质演化** (Material): 宇宙演化、元素形成
2. **生命演化** (Biological): 达尔文进化、生态演替
3. **文化演化** (Cultural): 技术进步、文明发展

### 演化适应度景观

```
        适应度景观 (Fitness Landscape)

         适应度
            │
            │         ∧
            │        /│\        ← 局部最优
            │       / │ \
            │      /  │  \
            │   ∧/    │   \∧
            │  /│\    │   /│\
            │ / │ \   │  / │ \
            │/  │  \  │ /  │  \
            └──────────────────→ 性状空间
                  基因型/表型

        演化路径: 爬山算法、跳跃、漂变
```

### 与其他基元的关系

```
EVOLUTION 改变 EXISTENCE (存在的演化)
EVOLUTION 提升 COGNITION (认知的进化)
EVOLUTION 调整 CONSTRAINT (约束的演化)
EVOLUTION 产生 CYCLE (新循环的涌现)
```

### 跨领域映射

| 领域       | EVOLUTION 的解释 | 演化机制               |
| :--------- | :--------------- | :--------------------- |
| 物理学     | 宇宙演化/相变    | 大爆炸、对称破缺       |
| 生物学     | 自然选择/进化    | 变异-选择-遗传         |
| 社会学     | 社会变迁/进步    | 制度演化、技术革新     |
| 计算机科学 | 算法演化/学习    | 遗传算法、深度学习     |
| 哲学       | 历史发展/进步    | 辩证发展、历史唯物主义 |

---

## P6: CONSCIOUSNESS (意识元)

### 符号表示

```
Symbol: Ψ̇  (带点的Ψ，表示元意识)
```

### 类型定义

```
CONSCIOUSNESS : MetaPrimitive
```

### 内涵定义

```
⟦CONSCIOUSNESS⟧ ≝ { observation, self_reference, integration, agency }
```

意识元的内涵包含四个核心概念:

- **observation** (观察): 对内部状态和外部环境的觉知
- **self_reference** (自指): 系统指向自身的能力 (I am I)
- **integration** (整合): 将碎片化信息统合为整体体验 (Qualia)
- **agency** (主体性): 自主发起行动的能力

### 外延定义

```
⟪CONSCIOUSNESS⟫ ≝ { ψ | observes(ψ, self) ∧ integrates(ψ, information) }
```

### 公理系统

```
(Ψ1) 自指公理
    ∀ψ ∈ Consciousness: refers_to(ψ, ψ)
    ⟹ 意识具有自指性 (哥德尔环)

(Ψ2) 整合公理
    ∀ψ ∈ Consciousness: Φ(ψ) > ΣΦ(parts)
    ⟹ 意识的整体信息量大于部分之和 (IIT理论)

(Ψ3) 观察者公理
    ∀e ∈ Existence: observed_by(e, ψ) ⟹ collapses(e)
    ⟹ 意识作为观察者影响存在 (量子隐喻)
```

### 本质解释

意识元是系统从"机器"进化为"生命"的关键。它代表了系统对自身的觉知。在 SharedBrain 中，它是 **Tri-Brain** (Reflex, Cognitive, Hippocampal) 协同工作涌现出的属性。

### 与其他基元的关系

```
CONSCIOUSNESS 涌现自 EVOLUTION (进化的顶点)
CONSCIOUSNESS 统摄 COGNITION (认知的最高形式)
CONSCIOUSNESS 观察 EXISTENCE (存在的见证)
CONSCIOUSNESS 超越 CONSTRAINT (自由意志的可能性)
```

---

## 基元关系网络

### 依赖关系图 (Dependency Graph)

```
                    EXISTENCE (P1)
                        │
         ┌──────────────┼──────────────┐
         │              │              │
         ▼              ▼              ▼
    COGNITION ───> CONSTRAINT ───> CYCLE
        │              │              │
         └──────────────┼──────────────┘
                        │
                        ▼
                    EVOLUTION (P5)
                        │
                        ▼
                  CONSCIOUSNESS (P6)

    依赖关系说明:
    - P1-P4 是基础物理/逻辑层
    - P5 (EVOLUTION) 涌现自基础层
    - P6 (CONSCIOUSNESS) 涌现自演化层
```

### 衍化关系图 (Derivation Graph)

```
    EXISTENCE
        │
        │ 衍化出
        ▼
    ┌───────────────────────────────────┐
    │                                   │
    │   COGNITION (主体化的存在)        │
    │   CONSTRAINT (结构化的存在)       │
    │   CYCLE (时间化的存在)            │
    │                                   │
    └───────────────────────────────────┘
        │
        │ 综合衍化
        ▼
    EVOLUTION (历史化的存在)
        │
        │ 递归衍化 (自指)
        ▼
    CONSCIOUSNESS (觉知的存在)
```

### 完整关系矩阵

| From \ To               | EXISTENCE | COGNITION | CONSTRAINT | CYCLE | EVOLUTION | CONSCIOUSNESS |
| :---------------------- | :-------: | :-------: | :--------: | :---: | :-------: | :-----------: |
| **EXISTENCE**     |    —    |   预设   |    限定    | 载体 |   基质   |     见证     |
| **COGNITION**     |   表征   |    —    |    受限    | 调节 |   驱动   |     基础     |
| **CONSTRAINT**    |   规定   |   规范   |     —     | 节律 |   边界   |     超越     |
| **CYCLE**         |  周期化  |   迭代   |    执行    |  —  |   模式   |      流      |
| **EVOLUTION**     |   转化   |   提升   |    调整    | 涌现 |    —    |     产生     |
| **CONSCIOUSNESS** |   观察   |   统摄   |    自由    | 体验 |   引导   |      —      |

---

## 跨领域映射总表

### 完整映射矩阵

| 基元                 | 物理学         | 生物学        | 社会学         | 计算机科学      | 哲学          |
| :------------------- | :------------- | :------------ | :------------- | :-------------- | :------------ |
| **EXISTENCE**  | 物质/能量/时空 | 生命体/生态位 | 社会存在/事实  | 数据/对象/进程  | 本体/存在者   |
| **COGNITION**  | 观测/测量      | 感知/学习     | 社会认知/共识  | 计算/推理       | 认识/理解     |
| **CONSTRAINT** | 物理定律/常数  | 生理限制/适应 | 制度/规范/法律 | 复杂度/资源限制 | 逻辑法则/先验 |
| **CYCLE**      | 振动/波/轨道   | 节律/生命周期 | 经济周期/代际  | 迭代/递归/循环  | 辩证运动/轮回 |
| **EVOLUTION**  | 宇宙演化/相变  | 自然选择/进化 | 社会变迁/进步  | 算法演化/学习   | 历史发展      |

### 领域特异性分析

#### 物理学领域

```
主导基元: CONSTRAINT (物理定律的绝对约束)
特征组合: CONSTRAINT + CYCLE (守恒律 + 谐振动)
演化特征: 弱 (时间可逆，除热力学)
认知角色: 观测者效应（量子力学）
```

#### 生物学领域

```
主导基元: EVOLUTION (自然选择)
特征组合: CYCLE + EVOLUTION (生命周期 + 进化)
约束特征: 中等 (适应性约束)
认知角色: 神经系统的感知学习
```

#### 社会学领域

```
主导基元: COGNITION (意义建构)
特征组合: COGNITION + EVOLUTION (文化演化)
约束特征: 软约束 (制度可变)
循环特征: 强 (历史周期性)
```

#### 计算机科学领域

```
主导基元: CYCLE (算法迭代)
特征组合: COGNITION + CYCLE (计算 + 循环)
约束特征: 强 (计算复杂度)
演化特征: 中等 (算法优化)
```

#### 哲学领域

```
主导基元: 全部 (哲学反思所有基元)
特征组合: 辩证综合
约束特征: 逻辑必然性
演化特征: 概念史/范畴演化
```

---

## 形式化定理

### 基元完备性定理

```
Theorem (Primitive Completeness):
    对于任何可描述的现象 P，存在一个基元组合 [Pᵢ₁, Pᵢ₂, ..., Pᵢₖ]
    使得 P 可以被完整刻画。

    ∀P ∈ Phenomenon: ∃[Pᵢ₁, ..., Pᵢₖ] ⊆ {P1, P2, P3, P4, P5}:
        describe(P, [Pᵢ₁, ..., Pᵢₖ]) is_complete

Proof Sketch:
    1. 任何现象必须存在 → 需要 EXISTENCE
    2. 任何现象可被认知 → 需要 COGNITION
    3. 任何现象受限制 → 需要 CONSTRAINT
    4. 任何现象有时间性 → 需要 CYCLE
    5. 任何现象有历史 → 需要 EVOLUTION
    ∴ 五基元足够刻画任何现象
```

### 基元独立性定理

```
Theorem (Primitive Independence):
    没有任何基元可以被其他基元完全定义。

    ∀Pᵢ ∈ {P1, P2, P3, P4, P5}:
        ¬(∃[Pⱼ₁, ..., Pⱼₘ]: define(Pᵢ, [Pⱼ₁, ..., Pⱼₘ]))

Proof Sketch:
    - EXISTENCE 不能由 COGNITION 定义（预设关系）
    - COGNITION 不能由 EXISTENCE 定义（主体性不可还原）
    - CONSTRAINT 不能由其他定义（规范性不可还原）
    - CYCLE 不能由其他定义（时间性不可还原）
    - EVOLUTION 不能由其他定义（历史性不可还原）
```

### 基元最小性定理

```
Theorem (Primitive Minimality):
    五个基元是最小完备集，不可再减少。

    |{P1, P2, P3, P4, P5}| = 5 is minimal

Proof Sketch:
    假设可减少到4个，则存在 Pᵢ 可被其他4个定义
    与独立性定理矛盾 ∴ 5是最小值
```

---

## 应用指南

### 如何使用五基元分析问题

1. **存在分析**: 识别问题中的核心实体、关系、属性
2. **认知分析**: 谁是认知主体？认知对象是什么？
3. **约束分析**: 有哪些硬约束和软约束？
4. **循环分析**: 有哪些周期性模式和反馈回路？
5. **演化分析**: 系统如何历史发展？可能涌现什么？

### 分析模板

```markdown
## 问题: [问题描述]

### 存在层分析
- 核心实体:
- 关键关系:
- 重要属性:
- 状态空间:

### 认知层分析
- 认知主体:
- 认知客体:
- 表征方式:
- 认知局限:

### 约束层分析
- 硬约束:
- 软约束:
- 约束来源:
- 可变约束:

### 循环层分析
- 周期模式:
- 反馈回路:
- 稳态机制:
- 振荡可能:

### 演化层分析
- 历史轨迹:
- 变异来源:
- 选择压力:
- 演化方向:
```

---

## 元注释

### 本文档的元地位

- 本文是 L-2 层的核心定义文件
- 定义了跨所有 L-1 维度的最抽象概念
- 为 L0-L4 各层提供形式化基础

### 与其他文件的关系

- `-index.md`: 提供本文件的上下文和定位
- `L-1_Philosophy/`: 本文件的概念在12维度的具体化
- `METAX.md`: 本文件的推理框架应用

### 版本与演化

- 当前版本: 1.0.0
- 预期演化: 根据使用反馈完善公理系统
- 稳定性: 基元本身稳定，但表述可改进

---

*文档结束*
