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
PhilosophyDoc ≝ {Principles, Dimensions, Relations}
∀x ∈ PhilosophyDoc: consistent(x) ∧ derivable(x)
```

---


# 核心原语符号系统


---

## 约束层级 🔴

> **本文件约束**: 🔴 MANDATORY — 完全不可违反
>
> 本文件定义了 L-1 Philosophy 的核心形式化符号系统，所有维度文件必须使用本文件定义的符号进行形式化描述。

| 约束类型 | 说明 |
|:---|:---|
| 🔴 MANDATORY | 本文件所有内容必须严格遵守 |

---

## 0. 文件定位

本文件是 SharedBrain 哲学元元模型的**核心原语符号系统**，为统一描述所有 12 个哲学维度提供形式化工具。

**本文件定义**：
- 集合论原语 — 描述实体与属性
- 逻辑原语 — 描述推理与关系
- 关系原语 — 描述维度间的连接方式
- 模态原语 — 描述可能性与必然性

**与现有维度的关系**：
- 所有 12 个哲学维度（Being、Dynamics、Cognition、Mnemosyne、Semiosis、Chronotope、Genesis、Samsara、Constraint、Ethics、Will、Fabrication）均使用本文件定义的原语进行形式化描述

---

## 1. 集合论原语

### 1.1 基础符号

| 符号 | 名称 | 定义 | 示例 |
|:---|:---|:---|:---|
| `∈` | 属于 | 元素 x 是集合 S 的成员 | `e ∈ Entity`（实体 e 属于实体集合） |
| `∉` | 不属于 | 元素 x 不是集合 S 的成员 | `a ∉ Property`（属性 a 不属于属性集合） |
| `⊆` | 子集 | 集合 A 的所有元素都在集合 B 中 | `Dynamics ⊆ Being`（演化论是本体论的子集） |
| `⊂` | 真子集 | A ⊆ B 且 A ≠ B | `M0 ⊂ Mnemosyne`（M0 是记忆论的真子集） |
| `⊇` | 超集 | 集合 B 包含集合 A | `Being ⊇ Dynamics` |
| `∪` | 并集 | 至少在 A 或 B 中出现的元素集合 | `Entity ∪ Relation` |
| `∩` | 交集 | 同时在 A 和 B 中出现的元素集合 | `Will ∩ Ethics` |
| `∅` | 空集 | 不包含任何元素的集合 | `∅ = {x | ⊥}` |
| `\{}` | 集合 | 元素的有限集合 | `\{Being, Dynamics\}` |

> **修正说明** (v1.2): 原定义 `∅ = no_conflict` 是错误的，违反集合论基本定义。正确的定义是 `∅ = {x | ⊥}` (满足false的元素集合)。新增 `no_conflict` 作为独立概念。
| `|` | such that | 满足条件的元素 | `{x | x ∈ Entity ∧ x.active}` |

### 1.2 索引符号

| 符号 | 名称 | 定义 | 示例 |
|:---|:---|:---|:---|
| `ℰ` | 实体全集 | 所有实体的集合 | `ℰ = {e₁, e₂, ..., eₙ}` |
| `ℛ` | 关系全集 | 所有关系的集合 | `ℛ ⊆ ℰ × ℰ` |
| `ℙ` | 属性全集 | 所有属性的集合 | `ℙ = {p₁, p₂, ..., pₙ}` |
| `ℒ` | 维度全集 | 所有 12 个哲学维度的集合 | `ℒ = {Being, Dynamics, ..., Fabrication}` |
| `ℳ` | 记忆层级全集 | M0-M3 记忆层级 | `ℳ = {M0, M1, M2, M3}` |
| `ℵ` | 无冲突集合 | 无冲突的元素集合 | `ℵ = {C | ¬∃c₁,c₂: conflict(c₁,c₂)}` |

### 1.3 运算符号

| 符号 | 名称 | 定义 | 示例 |
|:---|:---|:---|:---|
| `\` | 差集 | 在 A 中但不在 B 中的元素 | `ℒ \ {Samsara, Genesis}` |
| `×` | 笛卡尔积 | 所有有序对的集合 | `ℰ × ℰ`（实体对） |
| `→` | 函数映射 | 从 A 到 B 的函数 | `Entity → Property` |
| `↦` | 单个映射 | 特定元素的映射 | `e ↦ p`（实体 e 映射到属性 p） |

---

## 2. 逻辑原语

### 2.1 命题逻辑符号

| 符号 | 名称 | 定义 | 示例 |
|:---|:---|:---|:---|
| `¬` | 非 | 命题的否定 | `¬consistent(A)`（A 不一致） |
| `∧` | 与 | 命题的合取 | `A ∧ B`（A 与 B 同时成立） |
| `∨` | 或 | 命题的析取 | `A ∨ B`（A 或 B 至少一个成立） |
| `→` | 蕴含 | 如果 A 则 B | `A → B` |
| `↔` | 等价 | 当且仅当 | `A ↔ B` |
| `⊕` | 异或 | 恰好一个成立 | `A ⊕ B` |

### 2.2 谓词逻辑符号

| 符号 | 名称 | 定义 | 示例 |
|:---|:---|:---|:---|
| `∀` | 全称量词 | 对所有 | `∀e ∈ ℰ: hasIdentity(e)`（所有实体都有身份） |
| `∃` | 存在量词 | 存在至少一个 | `∃d ∈ ℒ: isFundamental(d)`（存在基础维度） |
| `∃!` | 唯一存在量词 | 恰好存在一个 | `∃!p ∈ ℙ: isPrime(p)`（恰好存在一个原始属性） |
| `∄` | 不存在量词 | 不存在 | `∄c ∈ ℒ: isIndependent(c) ∧ isDerived(c)` |

### 2.3 模态逻辑符号

| 符号 | 名称 | 定义 | 示例 |
|:---|:---|:---|:---|
| `□` | 必然 | 必然成立 | `□(Being → exists(Dynamics))`（本体论存在则演化论必然存在） |
| `◇` | 可能 | 可能成立 | `◇possible(Genesis)`（生成论是可能的） |
| `◻` | 必须 | 义务模态 | `◻obligation(Ethics)`（伦理论是必须的） |
| `◇p` | 允许 | 许可模态 | `◇permitted(Will)`（意志论是被允许的） |

---

## 3. 关系原语

### 3.1 基础关系符号

| 符号 | 名称 | 定义 | 形式化 |
|:---|:---|:---|:---|
| `≝` | 定义为 | 形式定义 | `A ≝ {x | P(x)}` |
| `≈` | 等价于 | 实质等价 | `A ≈ B ↔ (A ⊆ B ∧ B ⊆ A)` |
| `⟂` | 正交 | 独立不相关 | `A ⟂ B ↔ ¬∃R: connects(A, B)` |
| `∥` | 平行 | 无因果关系 | `A ∥ B ↔ ¬(A → B) ∧ ¬(B → A)` |
| `↭` | 可交换 | 顺序无关 | `A ↭ B ↔ (A ○ B) = (B ○ A)` |

### 3.2 维度关系符号

| 符号 | 名称 | 定义 | 示例 |
|:---|:---|:---|:---|
| `⊢` | 衍化 | 维度 A 衍生维度 B | `Being ⊢ Dynamics`（本体论衍化出演化论） |
| `⊣` | 逆衍化 | B 是 A 的基础 | `Cognition ⊣ Being`（认知论依赖本体论） |
| `⊕` | 冲突 | 维度 A 与 B 冲突 | `Will ⊕ Constraint`（意志论与约束论存在张力） |
| `⊖` | 冲突解决 (v1.1新增) | A 与 B 冲突，由 C 裁决 | `Constraint ⊕ Ethics ⊖ Prime_Directive` |
| `⊗` | 独立 | 维度 A 与 B 独立 | `Semiosis ⊗ Chronotope` |
| `⊛` | 包含 | 维度 A 包含维度 B | `Cognition ⊛ Mnemosyne` |
| `≋` | 对偶 | 维度 A 与 B 对偶 | `Genesis ≋ Samsara` |
| `⟳` | 循环 | 维度 A 循环依赖 B | `Will ⟳ Ethics ⟳ Constraint` |

### 3.3 自举关系符号

| 符号 | 名称 | 定义 | 示例 |
|:---|:---|:---|:---|
| `⇸` | 验证 | A 验证 B | `Being ⇸ Cognition`（本体论验证认知论） |
| `⤺` | 反馈 | 实践反馈到理论 | `Samsara ⤺ Genesis` |
| `⟲` | 自举 | 自我验证循环 | `ℒ ⟲`（维度网络自我验证） |

### 3.3.1 验证算子形式化定义 (v1.2新增)

> **本节约束**: 🔴 MANDATORY — 必须遵守
>
> v1.2新增：验证算子的完整形式化定义，解决验证规则缺失问题

**验证算子定义**：

```
⇸_v : Relation × Property → Verification

