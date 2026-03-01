---
Type: Report
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Codex'
Authority: 06-context/30-areas/rfc/active/rfc-protocol.md
Created: '2026-02-17'
Updated: '2026-02-17'
Layer: L4
---


# REVIEW RFC 待审清单与优先级队列（2026-02-17）

## 0. 范围与方法

1. 范围：`06-context/30-areas/rfc/active/*.md`
2. 过滤条件：`Type=RFC` 且 `Status=REVIEW`
3. 排序规则：`Priority(P0>P1>P2>P3) -> 更新时间(旧优先) -> 文件名`

## 1. 待审清单（真实状态）

共 7 项：

1. `06-context/30-areas/rfc/active/rfc-self-check-hardening-package-20260217.md`（P0）
2. `06-context/30-areas/rfc/active/rfc-comprehensive-audit-system-20260217.md`（P1）
3. `06-context/30-areas/rfc/active/rfc-residual-hygiene-and-legacy-links-remediation-20260217.md`（P1）
4. `06-context/30-areas/rfc/active/rfc-self-check-hardening-p1-p2-20260217.md`（P1）
5. `06-context/30-areas/rfc/active/rfc-audit-framework-20260216.md`（P2）
6. `06-context/30-areas/rfc/active/rfc-index-ssot-convergence-20260217.md`（P2）
7. `06-context/30-areas/rfc/active/rfc-role-governance-system-20260217.md`（P2）

## 2. 建议评审队列（执行顺序）

1. `rfc-self-check-hardening-package-20260217.md`  
原因：P0，且对治理基线与后续审计收敛有直接约束。

2. `rfc-comprehensive-audit-system-20260217.md`  
原因：P1，提供系统级审计框架，影响面广。

3. `rfc-residual-hygiene-and-legacy-links-remediation-20260217.md`  
原因：P1，处理历史包袱与发布质量门禁。

4. `rfc-self-check-hardening-p1-p2-20260217.md`  
原因：P1，偏执行闭环，应在框架类 RFC 后收敛。

5. `rfc-audit-framework-20260216.md`  
原因：P2，作为治理方法学补强项。

6. `rfc-index-ssot-convergence-20260217.md`  
原因：P2，索引统一对执行有益，但紧急度低于治理闭环。

7. `rfc-role-governance-system-20260217.md`  
原因：P2，组织治理项，建议在前述基础治理稳定后推进。

## 3. 风险提示

1. `global-todo.md` 的 Active RFC 列表与真实状态存在延迟（自动生成窗口问题）。
2. 并行评审时，需固定批次 `snapshot_ts`，避免队列抖动。
## 0. 形式化摘要 ≝

```
Archive(20260217-review-rfc-priority-queue) ⊢ History_Log
```
