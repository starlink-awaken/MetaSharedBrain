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
Rule ≝ { ... }
```





---


# OBR 规则本体 (Rule)


---

## 形式化摘要 ≝

```
OBR_Rule : OBR_Element
内涵  ≝ {Invariant, Scope, Temporal}
外延  ≝ {r | r ∈ Rule ∧ always(r) ∧ enforceable(r)}
公理  ≝
    (RC-1) Rule ≝ {Invariant, Scope, Temporal}
    (RC-2) ∀r ∈ Rule: ∀t ∈ Time: holds(r, t)
    (RC-3) □(scope_defined ∧ temporal_bounded)
依赖  ⊣ {OBR, Constraint}
衍化  ⊢ {L0, L1}
约束  🟠 STRICT
```

---

## 1. 规则定义

### 1.1 规则三要素

```
Rule ≝ {
    Invariant: {r | r ∈ ℛ ∧ always(r) ∧ never_violated(r)},
    Scope:     {s | s ⊆ ℰ ∧ applies_to(s, r)},
    Temporal:  {t | t ∈ Time ∧ when(r, t)}
}
```

### 1.2 不变式 (Invariant)

| 形式化              | 描述                   |
| :------------------ | :--------------------- |
| `inv(r)`            | 不变式，永恒成立的命题 |
| `always(r)`         | 规则在所有时间点都成立 |
| `never_violated(r)` | 规则不可被违反         |

### 1.3 作用范围 (Scope)

| 形式化                       | 描述                       |
| :--------------------------- | :------------------------- |
| `scope(r)`                   | 规则适用的实体集合         |
| `applies_to(s, r)`           | 范围对规则的约束           |
| `∀o ∈ scope(r): holds(r, o)` | 范围内所有对象都受规则约束 |

### 1.4 时间维度 (Temporal)

| 形式化                     | 描述                 |
| :------------------------- | :------------------- |
| `temp(r)`                  | 规则生效的时间条件   |
| `when(r, t)`               | 规则在特定时间点生效 |
| `∀t: temporal_valid(r, t)` | 时间维度的有效性     |

---

## 2. 规则建模

### 2.1 规则定义模板

```markdown
## Rule: [规则名称]

### Invariant
- 命题: [规则描述]
- 形式化: [∀x: P(x) → Q(x)]

### Scope
- 适用范围: [对象类型]
- 约束条件: [约束描述]

### Temporal
- 生效时间: [时间条件]
- 失效条件: [失效条件]
```

### 2.2 示例：签署协议规则

```
Rule: ContractSigningRule

Invariant:
  - 命题: 只有已签署的合同才能产生法律效力
  - 形式化: ∀c ∈ Contract: effective(c) → signed(c)

Scope:
  - 适用范围: Contract 对象
  - 约束条件: 所有合同对象

Temporal:
  - 生效时间: 规则创建后立即生效
  - 失效条件: 合同终止
```

---

## 3. 规则类型

### 3.1 规则分类

| 类型           | 形式化         | 描述                 |
| :------------- | :------------- | :------------------- |
| **约束规则**   | `Constraint`   | 对对象状态的限制     |
| **行为规则**   | `Precondition` | 行为执行的前置条件   |
| **不变式规则** | `Invariant`    | 永恒成立的状态关系   |
| **派生规则**   | `Derived`      | 从其他规则推导的规则 |

### 3.2 规则约束

```
规则约束规则:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. 确定性:
    ∀r ∈ Rule, o ∈ Scope(r): holds(r, o) ∨ ¬holds(r, o)

2. 可执行性:
    ∀r ∈ Rule: enforceable(r) → checkable(r)

3. 最小性:
    ∀r₁, r₂ ∈ Rule: (r₁ ⊆ r₂) → ¬independent(r₁)
```

---

## 4. 与 Constraint 约束论的映射

```
OBR_Rule → L-1/Constraint:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Rule.Invariant    ≝ Constraint.Rule-R (资源约束)
Rule.Scope       ≝ Constraint.Rule-T (时间约束)
Rule.Temporal    ≝ Constraint.Rule-I (中断约束)

验证:
    Rule ⊢ Constraint
    (规则本体论衍化出约束论维度)
```

---

## 5. OBR 三元组统一视角

```
OBR 完整映射:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Object.Entity    → Being.Entity
Object.State     → Being.Property
Object.Identity  → Being.Relation

Action.Behavior  → Dynamics.Mutation
Action.Precondition → Dynamics.Condition
Action.Postcondition → Dynamics.Effect

Rule.Invariant   → Constraint.Rule-R
Rule.Scope       → Constraint.Boundary
Rule.Temporal    → Constraint.Penalty

统一验证:
    OBR = Object ∪ Action ∪ Rule
    OBR ⊢ L-1 (Being ∪ Dynamics ∪ Constraint)
```

---

*Rule — 规则是不变式的表达。*
