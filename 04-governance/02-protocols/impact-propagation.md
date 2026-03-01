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
ID: RFC-20260216-IPP-01
Parent: rfc--egmp-meta-protocol--20260216.md
Tags:
- impact
- propagation
- tasking
---
## 0. 形式化摘要 ≝

```
Rfcimpactpropagation20260216 ≝ { ... }
```



## 形式化摘要 ≝

```
IPP ≝ {Impact, Propagate, Task, Trace}
∀c ∈ Change: impact(c) ⇒ tasks(c)
□ map(Dependencies) ∧ ◇ contain(BlastRadius)
IPP ⊣ EGMP
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。

# RFC — Impact Propagation Protocol

## 1. 目的
确保变更影响可识别、可传播到任务层并可追溯。

## 2. 机制
- 影响范围标注
- 依赖链映射
- 自动生成任务

## 2.1 触发条件
- RFC 通过
- 影响范围重大变更

## 2.2 产出物 (最小清单)
- 影响矩阵
- 依赖链映射
- 任务注入记录
- EvidenceChain

## 3. 与 EGMP 关系
IPP 属于 Change + Evidence 轴。
## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`

