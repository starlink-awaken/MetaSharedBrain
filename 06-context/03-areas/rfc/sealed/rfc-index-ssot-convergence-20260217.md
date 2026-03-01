---
Type: RFC
ID: RFC-INDEX
Status: WIP
Strategy: Cognition
Pack: CORE-PRIMITIVES
Version: 4.0
Owner: '@Worker-Claude'
Authority: 04-governance/02-protocols/rfc-protocol.md
Created: '2026-02-17'
Updated: '2026-02-17'
Layer: L3
---


## 0. 形式化摘要 ≝

```
SSOT ≝ {Primary, Derived, Convention}
Primary ≝ {layermap.yaml}
Derived ≝ {INDEX.md, AGENTS.md, README.md}
Convention ≝ {SingleSource, AutoGenerate, NoDuplication}
∀info ∈ System: info ∈ Primary ∨ derived(info, Primary)
```

---

# RFC: 索引信息收敛方案 — 唯一真实信源 (SSOT)
> Meta-Mechanism Reference: 06-context/30-areas/rfc/active/rfc-discussion-to-protocol-mechanism-20260216.md

> **ID**: RFC-20260217-005
> **Type**: Standard (标准制定)
> **Status**: REVIEW
> **Author**: @Worker-Claude
> **Reviewer**: @Worker-Claude
> **Priority**: P0
> **Layer**: L2
> **Deadline**: 2026-02-21

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守

---

## 1. 提案 (Proposal)

### 1.1 问题陈述

**现状**：
- 根目录有 AGENTS.md、SOUL.md、METAX.md、.layermap.yaml
- 每个十柱目录有 INDEX.md、AGENTS.md、.layermap.yaml
- **信息高度冗余**，更新一处要同步多处
- **维护困难**，经常出现不一致

**冗余示例**（以 00-origin 为例）：

| 信息 | AGENTS.md | INDEX.md | .layermap.yaml |
|:---|:---:|:---:|:---|
| 层级 | L-2 | L-2 | L-2 |
| 描述 | "Genesis Origin Layer" | "SharedBrain 起点" | - |
| 目录结构 | 无 | 详细 | 无 |
| 核心文件 | 部分 | 详细 | 无 |

### 1.2 目标 (Goals)

1. **唯一真实信源**：所有索引信息只在一处定义
2. **自动生成衍生文件**：INDEX.md/AGENTS.md 由脚本从 layermap.yaml 生成
3. **信息零冗余**：不重复定义任何索引信息
4. **向后兼容**：保持现有入口可用，不破坏现有工作流

---

## 2. 解决方案 (Solution)

### 2.1 SSOT 架构

```
┌─────────────────────────────────────────────────────────────┐
│                     根目录核心入口                             │
│                                                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐    │
│  │ SOUL.md     │  │ METAX.md    │  │ AGENTS.md   │    │
│  │ (宪法/入口)   │  │ (推理框架)   │  │ (矩阵总览)   │    │
│  └──────────────┘  └──────────────┘  └──────────────┘    │
│         │                │                │                 │
│         └────────────────┼────────────────┘                 │
│                          ▼                                  │
│  ┌───────────────────────────────────────────────────────┐  │
│  │              唯一真实信源 (SSOT)                        │  │
│  │           .layermap.yaml (每个目录)                    │  │
│  │                                                           │  │
│  │  ┌───────────────────────────────────────────────────┐  │  │
│  │  │ layer_mapping:     # 原有：层级映射                │  │  │
│  │  │ exceptions:        # 原有：例外规则                │  │  │
│  │  │ semantic_index:   # 新增：语义索引                │  │  │
│  │  │   purpose:        # 必填：核心职能                │  │  │
│  │  │   description:    # 选填：详细描述                │  │  │
│  │  │   entry_files:    # 选填：关键入口                │  │  │
│  │  │   key_concepts:   # 选填：核心概念               │  │  │
│  │  │   child_dirs:     # 选填：子目录                  │  │  │
│  │  │   owner:          # 选填：负责人                  │  │  │
│  │  │   maturity:       # 选填：成熟度 (0-100%)         │  │  │
│  │  └───────────────────────────────────────────────────┘  │  │
│  └───────────────────────────────────────────────────────┘  │
│                          │                                  │
│         ┌────────────────┼────────────────┐                 │
│         ▼                ▼                ▼                 │
│   ┌─────────────┐  ┌─────────────┐  ┌─────────────┐      │
│   │ INDEX.md    │  │ AGENTS.md   │  │ README.md   │      │
│   │ (自动生成)   │  │ (自动生成)   │  │ (自动生成)   │      │
│   └─────────────┘  └─────────────┘  └─────────────┘      │
```

