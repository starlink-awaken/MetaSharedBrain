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
ID: RFC-20260216-FABP-01
Parent: rfc--egmp-meta-protocol--20260216.md
Tags:
- allowlist
- blocklist
- file-protection
---
## 0. 形式化摘要 ≝

```
Rfcfileallowlistblocklist20260216 ≝ { ... }
```



## 形式化摘要 ≝

```
FABP ≝ {Allowlist, Blocklist, Scope}
∀f ∈ File: blocked(f) ⇒ restricted(f)
□ enforce(Lists) ∧ ◇ update(Lists)
FABP ⊣ EGMP
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。

# RFC — File Allowlist/Blocklist Protocol

## 1. 目的
统一文件白名单/黑名单机制，强化关键资产保护。

## 1.1 EGMP 归属轴
- Authority + Evidence

## 2. 机制
- 关键路径纳入 Allowlist
- 禁止路径纳入 Blocklist
- 变更需审计与授权

## 2.1 产出物 (最小清单)
- Allowlist/Blocklist 配置
- 变更审计记录
- EvidenceChain

## 3. 与 EGMP 关系
FABP 属于 Authority + Evidence 轴。
## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`

