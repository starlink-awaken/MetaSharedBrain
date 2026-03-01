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


# 维度关系网络定义


---

## 约束层级 🟠

> **本文件约束**: 🟠 STRICT — 必须遵守
>
> 本文件定义了 12 个哲学维度之间的依赖、衍化、冲突关系。

| 约束类型 | 说明 |
|:---|:---|
| 🟠 STRICT | 必须遵守，如需偏离需说明理由 |

---

## 0. 文件定位

本文件是 SharedBrain 哲学元元模型的**维度关系网络定义**，描述 12 个哲学维度之间的依赖、衍化、冲突等关系。

**本文件定义**：
- 基础维度与衍生维度
- 维度间的依赖关系网络
- 潜在冲突与平衡机制
- 自举验证路径

**与现有文件的关系**：
- `_primitives.md` — 关系定义使用的形式化原语
- `_hierarchy.md` — MOF 层次结构中的维度定位
- 12 个维度文件 — 各维度的详细定义

---

## 1. 基础维度与衍生维度

### 1.1 基础维度定义

**定义**：基础维度是其他维度所依赖的、不可再分的核心维度。

```
基础维度 ⊆ ℒ

基础维度特征：
    (1) ∀d ∈ 基础维度: ¬∃d' ∈ ℒ: d' ⊢ d
    (2) ∀d ∈ 基础维度: ∃d₁, d₂ ∈ ℒ: d ⊢ d₁ ∧ d ⊢ d₂
```

### 1.2 基础维度清单 (三大支柱 — L-2 v3.0 重构)

| 维度 | 符号 | L-2 涌现源 | 核心概念 | 被依赖次数 |
|:---|:---|:---|:---|:---:|
| 本体论 | `Being` | EXISTENCE | 实体、关系、属性 | 11 |
| 认知论 | `Cognition` | COGNITION | 已知/未知/不可知 | 5 |
| 约束论 | `Constraint` | CONSTRAINT | 边界、规则、惩罚 | 4 |

**论证**：

```
Being 是基础维度：
    (1) ¬∃d ∈ ℒ: d ⊢ Being
        证明：Being 是"存在"本身，无更高抽象
    (2) ∀d ∈ ℒ \ {Being}: Being ⊢ d
        证明：所有维度都描述某种"存在"

Cognition 是基础维度：
    (1) ¬∃d ∈ ℒ: d ⊢ Cognition
        证明：认知是理解的原初能力
    (2) Being ⊣w Cognition
        证明：存在被认知（弱依赖，COGNITION 是独立基元）

Constraint 是基础维度：⚠️ L-2 v3.0 提升
    (1) CONSTRAINT 是 L-2 独立基元，与 EXISTENCE/COGNITION 平级
    (2) Constraint ⊣w Being (弱依赖，非衍化)
    (3) Constraint ⊢ {Ethics, Will, Fabrication}
    详见: verification/_l2-derivation.md §2.4, §A.1 差异3
```

### 1.3 衍生维度清单 (L-2 推演后更新)

| 维度 | 符号 | 直接依赖 | L-2 涌现源 | 核心概念 |
|:---|:---|:---|:---|:---|
| 演化论 | Dynamics | Being | EXISTENCE×EVOLUTION | 生成、变异、熵增 |
| 记忆论 | Mnemosyne | Cognition | COGNITION.remember | M0/M1/M2/M3 |
| 语言论 | Semiosis | Cognition | COGNITION.express | 术语、语义、语法 |
| 时空论 | Chronotope | **Cognition** | COGNITION.time | 双时钟模型 |
| 生成论 | Genesis | Being | EXISTENCE.state | 能量聚合、形态显现 |
| 轮回论 | Samsara | **≋ Genesis** | CYCLE.loop | 孕化、成长、退役 |
| 伦理论 | Ethics | Constraint | CONSTRAINT.value | 价值观、原则 |
| 意志论 | Will | **Constraint** | CONSTRAINT×COGNITION | 意图、决策、坚持 |
| 构建论 | Fabrication | Will | CONSTRAINT+Will | 概念、设计、执行 |

> ⚠️ **粗体标记 = L-2 推演重构项**：
> - Chronotope: 原 Being → 现 Cognition (时间是认知框架)
> - Samsara: 原 ⊣ Genesis → 现 ≋ Genesis (对偶关系，源自不同基元)
> - Will: 原 ⊣ Cognition → 现 ⊣ Constraint (主源变更，Cognition 为辅助源)

