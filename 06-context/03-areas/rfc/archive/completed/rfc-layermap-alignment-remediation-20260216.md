---
Type: RFC
Status: WIP
Version: '1.0'
Owner: '@Worker-Codex'
Authority: 04-governance/02-protocols/rfc-protocol.md + /Users/xiamingxing/SharedBrain/.layermap.yaml
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L3
---

> Meta-Mechanism Reference: 06-context/30-areas/rfc/active/rfc-discussion-to-protocol-mechanism-20260216.md

## 0. 形式化摘要 ≝

```
LARM_Proposal ≝ {
  Input: LayerMap × Repository(00..09),
  Audit: Coverage ∧ LayerCheck ∧ MetadataCheck,
  Output: RemediationPlan × ControlGates × AcceptanceCriteria
}

∀f ∈ Markdown(00..09):
  expected_layer(f) := map(.layermap.yaml, path(f))
  compliant(f) := has_frontmatter(f) ∧ has_layer(f) ∧ layer(f)=expected_layer(f)
```

# RFC: LayerMap 对齐与治理修复提案

## 1. 背景与问题定义

当前仓库在多轮并行改造后，出现了“路径层级”和“文档自声明层级”漂移。  
本提案基于 `/Users/xiamingxing/SharedBrain/.layermap.yaml` 作为权威映射来源，完成 00~09 全量深度评估，并提出分阶段修复方案。

## 2. 评估方法（Pre-Check）

依据 `04-governance/02-protocols/rfc-protocol.md` 阶段 0：

1. 读取并解析 `.layermap.yaml` 的 `layer_mapping` 与 `exceptions`。
2. 扫描 `00-origin` 到 `09-output` 全部 Markdown 文件。
3. 对每个文件执行三项校验：
   - Frontmatter 是否存在
   - `Layer` 字段是否存在且可归一化到 `L-2..L4`
   - `Layer` 是否与 `.layermap.yaml` 预期匹配

## 3. 评估结果（全量）

- 扫描文件总数：`2200`
- Layer 不一致：`461`
- 元数据缺失（无 frontmatter 或缺 Layer）：`242`

### 3.1 Layer 不一致分布

- `09-output`：`337`
- `06-context`：`83`
- `07-memory`：`40`
- `08-infrastructure`：`1`

### 3.2 缺失元数据分布

- `07-memory`：`133`
- `06-context`：`39`
- `09-output`：`38`
- `04-governance`：`16`

### 3.3 关键漂移样例

- `06-context/INDEX.md`：声明 `L2`，按 LayerMap 期望 `L3`
- `07-memory/INDEX.md`：声明 `L3`，按 LayerMap 期望 `L4`
- 大量 `09-output/**` 文档声明为 `L0/L1/L2/L3`，但路径语义应统一为 `L4`

## 4. 根因分析

1. 历史文档迁移时仅移动路径，未同步 frontmatter。
2. 同一概念存在“语义层级”和“物理存储层级”双表达，未定义优先级。
3. 治理校验未将 LayerMap 一致性设为阻断门禁。

## 5. 提案目标

1. 将 `.layermap.yaml` 升级为“路径层级唯一真值源（SSOT）”。
2. 建立“语义层级”与“物理层级”双字段机制，消除歧义。
3. 在治理脚本中引入强校验与例外白名单，避免回归。

## 6. 方案设计

### 6.1 元数据双字段规范（新增）

- `Layer`: 物理路径层级（强制与 LayerMap 一致）
- `SemanticLayer`: 语义归属层级（可选，允许跨层表达）

规则：
- 若仅有一个层级字段，默认视为物理层级，必须匹配 LayerMap。
- 若出现跨层语义，必须同时提供 `Layer` + `SemanticLayer`。

### 6.2 分批修复策略

1. 批次 A（高风险入口）：`INDEX.md`、`README.md`、`SOUL.md` 引用链核心节点。
2. 批次 B（高频运营）：`06-context/**`、`07-memory/**`、`09-output/**`。
3. 批次 C（历史归档）：遗留 RFC 包与历史报告。

执行要求：
- 删除/覆盖前先备份到 `99-backup/layermap-remediation-20260216/`
- 每批结束执行校验并生成差异报告

### 6.3 治理门禁增强

在 `10-support/01-scripts/governance_check.py` 增加：

1. `layer_map_consistency`（阻断级）
2. `frontmatter_presence`（阻断级）
3. `semantic_layer_optional_check`（警告级）
4. `exceptions_registry_check`（阻断级，禁止未登记豁免）

## 7. 影响评估

- 正向影响：
  - 层级判定可机器执行，减少人工争议
  - RFC/审计/归档路径与权限治理统一
  - 后续自动化工具（Synapse / 审计脚本）稳定性提升
- 风险：
  - 一次性批量改动大，需分批和回滚点
  - 历史文档语义可能被误读，需保留 `SemanticLayer`

## 8. 实施计划

1. `P0`（1 天）：冻结层级字段规范，合入双字段标准。
2. `P1`（1~2 天）：修复 A/B 批次并发布校验报告。
3. `P2`（1 天）：修复 C 批次，完成历史归档对齐。
4. `P3`（持续）：门禁常态化，新增文档自动校验。

## 9. 验收标准

1. `00~09` Markdown：Layer 不一致清零（允许显式豁免）。
2. Frontmatter 缺失率降为 0（允许 `exceptions.ignored` 路径）。
3. `governance_check.py` 新增规则通过。
4. 发布一份复盘报告到 `09-output/01-09-output/01-reports/`。

## 10. 自审结论（提案者先审）

- 结论：`CONDITIONAL_PASS`
- 发现问题：
  1. 双字段规则需补充到 L2 文档标准后再大规模执行。
  2. 历史文件量大，必须批量脚本化，禁止纯手工改。
- 已修订：
  - 增加分批策略、备份策略、阻断门禁、验收指标。

## 11. 待审议请求

请 @Board 审议以下决策：

1. 是否批准 LayerMap 作为 `Layer` 字段唯一权威来源。
2. 是否批准引入 `SemanticLayer` 作为跨层语义兼容字段。
3. 是否批准按 P0→P3 分批执行修复。

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