A ⇸_v B ≝ verification(A, B) 满足:

    (V1) □(A → claim(B))        // 验证需要主张
        // A存在时，B被主张

    (V2) □(claim(B) → evidence(B))  // 主张需要证据
        // B的主张需要证据支持

    (V3) ◇(evidence(B) → accept(B)) // 证据可被接受
        // 证据可能被接受（非必然）

    (V4) □(accept(B) → stable(B))   // 接受的命题是稳定的
        // 被接受的命题在相同条件下保持有效
```

**Bootstrap闭环形式化**：

```
Bootstrap_Closed ≝
    □(
        (Being ⇸_v Dynamics) ∧
        (Dynamics ⇸_v Cognition) ∧
        (Cognition ⇸_v Agency) ∧
        (Agency ⇸_v External_Anchor) ∧
        (External_Anchor ⇸_v Being)
    )
```

**验证终止性保障**：

```
verify(A ⇸_v B, depth, timeout):
    if depth > max_depth:
        return timeout_exceeded
    if elapsed > timeout:
        return timeout_exceeded
    if not can_verify(A, B):
        return insufficient_evidence
    return verify_result(A, B)
```

### 3.4 动态关系符号 (v2.1 新增)

> **本节约束**: 🟠 STRICT — 必须遵守
>
> 动态关系符号用于描述关系的变化和传播，是关系扩散机制的核心组件。

| 符号 | 名称 | 定义 | 形式化 |
|:---|:---|:---|:---|
| `↝` | 触发 | A 变化触发 B | `A ↝ B ≝ change(A) → effect(B)` |
| `⤅` | 传播 | 变化在网络中扩散 | `A ⤅ B ≝ ripple(A, B, depth)` |
| `≍` | 同步 | 双向同步保持一致 | `A ≍ B ≝ sync(A) ↔ sync(B)` |

### 3.5 关系分类总结

```
关系全集 ℛ = ℛ_static ∪ ℛ_dynamic