**核心入口定位**（不属于 SSOT，是独立的宪法性文件）：
- **SOUL.md**: 统一入口，冷启动协议 — **不收敛**
- **METAX.md**: 推理引擎，方法论框架 — **不收敛**
- **AGENTS.md (根目录)**: 矩阵总览 — **从所有 layermap.yaml 汇总生成**
- **AGENTS.md (各目录)**: 从本目录 layermap.yaml 自动生成
- **INDEX.md**: 从本目录 layermap.yaml 自动生成

**核心原则**：
- **layermap.yaml 是唯一真实信源**
- **INDEX.md/AGENTS.md 是衍生视图**
- **手动只修改 layermap.yaml，自动生成其他**

### 2.2 字段映射

#### 2.2.1 元数据字段 (Metadata)

| 字段 | 必填 | 说明 | 来源 |
|:---|:---:|:---|:---|
| `layer` | ✅ | 对应的层级 (L-2..L4) | 原有 |
| `semantic_layer` | ✅ | 语义层级 (00-origin 等) | 原有 |
| `version` | - | 版本号 | 新增 |
| `updated` | - | 最后更新时间 | 新增 |

#### 2.2.2 语义索引字段 (Semantic Index)

| 字段 | 必填 | 说明 | 生成到 |
|:---|:---:|:---|:---|
| `purpose` | ✅ | 核心职能，一句话 | OVERVIEW/系统职责 |
| `derived_from` | - | 上游依赖 | 层级关系 |
| `description` | - | 详细描述 | 详细说明 |
| `entry_files` | - | 关键入口文件 | 文件索引表格 |
| `key_concepts` | - | 核心概念 | WHERE TO LOOK |
| `child_dirs` | - | 直接子目录 | STRUCTURE |
| `owner` | - | 负责人 | Owner |
| `guardian` | - | 监护人 | - |
| `maturity` | - | 成熟度 (0-100) | 成熟度 |
| `status` | - | 状态 | Status |
| `constraint_level` | - | 约束级别 | Constraint |
| `evolves_to` | - | 向下演进到 | 层级关系 |
| `related_rfcs` | - | 相关RFC | - |
| `related_systems` | - | 相关系统 | - |
| `related_scripts` | - | 相关脚本 | - |

#### 2.2.3 字段来源说明

```
根目录 .layermap.yaml:
├── layer_mapping: ...     # 全局路径→层级映射
├── semantic_summary: ...   # 汇总（自动生成）
└── exceptions: ...

各目录 .layermap.yaml:
├── metadata: {layer, semantic_layer, version, updated}
├── semantic_index: {purpose, derived_from, description, ...}
└── (无 layer_mapping，从父级继承)
```

### 2.3 示例

#### 2.3 示例

#### 2.3.1 根目录 layermap.yaml (完整版)

根目录的 layermap.yaml 是**全局配置**，包含：

