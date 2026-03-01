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
ID: RFC-20260216-EQP-01
Parent: rfc--egmp-meta-protocol--20260216.md
Tags:
- evidence
- quality
- governance
---
## 0. 形式化摘要 ≝

```
Rfcevidencequality20260216 ≝ { ... }
```



## 形式化摘要 ≝

```
EQP ≝ {Evidence, Score, Threshold, Audit}
∀e ∈ Evidence: score(e) ≥ threshold ⇒ acceptable(e)
□ normalize(Scoring) ∧ ◇ improve(Evidence)
EQP ⊣ EGMP
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。

# RFC — Evidence Quality Protocol

## 1. 目的
统一证据质量标准，避免“低质量证据”驱动决策。

## 2. 机制
- 证据评分与阈值
- 低质量证据必须补充或降权

## 2.1 触发条件
- 证据不可验证或缺字段
- 决策争议需要证据复核

## 2.2 产出物 (最小清单)
- 证据评分记录
- 补证/降权记录
- EvidenceChain

## 3. 与 EGMP 关系
EQP 属于 Evidence 轴。
## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`