ℛ_static (静态关系):
    ⊢ 衍化、⊣ 依赖、⊕ 冲突、⊗ 独立、⊛ 包含、≋ 对偶、⟳ 循环
    ⇸ 验证、⤺ 反馈、⟲ 自举

ℛ_dynamic (动态关系):
    ↝ 触发、⤅ 传播、≍ 同步
```

### 3.6 动态关系运算符号

| 符号 | 名称 | 定义 | 示例 |
|:---|:---|:---|:---|
| `diffuse` | 扩散函数 | 变化传播算法 | `diffuse(C, G) → I` |
| `impact` | 影响函数 | 量化影响值 | `impact(n, c) ∈ [0,5]` |
| `propagate` | 传播函数 | 递归传播 | `propagate(n, d, w)` |
| `sync` | 同步函数 | 双向同步 | `sync(A, B)` → `{valid}` |

### 3.7 冲突解决机制 (v1.1新增)

> **本节约束**: 🔴 MANDATORY — 必须遵守
>
> 解决维度间冲突的具体规则，用于Bootstrap循环2

#### 3.7.1 冲突类型

| 冲突类型 | 描述 | 示例 |
|:---|:---|:---|
| 价值冲突 | 两个维度追求不同价值目标 | Will ⊕ Constraint |
| 资源冲突 | 有限资源在维度间分配 | Fabrication ⊕ Dynamics |
| 边界冲突 | 维度边界定义重叠 | Ethics ⊕ Will |
| 优先级冲突 | 维度优先级不明确 | Genesis ⊕ Samsara |

#### 3.7.2 解决算子 ⊖

```
⊖ : Conflict × Resolver → Resolution

