---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 02-heaven/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L0
Constraint: SEALED
---

# 文件治理规则 (File Rule) — L0 天道层

---
Status: ACTIVE (🔴 SEALED)
Version: 2.0 (Ten-Pillar Compliant)
Created: 2026-02-14
Updated: 2026-02-15
Author: @Worker-Antigravity
Owner: @Prime
Authority: L-1 Philosophy Constitution v3.0
Layer: L0 天道层 (Axiom Layer)
Constraint: 🔴 MANDATORY
---

## 0. 形式化摘要 ≝

```
FileRule : Rule ⊂ Constraint
内涵  ≝ {NamingAxiom, StructureAxiom, LayeringConsistency, Lifecycle}
外延  ≝ {f | f ∈ Artifact ∧ resides_in_TenPillar(f)}
公理  ≝
    (R1) ∀f ∈ System: name(f) ∈ kebab-case ∧ matches(f.path, Pillar_Index)
    (R2) ∀f ∈ {Ring-1..Ring1}: hasStructure(f, {Layer0, Layer1, Layer2})
    (R3) ∀f ∈ System: hasMetadata(f, REQUIRED_KEYS)
    (R4) □(Naming_Violation → IO_Blocker)
前置  ⊣ {L-1: Philosophy Constitution §2.5}
衍化  ⊢ {L2: DocumentStandard, L2: CreationProtocol}
映射  ⊢ MOF::M1 (Axiomatic Format)
```

## 1. 命名公理 (Naming Axioms) ⛔

```yaml rule
id: R1
name: Naming Convention
level: ERROR
scope: "**/*"
ignore: 
  - "README.md"
  - "LICENSE"
  - "Makefile"
  - "CLAUDE.md"
  - "AGENTS.md"
  - "SOUL.md"
  - "METAX.md"
  - "INDEX.md"
  - "-index.md"
  - "*.py"
  - "*.plist"
  - ".spec-workflow/**/*"
constraint:
  type: regex
  pattern: "^[@a-z0-9-]+$"
message: "Files must be kebab-case (lowercase, numbers, hyphens, @ for roles)."
```

### 1.1 核心风格 (Kebab-Case)
文件名必须全小写，使用短横线 `-` 分隔。严禁使用空格、下画线（Index 除外）或中文字符。允许使用 `@` 前缀标识角色文件。

### 1.2 语义双横线 (Semantic Double-Hyphen)
用于标识动态实例（L3/L4）。
*   `rfc--[slug]--[date].md`
*   `report--[slug]--[date].md`
*   `feedback--[agent]--[task]--[date].md`

## 2. 结构公理 (Structure Axioms) 🔴

```yaml rule
id: R2
name: Triple-Layer Loading
level: WARNING
scope: "**/*.md"
ignore:
  - ".spec-workflow/**/*"
constraint:
  type: content_regex
  pattern: "## 0. 形式化摘要 ≝"
message: "Formal documents must include a 'Formal Summary' section."
```

强制执行 **三层加载协议 (Triple-Layer Loading Protocol)**：
1.  **Layer 0**: 形式化摘要（必须包含符号 `≝ ∀ ∃ □ ◇`）。
2.  **Layer 1**: 形式化接口（必须定义 `⊣ ⊢ ⊕ ⟲`）。
3.  **Layer 2**: 自然语言说明（人类可读描述）。

## 3. 层级一致性公理 (Hierarchical Consistency) ⛔

```yaml rule
id: R3
name: Hierarchy Check
level: ERROR
scope: "**/*"
ignore:
  - ".spec-workflow/**/*"
  - ".crush/**/*"
  - ".pytest_cache/**/*"
  - ".ruff_cache/**/*"
  - ".claude/**/*"
  - ".obsidian/**/*"
  - ".venv/**/*"
  - ".serena/**/*"
  - ".sisyphus/**/*"
  - ".agent/**/*"
  - ".brain/**/*"
  - ".agent/**/*"
  - ".brain/**/*"
  - ".vscode/**/*"
  - ".idea/**/*"
  - "tests/**/*"
  - "mkdocs/**/*"
  - "10-support/01-scripts/_brain/**/*"
  - "09-output/**/*"
  - "06-context/30-areas/rfc/sealed/**/*"
  - "07-memory/01-dialectic/**/*"
  - "07-memory/11-backups/**/*"
  - ".agent/**/*"
  - ".brain/**/*"
  - ".vscode/**/*"
  - ".idea/**/*"
  - "tests/**/*"
  - "mkdocs/**/*"
  - "10-support/01-scripts/_brain/**/*"
  - "09-output/**/*"
  - "06-context/30-areas/rfc/sealed/**/*"
  - "07-memory/01-dialectic/**/*"
  - "07-memory/11-backups/**/*"
  - "node_modules/**/*"
  - "**/__pycache__/**/*"
  - "08-infrastructure/**/*.py"
  - "08-infrastructure/**/*.json"
  - "08-infrastructure/**/*.yaml"
  - "08-infrastructure/**/*.sh"
  - "08-infrastructure/**/*.plist"
  - "08-infrastructure/**/*.mmd"
  - "08-infrastructure/**/*.txt"
constraint:
  type: custom
  function: check_hierarchy
message: "File must reside in a valid Ten-Pillar directory."
```

文件目录编号必须与逻辑层级严格对齐：

| Pillar | 逻辑层级 | 环 (Ring) | 职能定义 |
|:---|:---|:---:|:---|
| **01** | **L-1 Philosophy** | Ring -1 | 元元理论、维度定义 |
| **00, 02** | **L0 Axiom/Heaven** | Ring 0 | 出身公理、元规则 |
| **03** | **L1 Vision** | Ring 0 | 愿景、使命、北极星 |
| **04** | **L2 Governance** | Ring 1 | 治理标准、协议、宪章 |
| **05** | **L3 Actors** | Ring 1 | 角色接口 (Soul Interface)、任务 |
| **06** | **L3 Context** | Ring 2 | RFC 实例、Session 记录 |
| **07, 08** | **L4 Infra/Memory** | Ring 2 | 记忆持久化、Hive 基建 |
| **09, 10** | **L4 Output/Support**| Ring 3 | 工具脚本、模板、归档产出 |

## 4. 元数据强制性 (Metadata Enforcement) 🔴

```yaml rule
id: R4
name: Metadata Check
level: ERROR
scope: "**/*.md"
ignore:
  - "README.md"
  - "LICENSE"
  - "CLAUDE.md"
  - "AGENTS.md"
  - "SOUL.md"
  - "METAX.md"
  - ".spec-workflow/**/*"
constraint:
  type: frontmatter
  required: ["Type", "Status", "Owner"]
message: "Markdown files must have valid YAML frontmatter with Type, Status, and Owner."
```

所有正式文档必须包含完整的 YAML Frontmatter，且 `Owner` 必须指向有效角色。缺失元数据的文件将触发 `governance_check.py` 的 P0 级严重警报。

---
*Verified by: @Worker-Antigravity*
*Deducted from: L-1 Philosophy §2.5*
