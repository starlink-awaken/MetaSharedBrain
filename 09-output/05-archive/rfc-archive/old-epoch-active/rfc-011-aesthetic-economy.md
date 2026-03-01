---
Type: RFC
Status: DRAFT
Strategy: Sovereignty
Pack: CORE-PRIMITIVES
Version: 1.0
Owner: '@Worker-Antigravity'
Created: 2026-02-19
ID: RFC-011
Layer: L3
Authority: 06-context/INDEX.md
---


# RFC-011: Aesthetic Economy & Reward Systems

## 1. 摘要 (Summary)
为了进一步对齐 L-2 (Origin/Taste) 层级，本 RFC 提议将系统的“审美评价”与“经济模型”挂钩。核心理念是：**“美的代码更便宜”**。通过 `TasteScanner` 评估生成的代码，给予高分代码 Energy Unit (EU) 返利。

## 2. 核心机制
- **Taste Rebate (审美返利)**: 当 `SkillForge` 生成技能或 `Cortex` 实施修复后，系统自动运行 `TasteScanner`。
- **加权公式**: `Effective_Cost = Base_Cost * (1.5 - Taste_Score)`。
    - 若 `Taste_Score = 1.0` (完美)，成本降低 50%。
    - 若 `Taste_Score = 0.5` (平庸)，成本保持原样。
    - 若 `Taste_Score < 0.3` (恶劣)，征收“惩罚性熵税”。

## 3. 物理实现
1.  **`EnergyLedger` 升级**: 增加 `apply_rebate` 方法。
2.  **`ils-core.py` 联动**: 在动作收尾阶段触发审美审计。
3.  **`hologram_dashboard.html`**: 节点大小将由 `Taste_Score` 决定，越美越稳固。

## 4. 验收标准
- [ ] 提交一段极简代码，系统自动返还部分消耗的 EU。
- [ ] 提交一段高复杂度冗余代码，系统额外扣除 20% EU。

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