A ⊕ B ⊖ C  ≝
    conflict(A, B) ∧ resolver(C) → resolution(A, B)
```

#### 3.7.3 解决规则库

| 冲突 | 解决路径 | 裁决者 |
|:---|:---|:---|
| Will ⊕ Constraint | ⊖ Prime_Directive | @Prime |
| Will ⊕ Ethics | ⊖ Prime_Directive | @Prime |
| Fabrication ⊕ Dynamics | ⊖ ContextPriority | 场景上下文 |
| Genesis ⊕ Samsara | ⊖ LifecycleState | 生命周期状态 |
| Semiosis ⊕ Samsara | ⊖ TemporalScope | 时间范围 |

#### 3.7.4 冲突解决算法

```
resolveConflict(A, B):
    1. 检测冲突类型 type(A, B)
    2. 查找解决规则 rule = lookupRule(type)
    3. 获取裁决者 resolver = rule.resolver
    4. 提交裁决 resolution = resolver.decide(A, B)
    5. 应用解决 apply(resolution)
    6. 验证闭环 verify(resolution)
```

#### 3.7.5 Bootstrap循环2的完整形式化

```
// 价值论循环 (v1.1完整版)
Cycle2 ≝
    □(
        (Constraint ⊕ Ethics) ⊖ Prime_Directive ⟲
        ∧
        (Ethics ⊕ Will) ⊖ Prime_Directive ⟲
        ∧
        (Will ⊕ Constraint) ⊖ Prime_Directive ⟲
    )
```
| `conflict` | 冲突检测 | 检测变化冲突 | `conflict(C₁, C₂)` |

### 3.7 影响量级符号

| 符号 | 名称 | 范围 | 含义 |
|:---|:---|:---:|:---|
| `⚡` | Critical | ≥4.0 | 立即阻断 |
| `🔶` | High | ≥2.0 | 48h内审查 |
| `⚠️` | Medium | ≥1.0 | 记录观察 |
| `✓` | Low | <1.0 | 可忽略 |

### 3.8 时态符号

| 符号 | 名称 | 定义 |
|:---|:---|:---|
| `static` | 静态 | 关系不随时变化 |
| `dynamic` | 动态 | 关系随时变化 |
| `stable` | 稳定 | 变化收敛 |
| `volatile` | 易变 | 变化扩散 |

### 3.9 UML关系映射符号 (v2.2 新增)

> **本节约束**: 🟠 STRICT — 必须遵守
>
> UML关系映射符号提供与UML建模语言的兼容映射，用于结构建模和实例关系描述。

#### 3.9.1 结构关系

| 符号 | 名称 | 定义 | 形式化 |
|:---|:---|:---|:---|
| `◆` | 组合 | 强包含，部分不可独立 | `A ◆ B ≝ A ⊂ B ∧ ¬independent(B)` |
| `◇` | 聚合 | 包含，部分可独立 | `A ◇ B ≝ A ⊛ B ∧ independent(B)` |

#### 3.9.2 引用关系

| 符号 | 名称 | 定义 | 形式化 |
|:---|:---|:---|:---|
| `→` | 引用 | A 指向 B | `A → B ≝ references(A, B)` |
| `←` | 被引用 | A 被 B 指向 | `A ← B ≝ referenced_by(B, A)` |
| `↛` | 弱引用 | 可选引用 | `A ↛ B ≝ optional_ref(A, B)` |

#### 3.9.3 层级约束关系

| 符号 | 名称 | 定义 | 形式化 |
|:---|:---|:---|:---|
| `↑` | 上行 | L0 → L1 需审批 | `A ↑ B ≝ escalate(A, B)` |
| `↓` | 下行 | L-1 → L0 自动同步 | `A ↓ B ≝ sync_down(A, B)` |
| `⫝` | 隔离 | 层级间有防火墙 | `A ⫝ B ≝ isolated(A, B)` |

#### 3.9.4 权限关系

| 符号 | 名称 | 定义 | 形式化 |
|:---|:---|:---|:---|
| `∋` | 拥有 | A 拥有修改 B 的权限 | `A ∋ B ≝ owns(A, B)` |
| `⇒` | 授权 | A 授权 B 修改 | `A ⇒ B ≝ delegates(A, B)` |
| `∅` | 禁止 | A 禁止 B 修改 | `A ∅ B ≝ forbids(A, B)` |
| `⇛` | 需要 | A 需要 B 批准 | `A ⇛ B ≝ requires(A, B)` |

#### 3.9.5 同步关系

| 符号 | 名称 | 定义 | 形式化 |
|:---|:---|:---|:---|
| `≡` | 强同步 | 必须完全一致 | `A ≡ B ≝ must_equal(A, B)` |
| `≈` | 弱同步 | 大致一致，允许偏差 | `A ≈ B ≝ approximate(A, B)` |
| `∥` | 异步 | 无需同步 | `A ∥ B ≝ no_sync(A, B)` |
| `◷` | 待同步 | 等待同步 | `A ◷ B ≝ pending_sync(A, B)` |

### 3.10 UML关系强度等级

```
RelationStrength:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Level 5 - 继承/组合 (⊢ / ◆)
    A 是 B 的一部分，B不存在A也不存在
    示例: L0 ◆ L1

