---
Type: RFC
ID: RFC-UNFINISHED
Status: ACTIVE
Strategy: Sovereignty
Pack: GOVERNANCE-v1
Version: 1.2
Owner: '@Worker-Antigravity'
Authority: 06-context/30-areas/rfc/active/rfc-protocol.md
Created: '2026-02-17'
Updated: '2026-02-17'
Layer: L3
---


# RFC: 未完成提案状态核实与收敛方案

> ID: RFC-20260217-UPSR-01

> Meta-Mechanism Reference: 06-context/30-areas/rfc/active/rfc-discussion-to-protocol-mechanism-20260216.md  
> EGMP Binding: Evidence -> Governance -> Mitigation -> Proof

## 0. 形式化摘要 ≝

```text
UPSR ≝ {Inventory, Verify, Reconcile, Report}
Inventory ≝ scan(active/*.md, active/**.md)
Verify ≝ frontmatter_status ⊕ body_status ⊕ review_state
Reconcile ≝ normalize(status_set) ∧ eliminate(drift)
acceptance ≝ (drift=0) ∧ (unfinished_list_frozen) ∧ (board_reported)
```

## 1. 问题定义

当前存在三类状态真实性问题：

1. 统计口径不一致：提案本体与 `reviews/packs` 混合统计，导致“未完成数量”认知不一致。
2. 状态漂移：frontmatter 状态与正文状态不一致，导致看板与审计结果不可靠。
3. 并发改写：多 Worker 同时修订状态字段，导致同一时间窗内统计结果抖动。

## 2. 目标

1. 建立“提案本体口径”和“全 active 口径”双视图，并显式区分是否纳入 `reviews/**`。
2. 清零状态漂移（frontmatter vs 正文）。
3. 固化未完成提案清单，避免并发改写造成统计抖动。
4. 建立可复算的判定规则（同输入必得同输出）。

## 3. 执行方案

### 3.1 盘点与冻结（P0）

1. 生成双口径清单：
   - 口径 A：`06-context/30-areas/rfc/active/*.md`
   - 口径 B：`06-context/30-areas/rfc/active/**.md`
   - 口径 C（扩展）：`06-context/30-areas/rfc/active/**.md` 且排除 `**/reviews/**` 与 `**/packs/**`
2. 冻结清单版本（加时间戳）。

### 3.2 漂移修复（P1）

1. 识别状态漂移文件。
2. 以 frontmatter 为主状态源，修正文内状态描述（正文仅允许说明“阶段叙述”，不作为状态真值）。
3. 保留修订日志与证据链接。

### 3.3 状态收敛（P1）

1. 白名单状态：`DRAFT|REVIEW|APPROVED|IMPLEMENTED|BLOCKED|SUPERSEDED|ARCHIVED`
2. 清理非白名单状态与历史别名。

### 3.4 并发控制（P1）

1. 统计与修复任务使用同一批次 `run_id`。
2. 报告中强制输出 `snapshot_ts` 与 `run_id`。
3. 若 `snapshot_ts` 后发生文件写入，则本批次结果标记 `STALE` 并触发重跑。

### 3.5 发布与追踪（P2）

1. 生成核实报告并发公告。
2. 将该流程纳入周度审计。

## 4. 验收标准

1. 未完成清单（A/B/C 三口径）可重复生成且一致。
2. 状态漂移文件数 = 0。
3. 状态白名单违规数 = 0。
4. `run_id`、`snapshot_ts`、`input_hash` 在报告中完整可追溯。
5. 报告与公告完成。

## 5. 风险与约束

1. 风险：批量状态修复误改语义。
2. 缓解：先 dry-run，再分批落盘，逐批复验。
3. 约束：不修改 `02-heaven/**`，删除前必须备份。
4. 范围约束：本 RFC 仅针对 RFC 主文档状态治理，不改变 review 文档审批语义。

## 6. 交付物

1. `09-output/01-09-output/01-reports/20260217-unfinished-proposals-truth-report.md`
2. `09-output/01-09-output/01-reports/20260217-status-drift-reconciliation-report.md`
3. `08-infrastructure/01-hive/bulletin.md` 公告

## 7. 提案内容（Proposal）

1. 建立 UPSR 作为统一状态核实流程，默认每周执行一次。
2. 以 RFC 主文档作为“未完成提案”主口径，review/packs 作为扩展口径独立披露。
3. 将 `run_id + snapshot_ts + input_hash` 作为审计报告必填字段。

## 8. 审议与决策（Decision/Review）

1. 自审已完成：`06-context/30-areas/rfc/active/reviews/unfinished-proposals-status-reconciliation/codex-self-review-20260217.md`
2. 当前决策状态：`REVIEW`
3. 待决项：@Prime/@Board 对执行窗口与优先级确认

## 9. 审查日志

| Date | Reviewer | Verdict | Notes |
|---|---|---|---|
| 2026-02-17 | @Worker-Codex | DRAFTED | 初稿 |
| 2026-02-17 | @Worker-Codex | REVISION | 自审后补充三口径、并发控制与可复算要求 |
| 2026-02-17 | @Worker-Codex | REVIEW_REQUESTED | 已发起正式评审 |

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
