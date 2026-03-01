---
Type: RFC
ID: RFC-MARKDOWN
Status: ACTIVE
Strategy: Sovereignty
Pack: GOVERNANCE-v1
Version: 2.0
Owner: '@Worker-Antigravity'
Authority: 06-context/30-areas/rfc/active/rfc-protocol.md
Created: '2026-02-20'
Updated: '2026-02-20'
Layer: L3
---

## 0. 形式化摘要 ≝

```
Rfc markdown_frontmatter_autofix ≝ { 
  target: "All markdown files",
  exclude: ["02-heaven/", ".git/", "node_modules/"],
  action: "Inject/Repair YAML frontmatter",
  constraint: "Idempotent, Git-isolated"
}
```

> Meta-Mechanism Reference: 06-context/30-areas/rfc/active/rfc-discussion-to-protocol-mechanism-20260216.md

# RFC: [Governance] Markdown Frontmatter Auto-Fixer
> **ID**: RFC-20260220-GOV
> **Type**: Standard
> **Status**: DRAFT
> **Author**: @Worker-Antigravity
> **Reviewer**: Momus/Council
> **Priority**: P1
> **Layer**: L2

---

## 1. 提案 (Proposal)

### 1.1 问题陈述
运行 `./brain check` 显示系统存在严重的文档合规性技术债。在扫描的 975 个 Markdown 文件中，发现了 332 个违规项，其中绝大多数（152项）集中在 `frontmatter` 格式不规范（如缺少 Type, Status, Version, Owner, Layer 等必填字段）。这违反了 `04-governance` 中定义的文档标准。

### 1.2 目标
1. 开发一个自动化的 Python 脚本 `10-support/01-scripts/fix_frontmatter.py`，批量扫描并修复项目中所有 Markdown 文件的 frontmatter。
2. 确保修复后的文件能 100% 通过 `./brain check` 的 frontmatter 校验。
3. 确保脚本具有幂等性（Idempotency），且绝对不触碰 SEALED 目录。

---

## 2. 背景与 Protocol-T 分析 (Background & Protocol-T)

### 2.1 背景
SharedBrain 是一个“宪法化数字生命系统”，高度依赖结构化的元数据来进行治理和自动化处理。Frontmatter 的缺失会导致系统在解析文档层级、所有权和状态时发生错误。

### 2.2 Protocol-T (十柱覆盖协议) 分析
- **00-Origin (Genesis)**: 强化了系统的自我认知，确保每个文件都有明确的身份标识。
- **01-Philosophy**: 符合系统追求秩序和结构化的哲学。
- **02-Heaven (Laws)**: **严格遵守**，脚本将硬编码排除 `02-heaven/` 目录，确保宪法层不可变。
- **03-Vision**: 消除技术债，为后续的自动化演进铺平道路。
- **04-Governance**: 直接落实 `document-standard.md` 的要求。
- **05-Actors**: 明确文件的 Owner，增强责任归属。
- **06-Context**: 规范化上下文元数据，提升检索准确率。
- **07-Memory**: 结构化的 frontmatter 有助于向量数据库更好地理解文档元信息。
- **08-Infrastructure**: 修复了 `./brain check` 基础设施的报错噪音。
- **09-Output**: 提升了最终输出文档的质量和一致性。

---

## 3. 解决方案 (Solution)

编写一个独立的 Python 脚本 `10-support/01-scripts/fix_frontmatter.py`。

### 3.1 核心逻辑与排除规则
- **排除目录 (SEALED Protection)**: `02-heaven/`, `.git/`, `node_modules/`, `__pycache__/`, `venv/`。
- **幂等性 (Idempotency)**: 如果文件已经包含完全合规的 frontmatter，脚本将不进行任何修改（跳过写入操作）。

### 3.2 默认推断算法 (Inference Mapping Table)
脚本将根据文件所在的目录前缀，推断缺失的必填字段：

| 目录前缀 | 默认 Type | 默认 Layer | 默认 Owner | 默认 Status |
| :--- | :--- | :--- | :--- | :--- |
| `00-origin/` | Identity | L-2 | @Prime | ACTIVE |
| `01-philosophy/` | Philosophy | L-1 | @Prime | ACTIVE |
| `02-heaven/` | **SKIP** | **SKIP** | **SKIP** | **SKIP** |
| `03-vision/` | Vision | L1 | @Prime | ACTIVE |
| `04-governance/` | Standard | L2 | @Prime | ACTIVE |
| `05-actors/` | Profile | L3 | @Prime | ACTIVE |
| `06-context/` | Context | L3 | @Worker | ACTIVE |
| `07-memory/` | Memory | L4 | @Worker | ACTIVE |
| `08-infrastructure/`| System | L4 | @Worker | ACTIVE |
| `09-output/` | Report | L4 | @Worker | ACTIVE |
| `10-support/` | Support | L4 | @Worker | ACTIVE |

*注：Version 默认设为 `1.0`，Created 默认设为当前日期（如果缺失）。*

---

## 4. 影响分析与回滚策略 (Impact & Rollback)

### 4.1 潜在风险
- 批量修改可能意外破坏某些特殊格式的文档（如包含代码块的 Markdown）。
- 错误地修改了受保护的文件。

### 4.2 缓解与回滚策略 (Mitigation & Rollback)
1. **Git 分支隔离**: 所有修改必须在一个独立的分支（如 `fix/frontmatter-debt`）上进行。
2. **Dry-run 模式**: 脚本默认支持 `--dry-run` 参数，只打印将要修改的文件和内容，不执行实际写入。
3. **Post-write Validation**: 写入后，立即运行 `./brain check` 验证是否引入了新的格式错误。
4. **回滚**: 如果验证失败，直接 `git reset --hard` 放弃该分支的修改。

---

## 5. 实施计划 (Implementation Plan)

| 阶段 | 预估工时 | 内容 | 负责人 |
|:---|:---:|:---|:---|
| Phase 1: Scripting | 1h | 编写 `fix_frontmatter.py` 并实现 Dry-run 和推断逻辑 | @Worker-Antigravity |
| Phase 2: Testing | 0.5h | 在新分支上运行 Dry-run，人工抽查 10 个文件的 diff | @Worker-Antigravity |
| Phase 3: Execution | 0.5h | 执行实际写入，运行 `./brain check`，提交 PR/Commit | @Worker-Antigravity |

---

## 6. 验收标准 (Acceptance Criteria)

- [ ] **SEALED 保护**: 明确验证 `02-heaven/` 下的任何文件均未被修改。
- [ ] **幂等性**: 连续运行两次脚本，第二次运行的 modified count 必须为 0。
- [ ] **合规性**: 运行 `./brain check` 后，frontmatter 相关的 Error 和 Warning 降至 0（针对被处理的文件）。
- [ ] **Git 隔离**: 所有更改都在独立的 Git commit/branch 中完成，可一键回滚。

---

## 7. 审查记录 (Review Log)

| 日期 | 审查者 | 意见 | 状态 |
|:---|:---|:---|:---|
| 2026-02-20 | @Worker-Antigravity | 初始修订版本，已解决 Momus 提出的所有 Critical 和 Major 问题 | DRAFT |

---

*本文档遵循 RFC Protocol v2.0 和 Document Standard v1.0*

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
