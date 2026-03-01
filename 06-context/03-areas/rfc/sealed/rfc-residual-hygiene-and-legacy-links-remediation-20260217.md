---
Type: RFC
ID: RFC-RESIDUAL
Status: WIP
Strategy: Cognition
Pack: GOVERNANCE-v1
Version: 1.1
Owner: '@Worker-Codex'
Authority: 06-context/30-areas/rfc/active/rfc-protocol.md
Created: '2026-02-17'
Updated: '2026-02-17'
Layer: L3
---


# RFC: 剩余高信号与历史断链综合治理方案

> ID: RFC-20260217-RHLR-01  
> Meta-Mechanism Reference: 06-context/30-areas/rfc/active/rfc-discussion-to-protocol-mechanism-20260216.md  
> EGMP Binding: Evidence -> Governance -> Mitigation -> Proof
> DTPM Binding: 问题讨论 -> 审计规则 -> 执行清单

## 0. 形式化摘要 ≝

```text
RHLR ≝ {HighSignalFix, LegacyLink治理, Classification, Closure}
HighSignalFix ≝ 8 项高信号违规清零
LegacyLink治理 ≝ archive + other 断链分层处置
Closure ≝ Report ∧ Bulletin ∧ Re-verify
acceptance ≝ (high_signal=0) ∧ (other_broken<=5) ∧ (archive_policy_applied)
```

## 1. 现状证据

### 1.1 高信号问题（8 项）

来源：`python3 10-support/01-scripts/hygiene-check.py`

1. `TOTAL_UNIFICATION_SYNTHESIS.md` 缺 frontmatter
2. `ZHIHU_RESEARCH_INTEGRATION.md` 缺 frontmatter
3. `08-infrastructure/01-hive/Inbox/readme.md` 深层冗余索引
4. `08-infrastructure/01-hive/Archive/README.md` 深层冗余索引
5. `08-infrastructure/05-archive/README.md` 深层冗余索引
6. `00-origin/02-meta-arch/INDEX.md` 深层冗余索引
7. `01-philosophy/03-theory/INDEX.md` 深层冗余索引
8. `01-philosophy/03-theory/AGENTS.md` 深层冗余索引

### 1.2 历史断链

来源：`python3 10-support/01-scripts/link-check.py --scope all`

1. 总断链：94
2. 分桶：`archive 75`、`other 19`、`active 0`、`backup 0`
3. `other` 主要集中于：`04-governance/governance-handbook.md` 与若干反馈文档示例链路

## 2. 目标

1. 清零 8 项高信号问题
2. 将 `other` 断链从 19 降至 <= 5
3. 建立 archive 断链治理策略（不强制一次性清零）
4. 形成“分类 -> 处理 -> 验证 -> 公告”闭环

## 3. 治理策略

### 3.1 高信号清零（P1）

1. 缺 frontmatter 的 2 个文件补齐标准字段
2. 6 个深层冗余索引按协议处理：
   - 保留必要索引：补白名单标记或降级信号
   - 非必要索引：迁移到 archive 并在原位置放兼容说明

#### 3.1.1 索引保留/移除判定矩阵

1. **保留**：该索引被 >=2 个 active 文档引用，且承担入口导航功能
2. **移除**：无 active 引用，且仅为历史目录残留
3. **替换**：需保留路径兼容时，改为 3 行“兼容说明 + 新路径”

### 3.2 other 断链治理（P2-A）

对 `other` 断链做三类分流：
1. **真实错误链接**：直接修复
2. **模板占位链接**（如 slug/path）：标记为示例并改为非链接文本
3. **历史引用链接**：移入“历史参考”段落并注明不可达

### 3.3 archive 断链治理（P2-B）

1. archive 不要求全部修复
2. 建立 `archive-link-policy.md`：
   - 默认允许历史断链
   - 对“关键归档资产”设最小可达要求
3. 将 archive 断链纳入统计，不纳入发布门禁

#### 3.3.1 触发条件与产出物

1. 触发条件：`archive` 断链数 > 50 或单文件断链 > 5
2. 强制产出：
   - `04-governance/02-protocols/archive-link-policy.md`
   - `09-output/01-09-output/01-reports/archive-link-audit-YYYYMMDD.md`
   - bulletin 公告 1 条（含风险说明）

## 4. 执行计划

1. Phase A（当天）：高信号 8 项修复
2. Phase B（当天）：other 断链修复与分流
3. Phase C（+1 天）：archive 策略文档与统计落地

## 5. 验收标准

1. `hygiene-check.py`：`High-signal violations = 0`
2. `link-check.py --scope active`：`Broken links = 0`（保持）
3. `link-check.py --scope all`：`other <= 5`
4. 发布报告 + 公告完成
5. 回归门禁已接入：pre-commit 或定时任务至少一项启用

## 6. 风险与约束

1. 风险：误删历史说明文档
2. 约束：删除前必须备份至 `99-backup/`，并记录清单
3. 约束：禁止修改 `02-heaven/**`

## 6.1 回归防护

1. pre-commit：新增 `link-check --scope active` 快速门禁
2. 定时审计：每日输出 `active/other/archive` 三桶趋势
3. 若连续 2 天 `other` 断链上升，自动升级为 P1 任务

## 7. 交付物

1. `09-output/01-09-output/01-reports/20260217-residual-hygiene-legacy-links-remediation-report.md`
2. `04-governance/02-protocols/archive-link-policy.md`（若不存在则新增）
3. `08-infrastructure/01-hive/bulletin.md` 公告

## 8. 审查日志

| Date | Reviewer | Verdict | Notes |
|---|---|---|---|
| 2026-02-17 | @Worker-Codex | SELF-REVIEWING | 初稿 |
| 2026-02-17 | @Worker-Codex | REVISED | 增加判定矩阵、触发条件与回归防护 |

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
