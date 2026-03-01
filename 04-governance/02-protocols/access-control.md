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
ID: RFC-20260216-ACP-01
Parent: rfc--egmp-meta-protocol--20260216.md
Tags:
- access
- control
- authority
---
## 0. 形式化摘要 ≝

```
Rfcaccesscontrol20260216 ≝ { ... }
```



## 形式化摘要 ≝

```
ACP ≝ {Role, Permission, Scope}
∀a ∈ Action: permitted(a) ⇒ allowed(a)
□ enforce(Permission) ∧ ◇ refine(Scope)
ACP ⊣ EGMP
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。

# RFC — Access Control Protocol

## 1. 目的
定义角色权限与动作范围，避免越权操作。

## 2. 机制
- 角色-权限矩阵
- 授权链验证

## 2.1 触发条件
- 新角色/权限变更
- 高风险操作请求

## 2.2 产出物 (最小清单)
- 权限矩阵
- 授权记录
- EvidenceChain

## 3. 与 EGMP 关系
ACP 属于 Authority 轴。
## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`