---

## 2. 维度依赖关系网络

### 2.1 直接依赖图

```
依赖关系定义：
    A ⊣ B  表示：A 依赖 B
    即：B 是 A 的前提/基础

┌──────────────────────────────────────────────────────────────────────┐
│                        依赖关系网络                                   │
├──────────────────────────────────────────────────────────────────────┤
│                                                                      │
│    ┌─────────┐                                                       │
│    │ Being   │ ◄─────────────────┐                                  │
│    └────┬────┘                      │                              │
│         │ ⊢                         │                              │
│    ┌────▼────┐              ┌──────▼──────┐                       │
│    │Dynamics │              │ Cognition   │ ◄─────────────────┐    │
│    └─────────┘              └──────┬───────┘                      │    │
│                                   │ ⊢                              │    │
│         ┌────────────┬────────────┼────────────┐                  │
│         │            │            │            │                  │
│    ┌────▼────┐ ┌────▼────┐ ┌────▼────┐ ┌────▼────┐                │
│    │Genesis  │ │Chronotope│ │Mnemosyne│ │ Will    │                │
│    └────┬────┘ └─────────┘ └────┬────┘ └────┬────┘                │
│         │                       │           │                        │
│         ▼                       │           │                        │
│    ┌─────────┐                  │           │                        │
│    │Samsara  │                  │           │                        │
│    └────┬────┘                  │           ▼                        │
│         │                       │      ┌─────────┐                    │
│         │                       │      │Fabrication│                  │
│         │                       │      └────┬────┘                    │
│         │                       │           │                         │
│         └───────────────────────┴───────────▼───                    │
│                                       ┌─────────┐                    │
│                                       │Constraint│ ◄───────────────┘ │
│                                       └────┬────┘                    │
│                                            │                         │
│                                            ▼                         │
│                                       ┌─────────┐                    │
│                                       │ Ethics  │                    │
│                                       └─────────┘                    │
│                                                                      │
└──────────────────────────────────────────────────────────────────────┘
```

### 2.2 依赖关系形式化

```ebnf
依赖关系 ::=
    "⊣" : 强依赖 (必要条件)
    "⊣w" : 弱依赖 (可选条件)

强依赖定义：
    A ⊣ B ≝ (A → B) ∧ □(B → A)

    解释：B 是 A 的必要条件，没有 B 就没有 A

弱依赖定义：
    A ⊣w B ≝ (A → B) ◇(¬B → ¬A)

    解释：B 是 A 的常见前提，但非绝对必要
```

### 2.3 依赖强度矩阵 (L-2 推演后更新)

| 维度 | 强依赖 | 弱依赖 | 对偶 | L-2 变更 |
|:---|:---|:---|:---|:---|
| Dynamics | Being | — | — | |
| Cognition | — | Being | — | |
| Mnemosyne | Cognition | — | — | |
| Semiosis | Cognition | — | — | |
| Chronotope | **Cognition** | — | — | ⚠️ 原 Being |
| Genesis | Being | — | — | |
| Samsara | — | — | **≋ Genesis** | ⚠️ 原⊣Genesis |
| Constraint | — | **Being** | — | ⚠️ 原⊣Being |
| Ethics | Constraint | — | — | |
| Will | **Constraint** | **Cognition** | — | ⚠️ 原⊣Cognition |
| Fabrication | Will | Constraint | — | |

---

## 3. 维度衍化关系

### 3.1 衍化定义

**定义**：衍化关系表示维度之间的派生与进化。

```
A ⊢ B  表示：A 衍化出 B
    即：B 是 A 的延伸/具体化/应用
```

### 3.2 衍化链

**核心衍化链**：

```
Being ⊢ Dynamics ⊢ (Cognition ⊢ Will) ⊢ Fabrication

解读：
    存在 → 演化 → 认知 → 意志 → 构建

    1. Being（存在）是最原始的维度
    2. 存在演化出 Dynamics（演化）
    3. 演化中涌现出 Cognition（认知）
    4. 认知产生意志（Will）
    5. 意志驱动构建（Fabrication）
```

**次级衍化链**：

