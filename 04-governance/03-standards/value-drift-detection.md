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
ID: RFC-20260216-VDDP-01
Parent: rfc--egmp-meta-protocol--20260216.md
Tags:
- value
- drift
- meta
---
## 0. 形式化摘要 ≝

```
Rfcvaluedriftdetection20260216 ≝ { ... }
```



## 形式化摘要 ≝

```
VDDP ≝ {Signal, Drift, Correct}
∀v ∈ Value: drift(v) ⇒ detect(v)
□ monitor(Value) ∧ ◇ correct(Deviation)
VDDP ⊣ EGMP
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。

# RFC — Value Drift Detection Protocol

## 1. 目的
监测提案与执行是否偏离价值观体系。

## 2. 触发条件
- 高风险变更
- 价值争议
- 复盘发现偏差

## 3. 产出物
- 漂移检测记录
- 纠偏建议
- EvidenceChain

## 4. 与 EGMP 关系
VDDP 属于 Value + Authority 轴。
## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`

