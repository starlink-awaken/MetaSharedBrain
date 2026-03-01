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
Action ≝ { ... }
```





---


# OBR 行为本体 (Action)


---

## 形式化摘要 ≝

```
OBR_Action : OBR_Element
内涵  ≝ {Behavior, Precondition, Postcondition}
外延  ≝ {a | a ∈ Action ∧ transforms(a) ∧ constrains(a)}
公理  ≝
    (AC-1) Action ≝ {Behavior, Precondition, Postcondition}
    (AC-2) ∀a ∈ Action: pre(a) → post(a)
    (AC-3) □(deterministic_effect)
依赖  ⊣ {OBR, Dynamics}
衍化  ⊢ {L0, L1}
约束  🟠 STRICT
```

---

## 1. 行为定义

### 1.1 行为三要素

```
Action ≝ {
    Behavior:     {b | b ∈ ℰ × ℰ ∧ transitions(b)},
    Precondition: {p | p ∈ Constraint ∧ required(p, b)},
    Postcondition:{c | c ∈ State ∧ changed(c, b)}
}
```

### 1.2 行为 (Behavior)

| 形式化           | 描述                               |
| :--------------- | :--------------------------------- |
| `b: Behavior`    | 行为，从一种状态到另一种状态的转换 |
| `transitions(b)` | 行为导致状态转换                   |

### 1.3 前置条件 (Precondition)

| 形式化             | 描述                   |
| :----------------- | :--------------------- |
| `pre(a)`           | 行为执行必须满足的条件 |
| `required(pre, a)` | 前置条件对行为的约束   |

### 1.4 后置条件 (Postcondition)

| 形式化             | 描述               |
| :----------------- | :----------------- |
| `post(a)`          | 行为执行后的状态   |
| `changed(post, a)` | 行为导致的状态变化 |

---

## 2. 行为建模

### 2.1 行为定义模板

```markdown
## Action: [行为名称]

### Behavior
- 从: [起始状态]
- 到: [目标状态]
- 转换: [转换描述]

### Precondition
- 条件1: [条件描述]
- 条件2: [条件描述]

### Postcondition
- 变化1: [状态变化]
- 变化2: [状态变化]
```

### 2.2 示例：Sign 行为

```
Action: Sign

Behavior:
  - 从: draft
  - 到: signed
  - 转换: 双方签署协议

Precondition:
  - 条件1: 协议内容已确定
  - 条件2: 双方已确认

Postcondition:
  - 变化1: status = signed
  - 变化2: signed_at = timestamp
```

---

## 3. 行为类型

### 3.1 行为分类

| 类型     | 形式化       | 描述           |
| :------- | :----------- | :------------- |
| **转换** | `Transition` | 状态变化       |
| **查询** | `Query`      | 读取状态不改变 |
| **创建** | `Create`     | 生成新对象     |
| **销毁** | `Destroy`    | 删除对象       |
| **组合** | `Composite`  | 多个行为组合   |

### 3.2 行为约束

```
行为约束规则:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. 完备性:
    pre(a) ∧ execute(a) → post(a)

2. 确定性:
    ∀s, a: pre(s, a) → unique(post(s, a))

3. 可观察性:
    post(a) → observable_change(a)
```

---

## 4. 与 Dynamics 演化论的映射

```
OBR_Action → L-1/Dynamics:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Action.Behavior    ≝ Dynamics.Mutation
Action.Precondition≝ Dynamics.Condition
Action.Postcondition ≝ Dynamics.Effect

验证:
    Action ⊢ Dynamics
    (行为本体论衍化出演化论维度)
```

---

*Action — 行为是状态改变的表达。*