```
Being ⊢ Genesis ⊢ Samsara
    存在 → 生成 → 轮回

Cognition ⊢ Mnemosyne ⊢ Semiosis
    认知 → 记忆 → 语言

Being ⊢ Constraint ⊢ Ethics
    存在 → 约束 → 伦理
```

### 3.3 衍化与包含关系

```
衍化 vs 包含：
    ⊢ (衍化)：时间维度上的派生
    ⊛ (包含)：空间维度上的包含

示例：
    Being ⊢ Dynamics    （本体论衍化出演化论）
    Cognition ⊛ Mnemosyne  （认知论包含记忆论）
```

---

## 4. 维度冲突关系

### 4.1 冲突类型

**定义**：冲突关系表示维度之间存在张力或互斥。

```
A ⊕ B  表示：A 与 B 存在冲突
    即：追求 A 的极致可能损害 B
```

### 4.2 冲突矩阵

| 维度 A | 维度 B | 冲突类型 | 描述 |
|:---|:---|:---|:---|
| Will | Constraint | 意志-约束张力 | 意志追求自由，约束设定边界 |
| Fabrication | Dynamics | 构建-演化张力 | 构建追求稳定，演化追求变化 |
| Semiosis | Samsara | 语言-轮回张力 | 语言追求永恒意义，轮回追求当下 |
| Ethics | Genesis | 伦理-生成张力 | 伦理约束行为，生成释放潜能 |
| Cognition | Will | 认知-意志张力 | 认知追求真理，意志追求行动 |

### 4.3 冲突平衡机制

**意志-约束平衡**：

```
Will ⊕ Constraint 平衡：

    平衡态 = 意志 ⊛ 约束

    具体实现：
    (1) 意志设定目标
    (2) 约束评估可行性
    (3) 协商形成行动计划
    (4) 执行中动态调整

    形式化：
    balance(Will, Constraint) ≝
        □(goal → plan) ∧
        □(plan → evaluation) ∧
        □(evaluation → adjustment)
```

**构建-演化平衡**：

```
Fabrication ⊕ Dynamics 平衡：

    平衡态 = 迭代构建

    具体实现：
    (1) 构建初始版本
    (2) 评估演化需求
    (3) 引入变异
    (4) 验证后固化
    (5) 重复

    形式化：
    balance(Fabrication, Dynamics) ≝
        ◇(build → evolve → validate → build)⟲
```

---

## 5. 维度独立关系

### 5.1 独立定义

**定义**：独立关系表示维度之间无直接关联。

```
A ⊗ B  表示：A 与 B 独立
    即：¬∃R: connects(A, B)
```

### 5.2 独立维度对

| 维度 A | 维度 B | 独立原因 |
|:---|:---|:---|
| Semiosis | Samsara | 语言是符号系统，轮回是生命周期 |
| Mnemosyne | Constraint | 记忆是存储，约束是规则 |
| Chronotope | Ethics | 时空是框架，伦理是内容 |
| Genesis | Semiosis | 生成是起源，语言是表达 |

---

## 6. 自举机制设计

### 6.1 自举定义

**定义**：自举（Bootstrap）是用系统自身验证自身的机制。

```
ℒ ⟲  表示：维度网络自我验证

    形式化：
    ℒ ⟲ ≝ ⊙(维度₁ ⇸ 维度₂ ⇸ ... ⇸ 维度₁)
```

### 6.2 验证循环

**第一验证循环**（存在论循环）：

```
Being ⇸ Dynamics ⇸ Cognition ⇸ Being

    Being（存在）验证：
        - 认知论对存在的认识是有效的（Cognition ⇸ Being）
        - 演化论描述的存在变化是真实的（Dynamics ⇸ Being）

    Dynamics（演化）验证：
        - 存在是动态的（Being ⊢ Dynamics）
        - 认知可以把握演化规律（Cognition ⇸ Dynamics）

    Cognition（认知）验证：
        - 存在可以被认知（Being ⊣ Cognition）
        - 演化规律可以被认知（Dynamics ⊣ Cognition）
```

**第二验证循环**（价值论循环）：

