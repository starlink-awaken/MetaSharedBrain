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
ID: RFC-20260216-FPGP-01
Parent: rfc--egmp-meta-protocol--20260216.md
Supersedes: rfc-file-protection-system-20260215.md
Tags:
- file-protection
- governance
- boundary
- evidence
---
## 0. 形式化摘要 ≝

```
Rfcfileprotectiongovernance20260216 ≝ { ... }
```



## 形式化摘要 ≝

```
FPGP ≝ {Boundary, Authorization, Audit, Retention, Recovery}
∀d ∈ Deletion: authorized(d) ⇒ logged(d)
∃e: EvidenceChain(e) ∧ binds(e, d)
□ enforce(Boundary) ∧ ◇ recover(d)
FPGP ⊣ EGMP
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。

# RFC — File Protection Governance Protocol (FPGP)

## 1. 目的
建立文件保护的治理级协议，保证删除/变更行为有授权、有审计、有回滚。

## 2. 上层锚定
- L-2: 核心资产不可丢失
- L-1: 证据优先、闭环可证明
- L0: 权限边界与审计链不可缺失

## 3. 保护分层
- L-2~L1：绝对保护（禁止删除）
- L2：严格保护（授权后可回收）
- L3：轻度保护（回收站）
- L4：基础保护（回收站）

## 4. 授权与证据链
- 删除必须具备 Authority 链路
- EvidenceChain 最小字段：Source/Decision/Output/Authority/Timestamp

## 4.1 触发条件
- 删除/移动核心目录或关键文件
- 回收站清空或永久删除

## 4.2 产出物 (最小清单)
- 保护规则配置
- 审批与审计记录
- EvidenceChain

## 5. 例外与补审计
- 紧急删除必须走 Exception Handling
- 例外必须补齐审计链

## 6. 子协议依赖
- `rfc--audit-governance-protocol--20260216.md`
- `rfc--exception-handling--20260216.md`
- `rfc--evidence-quality--20260216.md`

## 7. 与 EGMP 关系
FPGP 属于 Authority + Evidence 轴的执行子协议。
## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`

