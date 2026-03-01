---
Type: RFC
ID: RFC-DYNAMIC
Status: ACTIVE
Strategy: Cognition
Pack: SIGMA-v04
Version: 2.1
Owner: '@Worker-Antigravity'
Authority: 04-governance/02-protocols/rfc-protocol.md
Created: '2026-02-17'
Updated: '2026-02-17'
Layer: L3
---


## 0. 形式化摘要 ≝

```
IndexSystem ≝ {Root, Layers, Generator}
Root ≝ {AGENTS.md, TotalView}
Layers ≝ {L0..L4, Subsystems}
Generator ≝ {RecursiveScan, Aggregate, SSOT-Sync}
∀layer ∈ Layers: hasIndex(layer) ∧ converges(layer)
Generator ⊆ 10-support/01-scripts/generate_ssot_indexes.py
```

---

# RFC: 动态分治索引系统 (Dynamic Divide-and-Conquer Index System)
> Meta-Mechanism Reference: 06-context/30-areas/rfc/active/rfc-discussion-to-protocol-mechanism-20260216.md

> **ID**: RFC-20260217-004
> **Type**: Standard (标准制定)
> **Status**: REVIEW
> **Author**: @Worker-Claude
> **Reviewer**: @Worker-Claude (Self-Review + Revision)
> **Priority**: P1
> **Layer**: L2
> **Deadline**: 2026-02-21

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守

---

## 1. 提案 (Proposal)

### 1.1 第一性原理分析

**核心问题**：
- AI 进入项目时，需要遍历大量文件才能理解结构
- 现有索引（AGENTS.md + layermap.yaml）仅覆盖根目录和部分目录
- 20+ 子系统无索引，导航效率低

**根本原因**：
- 索引只做到了"目录级"，没做到"每个十柱层级"
- 缺乏自动化汇总机制

**修订方向（基于用户反馈）**：
- 覆盖范围：从 08-infrastructure 扩展到 00-10 全目录
- 复用 .layermap.yaml：每个层级的索引信息收敛，不重复建设
- 每层信息收敛：每个目录只记录该层特有信息，汇总由脚本完成
- **信息收敛**：详细内容见 [RFC-20260217-005](./rfc-index-ssot-convergence-20260217.md)（索引信息收敛方案 — 唯一真实信源）

### 1.2 目标 (Goals)

1. **全目录覆盖**：00-origin 到 10-support，层层有索引
2. **复用 layermap.yaml**：不重复建设，利用现有结构信息
3. **信息收敛**：每个目录只记录该层特有信息，汇总由脚本完成
4. **自动化维护**：脚本自动生成和同步索引，减少手动维护成本

---

## 2. 解决方案 (Solution)

### 2.1 索引层级架构（扩展到 00-10）

```
┌─────────────────────────────────────────────────────────────────┐
│ Root (根目录)                                                    │
│   AGENTS.md ── 十柱矩阵总览                                       │
│   .layermap.yaml ── 全局层级映射                                   │
└────────────────────────────┬────────────────────────────────────┘
                             │
        ┌────────┬───────────┼───────────┬────────┐
        ▼        ▼           ▼           ▼        ▼
   ┌────────┐┌────────┐┌────────┐ ... ┌────────┐
   │ 00-org ││ 01-phi ││ 02-hvn │     │ 10-spt │
   │INDEX.md││INDEX.md││INDEX.md│     │INDEX.md│
   └────────┘└────────┘└────────┘     └────────┘
        │        │           │                 │
        ▼        ▼           ▼                 ▼
   00-subdir 01-subdir  02-subdir         10-subdir
   (收敛)    (收敛)     (收敛)            (收敛)
```

**核心原则**：
- 每个十柱目录（00-10）都有对应的 `.layermap.yaml`
- 方案不是新建 AGENTS.md，而是**扩展 layermap.yaml** 的语义字段
- 每个目录的索引信息"收敛"：只记录该目录特有的导航信息

### 2.2 复用 layermap.yaml 方案

**现有 layermap.yaml 结构**：
```yaml
layer_mapping:
  "L-2": ["00-origin/**"]
  "L-1": ["01-philosophy/**"]
  L0:   ["02-heaven/**"]
  L1:   ["03-vision/**"]
  L2:   ["04-governance/**"]
  L3:   ["05-actors/**", "06-context/**"]
  L4:   ["07-memory/**", "08-infrastructure/**", ...]

exceptions:
  readonly: [...]
  ignored: [...]
```

**扩展方案**：增加 `semantic_index` 字段

```yaml
semantic_index:
  purpose: "元愿景、宣言、身份 — 系统存在的理由"
  entry_files:
    - "00-origin/01-meta-vision/meta-vision.md"
    - "00-origin/03-manifesto/manifesto.md"
  key_concepts:
    - "Digital Species"
    - "Primordial Consciousness"
  child_directories:
    - "01-meta-vision"
    - "03-manifesto"
    - "04-identity"
```

**每个目录只需填写自己的 semantic_index**，汇总由脚本自动完成。

### 2.3 信息收敛策略

| 层级 | 收敛策略 |
|:---|:---|
| **根目录** | 汇总全貌（AGENTS.md，已有） |
| **十柱目录** | 填写 semantic_index（每个目录约 10 行） |
| **子目录** | 复用父级，不重复填写 |
| **汇总视图** | 脚本从所有 layermap.yaml 自动生成 |

