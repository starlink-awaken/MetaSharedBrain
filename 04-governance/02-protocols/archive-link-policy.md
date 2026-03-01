---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Codex'
Authority: 06-context/30-areas/rfc/active/rfc-residual-hygiene-and-legacy-links-remediation-20260217.md
Created: '2026-02-17'
Updated: '2026-02-17'
Layer: L2
Constraint: REQUIRED
Type: Protocol
---
## 0. 形式化摘要 ≝

```
Archive link policy ≝ { ... }
```



# Archive Link Policy
> Meta-Mechanism Reference: 06-context/30-areas/rfc/active/rfc-discussion-to-protocol-mechanism-20260216.md

## 1. 目标

定义归档资产（`archive` 桶）断链治理策略，避免历史噪音干扰当前发布门禁。

## 2. 范围

1. `06-context/30-areas/rfc/archive/**`
2. `09-output/02-archive/**`
3. 其他路径中包含 `/archive/` 的文档

## 3. 规则

1. `active` 断链是门禁项，必须为 0。
2. `archive` 断链默认不阻塞发布，但必须纳入统计。
3. 当 `archive` 断链 > 50 或单文件断链 > 5 时，触发专项清理任务。
4. archive 中文档的模板占位链接可保留，但必须标记为“历史示例”。

## 4. 产出要求

触发专项清理时必须产出：

1. 断链审计报告：`09-output/01-09-output/01-reports/archive-link-audit-YYYYMMDD.md`
2. 处理清单（修复/保留/忽略）
3. bulletin 公告（含残余风险）

## 5. 校验

1. `python3 10-support/01-scripts/link-check.py --scope active`
2. `python3 10-support/01-scripts/link-check.py --scope all`

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