Level 4 - 聚合/实现 (⊛ / ≍)
    A 包含 B，但 B 可独立存在
    示例: 框架 ◇ 模型

Level 3 - 关联 (—)
    A 与 B 有结构关系
    示例: 维度之间

Level 2 - 依赖 (⊣)
    A 使用 B，但 B 不属于 A
    示例: 角色 ⊣ 任务

Level 1 - 引用 (→)
    A 指向 B，仅此而已
    示例: 引用关系

Level 0 -/冲突 ( 独立⊗ / ⊕)
    A 与 B 完全无关或冲突
    示例: Semiosis ⊗ Samsara
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

### 3.11 完整关系分类 (v2.2 更新)

```
关系全集 ℛ = ℛ_static ∪ ℛ_dynamic ∪ ℛ_uml

ℛ_static (静态关系):
    ⊢ 衍化、⊣ 依赖、⊕ 冲突、⊗ 独立、⊛ 包含、≋ 对偶、⟳ 循环
    ⇸ 验证、⤺ 反馈、⟲ 自举

ℛ_dynamic (动态关系):
    ↝ 触发、⤅ 传播、≍ 同步

ℛ_uml (UML映射关系):
    结构: ◆ 组合、◇ 聚合
    引用: → 引用、← 被引用、↛ 弱引用
    层级: ↑ 上行、↓ 下行、⫝ 隔离
    权限: ∋ 拥有、⇒ 授权、∅ 禁止、⇛ 需要
    同步: ≡ 强同步、≈ 弱同步、∥ 异步、◷ 待同步
```

---

## 4. 类型论原语

### 4.1 类型构造

| 符号 | 名称 | 定义 | 示例 |
|:---|:---|:---|:---|
| `:` | 类型标注 | x 是类型 T | `e: Entity` |
| `::` | 类型构造 | 类型推导 | `x :: Type` |
| `→` | 函数类型 | 从 A 到 B 的函数 | `Entity → Property` |
| `×` | 积类型 | A 和 B 的乘积 | `Entity × Relation` |
| `+` | 和类型 | A 或 B 的和 | `Internal + External` |
| `1` | 单元类型 | 唯一的值 | `Prime: 1` |
| `0` | 底类型 | 无值 | `Void: 0` |

### 4.2 多态与参数化

| 符号 | 名称 | 定义 | 示例 |
|:---|:---|:---|:---|
| `∀T` | 全类型量词 | 对所有类型 T | `∀T: T → T` |
| `∃T` | 存在类型量词 | 存在类型 T | `∃T: isDimension(T)` |
| `λ` | 抽象 | Lambda 抽象 | `λx: Entity . hasProperty(x)` |
| `·` | 应用 | 函数应用 | `(λx: Entity . p(x)) · e` |

---

## 5. 形式化定义模板

### 5.1 维度定义模板

```bnf
<维度定义> ::= <维度名> <类型标注> <内涵> <外延> <公理>

<内涵> ::= <特征集> ∧ <属性集> ∧ <行为集>

<外延> ::= { x | x ∈ <全集> ∧ <约束条件> }

<公理> ::= <公理1> ∧ <公理2> ∧ ... ∧ <公理n>
```