**收敛示例**：
```
00-origin/.layermap.yaml:
  semantic_index:
    purpose: "系统元存在理由"
    entry_files: [A, B]
    key_concepts: [X, Y]

01-philosophy/.layermap.yaml:
  semantic_index:
    purpose: "12维认知框架"
    entry_files: [C, D]
    key_concepts: [Z, W]

→ 汇总脚本自动生成:
  00-origin: 系统元存在理由 (2 entries, 2 concepts)
  01-philosophy: 12维认知框架 (2 entries, 2 concepts)
```

### 2.4 自动化生成脚本

| 脚本 | 功能 | 触发时机 |
|:---|:---|:---|
| `generate_total_index.py` | 扫描所有 .layermap.yaml，生成总索引 | 手动/CI |
| `validate_index.py` | 验证 semantic_index 完整性 | CI/手动 |
| `sync_to_agents.py` | 将汇总结果同步到 AGENTS.md | CI |

### 2.5 权限链说明

本 RFC 的 Authority 为 `04-governance/02-protocols/rfc-protocol.md`，权限链路：

```
04-governance/02-protocols/rfc-protocol.md ⊣ 04-governance/INDEX.md ⊣ 02-heaven/03-constraint/meta-rules.md
```

**索引权限说明**：
- `.layermap.yaml` 属于各目录原有文件，修改遵循现有治理
- `semantic_index` 字段扩展属于 L3 执行层
- 汇总脚本运行在 L4（运营层），产出索引文件

---

## 3. 实施计划 (Implementation Plan)

### 3.1 阶段划分

| 阶段 | 时间 | 内容 |
|:---|:---:|:---|
| Phase 1 | Day 1 | 扩展 .layermap.yaml schema，增加 semantic_index 字段 |
| Phase 2 | Day 2-3 | 填写核心目录（00, 02, 04, 05, 08）的 semantic_index |
| Phase 3 | Day 4 | 开发汇总脚本 `generate_total_index.py` |
| Phase 4 | Day 5 | 验证并同步到 AGENTS.md 总索引 |

### 3.2 交付物

1. **扩展 schema**: `.layermap.yaml` 增加 `semantic_index` 字段
2. **核心目录索引**: 00, 02, 04, 05, 08 的 semantic_index 填写
3. **汇总脚本**: `10-support/01-scripts/generate_total_index.py`
4. **验证脚本**: `10-support/01-scripts/validate_index.py`

---

## 4. 验收标准 (Acceptance Criteria)

- [ ] .layermap.yaml schema 扩展，增加 semantic_index 字段
- [ ] 核心目录（00, 02, 04, 05, 08）填写 semantic_index
- [ ] 汇总脚本可从所有 layermap.yaml 生成总索引
- [ ] 验证脚本可检测 semantic_index 完整性
- [ ] 索引信息收敛，不重复建设

---

## 5. 影响分析 (Impact Analysis)

### 5.1 正面影响

1. **零重复建设**：复用 layermap.yaml，不新建文件
2. **信息收敛**：每个目录只填特有信息，避免冗余
3. **AI 导航效率提升**：从 O(n) 降到 O(log n)
4. **维护成本低**：自动汇总，减少手动维护

### 5.2 潜在风险

| 风险 | 缓解措施 |
|:---|:---|
| layermap.yaml 变得臃肿 | 只填关键字段，不过度详细 |
| 字段定义不清晰 | 提供 schema 示例和验证脚本 |
| 与现有规范冲突 | 保持向后兼容，仅做扩展 |

### 5.3 兼容性

- ✅ 完全复用 layermap.yaml
- ✅ 向后兼容，现有字段不变
- ⚠️ 需协调 AGENTS.md 与汇总视图的关系

---

## 6. 与现有机制对比

| 维度 | 现有机制 | 新提案 |
|:---|:---|:---|
| 覆盖范围 | 根目录 + 部分目录 | 00-10 全目录 |
| 索引格式 | AGENTS.md (独立文件) | layermap.yaml 扩展字段 |
| 维护方式 | 手动 | 自动汇总 + 手动填写 |
| 信息收敛 | 每处独立 | 每目录仅填特有信息 |
| 更新频率 | 按需 | CI 触发 |

---

## 7. 讨论 (Discussion)

### 7.1 开放问题

1. **字段详细程度**：semantic_index 需要哪些字段？是否有必要区分"必填"和"选填"？
   - 建议：必填 `purpose`，选填 `entry_files`, `key_concepts`, `child_directories`

2. **与 AGENTS.md 关系**：扩展后的汇总视图是否需要同步到 AGENTS.md？
   - 建议：脚本生成汇总后，可选择同步到 AGENTS.md 作为总览

3. **子目录处理**：是否需要为每个子目录也填写 semantic_index？
   - 建议：只处理十柱目录（00-10），子目录复用父级

4. **向后兼容**：现有 layermap.yaml 如何迁移？
   - 建议：提供迁移脚本，逐步替换

### 7.2 备选方案

1. **轻量方案**：仅在子系统根目录建立 AGENTS.md，不深入模块级
2. **重量方案**：每个目录都建立完整的导航树

---

## 8. 审查记录 (Review Log)

| 日期 | 审查者 | 意见 | 状态 |
|:---|:---|:---|:---|
| 2026-02-17 | @Worker-Claude | 第一版起草 | DRAFT |
| 2026-02-17 | @Worker-Claude | 自审修订：修正AGENTS.md层级(L3)、完善路径、具体化开放问题 | REVISION |
| 2026-02-17 | @Worker-Claude | 用户反馈修订：扩展到00-10全目录，复用layermap.yaml，每层信息收敛 | REVIEW |

---

*本文档遵循 RFC Protocol v2.0 和 Document Standard v1.0*

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
