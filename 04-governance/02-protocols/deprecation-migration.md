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
ID: RFC-20260216-DMP-01
Parent: rfc--egmp-meta-protocol--20260216.md
Tags:
- deprecation
- migration
- governance
---
## 0. 形式化摘要 ≝

```
Rfcdeprecationmigration20260216 ≝ { ... }
```



## 形式化摘要 ≝

```
DMP ≝ {Deprecate, Migrate, Compat, Sunset}
∀s ∈ Standard: deprecated(s) ⇒ migrated(s)
□ plan(Migration) ∧ ◇ preserve(Compat)
DMP ⊣ EGMP
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。

# RFC — Deprecation & Migration Protocol

## 1. 目的
定义标准/协议弃用与迁移路径，避免断裂与重复治理。

## 2. 流程
1. Deprecate 宣告
2. 迁移计划
3. 兼容期
4. Sunset 关闭

## 2.1 触发条件
- 标准/协议被新版本替换
- 兼容性成本过高

## 2.2 产出物 (最小清单)
- 弃用声明与时间表
- 迁移计划
- EvidenceChain

## 3. 与 EGMP 关系
DMP 属于 Evidence + Change 轴。
## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`

