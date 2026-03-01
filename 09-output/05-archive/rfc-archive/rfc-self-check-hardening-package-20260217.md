---
Type: RFC
Status: WIP
Version: 1.1
Owner: '@Worker-Codex'
Authority: 06-context/30-areas/rfc/active/rfc-protocol.md
Created: '2026-02-17'
Updated: '2026-02-17'
Layer: L3
---


# RFC: 全面自检加固与修复包 (Self-Check Hardening Package)

> ID: RFC-20260217-SCHP-01  
> Meta-Mechanism Reference: 06-context/30-areas/rfc/active/rfc-discussion-to-protocol-mechanism-20260216.md  
> EGMP Binding: Evidence -> Governance -> Mitigation -> Proof
> DTPM Binding: 讨论结论沉淀为执行协议条目

## 0. 形式化摘要 ≝

```text
SCHP ≝ {Signal, Classify, Prioritize, Remediate, Verify, Announce}
Signal ≝ {governance, links, hygiene, workspace-drift}
Priority ≝ {P0, P1, P2}
∀issue ∈ Signal: traceable(issue) ∧ owner(issue) ∧ due(issue)
acceptance ≝ (P0=0) ∧ (governance-check=pass) ∧ (entry-links=pass)
```

## 1. 问题与证据

### 1.1 当前问题（本次自检）

1. 元数据违规：7 项（关键文档 frontmatter 缺字段）
2. 入口断链：`README.md` 与 `CONTRIBUTING.md` 存在根级失效引用
3. 卫生审计噪音：`hygiene-check.py` 未与 `.layermap.yaml` 的 ignore 规则完全对齐
4. 工作区漂移：存在大量 `D/M/??` 混合变更，回归风险高

### 1.2 风险

1. 发布门禁无法稳定通过
2. 运维噪音掩盖真实故障
3. 文档导航失效导致执行偏差
4. 批量修复可能误伤存量资产

## 2. 目标

1. 在不触碰 `02-heaven/` 的前提下恢复治理可用态
2. 将“真问题”与“噪音”分离，形成可执行清单
3. 建立一次修复、可重复验证、可追溯公告的闭环

## 3. 方案

### 3.1 三阶段治理

1. P0（当天）：修复 7 个治理违规 + 根入口断链
2. P1（48 小时）：统一审计忽略策略（`hygiene-check.py` 对齐 `.layermap.yaml`）
3. P2（72 小时）：状态标准化与历史断链分层清理（active > archive > backup）

### 3.4 执行守门（Dry-Run First）

1. 所有脚本改动必须先 `dry-run` 输出差异样本
2. 仅在差异抽检通过后执行实际写入
3. 每次写入后立即执行同类复验（同脚本 + 交叉脚本）

### 3.2 执行边界

1. 禁止修改 `02-heaven/**`
2. 删除操作前必须备份到 `99-backup/`（本提案默认不执行删除）
3. 仅修复“可证明影响当前执行链”的问题（YAGNI）

### 3.3 产出物

1. 修复记录：`09-output/01-09-output/01-reports/20260217-self-check-hardening-report.md`
2. 审计脚本对齐说明：`10-support/01-scripts/` 对应变更注记
3. 公告：`08-infrastructure/01-hive/bulletin.md` 一条闭环通知

## 4. 验收标准

1. `python3 10-support/01-scripts/governance-check.py` 无错误
2. `README.md`、`CONTRIBUTING.md` 根入口链接可达
3. `hygiene-check.py` 的 high-signal 违规数下降 >= 60%，且噪音来源可解释
4. 形成“问题 -> 修复 -> 复验 -> 公告”证据链
5. P0/P1/P2 均有完成标记与时间戳

## 5. 实施计划

1. Day 0: 锁定问题清单与影响面
2. Day 0: 执行 P0 修复并复验
3. Day 1-2: 执行 P1 对齐并复验
4. Day 2-3: 执行 P2 清理计划并形成报告

### 5.1 阶段完成判据

1. P0 完成：7 项治理违规清零 + 根入口断链修复
2. P1 完成：`hygiene-check.py` 忽略规则与 `.layermap.yaml` 对齐，复验通过
3. P2 完成：状态标准化清单落地，active 层关键断链清零

## 6. 回滚与例外

1. 所有批量修改前做快照备份
2. 若出现意外回归，优先回滚单文件而非全局回滚
3. 涉及跨层争议时走 Conflict/Exception 协议

## 7. 公告最小字段

1. 变更范围（文件与层级）
2. 影响评估（用户/Worker/协议）
3. 复验结果（命令 + 结果）
4. 残余风险与后续动作

## 7. 审查日志

| Date | Reviewer | Verdict | Notes |
|---|---|---|---|
| 2026-02-17 | @Worker-Codex | SELF-REVIEWING | 初稿提交 |
| 2026-02-17 | @Worker-Codex | REVISED | 根据自审补充量化阈值、dry-run 守门与公告字段 |

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