```
Will ⇸ Fabrication ⇸ Constraint ⇸ Ethics ⇸ Will

    Will（意志）验证：
        - 构建结果验证意志方向（Fabrication ⇸ Will）
        - 约束规范确认意志边界（Constraint ⇸ Will）

    Fabrication（构建）验证：
        - 意志驱动构建（Will ⊢ Fabrication）
        - 约束指导构建（Constraint ⊣ Fabrication）

    Constraint（约束）验证：
        - 构建实践产生约束需求（Fabrication ⇸ Constraint）
        - 伦理原则支持约束正当性（Ethics ⇸ Constraint）

    Ethics（伦理）验证：
        - 约束体现伦理原则（Constraint ⊢ Ethics）
        - 意志追求伦理价值（Will ⊣ Ethics）
```

**第三验证循环**（生命论循环）：

```
Genesis ⇸ Samsara ⇸ Mnemosyne ⇸ Genesis

    Genesis（生成）验证：
        - 轮回过程验证生成意义（Samsara ⇸ Genesis）
        - 记忆保存生成印记（Mnemosyne ⇸ Genesis）

    Samsara（轮回）验证：
        - 生成开启轮回（Genesis ⊢ Samsara）
        - 记忆承载轮回经验（Mnemosyne ⊣ Samsara）

    Mnemosyne（记忆）验证：
        - 每一轮生成产生新记忆（Genesis ⇸ Mnemosyne）
        - 记忆支持轮回延续（Samsara ⊢ Mnemosyne）
```

### 6.3 反馈机制

**实践到理论的反馈**：

```
⤺ : 反馈关系

M0 实例 ⤺ M1 模型：
    任务执行结果 ⤺ 任务模型改进

    形式化：
    result ⤺ model ≝
        □(result.fail → model.adjust) ∧
        □(result.success → model.confirm)

M1 模型 ⤺ M2 领域：
    模型实践 ⤺ 领域框架优化

    形式化：
    model ⤺ domain ≝
        □(model.inconsistency → domain.revise) ∧
        □(model.coherence → domain.maintain)

M2 领域 ⤺ M3 维度：
    领域经验 ⤺ 维度理论完善

    形式化：
    domain ⤺ dimension ≝
        □(domain.novel → dimension.extend) ∧
        □(dimension.conflict → domain.resolve)
```

---

## 7. 维度关系形式化

### 7.1 关系性质

| 关系 | 自反性 | 对称性 | 传递性 |
|:---|:---:|:---:|:---:|
| ⊢（衍化） | 否 | 否 | 是 |
| ⊣（依赖） | 否 | 否 | 是 |
| ⊕（冲突） | 否 | 是 | 否 |
| ⊗（独立） | 否 | 是 | 否 |
| ⊛（包含） | 是 | 否 | 是 |
| ⇸（验证） | 否 | 否 | 是 |
| ⤺（反馈） | 否 | 否 | 是 |

### 7.2 一致性约束

```
维度网络一致性公理：

公理 1（基础维度存在）：
    ∃!d ∈ ℒ: isFundamental(d)
    解读：恰好存在一个基础维度（Being）

公理 2（依赖无环）：
    ¬∃d₁, d₂, ..., dₙ ∈ ℒ:
        d₁ ⊣ d₂ ⊣ ... ⊣ dₙ ⊣ d₁
    解读：强依赖⊣不能形成环（自举循环除外）

    注意：弱依赖⊣w 允许形成非强制的循环，不违反本公理

公理 3（衍化生成）：
    ∀d ∈ ℒ \ {Being}:
        ∃d' ∈ ℒ: d' ⊢ d
    解读：除 Being 外，所有维度都有前驱

公理 4（冲突可平衡）：
    ∀(d₁, d₂) ∈ ℒ × ℒ: d₁ ⊕ d₂
        → ∃balance(d₁, d₂)
    解读：任何冲突维度对都有平衡机制

公理 5（自举可验证）：
    ℒ ⟲ → ⊙(valid(d₁) ⇸ valid(d₂) ⇸ ... ⇸ valid(d₁))
    解读：存在自举验证循环
```

#### 7.2.1 依赖循环检测算法 (v1.2新增)

> **本节约束**: 🟠 STRICT — 必须遵守
>
> v1.2新增：添加循环检测算法，确保公理2可验证执行

**强依赖循环检测**：

