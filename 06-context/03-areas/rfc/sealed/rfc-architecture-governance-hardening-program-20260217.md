---
Type: RFC
Status: ACTIVE
Version: 1.4
Owner: '@Worker-Antigravity'
Authority: 06-context/30-areas/rfc/active/rfc-protocol.md
Created: '2026-02-17'
Updated: '2026-02-17'
Layer: L3
---


## 3.7 Matrix 融合与依赖声明

1. **SSOT 依赖**: L0 Seal 的验证逻辑必须读取 `matrix_data.json` (由 RFC-005 生成) 来确认文件的“合法血缘”。若 Matrix 中未记录该文件，即使 Seal 哈希匹配，也视为 `ORPHAN` 并拒绝加载。
2. **Governor 升级**: `in-situ-governor.py` 必须在 `_verify_l0_seal` 中增加 `_check_matrix_lineage(target_path)` 调用。
> Meta-Mechanism Reference: 06-context/30-areas/rfc/active/rfc-discussion-to-protocol-mechanism-20260216.md  
> EGMP Binding: Evidence -> Governance -> Mitigation -> Proof  
> DTPM Binding: 审查发现 -> 约束条款 -> 可执行治理任务

## 0. 形式化摘要 ≝

```text
AGHP ≝ {TestGate, SSOTData, RFCStateMachine, MigrationSafety, OpsConsistency}
TestGate ≝ pytest_collect_errors = 0
SSOTData ≝ semantic_index_coverage = 100%
RFCStateMachine ≝ non_whitelist(active_rfc) = 0
MigrationSafety ≝ dry_run ∧ snapshot ∧ rollback_plan
OpsConsistency ≝ governance_pass ∧ link_pass ∧ hygiene_high_signal=0
```

## 1. 问题清单（来自项目级审查）

1. 测试门禁失效：`pytest -q` 收集阶段出现 `ModuleNotFoundError`。
2. SSOT 未落地：13 个 `.layermap.yaml` 中 `semantic_index` 覆盖率为 0%。
3. RFC 状态漂移：`06-context/30-areas/rfc/active` 下仍存在非目标状态流转。
4. 迁移中间态风险：跨层大量 `D/M/??` 变更，回归风险高。
5. 脚本口径漂移：脚本命名与调用习惯仍有历史混用。

## 2. 目标

1. 恢复测试门禁可用性，支持持续回归。
2. 让 SSOT 生成链从“脚本存在”提升为“数据驱动可执行”。
3. 收敛 RFC 状态机到白名单，确保统计可信。
4. 建立大规模迁移的安全护栏和回滚机制。
5. 统一脚本命名和调用入口，降低运维复杂度。

## 3. 方案与工作包

### 3.1 W1 测试门禁修复（P0）

1. 建立旧模块名到新脚本名的兼容导入层（临时）。
2. 修复测试导入路径与 fixture 依赖。
3. 验收：`pytest -q` 收集错误为 0，核心测试通过。

### 3.2 W2 SSOT 数据补齐（P1）

1. 为 00-10 与核心子层 `.layermap.yaml` 增补 `semantic_index` 最小字段集：
   - `purpose`
   - `entry_files`
   - `owner`
   - `maturity`
2. 运行 `generate_ssot_indexes.py`，校验衍生索引一致性。
3. 验收：`semantic_index` 覆盖率 100%。

### 3.3 W3 RFC 状态机收敛（P1）

1. RFC 白名单：`DRAFT|REVIEW|APPROVED|IMPLEMENTED|BLOCKED|SUPERSEDED|ARCHIVED`。
2. 对 `06-context/30-areas/rfc/active/*.md` 执行状态迁移（先 dry-run）。
3. 生成状态收敛报告并公告。
4. 验收：白名单违规数为 0。

### 3.4 W4 迁移安全护栏（P1）

1. 批量操作前快照到 `99-backup/`。
2. 所有批处理脚本必须支持 `--dry-run`。
3. 批处理落盘后必须立即复验（governance/link/hygiene/test）。

### 3.5 W5 运维一致性治理（P2）

1. 脚本命名统一为 kebab-case。
2. 建立统一命令入口文档，废止历史别名调用。
3. 对无效别名给出迁移提示并设置退场窗口。

## 4. 量化验收标准

1. `python3 10-support/01-scripts/governance-check.py`：PASS。
2. `python3 10-support/01-scripts/link-check.py --scope all`：PASS。
3. `python3 10-support/01-scripts/hygiene-check.py`：`High-signal violations = 0`。
4. `pytest -q`：收集错误 = 0。
5. `semantic_index` 覆盖率：`13/13 = 100%`（以当前 layermap 总数计）。
6. RFC 状态白名单违规：`0`。

## 5. 风险与缓解

1. 风险：兼容层长期存在造成技术债。
   - 缓解：设置退场里程碑（T+7/T+14）。
2. 风险：大批量迁移误改。
   - 缓解：强制快照 + dry-run + 分批提交。
3. 风险：多 worker 并发冲突。
   - 缓解：冻结/解冻机制与写锁单点执行。

## 6. 执行节奏

1. Day 0：W1（测试修复）
2. Day 1：W2（SSOT 补齐）
3. Day 1：W3（状态收敛）
4. Day 2：W4 + W5（护栏与一致性）

## 7. 自审修订记录

1. v1.0 -> v1.1：补充量化验收指标与 `semantic_index` 口径。
2. 明确兼容层退场与迁移安全条款。
3. 增加多 worker 并发冲突处理约束。

## 8. 交付物

1. `09-output/01-09-output/01-reports/20260217-architecture-governance-hardening-report.md`
2. `09-output/01-09-output/01-reports/20260217-ssot-coverage-report.md`
3. `09-output/01-09-output/01-reports/20260217-rfc-state-convergence-report.md`
4. `08-infrastructure/01-hive/bulletin.md` 公告

## 9. 审查日志

| Date | Reviewer | Verdict | Notes |
|---|---|---|---|
| 2026-02-17 | @Worker-Codex | SELF-REVIEWING | 初稿 |
| 2026-02-17 | @Worker-Codex | REVISED | 自审后补充量化指标与退场条款 |

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