```yaml
# =============================================================================
# SharedBrain Layer Mapping Configuration
# 文件路径到 Layer 级别的映射规则，用于自动化治理权限检查
# =============================================================================

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# §1 Layer 映射规则 (File Path → Layer)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
layer_mapping:
  "L-2": ["00-origin/**"]
  "L-1": ["01-philosophy/**"]
  L0: ["02-heaven/**"]
  L1: ["03-vision/**"]
  L2: ["04-governance/**"]
  L3: ["05-actors/**", "06-context/**"]
  L4: ["07-memory/**", "08-infrastructure/**", "09-output/**", "10-support/**"]

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# §2 语义索引汇总 (由各目录 layermap.yaml 汇总)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 此字段由脚本从各目录的 layermap.yaml 汇总生成
semantic_summary:
  # 由 generate_total_index.py 自动生成
  total_dirs: 11
  last_updated: "2026-02-17"

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# §3 特殊规则 (Exceptions)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
exceptions:
  readonly:
    - "README.md"
    - "AGENTS.md"
  ignored:
    - ".git/**"
    - "__pycache__/**"
```

#### 2.3.2 各目录 layermap.yaml (SSOT) 完整示例

```yaml
# =============================================================================
# 02-heaven — 天道层索引
# 由 layermap.yaml 生成的唯一真实信源
# =============================================================================

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# §1 元数据 (Metadata)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
layer: "L0"                          # 对应的层级
semantic_layer: "02-heaven"          # 语义层级
version: "1.0"                       # 版本
updated: "2026-02-17"                # 最后更新

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# §2 层级映射 (从父级继承，本文件可省略)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# layer_mapping:
#   "L0": ["02-heaven/**"]

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# §3 语义索引 (SSOT - Single Source of Truth)
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
semantic_index:
  # --- 必填字段 ---
  purpose: "天道法则 — 规则、伦理、法律"     # 核心职能，一句话
  derived_from: "00-origin, 01-philosophy"   # 上游依赖

  # --- 选填字段：基础信息 ---
  description: >
    天道层是 SharedBrain 的规则体系。
    包含公理、元规则、世界观、伦理边界、架构标准等。
    属于强约束层，但可通过 RFC + @Prime 批准演化。

  # --- 选填字段：内容索引 ---
  entry_files:
    - "01-being/prime-axiom.md"     # 存在公理
    - "02-cognition/worldview.md"   # 世界观
    - "03-constraint/meta-rules.md"  # 元规则
    - "03-constraint/ethics-law.md"  # 伦理法律

  key_concepts:
    - "Prime Axiom"
    - "Meta Rules"
    - "Worldview"
    - "Ethics Boundary"

  child_dirs:
    - "01-being"
    - "02-cognition"
    - "03-constraint"
    - "04-dynamics"
    - "05-fabrication"
    - "06-mnemosyne"

  # --- 选填字段：管理信息 ---
  owner: "@Prime"                    # 负责人
  guardian: "@Board"                  # 监护人
  maturity: 100                      # 成熟度 0-100
  status: "ACTIVE"                   # 状态
  constraint_level: "SEALED"         # 约束级别

  # --- 选填字段：关系 ---
  evolves_to: "03-vision"            # 向下演进到
  related_rfcs:
    - "RFC-L0-Evolution"
    - "RFC-MetaRules"

  # --- 选填字段：运营 ---
  related_systems:
    - "governance/in_situ_governor.py"
    - "matrix/matrix_data.json"

  related_scripts:
    - "governance_check.py"
    - "link_check.py"
```

**自动生成的 INDEX.md**：
```markdown
# 02-heaven — 天道层

## OVERVIEW
天道层是 SharedBrain 的规则体系。包含公理、元规则、世界观、伦理边界、架构标准等。

## STRUCTURE
- 01-being/     (存在论)
- 02-cognition/  (认知论)
- 03-constraint/ (约束系统)
- 04-dynamics/   (动力系统)
- 05-fabrication/ (构建规则)
- 06-mnemosyne/  (记忆本体)

## KEY FILES
| 文件 | 用途 |
|:---|:---|
| 01-being/prime-axiom.md | 存在公理 |
| 02-cognition/worldview.md | 世界观 |
| 03-constraint/meta-rules.md | 元规则 |
| 03-constraint/ethics-law.md | 伦理法律 |

## WHERE TO LOOK
- Prime Axiom → 01-being/
- Meta Rules → 03-constraint/
- Worldview → 02-cognition/
```

