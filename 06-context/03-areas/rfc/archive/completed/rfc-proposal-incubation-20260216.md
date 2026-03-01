---
Type: RFC
Status: DRAFT
Version: 1.0
Owner: '@Worker-Codex'
Authority: 06-context/INDEX.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L3
---

## 0. 形式化摘要 ≝

```
Rfcproposalincubation20260216 ≝ { ... }
```



## 形式化摘要 ≝

```
Incubation ≝ {Idea, Problem, ValueHypothesis, Feasibility, IncubationReview, Promote}
∀p ∈ Proposal: incubated(p) ⇒ review_ready(p)
□ validate(value(p)) ∧ ◇ pivot(p)
Incubation ⊣ EGMP
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。

# RFC — Proposal Incubation Mechanism

## 1. 目的
将低质量想法挡在评审之前，确保进入 RFC 的提案具备问题定义与价值假设。

## 2. 流程
1. Idea Capture
2. Problem Framing
3. Value Hypothesis
4. Feasibility Snapshot
5. Incubation Review
6. Promotion to RFC

## 3. 裁剪
- 低风险可快速孵化
- 高风险必须完成孵化审议

## 4. 与 EGMP 关系
孵化机制为 EGMP 的 Evidence + Value 子协议。
## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`