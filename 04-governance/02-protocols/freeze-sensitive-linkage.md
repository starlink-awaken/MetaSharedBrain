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
ID: RFC-20260216-FSL-01
Parent: rfc--egmp-meta-protocol--20260216.md
Tags:
- freeze
- sensitive
- linkage
---
## 0. 形式化摘要 ≝

```
Rfcfreezesensitivelinkage20260216 ≝ { ... }
```



## 形式化摘要 ≝

```
FSL ≝ {Freeze, SensitiveWindow, Linkage}
∀c ∈ Change: in_window(c) ⇒ gated(c)
□ enforce(Linkage) ∧ ◇ release(c)
FSL ⊣ EGMP
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。

# RFC — Freeze & Sensitive Window Linkage Protocol

## 1. 目的
将冻结机制与敏感期保护联动，控制关键窗口内的变更。

## 1.1 EGMP 归属轴
- Authority + Change

## 2. 机制
- 定义敏感期与冻结窗口
- 关键变更需额外审批
- 解除后恢复流程

## 2.1 产出物 (最小清单)
- 冻结声明与范围
- 敏感期清单
- 解除记录
- EvidenceChain

## 3. 与 EGMP 关系
FSL 属于 Authority + Change 轴。
## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`

