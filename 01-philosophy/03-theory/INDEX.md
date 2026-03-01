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
## 0. 形式化摘要 ≝

```
Index ≝ { ... }
```





---


# 🎯 L-1 理论层索引 (Theory Index)


---

## 形式化摘要 ≝

```
Theory : Application
内涵  ≝ {CognitionModel, ModelingMethod, ArchitecturePattern, VerificationLogic}
外延  ≝ {t | t ∈ L-1 ∧ applies(t, Dimensions)}
公理  ≝
    (T1) ∀t ∈ Theory: derivesFrom(t, Dimensions) ∧ solves(t, Problem)
    (T2) ∀m ∈ Model: abstraction(m) ∧ executable(m)
    (T3) □(theory_validity ∧ theory_utility)
前置  ⊣ {L-1: Dimensions, Meta-Vision (L-2)}
衍化  ⊢ {L0: Rules, L1: Strategy, L2: Standards}
约束  🟠 STRICT — 理论必须严谨且可执行
```

---

## 理论体系架构

### 1. 认知理论 (Cognition)

> Source: Cognition Dimension

| 理论         | 文件                            | 核心概念                   |
| :----------- | :------------------------------ | :------------------------- |
| **记忆系统** | `01-cognition/memory-system.md` | Watch-Index-Search-Compact |
| **推理模式** | `01-cognition/reasoning.md`     | 演绎/归纳/溯因/类比        |

### 2. 建模理论 (Modeling)

> Source: Being + Constraint Dimensions

| 理论         | 文件                       | 核心概念             |
| :----------- | :------------------------- | :------------------- |
| **OBR 模型** | `02-modeling/obr-index.md` | Object-Behavior-Rule |
| **对象论**   | `02-modeling/object.md`    | 实体定义             |
| **行为论**   | `02-modeling/action.md`    | 交互定义             |
| **规则论**   | `02-modeling/rule.md`      | 约束定义             |

### 3. 架构理论 (Architecture)

> Source: Fabrication Dimension

| 理论           | 文件                                  | 核心概念     |
| :------------- | :------------------------------------ | :----------- |
| **Agent 模式** | `03-architecture/agent-patterns.md`   | 21种设计模式 |
| **云边协同**   | `03-architecture/cloud-edge.md`       | 分布式架构   |
| **关系网络**   | `03-architecture/relation-network.md` | 维度关联     |

### 4. 验证理论 (Verification)

> Source: Ethics + Will Dimensions

| 理论         | 文件                                    | 核心概念       |
| :----------- | :-------------------------------------- | :------------- |
| **推演逻辑** | `04-verification/derivation-logic.md`   | L-2 → L-1 推导 |
| **验证套件** | `04-verification/verification-suite.md` | 一致性检查     |
| **局限性**   | `04-verification/limitations.md`        | 理论边界       |

---

## L-1 维度映射矩阵

| L-1 维度        | 对应理论      | 应用场景             |
| :-------------- | :------------ | :------------------- |
| **Being**       | OBR Modeling  | 角色定义、实体建模   |
| **Cognition**   | Memory System | 知识库、记忆检索     |
| **Constraint**  | Rule Theory   | L0 元规则、L2 宪法   |
| **Dynamics**    | Action Theory | 协议流程、生命周期   |
| **Fabrication** | Architecture  | 系统架构、蓝图设计   |
| **Ethics**      | Verification  | 合规性检查、伦理审查 |

---

*最后更新: 2026-02-14*
*创建者: @Worker-Claude*
*依据: L-1 Philosophy*

- [[AGENTS]] (Auto-Anchored)

## RELATED
- [**AGENTS.md**](./AGENTS.md)

## RELATED
- [**self-derivation.md**](./04-verification/self-derivation.md)

## RELATED
- [**derivation.md**](./04-verification/derivation.md)

## RELATED
- [**relation-mechanism.md**](./03-architecture/relation-mechanism.md)

## RELATED
- [**uml-relation-mapping.md**](./03-architecture/uml-relation-mapping.md)

## RELATED
- [**relation-analysis.md**](./03-architecture/relation-analysis.md)
