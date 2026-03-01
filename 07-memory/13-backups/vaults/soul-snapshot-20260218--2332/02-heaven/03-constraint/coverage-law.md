---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 02-heaven/INDEX.md
Updated: '2026-02-15'
Created: 2026-02-15
Layer: L4
Constraint: SEALED
Type: Knowledge
---
## 0. 形式化摘要 ≝

```
Coveragelaw ≝ { ... }
```





---


# 覆盖法 (Coverage Law) — L0 天道层

**L-1 映射**: CoverageConstraint

---

## 形式化摘要 ≝

```
CoverageLaw : Law ⊂ Constraint
内涵  ≝ {PillarScope, TierThreshold, Traceability, Exemption}
外延  ≝ {c | c ∈ Rule ∧ ensures(c, ReasoningCompleteness)}
公理  ≝
    (L1) ∀input ∈ Significant: reasoning(input) → covered(TenPillar)
    (L2) □(Tier1_Covered ∧ Tier2_Threshold ≥ 66% ∧ Total_Covered ≥ 60%)
    (L3) ∀decision ∈ Decision: exists(basis) ∧ basis ⊆ TenPillar
    (L4) ∀agent ∈ System: mustReportCoverage()
前置  ⊣ {01-philosophy/01-constitution/philosophy-constitution.md}
衍化  ⊢ {L2: Protocol-T (protocol-t-ten-pillar.md)}
```

---

## 约束层级 ⛔ ABSOLUTE

> **本法律约束**: ⛔ ABSOLUTE — 必须强制执行
>
> 覆盖法确保系统在思考重大事项时，不遗漏任何关键维度。

---

## 1. 覆盖公理 (Coverage Axiom) ⛔

所有被识别为“重大输入”（Significant Input）的任务，必须经过十柱维度分析。

### 1.1 分层阈值 (The Tiered Threshold)
| 层级                | 覆盖要求           | 违反后果       |
| :------------------ | :----------------- | :------------- |
| **Tier-1 (🔴 必须)** | 100% (00, 02, 03)  | **阻断执行**   |
| **Tier-2 (🟠 应该)** | ≥ 66% (01, 04, 05) | 警告并记录理由 |
| **Tier-3 (⚠️ 推荐)** | 按需 (06-10)       | 无             |

**整体完整度公式**:
$Coverage_{Total} = \frac{|Pillar_{Covered}|}{11} \ge 60\%$

---

## 2. 溯源公理 (Traceability Axiom) 🔴

任何产出的结论，必须能够溯源至其覆盖分析中对应的柱（Pillar）。
- **禁止无本之木**: 复杂的架构建议必须声明其哲学基础 (01) 或天道公理 (02)。
- **强制对齐**: 新规则必须与北极星指标 (00) 对齐。

---

## 3. 豁免机制 (Exemption) 🟢

以下情况可豁免覆盖分析：
1. **INT-0/INT-1 中断**: 紧急安全事件。
2. **纯粹性操作**: 简单的文件移动、格式修正、日志记录。
3. **已定义标准**: 重复执行已通过覆盖分析的标准流程 (SOP)。

---

## 4. 违规处理

- **思维偏见 (Blind Spot)**: 若发现决策漏掉 Tier-1 维度，该决策无效。
- **浅层分析 (Shallow Analysis)**: 整体覆盖率低于 60% 时，需进入“深度沉思” (Deep Deliberation) 流程。

---

*Coverage Law — 智者虑必周。*
*基于 Protocol-T (十柱覆盖协议) 十柱深度覆盖理论推演。*

_— @Worker-Antigravity 推演执行, 2026-02-15_