### 5.2 维度关系定义模板

```bnf
<关系定义> ::= <关系名> : <维度A> <关系符号> <维度B>

<关系性质> ::= { 自反, 对称, 传递, 反对称, 循环 } 的子集
```

### 5.3 示例：本体论维度定义

```
Being : Dimension
内涵   ≝ { 实体, 关系, 属性 }
外延   ≝ { x | x ∈ ℰ ∧ hasIdentity(x) ∧ hasBoundary(x) }
公理   ≝
    (1) ∀e ∈ ℰ: hasIdentity(e)
    (2) ∃r ∈ ℛ: r ⊆ ℰ × ℰ
    (3) ∀p ∈ ℙ: ∃e ∈ ℰ: e ↦ p
```

### 5.4 维度模板扩展：处理复杂概念 (v2.0新增)

> **本节约束**: 🟠 STRICT — 必须遵守
>
> v2.0新增：解决P2-3维度模板不完备问题，支持不可形式化声明

#### 5.4.1 扩展模板结构

```bnf
<维度定义> ::=
    <维度名> <类型标注>
    <内涵>
    <外延>
    <公理>
    <复杂度等级>
    <不可形式化声明>

<复杂度等级> ::= L1 | L2 | L3 | L4

<L1> ::= "完全形式化"      // 可完全用公理描述
<L2> ::= "部分形式化"      // 可形式化核心，边界需解释
<L3> ::= "隐喻形式化"      // 仅能用类比/隐喻表达
<L4> ::= "不可形式化"      // 原则上无法形式化

<不可形式化声明> ::=
    {
        formalizable: <可形式化部分>,
        interpretive: <需人工解释部分>,
        known_bounds: <已知边界>
    }
```

#### 5.4.2 已知边界声明模式

**模式1: 本质限制声明**

```
known_bounds: {
    本质限制: {
        描述: "该概念在原则上无法形式化",
        示例: {意识的起源, 宇宙的终点, Qualia的本质},
        态度: "承认但不放弃探索"
    }
}
```

**模式2: 资源限制声明**

```
known_bounds: {
    资源限制: {
        描述: "当前资源无法完全形式化",
        示例: {自由意志的计算, 长期影响评估},
        态度: "在预算内尽可能形式化"
    }
}
```

**模式3: 认知边界声明**

```
known_bounds: {
    认知边界: {
        描述: "超出当前认知能力",
        示例: {量子引力, 高维空间},
        态度: "标注W-2边界 (可理解但有边界)"
    }
}
```

#### 5.4.3 示例：意志论维度扩展

```
Will : Dimension
内涵   ≝ {Intention, Decision, Persistence, Collaboration}
外延   ≝ {x | x ∈ Action ∧ initiates(x) ∧ drives(x)}
公理   ≝
    (A1) ∀w ∈ Will: hasIntention(w)
    (A2) ∀w ∈ Will: makesDecision(w)
    (A3) □Freedom × □Rationality → StrongWill
    (A4) AgencyWill ⊂ Will
    (A5) ∀a ∈ AgencyWill: □(authorized(a) → executes(a))

复杂度等级  ≝ L2-部分形式化

不可形式化声明  ≝
    可形式化部分: {Intention, Decision, Persistence, Collaboration}
    需人工解释部分: {Freedom的实质, 意志的"程度"计算}
    已知边界: {
        Freedom ⊂ Unformalizable,    // 自由的本质不可形式化
        Qualia ⊂ Unformalizable,    // 主观体验不可形式化
        自主意志 ← Bounded  // 受限于代理架构
    }
```

#### 5.4.4 类型系统扩展

在 `_primitives.md` 中添加新类型支持：

```
// 新增类型
Unformalizable : Type
    描述: 原则上无法形式化的概念
    示例: {意识的起源, Qualia, 宇宙的终点}

KnownBoundary : Type
    描述: 已识别但无法精确描述的边界
    形式: {type: 本质限制|资源限制|认知边界, examples: Set, attitude: String}

Interpretive : Type
    描述: 需要自然语言补充解释的概念
    形式: {core_formal: String, explanation: String}
```

#### 5.4.4 验收标准

