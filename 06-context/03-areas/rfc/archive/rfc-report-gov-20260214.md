---
Type: Research | Architecture | Operations | Incident
ID: RFC-REPORT
Status: CANCELLED
Version: '1.0'
Owner: '@Worker-Antigravity'
Pack: GOVERNANCE-v1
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



# RFC: Report Governance Framework (报告治理框架)


> **Status**: PROPOSAL
> **Date**: 2026-02-14
> **Author**: @Worker-Trae
> **Type**: Governance
> **Context**: `02-heaven/05-fabrication/architecture.md` (3RA)

## 1. 问题陈述 (Problem Statement)

随着 SharedBrain 项目的发展，`Report/` 目录下的文件数量急剧增加（目前 >50 个），存在以下混乱现象：
1.  **命名不统一**: 中英文混杂，日期格式不一致，缺乏语义化前缀。
2.  **分类缺失**: 所有文件堆积在根目录，难以快速检索。
3.  **格式随意**: 缺乏统一的 Frontmatter 和结构模版，解析困难。
4.  **生命周期不明**: 无法区分草稿、正式版和已归档报告。

这种熵增状态违反了 SharedBrain "极致有序" 的核心价值观，阻碍了知识的沉淀与复用。

## 2. 治理目标 (Objectives)

1.  **结构化**: 建立清晰的子目录分类体系。
2.  **标准化**: 强制执行统一的命名规范和元数据格式。
3.  **可读性**: 提升人工阅读和机器解析的效率。
4.  **可维护性**: 引入生命周期管理（Draft -> Active -> Archived）。

## 3. 提案内容 (Proposal)

### 3.1 目录结构重构 (Directory Structure)

我们将 `Report/` 根目录下的文件迁移至以下分类子目录：

```text
Report/
├── _contract.md          # 目录契约 (定义本目录规则)
├── Research/             # [R] 调研报告 (新技术、竞品、理论研究)
├── Architecture/         # [A] 架构分析 (系统设计、决策权衡、深度回顾)
├── Operations/           # [O] 运营报告 (周报、Sprint计划、复盘、治理审计)
├── Incidents/            # [I] 事故复盘 (Bug分析、断链修复记录)
└── Archive/              # [X] 归档区 (过时或废弃的报告)
```

### 3.2 命名规范 (Naming Convention)

所有报告必须遵循以下命名格式：

`{YYYYMMDD}_{Type}_{Slug}.md`

*   **YYYYMMDD**: ISO 8601 日期 (e.g., `20260214`)
*   **Type**: 单字母类型代码 (可选，或包含在 Slug 中，建议作为元数据)
    *   实际上，建议文件名保持语义化，类型通过目录区分。
    *   **修订**: 为了文件名的独立自解释性，建议保留类型前缀。
    *   `RES`: Research
    *   `ARC`: Architecture
    *   `OPS`: Operations
    *   `INC`: Incidents
*   **Slug**: 英文/拼音简述，使用下划线 `_` 分隔，**禁止中文文件名** (为了跨平台和 CLI 友好)。

**示例**:
*   `20260214_RES_Ralph_Loop.md` (原: `20260214_Research_Ralph_Loop.md`)
*   `20260214_ARC_Hive_Scheduling.md` (原: `20260214_DeepAnalysis_Ralph_Scheduling.md`)
*   `20260213_OPS_Phase1_Week1_Retro.md`

### 3.3 内容模版 (Templates)

所有报告必须包含标准 YAML Frontmatter (或 Markdown 表格形式的元数据块)：

```markdown
# {Title}

> **Date**: 2026-02-14
> **Type**: Research | Architecture | Operations | Incident
> **Status**: DRAFT | FINAL | ARCHIVED
> **Author**: @Worker-Name
> **Tags**: #tag1 #tag2

## 1. Summary
...
```

### 3.4 迁移计划 (Migration Plan)

1.  **Create**: 创建上述子目录。
2.  **Move**: 编写脚本或手动将现有文件移动到对应目录。
3.  **Rename**: 将中文文件名批量重命名为英文 Slug。
4.  **Verify**: 确保所有链接（尤其是 RFC 引用）不失效（或建立重定向）。

## 4. 治理行动 (Governance Action)

请求批准立即执行以下操作：
1.  创建 `Report/{Research,Architecture,Operations,Incidents,Archive}`。
2.  执行批量重命名和移动。
3.  更新 `Report/README.md` 为 `Report/_contract.md`。

## 5. 审阅请求 (Review Request)