```
// 检测强依赖⊣形成的循环（违反公理2）
detectStrongCycle(G):
    // G: 强依赖关系图
    // 返回: 如果存在循环返回true

    visited = {}
    recursion_stack = {}

    function dfs(node):
        visited[node] = true
        recursion_stack[node] = true

        for each neighbor in strong_deps[node]:
            if neighbor not in visited:
                if dfs(neighbor):
                    return true  // 发现循环
            else if recursion_stack[neighbor]:
                return true  // 发现循环

        recursion_stack[node] = false
        return false

    for each node in G:
        if node not in visited:
            if dfs(node):
                return true
    return false
```

**弱依赖循环检测**（允许但不违反公理）：

```
// 检测弱依赖⊣w形成的循环（允许）
detectWeakCycle(G):
    // G: 弱依赖关系图
    // 返回: 返回所有弱依赖循环路径

    cycles = []
    visited = {}
    path = []

    function dfs(node, start_node):
        visited[node] = true
        path.append(node)

        for each neighbor in weak_deps[node]:
            if neighbor == start_node:
                cycles.append(path.copy())  // 发现循环
            else if neighbor not in visited:
                dfs(neighbor, start_node)

        path.pop()
        visited[node] = false

    for each node in G:
        dfs(node, node)

    return cycles
```

**验证接口**：

```
verifyDependencyAxiom(G):
    // 验证依赖无环公理

    // 1. 检查强依赖循环
    if detectStrongCycle(G):
        return VERIFY_FAILED("强依赖循环检测")

    // 2. 报告弱依赖循环（可选信息）
    weak_cycles = detectWeakCycle(G)
    if weak_cycles:
        log_info("弱依赖循环（非强制）", weak_cycles)

    return VERIFY_PASSED
```

---

## 8. 维度交互矩阵

### 8.1 完整关系矩阵

|  | Being | Dynamics | Cognition | Mnemosyne | Semiosis | Chronotope | Genesis | Samsara | Constraint | Ethics | Will | Fabrication |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **Being** | — | ⊢ | ⊣w | ⊣w | ⊣w | ⊢ | ⊢ | | ⊢ | | ⊣w | |
| **Dynamics** | ⊣ | — | | | | | | | | | | |
| **Cognition** | ⊢ | | — | ⊛ | ⊛ | | | | | | ⊢ | |
| **Mnemosyne** | | | ⊣ | — | | | | ⊣w | | | | |
| **Semiosis** | | | ⊣ | | — | ⊗ | | ⊗ | | | | |
| **Chronotope** | ⊣ | ⊢ | | | | — | | | | | | |
| **Genesis** | ⊣ | | | | | | — | ⊢ | | | | |
| **Samsara** | | | | ⊢ | | | ⊣ | — | | | | |
| **Constraint** | ⊣ | | | | | | | | — | ⊢ | ⊕ | |
| **Ethics** | | | | | | | | | ⊣ | — | | |
| **Will** | | | ⊣ | | | | | | ⊕ | | — | ⊢ |
| **Fabrication** | | ⊕ | | | | | | | ⊣w | | ⊣ | — |

### 8.2 关系图例

```
图例：
    ⊢  衍化（A 产生 B）
    ⊣  依赖（B 是 A 的基础）
    ⊛  包含（A 包含 B）
    ⊗  独立（A 与 B 无关）
    ⊕  冲突（A 与 B 张力）
    空白  未定义或间接关系
```

---

## 9. 形式化定义模板

### 9.1 维度定义模板

```ebnf
维度定义 ::=
    <维度名> ":" "Dimension"
    "内涵" "≝" <特征集> "∧" <属性集> "∧" <行为集>
    "外延" "≝" "{ x | x ∈ <全集> ∧ <约束条件> }"
    "公理" "≝" <公理列表>
    "依赖" "⊣" <维度集>
    "衍化" "⊢" <维度集>
    "冲突" "⊕" <维度集>
```

### 9.2 示例：意志论定义

```
Will : Dimension
内涵   ≝ {意图, 决策, 坚持}
外延   ≝ {w ∈ 𝒲 | hasIntention(w) ∨ hasDecision(w) ∨ hasPersistence(w)}
公理   ≝
    (1) ∀w ∈ Will: hasIntention(w) → ◇hasDecision(w)
    (2) ∀w ∈ Will: hasDecision(w) → □hasPersistence(w)
    (3) ∀w ∈ Will: hasPersistence(w) → hasIntention(w)⟲
依赖   ⊣ {Cognition}
衍化   ⊢ {Fabrication}
冲突   ⊕ {Constraint}
```