```
□ 维度模板支持不可形式化声明
□ 复杂度等级分类完成
□ 已知边界声明模式建立
□ 自由意志概念有明确形式化边界
□ Qualia 概念有明确处理策略
□ 不可知领域有显式声明
```

---

## 5.4 形式化-自然语言映射 (v1.2新增)

> **本节约束**: 🟠 STRICT — 必须遵守
>
> v1.2新增：建立形式化定义与自然语言之间的映射，确保可理解性和可执行性

### 三层映射结构

| 层级 | 表示方式 | 用途 | 示例 |
|:---|:---|:---|:---|
| **Layer 1** | 形式化定义 (≝, ∀, ∃, □, ◇) | 精确推理 | `∀e ∈ ℰ: hasIdentity(e)` |
| **Layer 2** | 可执行规范 (自然语言 + 伪代码) | 实现指导 | `if token > threshold: trigger()` |
| **Layer 3** | 文档解释 (自然语言) | 人类理解 | "所有实体都具有身份" |

### 符号映射表

```
形式化符号 → 自然语言解释:

≝   ::= "定义为" / "内涵是"
∀   ::= "对于所有" / "任意"
∃   ::= "存在" / "至少有一个"
∃!  ::= "恰好存在一个"
□   ::= "必然" / "一定"
◇   ::= "可能" / "也许"
→   ::= "蕴含" / "则"
↔   ::= "当且仅当" / "等价于"
⊢   ::= "衍化出" / "产生"
⊣   ::= "依赖于" / "以...为基础"
⊕   ::= "与...冲突" / "与...张力"
⊖   ::= "由...裁决" / "通过...解决"
⟲   ::= "自我验证" / "循环验证"
⇸   ::= "验证" / "检验"
⤺   ::= "反馈到" / "回溯到"
```

### 示例：完整三层映射

```
// Layer 1: 形式化定义
Dimension ≝
    (D1) ∀d ∈ ℒ: hasName(d) ∧ hasDefinition(d)
    (D2) ∃d₀ ∈ ℒ: isFundamental(d₀)
    (D3) □(isFundamental(d) → ¬∃d' ∈ ℒ: d' ⊢ d)

// Layer 2: 可执行规范
function isFundamental(dimension):
    // 检查该维度是否是基础维度
    // 条件1: 没有其他维度衍生它
    if hasDerivator(dimension):
        return false
    // 条件2: 其他维度依赖它
    if countDependents(dimension) > 0:
        return true
    return false

// Layer 3: 文档解释
基础维度是指：
1. 没有其他维度可以衍生它（它是"源"）
2. 其他维度在定义时依赖它（它是"根"）
例如：Being（存在）是所有维度的基础
```

---

## 6. 维度符号速查表

### 6.1 集合表示

| 维度 | 符号 | 全集表示 |
|:---|:---|:---|
| 本体论 | `Being` | `ℰ_Being = ℰ`（实体全集） |
| 演化论 | `Dynamics` | `ℰ_Dynamics = {e ∈ ℰ | hasState(e)}` |
| 认知论 | `Cognition` | `ℰ_Cognition = {k ∈ Knowledge | classified(k)}` |
| 记忆论 | `Mnemosyne` | `ℳ = {M0, M1, M2, M3}` |
| 语言论 | `Semiosis` | `Σ = {t ∈ Term | hasMeaning(t)}` |
| 时空论 | `Chronotope` | `𝒯 = {system_time, human_time}` |
| 生成论 | `Genesis` | `ℰ_Genesis = {e ∈ ℰ | isBorn(e)}` |
| 轮回论 | `Samsara` | `𝒮 = {孵化, 成长, 退役}` |
| 约束论 | `Constraint` | `𝒞 = {boundary, rule, penalty}` |
| 伦理论 | `Ethics` | `ℰ_Ethics = {value, principle, duty}` |
| 意志论 | `Will` | `𝒲 = {intention, decision, persistence}` |
| 构建论 | `Fabrication` | `ℱ = {concept, design, execution, validation}` |

### 6.2 关系表示

