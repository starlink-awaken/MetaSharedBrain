---
Type: RFC
ID: RFC-ARCHITECTURE
Status: ACTIVE
Strategy: Cross-cutting
Pack: SIGMA-v04
Version: 1.0.0
Owner: '@Prime'
Authority: 04-governance/01-constitution/
Created: '2026-02-22'
Updated: '2026-02-23'
Layer: L3
Constraint: REQUIRED
Source-Audit: 09-output/01-reports/architecture-audit-20260222.md
---

# RFC-AC-001: 架构标准化与命名规范治理方案 (Architecture Standardization)

## 1. 背景与动机 (Context)

2026-02-22 的架构审计（`09-output/01-reports/architecture-audit-20260222.md`）发现了12项不合规问题，涵盖：

- **PascalCase 目录名**：违反全局 kebab-case 命名约定（如 `05-actors/06-hci/`、`07-memory/13-log/`）。
- **编号断层**：`04-governance/` 子目录缺少 `05-*` 条目，导致序号不连续。
- **重复资产**：`09-output/04-visuals/` 与 `09-output/04-visuals/` 并存，造成 SSOT 裂变。
- **根目录散落文件**：`03-vision/` 根层有未归类文件，破坏分层原则。
- **超大目录**：`07-memory/09-audit/` 含约 5,900 条目，缺少年月分区。
- **一次性垃圾文件**：`.tmp` 文件、`.venv_ppt/` 虚拟环境目录残留于版本库。
- **测试规范不统一**：`tests/Plans/` 应为 `tests/plans/`；测试文件命名混乱。
- **README 不一致**：部分支柱有 `README.md`，部分没有，标准未落地。
- **孤立文件命名错误**：`09-output/audit_graph.json` 使用下划线而非连字符。

逐项修复风险高，容易遗漏关联影响。本 RFC 提出**系统化、分阶段**的治理方案，确保每项变更有据可查、风险可控。

---

## 2. 标准化规则 (Standardization Rules)

本 RFC 执行后，以下规则具有**强制约束力**。任何新文件、目录、脚本的创建都必须遵守。

### 2.1 目录与文件命名

| 类型 | 规则 | 示例 |
| :--- | :--- | :--- |
| **支柱根目录** | `NN-kebab-case/`，两位数字前缀 | `04-governance/`, `08-infrastructure/` |
| **支柱子目录** | `NN-kebab-case/`，两位数字前缀 | `04-governance/01-constitution/` |
| **普通目录** | `kebab-case`，无空格，全小写 | `active/`, `archive/`, `scripts/` |
| **Markdown 文件** | `kebab-case.md` | `rfc-architecture-standardization-20260222.md` |
| **Python 文件** | `snake_case.py` | `event_log.py`, `task_scanner.py` |
| **JSON/YAML 配置** | `kebab-case.json/yaml` | `audit-graph.json`, `system-config.yaml` |

### 2.2 类与符号命名

| 类型 | 规则 | 示例 |
| :--- | :--- | :--- |
| **Python 类** | `PascalCase` | `EventLogManager`, `SystemHealthManager` |
| **Python 函数/变量** | `snake_case` | `get_config()`, `event_log` |
| **常量** | `UPPER_SNAKE_CASE` | `MAX_RETRY`, `DEFAULT_TIMEOUT` |

### 2.3 RFC 文件命名格式

```
rfc--{slug}--{YYYYMMDD}.md
```

- `slug` 必须为 `kebab-case`，描述核心议题。
- 日期格式 `YYYYMMDD`。
- 双连字符 `--` 作为段落分隔符。

### 2.4 禁止事项

- **严禁** PascalCase 或 camelCase 的目录名。
- **严禁** 带有数字前缀但无对应条目的编号跳跃（如直接从 `04-*` 跳到 `06-*`）。
- **严禁** `.tmp`、`.venv*/`、`node_modules/` 等临时/运行时目录进入版本库。
- **严禁** 同一逻辑资产存在两个物理副本（违反 SSOT 原则）。

---

## 3. 实施计划 (Implementation Plan)

### Phase 1: P1 — 结构性修正（Structural Corrections）

