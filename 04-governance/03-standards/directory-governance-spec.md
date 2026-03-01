---
Type: Knowledge
Status: ACTIVE
Version: 1.0
Owner: '@Prime'
Created: 2026-02-18
Layer: L2
Authority: 04-governance/INDEX.md
---


## 0. 形式化摘要 ≝

```
Directory governance spec ≝ { ... }
```



# Specification: SharedBrain Directory Governance & Remediation

---
Status: ACTIVE
Version: 1.0
Owner: @Worker-Antigravity
Created: 2026-02-16
Layer: L2 (Governance)
---

## 1. 核心原则 (Core Principles)

1.  **SSOT (Single Source of Truth)**: 根目录的 `AGENTS.md` 是全系统资产的唯一真相来源。各支柱目录下的 `AGENTS.md` 和 `INDEX.md` 除非具备特定子系统索引功能，否则应予清理。
2.  **Kebab-case**: 所有文件名必须全小写，使用中划线 `-` 分隔。严禁使用下划线 `_` 或空格。
3.  **Semantic Placement**: 文件必须根据其语义属性存放在正确的支柱中。
    -   **RFCs**: `06-context/30-areas/rfc/`
    -   **Protocols**: `04-governance/02-protocols/`
    -   **Standards**: `04-governance/03-standards/`
    -   **Knowledge**: `07-memory/05-knowledge/`
4.  **Metadata Compliance**: 所有 Markdown 文件必须包含标准的 Frontmatter。

## 2. 治理动作定义 (Governance Actions)

| 动作 | 描述 | 适用场景 |
| :--- | :--- | :--- |
| **MIGRATE** | 跨支柱迁移文件。 | RFC 文件误存于治理层。 |
| **RENAME** | 修正文件名以符合 kebab-case。 | `protocol_a.md` -> `protocol-a.md` |
| **CONSOLIDATE** | 整合多个碎片文件。 | 愿景/使命陈述分布在多个文件中。 |
| **ARCHIVE** | 移至 `02-archive` 或 `archive/` 目录。 | 过时、重复或已废弃的资产。 |
| **PURGE** | 物理删除。 | `.DS_Store`、临时备份、空目录。 |

## 3. 各支柱治理规格 (Pillar-Specific Specs)

### 03-vision (愿景层)
-   整合 `vision-statement.md`, `mission-statement.md`, `strategic-direction.md` 为统一的愿景规格。
-   清理 `AGENTS.md` 和 `INDEX.md`。

### 04-governance (治理层)
-   将 `03-protocols/` 中所有以 `rfc-` 开头的文件迁移至 `06-context/30-areas/rfc/active/`。
-   重命名 `protocol-a.md`, `protocol-b.md` 等为描述性名称。
-   统一 `c-hive.md` 和 `c--hive.md`。

### 05-actors (角色层)
-   规范化 Worker Profile 命名：`@worker-name.md`。
-   清理 `02-executives/` 下的 `.gitkeep`。

### 06-context (上下文层)
-   深度清理 `01-rfc/active/`。
-   将已完成的 RFC 移至 `archive/completed/`。
-   移除所有 `.DS_Store`。

### 07-memory (记忆层)
-   将 `02-knowledge/` 根目录下的散乱文件按主题（World, Coding, Governance）归类。

### 10-support (支持层)
-   将 `01-scripts/` 下的下划线命名脚本统一为 kebab-case。
-   清理 `__pycache__` 和备份文件。
---

## Forbidden Patterns (machine-checked at pre-commit)

### ❌ Never create files at root:
- No `.md` files at repo root (except SOUL.md, AGENTS.md, README.md, CHANGELOG.md, LICENSE)
- No `.py` files at repo root (except conftest.py, fix_*.py scripts)
- No `.db` files at repo root (except HIVE_CORE.db)

### ❌ Never create files/dirs inside 07-memory/ with numbers > 16

### ❌ Never create dirs in 09-output/ root (must go in 01-reports/, 02-archive/, etc.)

### ❌ Never create test files outside tests/ (except unit tests co-located with their module, must be in module/tests/)

### ❌ Never use underscore in directory names (use kebab-case)

### ❌ Never create summary/report/session dirs at pillar roots
