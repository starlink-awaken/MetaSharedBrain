---
Type: Decision
ID: RFC-TRIAGING
Status: ACTIVE
Strategy: Sovereignty
Pack: GOVERNANCE-v1
Version: 1.0
Owner: '@Worker-Antigravity'
Created: 2026-02-19
Layer: L3
Authority: 06-context/INDEX.md
---


# RFC Triaging — Epoch Beta (2026-02-19)

## 0. 形式化摘要 ≝

```
Triaging(RFCs) ⊢ {
  DO: [Health, Debt, Governance, Hardening],
  DEFER: [Features, Marketplace, Prototypes],
  DROP: [Obsolete, Duplicates]
}
```

## 1. DO (立即执行)
这些 RFC 属于 Epoch Beta 的核心目标：降低熵值，恢复相干性。

| RFC | 优先级 | 目标 |
| :--- | :--- | :--- |
| `rfc-system-health-recovery-20260217.md` | P0 | 恢复系统健康评分至 > 0.8 |
| `rfc-technical-debt-governance-20260217.md` | P1 | 清理 394+ TODO，建立债务治理机制 |
| `rfc-architecture-review-remediation-package-20260217.md` | P1 | 修复 20260218 审计报告中的违规项 |
| `rfc-role-governance-system-20260217.md` | P1 | 完善 Worker 运行时 (RRI) |
| `rfc-task-governance-system-20260217.md` | P1 | 建立任务生命周期管理系统 |
| `rfc-rfc-governance-enhancement-20260217.md` | P1 | 治理 RFC 膨胀，建立 TTL 机制 |
| `rfc-self-check-hardening-package-20260217.md` | P1 | 增强系统自愈能力 |

## 2. DEFER (延后处理)
这些 RFC 属于功能扩展或长期愿景，将在系统稳定后启动。

| RFC | 预计启动 | 理由 |
| :--- | :--- | :--- |
| `rfc-neural-link-prototype-20260216.md` | Epoch Gamma | 属于长期愿景，目前非核心路径 |
| `rfc-skillforge-marketplace-v1-20260216.md` | Epoch Delta | 属于生态建设，需先稳固核心系统 |
| `rfc-argus-exploration-engine-20260216.md` | Epoch Gamma | 探索引擎优化，非紧急修复 |
| `rfc-capability-system-v1-20260216.md` | Epoch Gamma | 能力系统重构，延后执行 |

## 3. DROP (放弃/合并)
| RFC | 理由 |
| :--- | :--- |
| `rfc-protocol-20260215-02.md` | 已被 `rfc-protocol.md` 覆盖 |
| `rfc-unfinished-proposals-status-reconciliation--20260217.md` | 已在本次分类中完成 |

## 4. NEXT STEPS
1. 更新 `global-todo.md`。
2. 启动 `rfc--system-health-recovery` 中的状态同步任务。
3. 执行 `rfc--technical-debt-governance` 中的 TODO 清理。