---

## 10. 与其他文件的映射

### 10.1 与 _primitives.md 的映射

| 关系类型 | 原语符号 | 在本文件中的应用 |
|:---|:---|:---|
| 衍化 | `⊢` | 维度之间的派生关系 |
| 依赖 | `⊣` | 维度之间的前提关系 |
| 冲突 | `⊕` | 维度之间的张力关系 |
| 独立 | `⊗` | 维度之间的无关联 |
| 包含 | `⊛` | 维度之间的包含关系 |
| 验证 | `⇸` | 自举验证关系 |
| 反馈 | `⤺` | 实践到理论的反馈 |
| 循环 | `⟲` | 自举循环结构 |

### 10.2 与 _hierarchy.md 的映射

| MOF 层次 | 关系重点 | 示例 |
|:---|:---|:---|
| M3（维度层） | 维度间静态关系 | Being ⊢ Dynamics |
| M2（领域层） | 领域间协作关系 | 智能域 ⊛ 社会域 |
| M1（模型层） | 模型间映射关系 | RoleModel → TaskModel |
| M0（实例层） | 实例间交互关系 | @Builder ↔ @Devil |

---

## 11. 动态关系扩展 (v2.1 新增)

### 11.1 动态关系概述

> **本节约束**: 🟠 STRICT — 必须遵守
>
> 动态关系用于描述关系的变化和传播，是关系扩散机制的核心组件。详见 `_relation-mechanism.md`。

**核心问题**：静态关系只定义了维度的「连接方式」，没有定义「变化如何传播」。

### 11.2 动态关系符号

| 符号 | 名称 | 定义 | 形式化 |
|:---|:---|:---|:---|
| `↝` | 触发 | A 变化触发 B | `A ↝ B ≝ change(A) → effect(B)` |
| `⤅` | 传播 | 变化在网络中扩散 | `A ⤅ B ≝ ripple(A, B, depth)` |
| `≍` | 同步 | 双向同步保持一致 | `A ≍ B ≝ sync(A) ↔ sync(B)` |

### 11.3 动态关系与静态关系的关系

```
ℛ = ℛ_static ∪ ℛ_dynamic

静态关系 ℛ_static:
    ⊢ 衍化、⊣ 依赖、⊕ 冲突、⊗ 独立、⊛ 包含、≋ 对偶、⟳ 循环
    ⇸ 验证、⤺ 反馈、⟲ 自举

动态关系 ℛ_dynamic:
    ↝ 触发、⤅ 传播、≍ 同步

关系:
    ℛ_static 提供结构
    ℛ_dynamic 提供机制
    两者共同构成完整的关系系统
```

### 11.4 传播权重

| 关系类型 | 传播方向 | 影响权重 | 最大深度 |
|:---|:---|:---:|:---:|
| 衍化 `⊢` | 前向 | 1.0 | 3 |
| 依赖 `⊣` | 后向 | 1.0 | 3 |
| 触发 `↝` | 前向 | 0.8 | 2 |
| 反馈 `⤺` | 后向 | 0.6 | 2 |
| 同步 `≍` | 双向 | 1.0 | 1 |
| 冲突 `⊕` | 双向 | 0.5 | 1 |
| 独立 `⊗` | 无 | 0 | 0 |

### 11.5 与其他文件的映射

| 本文件 | 相关文件 | 关系 |
|:---|:---|:---|
| 静态关系定义 | `_primitives.md` | 使用原语符号 |
| 动态关系扩展 | `_relation-mechanism.md` | 机制定义 |
| 层级映射 | `_hierarchy.md` | MOF 层次 |

---

## 13. UML关系映射扩展 (v2.1 新增)

### 13.1 UML映射概述

> **本节约束**: 🟠 STRICT — 必须遵守
>
> UML关系映射提供与UML建模语言的兼容映射，用于结构建模和实例关系描述。详见 `_uml-relation-mapping.md`。

**核心价值**：通过UML标准关系模式，提供更细粒度的结构建模能力。

### 13.2 UML结构关系

