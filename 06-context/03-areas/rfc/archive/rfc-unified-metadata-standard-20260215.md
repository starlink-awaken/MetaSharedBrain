---
Type: Knowledge
Status: SUPERSEDED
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



# RFC: 统一元数据治理标准 (Unified Metadata Governance Standard)


---

## 0. 摘要 (Abstract)

本提案旨在解决 SharedBrain 现有 460+ 文档中 75% (346/460) 缺失核心元数据的问题。
提案重新定义了**元数据 (Metadata)** 的系统地位：它不是文档的"装饰"，而是神经系统传递信息的**包头 (Packet Header)**。
本提案将确立一套**既治标（批量修复）又治本（自动化门禁）**的治理体系，确保系统一致性。

---

## 1. 问题陈述 (Problem Statement)

### 1.1 现状诊断
通过 `governance_check.py` 扫描发现：
1.  **元数据缺失**: 大量文件缺少 `Owner`, `Authority`, `Version`, `Status`。
2.  **约束不可见**: L1 Philosophy 定义的 6 级约束 (MANDATORY...FORBIDDEN) 仅停留在哲学层，未贯穿到执行层文档。
3.  **解析困难**: 由于格式不统一，自动化工具无法构建准确的 "Issue Graph" 或 "Knowledge Graph"。
4.  **责任模糊**: 只有作者，没有明确的 **Owner (维护者)** 和 **Authority (授权依据)**，导致文档腐烂后无人问津。

### 1.2 根本原因
*   **标准滞后**: 早期文档创建时缺乏统一标准。
*   **工具缺失**: 缺乏自动化的生成模板和强制校验工具。
*   **认知断层**: 约束层级被视为"哲学概念"而非"工程属性"。

---

## 2. 治理目标 (Objectives)

1.  **标准化 (Standardization)**: 确立全域唯一的元数据 schema。
2.  **显性化 (Visibility)**: 将约束层级 (`Constraint Level`) 提升为核心元数据字段。
3.  **自动化 (Automation)**: 实现元数据的自动注入、校验和更新。
4.  **责任制 (Accountability)**: 每个文件必须有且仅有一个 Owner 和明确的 Authority。

---

## 3. 标准定义 (The Standard)

### 3.1 通用元数据区块 (Universal Metadata Block)

所有 L0-L4 的**正式文档**（日志/临时文件除外）必须在文件顶部包含以下 Frontmatter (YAML 风格)：

```markdown
---
Status: [ACTIVE | DRAFT | ARCHIVED | DEPRECATED]
Version: [Major].[Minor] (e.g., 1.0)
Created: [YYYY-MM-DD]
Updated: [YYYY-MM-DD] (可选，系统自动维护)
Author: [Creator Name] (可选，用于溯源)
Owner: [Current Maintainer] (必填，负责更新的人/角色)
Authority: [Source of Truth] (必填，如 L0-FileRule, RFC-xxx)
Layer: [L0-L4]
Constraint: [MANDATORY | STRICT | REQUIRED | FLEXIBLE | OPTIONAL | FORBIDDEN]
---
```

### 3.2 字段详解

| 字段 | 说明 | 验证规则 |
|:---|:---|:---|
| **Status** | 文档生命周期状态 | 必须在枚举列表中 |
| **Owner** | **谁负责维护这个文件？** | 必须是有效的 @Worker 或 @Role |
| **Authority** | **谁授权了这个文件？** | 必须指向 L0/L1 标准、RFC 或通过审批的 Proposal |
| **Constraint** | **不仅是哲学，更是执行力度** | 必须符合 L1 速查表定义的 6 级 |

### 3.3 约束层级落地 (Constraint Implementation)

将 L1 `_constitution.md` 中的定义工程化：

*   **🔴 MANDATORY**: CI/CD 如果检测到违规直接报错 (Blocker)。
*   **🟠 STRICT**: 需要 Owner 显式批准才能豁免。
*   **⚠️ REQUIRED**: 默认执行，Bot 会在 PR 中提示。
*   **🟢 FLEXIBLE**: 仅作建议，不触发警告。

---

## 4. 实施方案 (Implementation Plan)

### 4.1 治标：批量修复 (Operation Fix-It)

开发 `metadata_fixer.py` 脚本，执行一次性清洗：

1.  **推断模式**:
    *   `Layer`: 根据目录路径自动填充 (e.g., `01-philosophy` -> `L1`).
    *   `Owner`: 默认为 `@Worker-Antigravity` (当前维护者) 或目录下的 `_contract.md` 定义者。
    *   `Authority`: 默认指向该 Layer 的 Index 文件。
    *   `Constraint`:
        *   L0/L1 核心文件 -> `MANDATORY` / `STRICT`.
        *   L2 架构文件 -> `STRICT`.
        *   L3/L4 执行文件 -> `REQUIRED`.
2.  **人工确认**: 生成变更预览，由用户确认后写入。

### 4.2 治本：自动化防御 (Automated Defense)

1.  **模板升级**: 更新 `10-support/03-templates` 下的所有模板，预置标准元数据块。
2.  **Git Hook / CI Check**:
    *   升级 `governance_check.py`，阻止没有元数据的文件提交（或在提交时报警）。
    *   新增 `Validation` 步骤：在 Worker 完成任务前，必须运行检查脚本。
3.  **生命周期管理**:
    *   Bot 定期扫描 `Status: DRAFT` 超过 7 天的文件，提醒 Owner 更新或归档。

---

## 5. 预期结果 (Expected Outcome)

1.  **数据质量**: 系统元数据覆盖率从 25% 提升至 100%。
2.  **可维护性**: 任意文件打开即可知"谁负责"、"依据什么"、"有多重要"。
3.  **机器可读**: 为未来的 Knowledge Graph 能够自动解析文件关系打下基础。

---

## 6. 决策请求 (Decision Request)

是否批准执行以下操作：
1.  **正式发布** 此 RFC 为 L2 治理标准。
2.  **开发并运行** `metadata_fixer.py` 对 346 个文件进行批量修复（使用推断策略）。
3.  **强制** 后续所有新建文件必须符合此标准。

---

*Proposed by @Worker-Antigravity*