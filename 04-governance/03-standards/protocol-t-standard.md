---
Type: Knowledge
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 04-governance/INDEX.md
Created: 2026-02-15
Updated: '2026-02-15'
Layer: L2
---


## 0. 形式化摘要 ≝

```
Protocoltstandard ≝ { ... }
```





---


# 十柱覆盖标准 (Protocol-T Standard) — L1 标准层

**L0 映射**: CoverageLaw

---

## 形式化摘要 ≝

```
Protocol-T : Standard ⊂ Governance
内涵  ≝ {PillarMatrix, Weighting, DeliberationThreshold, AuditTrail}
外延  ≝ {a | a ∈ Reasoning ∧ follows(a, Protocol-T)}
公理  ≝
    (T1) score(Analysis) ≝ Σ(Pillar_i * Weight_i)
    (T2) □(Critical_Input → (score ≥ 0.60 ∧ Tier1_Score == 1.0))
    (T3) ∀p ∈ Pillars: covered(p) ↔ explicitLink(p, Reasoning)
前置  ⊣ {02-heaven/03-constraint/coverage-law.md}
衍化  ⊢ {L2: ReasoningProtocol}
```

---

## 1. 重大输入判定标准 (Significant Input)

并非所有指令都需要十柱分析。以下标准用于判定是否触发 Protocol-T。

| 判定维度       | 触发条件                        | 示例                 |
| :------------- | :------------------------------ | :------------------- |
| **架构变更**   | 涉及 L0-L2 目录的文件变动       | 修改 `meta-rules.md` |
| **逻辑推演**   | 需要跨层级 ($⊢$) 进行推论的任务 | 基于哲学推演标准     |
| **系统初始化** | 冷启动协议、Session 恢复        | 每日 SESSION_START   |
| **外部集成**   | 引入新的 MCP 工具或外部 API     | 集成 Google Search   |

---

## 2. 覆盖度评分模型 (Scoring Model)

### 2.1 柱加权定义 (Weighting)
系统 11 根支柱根据其重要性分为三个等级。

| 等级       | 包含柱 (Pillars)   | 单项权重 |     必需性     |
| :--------- | :----------------- | :------: | :------------: |
| **Tier-1** | 00, 02, 03         |   20%    | **100% 覆盖**  |
| **Tier-2** | 01, 04, 05         |   10%    | **≥ 66% 覆盖** |
| **Tier-3** | 06, 07, 08, 09, 10 |   2.5%   |      可选      |

### 2.2 自动验收门禁 (Pass/Fail)
- **PASS**: Tier-1 全部覆盖 **且** 综合评分 ≥ 60%。
- **FAIL**: 任何 Tier-1 缺失 **或** 综合评分 < 60%。此时必须声明“豁免理由”或进行“深度沉思”。

---

## 3. 记录标准 (Reasoning Audit Trail)

在生成复杂的架构报告或推演文件时，必须包含以下“覆盖度矩阵” (Coverage Matrix) 摘要。

```markdown
### 📡 Protocol-T 覆盖审计
- **Tier-1**: [00, 02, 03] ✅ (100%)
- **Tier-2**: [01, 05] ✅ (66%)
- **Tier-3**: [08] (按需)
- **综合覆盖度**: 72% (PASS)
```

---

## 4. 验证与审计 (Enforcement)

- **AI 自检**: 在任务结束前，AI 必须对照此标准计算覆盖率。
- **GM 审计**: @GM 在复盘时会抽检 Tier-1 的关联是否真实有效（而非贴标签）。

---

*Last Updated: 2026-02-15 by @Worker-Antigravity*
*Deducted from L0 CoverageLaw v1.0.*