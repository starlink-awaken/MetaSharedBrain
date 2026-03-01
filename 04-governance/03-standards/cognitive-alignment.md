---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Codex'
Authority: 06-context/INDEX.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L2
Constraint: REQUIRED
Type: Standard
ID: RFC-20260216-CAP-01
Parent: rfc--egmp-meta-protocol--20260216.md
Tags:
- cognitive
- alignment
- meta
---
## 0. 形式化摘要 ≝

```
Rfccognitivealignment20260216 ≝ { ... }
```



## 形式化摘要 ≝

```
CAP ≝ {Definition, Conflict, Alignment}
∀c ∈ Conflict: resolved(c) ⇒ stable(c)
□ align(Concept) ∧ ◇ reduce(Dispute)
CAP ⊣ EGMP
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。

# RFC — Cognitive Alignment Protocol

## 1. 目的
在评审前消解概念冲突与定义冲突，降低后期争议成本。

## 2. 触发条件
- 术语冲突
- 定义不一致
- 多方争议

## 3. 产出物
- 对齐后的概念与定义清单
- EvidenceChain

## 4. 与 EGMP 关系
CAP 属于 Evidence + Authority 轴（上游语义对齐）。
## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`

