---
Type: Knowledge
ID: RFC-STRUCTURE
Status: ACTIVE
Strategy: Cross-cutting
Pack: GOVERNANCE-v1
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 06-context/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L3
---

## 0. 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。



# RFC: Structure Refactoring - Directory Cleanup

---

## 1. 背景

### 1.1 问题陈述

在 P002 Enactment 和 @Architect 的语义分析后，发现以下结构问题：

| 问题 | 表现 | 位置 |
|:---|:---|:---|
| **RFC 散落** | RFC 讨论区不在 Agent Governance 定义的位置 | `Context/RFC_Active/` |
| **Ideas 越界** | Ideas 目录未定义在 MAP 中 | `Context/Ideas/` |
| **目录职责不清** | Context 混入了治理过程和思维原材料 | `Context/` |

### 1.2 Architect 语义分析

```
Context (战略上下文) → 静态、高信噪比
RFC (治理过程) → 动态、交易性
Ideas (思维原材料) → 混沌、待孵化
```

**结论**：把 RFC 和 Ideas 放在 Context 里，如同"把工地脚手架放在精装客厅"。

---

## 2. 提案

### 2.1 提案 A: 迁移 RFC_Active/

**当前**：`Context/RFC_Active/`

**提案**：`Agents/RFC_Active/`

**理由**：
- RFC 是 Agent Governance 的核心机制
- 与 `Agents/Board/`、`Agents/Committee/` 同属治理层

### 2.2 提案 B: 迁移 Ideas/

**当前**：`Context/Ideas/`

**提案**：`Memories/Ideas/` 或 `Incubator/`

**理由**：
- Ideas 是"积累的思维资产"
- 属于 Memory 范畴

### 2.3 提案 C: 清理 Context/

**保留**：
- `VISION_DigitalSpecies.md` (L1: Vision)
- `MAP.md` (L3: Context 认知地图)
- `MISSION.md` (L3: Context 使命)
- `GOALS.md` (L3: Context 目标)
- `PRINCIPLES.md` (L3: Context 原则)

**移走**：`RFC_VISION_MAP_Discussion.md` (已完成)

---

## 3. 实施计划

### 3.1 Sprint-2 执行

| # | 行动 | 负责人 | 状态 |
|:---|:---|:---|:---|
| 1 | 创建 RFC_Structure_Refactoring | @Keeper | ✅ Draft |
| 2 | RFC 迁移: RFC_Active → Agents/ | @Keeper | ⏳ Pending |
| 3 | RFC 迁移: Ideas → Memories/ | @Keeper | ⏳ Pending |
| 4 | 更新 MAP.md | @Keeper | ⏳ Pending |
| 5 | 更新 GOVERNANCE_INDEX.md | @Keeper | ⏳ Pending |

### 3.2 迁移脚本

```bash
# 迁移 RFC_Active
mv Context/RFC_Active/* Agents/RFC_Active/
rmdir Context/RFC_Active

# 迁移 Ideas
mv Context/Ideas/* Memories/Ideas/
rmdir Context/Ideas
```

---

## 4. 影响分析

### 4.1 文档引用更新

| 文件 | 需要更新 |
|:---|:---|
| `MAP.md` | ✅ |
| `GOVERNANCE_INDEX.md` | ✅ |
| `Agents/README.md` | ✅ |
| `Constitution/Amendment_03_AgentGovernance.md` | ✅ |

### 4.2 历史兼容性

- 保留 `Context/` 目录结构的历史快照
- 在 `Memories/Ideas/Archive/` 保存 Ideas 迁移历史

---

## 5. 下一步

| 阶段 | 行动 |
|:---|:---|
| RFC | Open for comments |
| COMMITTEE_REVIEW | Committee审议 |
| BOARD_REVIEW | Board决策 |
| APPROVED | 执行迁移 |
| ENACTED | 更新所有引用 |

---

## 6. 相关文档

| 文档 | 位置 |
|:---|
| Architect 分析 | [Session Context] |
| MAP.md | `Context/MAP.md` |
| GOVERNANCE_INDEX.md | `Constitution/GOVERNANCE_INDEX.md` |

---

*Drafted by @Keeper*
*Status: DRAFT (Ready for RFC)*