> 优先级最高。这些问题直接破坏系统一致性，应在 Phase 2 之前完成。

#### AC-01: 重命名 PascalCase 目录

| 当前路径 | 目标路径 | 说明 |
| :--- | :--- | :--- |
| `05-actors/06-hci/` | `05-actors/06-hci/` | PascalCase → kebab-case + 编号 |
| `07-memory/13-log/` | `07-memory/13-log/` | PascalCase → kebab-case + 编号 |
| `07-memory/14-trials/` | `07-memory/14-trials/` | PascalCase → kebab-case + 编号 |
| `08-infrastructure/05-archive/` | `08-infrastructure/05-archive/` | PascalCase → kebab-case + 编号 |
| `08-infrastructure/06-messages/` | `08-infrastructure/06-messages/` | PascalCase → kebab-case + 编号 |

**注意事项**：执行前须全局搜索这些路径的引用，更新所有 Markdown 内链、Python `import` 和脚本路径。

#### AC-02: 修复 `04-governance` 编号断层

`04-governance/` 当前子目录序列中缺失 `05-*` 条目，导致从 `04-*` 直接跳到 `06-hive-org`（如果存在）。

**方案**：
- 选项 A：将 `06-hive-org` 重命名为 `05-hive-org`。
- 选项 B：创建 `05-policies/` 作为新的策略汇聚点。

最终方案由架构师在执行前确认，优先选项 B（保留现有编号，新增必要目录）。

#### AC-03: 消除 `09-output/04-visuals/` 重复

`09-output/04-visuals/` 与 `09-output/04-visuals/` 并存。操作：
1. 将 `09-output/04-visuals/` 中的全部内容迁移至 `09-output/04-visuals/`（去重合并）。
2. 删除 `09-output/04-visuals/` 目录。
3. 更新所有引用该路径的文件。

#### AC-04: 归类 `03-vision/` 根目录散落文件

`03-vision/` 根层存在未归类文件，应移入以下子目录：
- `03-vision/01-mission/` — 使命相关文档
- `03-vision/02-strategy/` — 战略文档
- `03-vision/03-roadmap/` — 路线图文档

操作：扫描 `03-vision/` 根层所有 `.md` 文件，逐一判断归属并移动。

#### AC-05: 分区 `07-memory/09-audit/`（5,900 条目）

目录条目过多，影响工具性能。实施年月分区：

```
07-memory/09-audit/
├── 2025/
│   ├── 01/
│   ├── 02/
│   └── ...
└── 2026/
    ├── 01/
    └── 02/
```

操作：编写迁移脚本，按文件修改时间（mtime）自动分拣到对应年月目录。

---

### Phase 2: P2 — 一致性改进（Consistency Improvements）

> 在 Phase 1 完成并验证后执行，风险较低。

#### AC-06: 清理 `.tmp` 文件并更新 `.gitignore`

1. 删除所有 `*.tmp` 文件。
2. 在根目录 `.gitignore` 中追加：`*.tmp`。

#### AC-07: 重命名无编号子目录

| 当前路径 | 目标路径 |
| :--- | :--- |
| `04-governance/policies/` | `04-governance/05-policies/` |
| `03-vision/archive/` | `03-vision/04-archive/` |
| `09-output/gateways/` | `09-output/05-gateways/` |

#### AC-08: 重定位 `10-support/01-scripts/_brain/` 目录
`10-support/01-scripts/_brain/` 包含 SharedBrain 系统的核心维护脚本（如 `update_refs.py`、`synapse.py` 等），属于支持工具而非核心基建。应迁移至：

**目标路径**：`10-support/01-scripts/_brain/`

此路径符合 `10-support/` 支柱的定位（脚本、工具、模板），且能与同层其他工具脚本保持统一管理。迁移时须更新所有引用 `_brain` 的脚本和 Markdown 内链。

#### AC-09: 修复 `tests/` 内部不一致

1. 将 `tests/Plans/` 重命名为 `tests/plans/`（大写 → 小写）。
2. 将所有测试文件名标准化为 `test_*.py` 前缀（Python 标准）。

#### AC-10: 禁止手动 README，强制使用 INDEX.md（SSOT）

