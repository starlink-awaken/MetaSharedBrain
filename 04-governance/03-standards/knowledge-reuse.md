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
ID: RFC-20260216-KRP-01
Parent: rfc--egmp-meta-protocol--20260216.md
Tags:
- knowledge
- reuse
- meta
---
## 0. 形式化摘要 ≝

```
Rfcknowledgereuse20260216 ≝ { ... }
```



## 形式化摘要 ≝

```
KRP ≝ {Reuse, Template, Reference}
∀k ∈ Knowledge: reusable(k) ⇒ referenced(k)
□ enforce(Reuse) ∧ ◇ expand(Templates)
KRP ⊣ EGMP
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。

# RFC — Knowledge Reuse Protocol

## 1. 目的
将高质量方案沉淀为模板/模式，提高复用率。

## 2. 触发条件
- 多次重复出现的方案
- 高价值解决方案

## 3. 产出物
- 模板/模式条目
- 引用记录
- EvidenceChain

## 4. 与 EGMP 关系
KRP 属于 Evidence + Change 轴。
## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`