**自动生成的 AGENTS.md**：
```markdown
# 🕸️ 02-heaven — 天道层

| 层级 | L0 |
| 成熟度 | 🟢 100% |
| 负责人 | @Prime |
| 约束级别 | SEALED |

**核心职能**: 天道法则 — 规则、伦理、法律

**关键入口**:
- [存在公理](../../../../02-heaven/01-being/prime-axiom.md)
- [元规则](../../../../02-heaven/03-constraint/meta-rules.md)
- [世界观](../../../../02-heaven/02-cognition/worldview.md)

**核心概念**: Prime Axiom, Meta Rules, Worldview, Ethics Boundary
```

### 2.4 脚本实现

| 脚本 | 功能 |
|:---|:---|
| `generate_index.py` | 从 layermap.yaml 生成 INDEX.md |
| `generate_agents.py` | 从 layermap.yaml 生成 AGENTS.md |
| `generate_readme.py` | 从 layermap.yaml 生成 README.md |
| `generate_all.py` | 一键生成所有衍生文件 |
| `validate_ssot.py` | 验证所有索引一致性 |

### 2.5 文件职责分离与保护

| 文件 | 性质 | 修改方式 | 用途 | 保护机制 |
|:---|:---|:---|:---|:---|
| **layermap.yaml** | 真实信源 | 手动/脚本 | 权限+语义+结构 | InSituGovernor (L4) |
| **INDEX.md** | 衍生视图 | 自动生成 | 详细导航 | Pre-commit Hook (Readonly) |
| **AGENTS.md** | 衍生视图 | 自动生成 | 快速概览 | Pre-commit Hook (Readonly) |
| **README.md** | 衍生视图 | 自动生成 | 人类入口 | Pre-commit Hook (Readonly) |

**回退协议 (Fallback Protocol)**:
1. 所有衍生文件 Header 必须包含：`<!-- AUTO-GENERATED: DO NOT EDIT -->`。
2. Pre-commit Hook 将拦截任何包含该标记的手动修改。
3. 若生成逻辑失败，系统必须保留最后一次有效的 Derived 文件并触发 `DEGRADED` 警报。

### 2.6 过渡期与软保护模式

**过渡期设计 (6个月)**：
- 期间允许手动+自动双轨制
- Pre-commit Hook 使用 `--soft-mode`：仅警告，不阻止
- 逐步将手动编辑迁移到 layermap.yaml

**软保护模式 (Soft Protection)**：
```python
# pre-commit hook 配置
SOFT_MODE = True  # 6个月后改为 False

def check_derived_file():
    if is_auto_generated(file):
        if SOFT_MODE:
            warn("此文件为自动生成，建议修改 layermap.yaml")
        else:
            block("此文件为自动生成，请修改 layermap.yaml")
```

**失败回退方案**：
1. 生成脚本失败时，保留上一版本
2. 触发告警到 HealthMonitor
3. 提供人工干预入口：`python scripts/repair_index.py --force`
4. 最大容错时间：24小时，超过则锁定修改

---

## 3. 实施计划 (Implementation Plan)

### 3.1 阶段划分

| 阶段 | 时间 | 内容 | 备注 |
|:---|:---:|:---|:---|
| Phase 1 | Day 1 | 扩展 layermap.yaml schema，增加 semantic_index | 定义字段规范 |
| Phase 2 | Day 2 | 开发生成脚本 (generate_all.py) | 脚本开发 |
| Phase 3 | Day 3 | 试点：00-origin, 02-heaven 填写 semantic_index + 生成验证 | 2个目录试点 |
| Phase 4 | Day 4-5 | 推广：剩余9个十柱目录填写 semantic_index | 可并行 |
| Phase 5 | Day 6-7 | CI 集成 + 验证脚本 + 迁移旧文件 | 收尾 |

### 3.2 交付物

1. **layermap.yaml schema 扩展** — 字段定义文档
2. **生成脚本**: `10-support/01-scripts/generate_derived_indexes.py`
3. **验证脚本**: `10-support/01-scripts/validate_ssot.py`
4. **迁移脚本**: `10-support/01-scripts/migrate_index_files.py` — 将现有INDEX.md/AGENTS.md内容迁移到layermap.yaml
5. **CI 集成**: pre-commit hook 自动生成