**决策（修订）**：**明确禁止**在支柱根目录（`00-origin/` 到 `10-support/`）手动创建或维护 `README.md`。

**理由**：`generate_ssot_indexes.py` 已负责自动生成并维护每个支柱的 `INDEX.md`，该文件即为 SSOT 入口文档。在支柱根目录额外维护手动 `README.md` 会造成 SSOT 裂变，引入信息不一致风险。

**强制规则**：
- 任何支柱根目录下**不得存在** `README.md`。
- 所有导航、用途说明、子目录索引一律通过 `INDEX.md`（由 SSOT 工具生成）提供。
- 若现有支柱已有 `README.md`，须在本 RFC Phase 2 执行期间删除。

#### AC-11: 清理 `.venv_ppt/` 并更新 `.gitignore`
**状态**：`[x]` 已通过 RFC-023（运行时隔离协议）完成逻辑隔离，仅需执行物理删除。

1. 删除 `.venv_ppt/` 目录（孤立虚拟环境，已从引用中抽除）。
2. 在 `.gitignore` 中追加：`.venv*/`。

#### AC-12: 修复 `audit_graph.json` 文件名

将 `09-output/audit_graph.json` 重命名为 `09-output/audit-graph.json`（下划线 → 连字符）。

---

## 4. 依赖与风险 (Dependencies & Risks)

| 风险 | 影响 | 缓解措施 |
| :--- | :--- | :--- |
| 目录重命名导致 Markdown 内链失效 | Medium | 执行前运行全局引用扫描（`task-scanner.py`） |
| Python `import` 路径断裂 | High | 仅在 P1 前做完整回归测试后合并 |
| `07-memory/09-audit/` 分区脚本错误分类文件 | Medium | 干跑（dry-run）模式先验证，再正式执行 |
| `10-support/01-scripts/_brain/` 重定位影响现有调用脚本 | High | 彻底搜索所有引用 `_brain` 的脚本后再迁移 |
| 支柱 README 策略冲突导致 SSOT 裂变 | High | AC-10 明确禁止手动 README，由 INDEX.md 统一提供 |

---

## 5. 验收标准 (Acceptance Criteria)

Phase 1 完成条件：
- [ ] 所有 PascalCase 目录已重命名，无引用断链。
- [ ] `04-governance` 编号连续，无跳跃。
- [ ] `09-output/04-visuals/` 已删除，内容完整迁入 `04-visuals/`。
- [ ] `03-vision/` 根层无散落 `.md` 文件。
- [ ] `07-memory/09-audit/` 已按年月分区，原目录条目清零。

Phase 2 完成条件：
- [ ] `.tmp` 文件已删除，`.gitignore` 已更新。
- [ ] AC-07 三个无编号目录全部重命名完毕。
- [ ] `10-support/01-scripts/_brain/` 已迁移至合规位置。
- [ ] `tests/` 目录规范统一（小写，`test_*` 前缀）。
- [ ] 各支柱根目录均**无** `README.md`（由 INDEX.md 替代）。
- [ ] `.venv_ppt/` 已删除，`.gitignore` 已更新。
- [ ] `audit-graph.json` 命名已修正。

全量验收：
- [ ] 运行 `10-support/01-scripts/governance_check.py` 无错误输出。
- [ ] 全局 Markdown 内链扫描无断链。
- [ ] 每次目录/文件重命名后，须依次执行：
  1. `python update_refs.py` — 自动更新全局 Markdown 内链引用。
  2. `python synapse.py build` — 重建知识图谱，确认 0 断链。

---

## 6. 关联文档 (References)

- 审计报告：`09-output/01-reports/architecture-audit-20260222.md`
- 任务看板：`05-actors/04-tasks/global-todo.md` § Architecture Cleanup
- 治理宪法：`04-governance/01-constitution/`
- 物理架构 RFC：`06-context/30-areas/rfc/active/rfc-013-physical-architecture-governance.md`
- 运行时隔离 RFC：`06-context/30-areas/rfc/active/rfc-runtime-isolation-protocol-20260223.md`

---

*Drafted by @Worker-Claude | SharedBrain Engineering Board | 2026-02-23*

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
