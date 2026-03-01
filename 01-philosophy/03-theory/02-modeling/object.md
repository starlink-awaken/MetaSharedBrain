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
Object ≝ { ... }
```





---


# OBR 对象本体 (Object)


---

## 形式化摘要 ≝

```
OBR_Object : OBR_Element
内涵  ≝ {Entity, State, Identity}
外延  ≝ {o | o ∈ Object ∧ hasIdentity(o) ∧ hasState(o)}
公理  ≝
    (OB-1) Object ≝ {Entity, State, Identity}
    (OB-2) ∀o ∈ Object: entity(o) ∧ state(o) ∧ identity(o)
    (OB-3) □(unique_identity ∧ observable_state)
依赖  ⊣ {OBR, Being}
衍化  ⊢ {L0, L1}
约束  🟠 STRICT
```

---

## 1. 对象定义

### 1.1 对象三要素

```
Object ≝ {
    Entity:   {e | e ∈ ℰ ∧ exists(e) ∧ discrete(e)},
    State:    {s | s ∈ ℙ ∧ changeable(s) ∧ observable(s)},
    Identity: {i | i ∈ ℙ ∧ unique(i) ∧ persistent(i)}
}
```

### 1.2 实体 (Entity)

| 形式化        | 描述             |
| :------------ | :--------------- |
| `e: Entity`   | 实体，存在的根本 |
| `exists(e)`   | 实体存在性       |
| `discrete(e)` | 实体可区分性     |

### 1.3 状态 (State)

| 形式化          | 描述                 |
| :-------------- | :------------------- |
| `s: State`      | 状态，实体的属性快照 |
| `changeable(s)` | 状态可变性           |
| `observable(s)` | 状态可观察性         |

### 1.4 身份 (Identity)

| 形式化          | 描述                 |
| :-------------- | :------------------- |
| `i: Identity`   | 身份，实体的唯一标识 |
| `unique(i)`     | 身份唯一性           |
| `persistent(i)` | 身份持久性           |

---

## 2. 对象建模

### 2.1 对象定义模板

```markdown
## Object: [对象名称]

### Entity
- 定义: [实体的本质]
- 属性: [属性列表]

### State
- 状态空间: {state1, state2, ...}
- 初始状态: [初始状态]
- 终态: [终止状态]

### Identity
- 标识符: [标识符类型]
- 唯一性约束: [约束条件]
```

### 2.2 示例：Contract 对象

```
Object: Contract

Entity:
  - 定义: 双方达成的法律协议
  - 属性: {parties, terms, duration}

State:
  - 状态空间: {draft, review, signed, expired}
  - 初始状态: draft
  - 终态: expired

Identity:
  - 标识符: contract_id (UUID)
  - 唯一性: 全局唯一
```

---

## 3. 与 Being 本体论的映射

```
OBR_Object → L-1/Being:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Object.Entity    ≝ Being.Entity
Object.State    ≝ Being.Property
Object.Identity  ≝ Being.Relation (特殊)

验证:
    Object.Entity ⊢ Being.Entity
    Object.State ⊢ Being.Property
    Object.Identity ⊢ Being.Relation
```

---

*Object — 对象是存在的第一性表达。*
