---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 04-governance/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L2
Constraint: REQUIRED
---

---

## 0. 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---

# 📄 文档标准 (Document Standard)

**Status**: ACTIVE
**Version**: 1.2
**Created**: 2026-02-12
**Last Updated**: 2026-02-13
**Authority**: L2 宪法层治理标准
**Enforced by**: @GM Patrol (一致性校验)
**Maintained by**: @Keeper (版本记录) → Pre-Genesis: @Worker-Kiro

---

## 0. 定义 (Definition) — 设计哲学

SharedBrain 的文件系统是系统的"共享记忆"。文档命名和格式的一致性直接影响：

- 可发现性 — Agent 能否快速找到需要的文件
- 可解析性 — 自动化工具能否正确处理文件
- 可追溯性 — 能否追踪文档的来源、版本和负责人
- 可维护性 — 新 Agent 能否理解文档结构

> 本标准与 Soul Interface v1.0 互补：Soul Interface 定义角色接口，本标准定义文档接口。

---

## 1. 规范 (Specification) — 文件命名规范 (File Naming Convention)

### 1.1 通用规则

| 规则     | 说明                                         | 示例                                         |
| :------- | :------------------------------------------- | :------------------------------------------- |
| 语言     | 文件名使用英文（内容可中英双语）             | ✅ `Deep_Review.md` ❌ `深度分析.md`         |
| 分隔符   | 使用下划线 `_` 连接词组                      | ✅ `Sprint_Plan.md` ❌ `Sprint-Plan.md`      |
| 大小写   | PascalCase 或 UPPER_CASE 用于关键词          | ✅ `RFC_Architecture.md` ✅ `global-todo.md` |
| 日期格式 | `YYYYMMDD`，放在文件名末尾（带日期的文件）   | ✅ `RFC_Vision_20260211.md`                  |
| 版本号   | `v{N}` 或 `v{N.N}`，放在主题词之后、日期之前 | ✅ `RFC_Architecture_v2_20260211.md`         |
| 扩展名   | 统一使用 `.md`                               | —                                            |
| 长度     | 文件名不超过 60 字符（不含扩展名）           | —                                            |

### 1.2 按文档类型的命名模式

| 文档类型       | 命名模式                             | 示例                                       |
| :------------- | :----------------------------------- | :----------------------------------------- |
| RFC            | `RFC_{主题}[_v{版本}]_{YYYYMMDD}.md` | `RFC_Architecture_v2_Genesis_20260211.md`  |
| 报告           | `{YYYYMMDD}_{主题}_{类型}.md`        | `20260212_Standards_Framework_Analysis.md` |
| 标准           | `{主题}.md` (无日期，版本化管理)     | `SoulInterface.md`, `DocumentStandard.md`  |
| Worker PROFILE | `@Worker-{Name}.md`                  | `@Worker-Kiro.md`, `@Worker-Generic.md`    |
| 角色 PROFILE   | `PROFILE.md` (在角色目录下)          | `Roles/GM/PROFILE.md`                      |
| 会议纪要       | `Board_Meeting_{YYYYMMDD}.md`        | `Board_Meeting_20260211.md`                |
| 公告           | `{主题}_{YYYYMMDD}.md`               | `AgentGovernance_Enactment_20260211.md`    |
| 反馈文件       | `{TaskID}_{AgentID}_{Type}.md`       | `0-A-4_Worker-Kiro_DELIVERY.md`            |

---

## 2. Markdown 格式规范 (Markdown Formatting)

### 2.1 Frontmatter (元数据头)

所有标准、RFC、报告文件必须包含 YAML 风格的元数据头（不带 `---` 包裹，直接作为第一块内容，或者放在一级标题下方）：

```markdown
# 标题

**Status**: ACTIVE | DRAFT | DEPRECATED
**Version**: 1.0
**Created**: YYYY-MM-DD
**Authority**: 授权来源
**Enforced by**: 谁来执行
**Maintained by**: 谁来维护
```

### 2.2 标题层级

- H1 (`#`): 文件标题，全文唯一。
- H2 (`##`): 主要章节 (0. Definition, 1. Specification, ...)。
- H3 (`###`): 子章节。
- 尽量避免 H4 及更深层级，保持扁平。

### 2.3 引用与链接

- 使用相对路径链接，格式：`[链接文本](./path/to/file.md)`
- 引用其他标准时，使用 `Standard Name §Section` 格式 (如 `SoulInterface §3.1`)。

---

## 3. 运营保障 (GovernanceOps)

> 依据 `Standards/GovernanceOps.md` §1 运营保障清单

| #   | 维度     | 声明                                  |
| :-- | :------- | :------------------------------------ |
| O-1 | 执行者   | @GM Patrol                            |
| O-2 | 监督者   | @Keeper                               |
| O-3 | 触发条件 | 文件创建/提交时                       |
| O-4 | 违规后果 | V-1 提醒 -> V-2 拒绝合入              |
| O-5 | 资源需求 | 自动化脚本检查                        |
| O-6 | 权限需求 | 文件名扫描                            |
| O-7 | 过渡方案 | Pre-Genesis: 依靠 governance_check.py |