---

## 4. 验收标准 (Acceptance Criteria)

- [ ] layermap.yaml 扩展 semantic_index 字段
- [ ] 生成脚本可从 layermap.yaml 生成 INDEX.md/AGENTS.md
- [ ] 所有十柱目录的 layermap.yaml 填写 semantic_index
- [ ] 衍生文件 (INDEX.md/AGENTS.md) 不再手动编辑
- [ ] 验证脚本检测一致性
- [ ] 信息零冗余

---

## 5. 影响分析 (Impact Analysis)

### 5.1 正面影响

1. **消除冗余**：信息只定义一次
2. **易于维护**：改一处自动同步所有视图
3. **一致性保证**：永远不会有不同步的问题
4. **自动化友好**：AI 可直接读取 layermap.yaml

### 5.2 潜在风险

| 风险 | 缓解措施 |
|:---|:---|
| 现有 INDEX.md/AGENTS.md 需重建 | 提供迁移脚本，一次性替换 |
| 字段定义不完整 | 先从必填字段开始，逐步扩展 |
| 使用习惯改变 | 保持 layermap.yaml 在原位置 |

### 5.3 兼容性

- ✅ layermap.yaml 位置不变
- ⚠️ INDEX.md/AGENTS.md 变为自动生成，不再手动编辑
- ⚠️ 需迁移现有内容到 layermap.yaml

---

## 6. 与其他RFC的关系

| RFC | 名称 | 关系 |
|:---|:---|:---|
| **RFC-004** | 动态分治索引系统 | 上位需求：覆盖00-10全目录 |
| **RFC-005** | 本提案 (SSOT) | 下位实现：如何收敛信息 |

**协同说明**：
- RFC-004 解决"索引覆盖到哪些目录"
- RFC-005 解决"索引信息如何不冗余"
- **两者互补，同时实施**

---

## 7. 讨论 (Discussion)

### 7.1 开放问题

1. **衍生文件是否保留手动编辑权限？**
   - 建议：不保留，强制自动生成，避免回退

2. **是否需要保留 INDEX.md/AGENTS.md 两种格式？**
   - 建议：保留，INDEX 面向详细导航，AGENTS 面向快速概览

3. **现有内容如何迁移？**
   - 建议：提供一次性迁移脚本 `migrate_index_files.py`
   - 迁移脚本功能：
     - 读取现有 INDEX.md/AGENTS.md
     - 提取关键信息（purpose, description, entry_files 等）
     - 自动写入 layermap.yaml 的 semantic_index 字段
     - 备份原文件后替换为自动生成版本

4. **README.md 是否也需要收敛？**
   - 建议：是，README 从 layermap.yaml 生成

### 7.2 备选方案

1. **更激进**：完全删除 INDEX.md/AGENTS.md，只用 layermap.yaml
2. **更保守**：保留手动编辑，通过 CI 检测冲突

---

## 8. 审查记录 (Review Log)

| 日期 | 审查者 | 意见 | 状态 |
|:---|:---|:---|:---|
| 2026-02-17 | @Worker-Claude | 第一版起草 | DRAFT |
| 2026-02-17 | @Worker-Claude | 自审修订：明确 SOUL.md/METAX.md 定位 | REVIEW |
| 2026-02-17 | @Worker-Claude | 深度自审：添加RFC关系、完整schema示例、完善字段映射 | REVISION |
| 2026-02-17 | @Worker-Claude | 用户反馈：分析 layermap.yaml 缺失字段，新增14个字段 | REVIEW |
| 2026-02-17 | @Worker-Claude | 自审修订：修正示例一致性(02-heaven)、延长实施计划、添加迁移脚本说明 | REVISION |
| 2026-02-17 | @Worker-Claude | 双视角审议修订：添加6个月过渡期、软保护模式、失败回退方案 | REVIEW |

---

*本文档遵循 RFC Protocol v2.0 和 Document Standard v1.0*

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