| 关系类型 | 符号 | 示例 |
|:---|:---|:---|
| 基础-衍生 | `Being ⊢ *` | `Being ⊢ Dynamics` |
| 依赖 | `* ⊣ Being` | `Cognition ⊣ Being` |
| 冲突 | `⊕` | `Will ⊕ Constraint` |
| 正交 | `⟂` | `Semiosis ⟂ Samsara` |
| 循环验证 | `⟲` | `ℒ ⟲` |

---

## 7. 形式化语法（EBNF）

### 7.1 维度语言

```ebnf
维度表达式 ::= 维度名
             | 维度集
             | 维度运算

维度集 ::= '{' 维度列表 '}'
        | 维度名 '∪' 维度集
        | 维度集 '∩' 维度集

维度运算 ::= 维度集 '⊢' 维度集    (* 衍化 *)
          | 维度集 '⊣' 维度集    (* 依赖 *)
          | 维度集 '⊕' 维度集    (* 冲突 *)
          | 维度集 '⊗' 维度集    (* 独立 *)

维度列表 ::= 维度名 [',' 维度列表]
```

### 7.2 命题表达

```ebnf
命题 ::= 原子命题
       | '¬' 命题
       | 命题 '∧' 命题
       | 命题 '∨' 命题
       | 命题 '→' 命题
       | '∀' 变量 '.' 命题
       | '∃' 变量 '.' 命题

原子命题 ::= 维度名 '(' 参数列表 ')'
          | 参数集 '∈' 维度集
          | 参数集 '⊆' 参数集
```

---

## 8. 使用示例

### 8.1 维度关系表达

**示例一：基础维度定义**

```
isFundamental(Being) ≝ True
isFundamental(Dynamics) ≝ False
isDerived(Dynamics) ≝ (Being ⊢ Dynamics)

∀d ∈ ℒ: isFundamental(d) → ¬∃b ∈ ℒ: b ⊢ d
```

**示例二：循环验证表达**

```
Bootstrap ≝
    □(Being ⇸ Dynamics) ∧
    □(Dynamics ⇸ Cognition) ∧
    □(Cognition ⇸ Will) ∧
    □(Will ⇸ Being) ∧
    ◇⤺(Samsara ⤺ Genesis ⤺ Generation)
```

**示例三：冲突检测表达**

```
hasConflict(A, B) ≝
    ¬(A ⊛ B) ∧
    (∀r ∈ Rules: (A ⊢ r) → ¬(B ⊢ r))

willConflict ≝ Will ⊕ Constraint
```

---

## 9. 与现有维度的映射

| 维度 | 核心原语 | 关键集合 | 核心关系 |
|:---|:---|:---|:---|
| 本体论 | `∈, ⊆, ∪` | `ℰ, ℛ, ℙ` | `⊢`（衍化其他维度） |
| 演化论 | `∀, ∃, →` | `{状态变迁}` | `⊢` from Being |
| 认知论 | `◇, ◻` | `{已知, 未知, 不可知}` | `⊣` to Being |
| 记忆论 | `∈, ⊂` | `ℳ = {M0,M1,M2,M3}` | `⊛` in Cognition |
| 语言论 | `λ, ·` | `Σ`（术语空间） | `⟂` to Samsara |
| 时空论 | `{system, human}` | `𝒯` | `↭` with all |
| 生成论 | `◇` | `{能量聚合}` | `≋` with Samsara |
| 轮回论 | `⟳` | `𝒮` | `⤺` to Genesis |
| 约束论 | `→, ¬` | `𝒞` | `⊕` with Will |
| 伦理论 | `◻, ◇p` | `{价值}` | `⊣` to Constraint |
| 意志论 | `□, ◇` | `𝒲` | `⊕` with Constraint |
| 构建论 | `∀, ∃!` | `ℱ` | `⇸` (validates all) |

---

## 10. 元数据

| 字段 | 值 |
|:---|:---|
| Status | ACTIVE |
| Version | 2.2 |
| Created | 2026-02-14 |
| Layer | L0 天道层 — 哲学元元模型 |
| Dependencies | None（本文件是元层定义） |
| Supersedes | None |

---

*本原语系统为 SharedBrain 的 12 个哲学维度提供统一的形式化描述工具，支持维度关系的形式化推理与自举验证。*

_— @Worker-Kiro, 2026-02-14_
