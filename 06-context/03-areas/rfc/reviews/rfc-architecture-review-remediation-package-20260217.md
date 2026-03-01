---
Type: RFC
Status: ACTIVE
Version: 1.3
Owner: '@Worker-Antigravity'
Authority: 06-context/30-areas/rfc/active/rfc-protocol.md
Created: '2026-02-17'
Updated: '2026-02-17'
Layer: L3
---


## 2.3 路径整改与债项清理 (Post-Audit Addendum)

1. **兼容层退场**: `tests/conftest.py` 中的兼容层仅作为临时桥梁。必须在 24 小时内完成全局 `ast-grep` 替换，将 `import governance_check` 等旧式引用直接修改为文件内实际可解析的 kebab-case 引用。
2. **零幻觉原则**: 禁止在 `08-infrastructure` 核心组件中使用任何 Stub 或 Mock。所有 `verify()` 逻辑必须基于实时的 `omniscient_chain.db`。
3. **不变性审计**: L0 核心文件 (如 `SOUL.md`) 的任何变动必须附带 `InSituGovernor` 的特权授权流水号。
> Meta-Mechanism Reference: 06-context/30-areas/rfc/active/rfc-discussion-to-protocol-mechanism-20260216.md  
> EGMP Binding: Evidence -> Governance -> Mitigation -> Proof
> DTPM Binding: 审查发现 -> 协议约束 -> 可执行整改项

## 0. 形式化摘要 ≝

```text
ARRP ≝ {TestFix, SSOTEnable, StatusConvergence, MigrationSafety}
TestFix ≝ pytest_collection_errors -> 0
SSOTEnable ≝ semantic_index coverage -> 100%
StatusConvergence ≝ RFC status set -> whitelist
acceptance ≝ governance_pass ∧ link_pass ∧ tests_pass ∧ rollback_ready
```

## 1. 问题陈述

基于项目级审查，当前存在四类结构性问题：

1. 测试链路失效：`pytest` 收集阶段存在 `ModuleNotFoundError`。
2. SSOT 落地不完整：13 个 `.layermap.yaml` 中 `semantic_index` 覆盖为 0。
3. RFC 状态口径漂移：`active` 目录存在非白名单流转状态。
4. 工作区迁移风险高：跨层大量 `D/M/??` 混合，回归风险显著。

## 2. 目标

1. 让测试链路恢复为可门禁状态（`pytest` 可完整收集并通过）。
2. 让 SSOT 生成链从“脚本存在”变为“数据可驱动”。
3. 收敛 RFC 状态到统一白名单。
4. 建立迁移安全护栏（备份、dry-run、回滚点）。

## 3. 方案

### 3.1 P0: 测试链路修复

1. 建立脚本命名兼容导入层（下划线 -> kebab-case 映射）。
2. 修复 `tests/` 中旧模块导入路径。
3. 验收：`pytest -q` 收集错误为 0。

#### 3.1.1 兼容层退场计划 (Deprecation)

1. T+0：引入兼容导入层，确保测试立即恢复。
2. T+7 天：完成测试用例导入迁移，兼容层仅保留告警。
3. T+14 天：移除兼容层，进入纯新命名体系。

### 3.2 P1: SSOT 数据补齐

1. 为 00~10 各层 `.layermap.yaml` 增补 `semantic_index` 最小字段。
2. 校验 `generate_ssot_indexes.py` 生成结果与现有入口一致。
3. 验收：`semantic_index` 覆盖率 100%，生成脚本可稳定执行。

### 3.3 P1: RFC 状态收敛

1. 定义白名单：`DRAFT|REVIEW|APPROVED|IMPLEMENTED|BLOCKED|SUPERSEDED|ARCHIVED`。
2. 对 `06-context/30-areas/rfc/active/*.md` 执行状态迁移脚本（先 dry-run）。
3. 验收：非白名单状态数为 0。

#### 3.3.1 基线定义

1. 基线采样时间：本 RFC 评审通过时刻。
2. 指标基线：
   - RFC 非白名单状态文件数（active 目录）
   - Report 非白名单状态文件数（`09-output/01-reports`）

### 3.4 P2: 迁移安全与运维护栏

1. 大批量改动前写入 `99-backup/` 快照。
2. 所有批处理脚本必须支持 `--dry-run`。
3. 建立“失败回滚清单 + 恢复命令”。

#### 3.4.1 冻结/解冻规则

1. 触发冻结：单次批量改动文件 > 30，或跨 3 个以上主层目录。
2. 冻结期间：仅允许持锁 worker 写入，其他 worker 只读审查。
3. 解冻条件：复验通过 + bulletin 公告 + 审批人确认。

## 4. 验收标准

1. `python3 10-support/01-scripts/governance-check.py` 通过。
2. `python3 10-support/01-scripts/link-check.py --scope all` 通过。
3. `pytest -q` 无收集错误且通过。
4. SSOT 覆盖 100%（口径：13/13 个 `.layermap.yaml` 含 `semantic_index`）。
5. RFC 状态白名单违规为 0（active 目录）。
6. Report 状态白名单违规数较基线下降 >= 80%。

## 5. 风险与约束

1. 禁止修改 `02-heaven/**`。
2. 删除操作前必须先备份。
3. 不做一次性大爆炸迁移，按 P0->P1->P2 分批推进。

## 6. 交付物

1. `09-output/01-09-output/01-reports/20260217-architecture-review-remediation-report.md`
2. `09-output/01-09-output/01-reports/20260217-ssot-coverage-report.md`
3. `09-output/01-09-output/01-reports/20260217-rfc-status-convergence-report.md`
4. `08-infrastructure/01-hive/bulletin.md` 公告

## 7. 审查日志

| Date | Reviewer | Verdict | Notes |
|---|---|---|---|
| 2026-02-17 | @Worker-Codex | SELF-REVIEWING | 初稿 |

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
