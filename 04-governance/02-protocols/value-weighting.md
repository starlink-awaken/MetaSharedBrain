---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Codex'
Authority: 06-context/INDEX.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L2
Constraint: REQUIRED
Type: Protocol
ID: RFC-20260216-VWP-01
Parent: rfc--egmp-meta-protocol--20260216.md
Tags:
- value
- weighting
- accountability
---
## 0. 形式化摘要 ≝

```
Rfcvalueweighting20260216 ≝ { ... }
```



## 形式化摘要 ≝

```
VWP ≝ {Value, Weight, Feedback, Sanction}
∀w ∈ Worker: weight(w) ← feedback(w)
□ reward(quality) ∧ ◇ correct(deviation)
VWP ⊣ EGMP
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。

# RFC — Value & Weighting Protocol

## 1. 目的
建立价值评价体系与 Worker 权重反馈机制。

## 2. 核心指标
- 问题贡献值
- 执行质量值
- 闭环完整度
- 协作影响值

## 2.1 触发条件
- 任务交付完成
- 复盘产出
- 审计结果生成

## 2.2 产出物 (最小清单)
- 权重评分记录
- 激励/惩戒记录
- EvidenceChain

## 3. 与 EGMP 关系
VWP 属于 Value 轴。
## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`

