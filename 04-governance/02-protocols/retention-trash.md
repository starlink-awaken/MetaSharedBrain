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
ID: RFC-20260216-RTP-01
Parent: rfc--egmp-meta-protocol--20260216.md
Tags:
- retention
- trash
- governance
---
## 0. 形式化摘要 ≝

```
Rfcretentiontrash20260216 ≝ { ... }
```



## 形式化摘要 ≝

```
RTP ≝ {Retention, Trash, Purge}
∀d ∈ Deletion: retained(d) ⇒ reversible(d)
□ enforce(Retention) ∧ ◇ purge(d)
RTP ⊣ EGMP
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。

# RFC — Retention & Trash Protocol

## 1. 目的
统一回收站与保留周期，避免误删与无法恢复。

## 2. 机制
- 软删除进入回收站
- 保留期后清理

## 2.1 触发条件
- 删除请求发生
- 保留期到期

## 2.2 产出物 (最小清单)
- 回收站记录
- 清理记录
- EvidenceChain

## 3. 与 EGMP 关系
RTP 属于 Evidence + Change 轴。
## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`