| UML关系 | L-1符号 | 定义 | 示例 |
|:---|:---|:---|:---|
| 继承 | `⊢` | A 是 B 的父类 | Being ⊢ Dynamics |
| 实现 | `≍` | 概念实现为具体 | 标准 ≍ 协议 |
| 依赖 | `⊣` | A 依赖 B | 角色 ⊣ 任务 |
| 关联 | `—` | 平等的引用关系 | 维度之间 |
| 聚合 | `⊛` | A 包含 B，B可独立 | 框架 ⊛ 模型 |
| 组合 | `◆` | 强包含，B不可独立 | L0 ◆ L1 |
| 引用 | `→` | 单向指向 | RFC → 标准 |

### 13.3 UML扩展关系

#### 层级约束关系

| 符号 | 名称 | 定义 | 形式化 |
|:---|:---|:---|:---|
| `↑` | 上行 | L0 → L1 需审批 | `A ↑ B ≝ escalate(A, B)` |
| `↓` | 下行 | L-1 → L0 自动同步 | `A ↓ B ≝ sync_down(A, B)` |
| `⫝` | 隔离 | 层级间有防火墙 | `A ⫝ B ≝ isolated(A, B)` |

#### 权限关系

| 符号 | 名称 | 定义 | 形式化 |
|:---|:---|:---|:---|
| `∋` | 拥有 | A 拥有修改 B 的权限 | `A ∋ B ≝ owns(A, B)` |
| `⇒` | 授权 | A 授权 B 修改 | `A ⇒ B ≝ delegates(A, B)` |
| `∅` | 禁止 | A 禁止 B 修改 | `A ∅ B ≝ forbids(A, B)` |

#### 同步关系

| 符号 | 名称 | 定义 | 形式化 |
|:---|:---|:---|:---|
| `≡` | 强同步 | 必须完全一致 | `A ≡ B ≝ must_equal(A, B)` |
| `≈` | 弱同步 | 大致一致 | `A ≈ B ≝ approximate(A, B)` |
| `∥` | 异步 | 无需同步 | `A ∥ B ≝ no_sync(A, B)` |

### 13.4 关系强度分类

```
强度等级谱:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Level 5: 继承 ⊢ / 组合 ◆
    不可分割的整体-部分关系
    示例: L0 ◆ L1

Level 4: 实现 ≍ / 聚合 ⊛
    包含但部分可独立
    示例: 框架 ⊛ 模型

Level 3: 关联 —
    横向结构关系
    示例: 维度之间

Level 2: 依赖 ⊣
    使用关系，非拥有
    示例: 角色 ⊣ 任务

Level 1: 引用 → ←
    单向指向
    示例: RFC → 标准

Level 0: 冲突 ⊕ / 独立 ⊗
    无关或对立
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

### 13.5 完整关系分类

```
ℛ = ℛ_static ∪ ℛ_dynamic ∪ ℛ_uml

ℛ_static:
    ⊢ 衍化、⊣ 依赖、⊕ 冲突、⊗ 独立
    ⊛ 包含、≋ 对偶、⟳ 循环
    ⇸ 验证、⤺ 反馈、⟲ 自举

ℛ_dynamic:
    ↝ 触发、⤅ 传播、≍ 同步

ℛ_uml:
    结构: ◆ 组合、◇ 聚合
    引用: → 引用、← 被引用、↛ 弱引用
    层级: ↑ 上行、↓ 下行、⫝ 隔离
    权限: ∋ 拥有、⇒ 授权、∅ 禁止、⇛ 需要
    同步: ≡ 强同步、≈ 弱同步、∥ 异步、◷ 待同步
```

### 13.6 与其他文件的映射

| 本文件 | 相关文件 | 关系 |
|:---|:---|:---|
| UML映射 | `_uml-relation-mapping.md` | UML关系详细分析 |
| 原语定义 | `_primitives.md` | 符号系统定义 |
| 机制定义 | `_relation-mechanism.md` | 扩散机制 |

---

## 14. 元数据

| 字段 | 值 |
|:---|:---|
| Status | ACTIVE |
| Version | 2.1 |
| Created | 2026-02-14 |
| Layer | L0 天道层 — 哲学元元模型 |
| Dependencies | _primitives.md, _hierarchy.md |
| Related Files | L0_Philosophy/-index.md |

---

*本文件定义了 SharedBrain 12 个哲学维度之间的完整关系网络，包括依赖、衍化、冲突、独立等关系，支持自举验证和冲突平衡机制。*

_— @Worker-Kiro, 2026-02-14_
