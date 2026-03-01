---
Type: Protocol
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 04-governance/INDEX.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L2
---

## 0. 形式化摘要 ≝

```
Ltp protocol ≝ { ... }
```



> Meta-Mechanism Reference: 06-context/30-areas/rfc/active/rfc-discussion-to-protocol-mechanism-20260216.md

# LTP Protocol (Layer Thinking Protocol)

## 1. 目的

约束跨层分析与决策过程，要求所有关键变更在 L-2~L4 上完成推演覆盖，避免局部最优导致系统性风险。

## 2. 触发条件

1. RFC 涉及跨层影响（至少 2 层）。
2. 结构调整涉及 00~09 任意核心目录。
3. 审计发现“物理层级 vs 语义层级”不一致。

## 3. 最小流程

1. 完成层级影响矩阵（上游约束/下游影响）。
2. 标注风险等级与回滚方案。
3. 输出可执行修复计划与验收指标。
4. 审议通过后执行并复盘。

## 4. 相关引用

- `04-governance/02-protocols/rfc-protocol.md`
- `04-governance/03-standards/system-layering.md`
- `10-support/01-scripts/ltp_check.py`

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
