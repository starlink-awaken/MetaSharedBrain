---
Type: RFC
ID: RFC-SELF
Status: WIP
Strategy: Evolution
Pack: CORE-PRIMITIVES
Version: 1.1
Owner: '@Worker-Codex'
Authority: 06-context/30-areas/rfc/active/rfc-protocol.md
Created: '2026-02-17'
Updated: '2026-02-17'
Layer: L3
---


# RFC: Self-Check Hardening P1/P2 执行提案

> ID: RFC-20260217-SCHP-02  
> Meta-Mechanism Reference: 06-context/30-areas/rfc/active/rfc-discussion-to-protocol-mechanism-20260216.md  
> EGMP Binding: Evidence -> Governance -> Mitigation -> Proof
> DTPM Binding: 讨论分歧 -> 规则化约束 -> 可执行检查项

## 0. 形式化摘要 ≝

```text
P1P2 ≝ {NoiseReduction, LinkGovernance, StatusNormalization}
P1 ≝ Align(hygiene-check, layermap.ignored)
P2 ≝ StratifiedCleanup(active > archive > backup)
acceptance ≝ (false_positive↓) ∧ (active_broken_links=0) ∧ (status_schema_converged)
```

## 1. 背景

P0 已完成并通过：治理校验恢复、入口断链修复。当前残余问题集中在：
1. 审计噪音偏高（`hygiene-check.py` 与 `.layermap.yaml` 忽略策略不一致）
2. 历史断链与活跃断链混杂，影响优先级判断
3. RFC/报告状态字段存在口径不统一

## 2. P1 提案：审计噪音治理

### 2.1 目标

1. 让 `hygiene-check.py` 读取并应用 `.layermap.yaml` 的 `exceptions.ignored`
2. 默认排除 `node_modules/`、`99-backup/`、缓存目录、IDE 目录
3. 保留 `active` 与核心层目录的高信号违规

### 2.2 实施范围

1. `/10-support/01-scripts/hygiene-check.py`
2. `/10-support/01-scripts/` 下必要的辅助模块（仅最小改动）

### 2.3 执行约束

1. 先 dry-run，后落盘
2. 不删除文件
3. 不修改 `02-heaven/**`

## 3. P2 提案：分层清理与状态标准化

### 3.1 目标

1. 断链治理分层执行：`active` -> `archive` -> `backup`
2. 优先清理 active 层真断链
3. 统一 RFC/报告关键状态口径（不改语义，仅收敛枚举）

### 3.2 执行策略

1. `active` 层：必须修复，作为发布门禁
2. `archive` 层：记录并批次修复
3. `backup` 层：默认忽略，仅统计

## 4. 验收标准

1. P1 后：高信号违规总量较 P0 基线下降 >= 60%
2. P1 后：`hygiene-check.py` 输出包含“忽略命中统计”和“高信号违规数”
3. P2 后：`active` 层断链数 = 0
4. P2 后：状态字段标准化清单落地并可追溯

## 4.1 状态枚举白名单

1. RFC 状态：`DRAFT | REVIEW | APPROVED | IMPLEMENTED | BLOCKED | SUPERSEDED | ARCHIVED`
2. Report 状态：`DRAFT | FINAL | ARCHIVED`
3. 非白名单值仅允许在历史归档中保留，不得新增

## 4.2 并发与冻结条件

1. 触发冻结：同一目录出现 >=2 个 worker 并发批量修复
2. 冻结策略：仅允许一个 worker 持有写锁，其他 worker 只读
3. 解冻条件：持锁 worker 发布复验结果并在 bulletin 通告

## 5. 风险与回滚

1. 风险：过滤过宽导致漏报
2. 缓解：引入“忽略命中审计明细”
3. 回滚：脚本改动按文件级回滚，不做全局回退

## 6. 交付物

1. 实施报告：`09-output/01-09-output/01-reports/20260217-self-check-hardening-p1-p2-report.md`
2. 审计脚本修订记录
3. 公告：`08-infrastructure/01-hive/bulletin.md`

## 7. 审查日志

| Date | Reviewer | Verdict | Notes |
|---|---|---|---|
| 2026-02-17 | @Worker-Codex | SELF-REVIEWING | 初稿 |
| 2026-02-17 | @Worker-Codex | REVISED | 补充量化 KPI、状态白名单、并发冻结规则 |

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
