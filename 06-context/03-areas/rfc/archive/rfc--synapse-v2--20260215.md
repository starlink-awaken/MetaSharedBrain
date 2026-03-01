---
Type: Architecture
ID: RFC--SYNAPSE
Status: CANCELLED
Version: '1.0'
Owner: '@Worker-Antigravity'
Pack: SIGMA-v04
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



# 📋 RFC: Synapse Protocol v2 — Knowledge Graph & Retrieval System


---

## 1. 执行摘要 (Executive Summary)

本 RFC 提议将 Synapse Protocol 从 v1（断链检测 + 语义锚点）升级为 v2——一个**编译型知识图谱与智能检索系统**。

核心命题：SharedBrain 的文件间已形成丰富的引用网络（当前 150+ 文件、300+ 内部链接），但这些关系**仅存在于文本中**，没有结构化的工具来维护和利用它们。这导致 AI Agent 冷启动时无法高效定位相关知识，每次都在做"全文扫描"式的盲目探索。

**Synapse v2 的本质是**：将散落在 Markdown 文件中的隐式关系**编译**为一个可查询的结构化图谱，并提供基于任务类型的智能检索协议。

**关键设计原则**：
- **编译而非维护** — 图谱是从源文件自动生成的计算产物，不是手动维护的文档
- **零外部依赖** — 纯 Python + Markdown，不引入数据库或向量存储
- **渐进增强** — 在 v1 的 `synapse_scan.py` 基础上演化，不是推倒重来

---

## 2. 问题陈述 (Problem Statement)

### 2.1 推演链论证 (L-2 → L0)

| 推演层级 | 论证 | 结论 |
| :--- | :--- | :--- |
| **L-2 起源** | SharedBrain 的元愿景是"数字生命体系"，数字生命需要意识连续性 | 意识连续性 = 可靠的知识检索 |
| **L-1 哲学** | Mnemosyne 本体论定义了 M0-M4 五层记忆体系 + RAG 架构 | 理论已就绪，缺少实例化 |
| **L0 天道** | `architecture.md` 要求仅向下依赖，`meta-rules.md` Rule-R 约束资源 | 方案必须轻量、local-first |

### 2.2 当前痛点数据

| 指标 | Synapse v1 时代 (Day 1) | 当前 (Day 4) | 趋势 |
| :--- | :--- | :--- | :--- |
| 文件总数 | ~70 | ~150+ | 📈 翻倍 |
| 内部链接数 | ~70 | ~300+ (估) | 📈 4x |
| 断链率 | 44.2% | ~5% (修复后) | 📉 大幅改善 |
| **Agent 冷启动效率** | **手动翻找** | **手动翻找** | ❌ **未改善** |
| **"找到相关文件"所需时间** | **~5 min** | **~5 min** | ❌ **未改善** |

**核心问题**：Synapse v1 解决了"链接是否有效"（静态完整性），但没有解决"我该读什么"（动态检索）。

### 2.3 真实场景还原

**场景 A：Agent 冷启动**
```
Agent 收到任务："为 SharedBrain 添加一个新的治理标准"
→ 读 SOUL.md (25KB, ~450行)
→ 读 AGENTS.md (8KB)
→ 猜测应该看 04-governance/03-standards/
→ 逐个翻看文件
→ 5 分钟后才开始实际工作
```

**有了 Synapse v2 后**：
```
Agent 收到任务："为 SharedBrain 添加一个新的治理标准"
→ 读 SOUL.md (照常)
→ 查询 .brain/retrieval-profiles.yaml → 匹配 "write_standard" profile
→ 自动加载 3 个必读文件 + 2 个背景文件
→ 30 秒后开始实际工作
```

**场景 B：断链预防**
```
Agent 重命名了一个文件
→ git commit
→ pre-commit hook 运行 synapse v2 检查
→ "❌ 发现 3 个断链，请修复后重新提交"
→ 断链在诞生的瞬间就被消灭
```

---

## 3. 背景与共识 (Background & Consensus)

### 3.1 Synapse v1 成果继承

Synapse Protocol v1（已批准）建立了以下基础设施：

| 成果 | 状态 | v2 关系 |
| :--- | :--- | :--- |
| 语义锚点标准 (`<a id="TYPE-SUBJECT-NAME">`) | ✅ 已定义 | 继承，不改变 |
| `synapse_scan.py` — 锚点/链接扫描器 | ✅ 已实现 | **增强**为 v2 核心引擎 |
| `link_check.py` — 基础断链检测 | ✅ 已实现 | **合并**入 synapse v2 |
| `BrainMap.mermaid` — 可视化图谱 | ⚠️ 严重过时 | **自动重建** |
| 孤岛检测 (Island Detection) | ✅ 已实现 | 继承 |
| 连接强度 (Synapse Strength) | ⏳ v1 标记为 Future | **v2 实现** |

### 3.2 Mnemosyne 理论对接

`02-heaven/06-mnemosyne/mnemosyne.md` 已定义的 RAG 架构：

```
用户查询 → 检索层 (Retrieval) → LLM 生成 (Generate)
                ↓
    ┌───────────────────┐
    │  向量存储   │ 知识库  │
    └───────────────────┘
```

**v2 的简化实现**：用**编译型图谱 + 任务 Profile 匹配**替代向量存储，在不引入外部依赖的前提下实现 80% 的检索效果。

### 3.3 已有工具评估

| 工具 | 能力 | 缺陷 | v2 决策 |
| :--- | :--- | :--- | :--- |
| `synapse_scan.py` (303行) | 锚点/链接扫描、有向图构建、Mermaid 生成 | ROOT_DIR 指向旧路径；不输出结构化 JSON；无层级感知 | 增强为 v2 核心 |
| `link_check.py` (76行) | 基础断链检测 | 功能与 synapse 高度重叠 | 合并入 synapse |
| `asset-registry.md` | 资产权限登记 | 全部旧路径，严重过时 | 由 v2 自动生成基础数据 |
| `.layermap.yaml` | 文件→层级映射 | ✅ 已更新至 v4.0.0 | 直接引用 |

---

## 4. 提案详情 (Proposal Details)

### 4.1 核心概念

#### 4.1.1 编译型知识图谱 (Compiled Knowledge Graph)

**核心洞察**：图谱不是"需要维护的文档"，而是"从源文件编译的产物"。

```
                 ┌─────────────┐
                 │  .md 源文件  │ ← 单一信源 (Source of Truth)
                 │  (150+ 个)  │
                 └──────┬──────┘
                        │
              synapse build (编译)
                        │
                 ┌──────▼──────┐
                 │  .brain/    │ ← 编译产出 (Build Artifacts)
                 │  (自动生成) │
                 └─────────────┘
```

**关键性质**：
- **幂等性** — 任何时候重新编译都得到相同结果
- **可丢弃性** — `.brain/` 目录可以安全删除并重建
- **版本无关性** — 不需要单独版本化（随 .md 文件一起 commit）

#### 4.1.2 层级感知检索 (Layer-Aware Retrieval)

结合 `.layermap.yaml` 的七级推演链，图谱中的每条边都带有**层级权重**：

```
引用权重 = f(源层级, 目标层级, 引用类型)

L-2 → L0 的引用 (起源指向天道) = 权重 HIGH
L4 → L4 的引用 (运营指向运营) = 权重 LOW
L0 → L2 的引用 (天道指向治理) = 权重 MEDIUM (推演链方向)
```

#### 4.1.3 检索 Profile (Retrieval Profiles)

预定义的"任务→文件"映射，解决"Agent 不知道该读什么"的问题：

```yaml
# 检索 Profile 结构
profile_name:
  description: "任务描述"
  trigger: "关键词匹配"
  must_read: [...]    # 必读 — Agent 必须先加载这些
  should_read: [...]  # 推荐 — 如果有余量则加载
  context: [...]      # 背景 — 仅在需要深入理解时加载
  layer_focus: "L2"   # 聚焦层级 — 优先搜索该层
```

### 4.2 架构设计

#### 4.2.1 系统架构

```
┌──────────────────────────────────────────────────────────────┐
│                    Synapse v2 Architecture                    │
├──────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌─────────────┐    ┌──────────────┐    ┌───────────────┐   │
│  │   Scanner    │───▶│  Compiler    │───▶│   Artifacts   │   │
│  │  (扫描器)    │    │  (编译器)    │    │   (产出物)    │   │
│  └─────────────┘    └──────────────┘    └───────────────┘   │
│        │                   │                    │            │
│        ▼                   ▼                    ▼            │
│  遍历 .md 文件      构建有向图谱        .brain/graph.json   │
│  提取链接/锚点      层级权重计算        .brain/graph.md     │
│  解析 frontmatter   统计分析            .brain/map.mermaid  │
│                                         .brain/health.md    │
│                                                              │
│  ┌─────────────┐    ┌──────────────┐                         │
│  │  Validator   │    │  Retriever   │    (Phase 2)           │
│  │  (校验器)    │    │  (检索器)    │                         │
│  └─────────────┘    └──────────────┘                         │
│        │                   │                                 │
│        ▼                   ▼                                 │
│  断链检测             任务→文件匹配                          │
│  孤岛检测             Profile 推荐                           │
│  层级违规检测         上下文包生成                            │
│                                                              │
│  ╔═════════════════════════════════════════════════════════╗  │
│  ║  Hooks (集成层)                                        ║  │
│  ║  • Git pre-commit: synapse validate --strict           ║  │
│  ║  • Agent cold-start: synapse retrieve --task "..."     ║  │
│  ║  • Manual: synapse build --full                        ║  │
│  ╚═════════════════════════════════════════════════════════╝  │
│                                                              │
└──────────────────────────────────────────────────────────────┘
```

#### 4.2.2 输出目录结构

```
SharedBrain/
├── .brain/                          ← 编译产出目录 (gitignore 可选)
│   ├── graph.json                   ← 机器可读的完整图谱
│   ├── graph.md                     ← 人类可读的图谱摘要
│   ├── map.mermaid                  ← 可视化 Mermaid 图
│   ├── health.md                    ← 系统健康报告 (断链/孤岛/热点)
│   ├── retrieval-profiles.yaml      ← 检索 Profile 定义
│   └── meta.json                    ← 编译元数据 (时间戳/哈希/统计)
```

#### 4.2.3 graph.json 数据模型

```json
{
  "version": "2.0",
  "compiled_at": "2026-02-15T06:30:00+08:00",
  "source_hash": "sha256:abc...",
  "stats": {
    "total_files": 153,
    "total_links": 312,
    "total_anchors": 89,
    "broken_links": 0,
    "islands": 3,
    "coverage": "98%"
  },
  "nodes": {
    "SOUL.md": {
      "layer": "L0",
      "type": "entry_point",
      "title": "SOUL — 统一入口",
      "size_bytes": 25297,
      "in_degree": 18,
      "out_degree": 27,
      "anchors": ["DEF-SOUL-COLDSTART", "PROC-SOUL-SHUTDOWN"],
      "tags": ["cold-start", "consciousness", "alignment"]
    },
    "02-heaven/03-constraint/meta-rules.md": {
      "layer": "L0",
      "type": "axiom",
      "title": "元规则 (R/T/I)",
      "size_bytes": 8500,
      "in_degree": 12,
      "out_degree": 5,
      "anchors": ["RULE-META-RESOURCE", "RULE-META-TIME", "RULE-META-INTERRUPT"],
      "tags": ["constraint", "rule-r", "rule-t", "rule-i"]
    }
  },
  "edges": [
    {
      "source": "SOUL.md",
      "target": "02-heaven/03-constraint/meta-rules.md",
      "type": "authoritative",
      "section": "Part I: 元规则",
      "anchor": "RULE-META-RESOURCE",
      "weight": "high",
      "layer_flow": "L0→L0"
    },
    {
      "source": "METAX.md",
      "target": "01-philosophy/03-theory/01-cognition/reasoning.md",
      "type": "reference",
      "section": "§2.1 推理引擎",
      "weight": "medium",
      "layer_flow": "readonly→L-1"
    }
  ]
}
```

#### 4.2.4 retrieval-profiles.yaml 设计

```yaml
# Synapse v2 检索 Profile
# 维护频率：极低 (仅在架构级变更时更新)
# 最后更新：2026-02-15

version: "1.0"

profiles:

  # ─── 通用 Profile ───────────────────────────────────────
  cold_start:
    description: "Agent 首次冷启动"
    trigger: "session.is_new == true"
    must_read:
      - SOUL.md
    should_read:
      - 02-heaven/03-constraint/meta-rules.md
      - 07-memory/02-state/pre-genesis-state.md
    context:
      - .layermap.yaml

  system_status:
    description: "查看系统当前状态"
    trigger: "/状态, /dashboard, 系统状态"
    must_read:
      - 07-memory/02-state/pre-genesis-state.md
    should_read:
      - 07-memory/02-state/dashboard.md
    context:
      - 05-actors/04-tasks/global-todo.md

  # ─── 治理类 Profile ─────────────────────────────────────
  write_standard:
    description: "创建/修改治理标准"
    trigger: "标准, standard, 规范"
    must_read:
      - 04-governance/03-standards/document-standard.md
      - 04-governance/03-standards/soul-interface.md
    should_read:
      - 02-heaven/05-fabrication/architecture.md
    context:
      - 02-heaven/03-constraint/governance-law.md
    layer_focus: "L2"

  write_protocol:
    description: "创建/修改协议"
    trigger: "协议, protocol, 流程"
    must_read:
      - 04-governance/02-protocols/c-hive.md
      - 04-governance/03-standards/document-standard.md
    should_read:
      - 04-governance/02-protocols/rfc.md
    layer_focus: "L2"

  submit_rfc:
    description: "撰写/审查 RFC 提案"
    trigger: "RFC, 提案, proposal"
    must_read:
      - 06-context/30-areas/rfc/templates/rfc-template.md
      - 04-governance/02-protocols/rfc.md
    should_read:
      - 06-context/30-areas/rfc/active/README.md
    layer_focus: "L3"

  # ─── 角色类 Profile ─────────────────────────────────────
  create_role:
    description: "创建新角色/Worker"
    trigger: "角色, Worker, 新建角色"
    must_read:
      - 04-governance/03-standards/soul-interface.md
      - 02-heaven/04-dynamics/gene-pool.md
    should_read:
      - 02-heaven/04-dynamics/incubator.md
      - 05-actors/03-workers/  # 列出现有 Workers
    context:
      - 02-heaven/03-constraint/ethics-law.md
    layer_focus: "L3"

  # ─── 哲学类 Profile ─────────────────────────────────────
  philosophy_work:
    description: "涉及 12 维度框架的修改"
    trigger: "哲学, 维度, philosophy, dimension"
    must_read:
      - 01-philosophy/01-constitution/philosophy-constitution.md
      - 01-philosophy/02-dimensions/primitives.md
    should_read:
      - METAX.md
    context:
      - 02-heaven/05-fabrication/architecture.md
    layer_focus: "L-1"

  # ─── 记忆类 Profile ─────────────────────────────────────
  memory_operation:
    description: "涉及记忆/知识管理"
    trigger: "记忆, memory, 知识, knowledge"
    must_read:
      - 02-heaven/06-mnemosyne/mnemosyne.md
    should_read:
      - 07-memory/05-knowledge/
    layer_focus: "L4"

  # ─── 架构类 Profile ─────────────────────────────────────
  architecture_review:
    description: "架构审查或重构"
    trigger: "架构, architecture, 重构, refactor"
    must_read:
      - 02-heaven/05-fabrication/architecture.md
      - .layermap.yaml
      - METAX.md
    should_read:
      - 02-heaven/01-being/cosmology.md
    context:
      - 01-philosophy/03-theory/03-architecture/agent-patterns.md
    layer_focus: "L0"

  # ─── 入口文件审计 Profile ──────────────────────────────
  entry_point_audit:
    description: "入口文件事实核查与路径验证"
    trigger: "入口文件, SOUL, AGENTS, METAX, 路径检查"
    must_read:
      - SOUL.md
      - AGENTS.md
      - METAX.md
      - CLAUDE.md
      - CONTRIBUTING.md
    should_read:
      - .layermap.yaml
    context:
      - .brain/health.md
    layer_focus: "L0"
```

### 4.3 实施细节

#### 4.3.1 CLI 接口设计

```bash
# 完整编译 (生成所有产出物)
python synapse.py build

# 仅校验 (不生成产出物，用于 pre-commit hook)
python synapse.py validate [--strict]

# 智能检索 (根据任务描述返回推荐文件)
python synapse.py retrieve --task "创建一个新的治理标准"

# 健康检查 (输出系统统计)
python synapse.py health

# 查询图谱 (查找某文件的所有引用关系)
python synapse.py query --file "SOUL.md" [--depth 2]
```

#### 4.3.2 编译触发策略

```
┌─────────────────────────────────────────────────────┐
│              编译触发策略 (双重保险)                  │
├─────────────────────────────────────────────────────┤
│                                                     │
│  触发点 A: Git pre-commit hook                      │
│  ─────────────────────────────                      │
│  行为: synapse validate --strict                    │
│  效果: 阻止含断链的提交                              │
│  耗时: < 2 秒                                       │
│                                                     │
│  触发点 B: Agent 冷启动                              │
│  ─────────────────────────────                      │
│  行为: 检查 .brain/meta.json 时间戳                  │
│        if 过时: synapse build                        │
│        then: synapse retrieve --task "..."           │
│  效果: 冷启动时自动获得相关文件列表                   │
│  耗时: 2-3 秒 (含编译) / < 0.5 秒 (仅检索)          │
│                                                     │
│  触发点 C: 手动                                      │
│  ─────────────────────────────                      │
│  行为: synapse build --full                          │
│  效果: 完整重建 + 健康报告                            │
│  适用: 架构变更后、定期审计                           │
│                                                     │
└─────────────────────────────────────────────────────┘
```

#### 4.3.3 health.md 输出示例

```markdown
# 🧠 SharedBrain 健康报告
> 编译时间: 2026-02-15 06:30:00 | 耗时: 1.8s

## 📊 统计概览
| 指标 | 值 |
| :--- | :--- |
| 文件总数 | 153 |
| 内部链接 | 312 |
| 语义锚点 | 89 |
| 断链 | 0 ✅ |
| 孤岛文件 | 3 ⚠️ |
| 覆盖率 | 98% |

## 🏝️ 孤岛文件 (需处理)
- `99-backup/old-migration-notes.md` (In=0, Out=0)
- ...

## 🔥 热点文件 (引用最多)
| 排名 | 文件 | 被引用次数 |
| :--- | :--- | :--- |
| 1 | SOUL.md | 18 |
| 2 | meta-rules.md | 12 |
| 3 | architecture.md | 9 |

## 🔻 层级违规 (向上依赖)
无 ✅
```

---

## 5. 运营保障 (GovernanceOps)

> 依据 `04-governance/03-standards/governance-ops.md` §1。

| # | 维度 | 声明 |
| :--- | :--- | :--- |
| O-1 | **执行者** | `synapse.py` 脚本自动执行。Pre-Genesis: @Worker-Antigravity 开发并维护。Post-Genesis: @Keeper 接管。 |
| O-2 | **监督者** | @Prime 监督编译结果。健康报告自动生成，无需人工审阅。 |
| O-3 | **触发条件** | 事件驱动: Git pre-commit + Agent 冷启动。手动: `synapse build`。 |
| O-4 | **违规后果** | 断链: 阻止 Git 提交。孤岛: 记录至 health.md 待处理。层级违规: 警告 + 记录。 |
| O-5 | **资源需求** | 编译耗时 < 3 秒 (150 文件)。磁盘占用 < 100KB。零外部依赖。 |
| O-6 | **权限需求** | 读取全库 .md 文件。写入 `.brain/` 目录。读取 `.layermap.yaml`。 |
| O-7 | **过渡方案** | Phase 1: 增强 synapse_scan.py → synapse.py (1-2天)。Phase 2: 编写 retrieval profiles + Git hook (1天)。Phase 3: 冷启动协议集成 (可选)。 |

---

## 6. 影响分析 (Impact Analysis)

### 6.1 受影响组件

| 组件 | 影响类型 | 变更内容 |
| :--- | :--- | :--- |
| `10-support/01-scripts/synapse_scan.py` | **重构** | 升级为 `synapse.py`，增加编译/检索/校验模式 |
| `10-support/01-scripts/link_check.py` | **弃用** | 功能合并入 synapse.py |
| `08-infrastructure/01-hive/BrainMap.mermaid` | **迁移** | 移至 `.brain/map.mermaid`，自动生成 |
| `.gitignore` (如有) | **新增条目** | 可选: `.brain/` 目录排除或包含 |
| `SOUL.md` Part V | **微调** | 冷启动协议增加 synapse retrieve 步骤 |
| `.layermap.yaml` | **引用** | synapse.py 读取层级映射，无需修改 |

### 6.2 向后兼容性

- **完全向后兼容** — `.brain/` 目录是纯新增产出，不修改任何现有 .md 文件
- Synapse v1 的语义锚点标准不变
- 旧的 `synapse_scan.py` 保留为 `synapse_scan_v1.py` 备份

---

## 7. 替代方案 (Alternatives)

| 方案 | 描述 | 放弃理由 |
| :--- | :--- | :--- |
| **向量数据库 RAG** | 使用 sentence-transformers + ChromaDB 做语义检索 | 引入外部依赖，违反 Local-First + 零依赖原则 |
| **MCP Server** | 启动本地 MCP 服务，提供图谱查询 API | Pre-Genesis 阶段过度工程，维护成本高 |
| **Obsidian Graph View** | 依赖 Obsidian 的内置图谱视图 | 仅限 Obsidian 用户，AI Agent 无法使用 |
| **手动维护索引文件** | 人工维护一个知识索引 Markdown | 不可持续，必然腐烂（asset-registry.md 已证明） |
| **不做任何事** | 继续手动翻找 | 文件数 > 200 后效率将急剧恶化 |

---

## 8. 实施计划 (Implementation Plan)

### Phase 1: 核心引擎 (Day 0-1)

- [ ] 将 `synapse_scan.py` 重构为 `synapse.py`
  - [ ] 增加 CLI 子命令: `build`, `validate`, `health`, `query`
  - [ ] 集成 `.layermap.yaml` 层级解析
  - [ ] 输出 `graph.json` + `graph.md` + `map.mermaid` + `health.md`
  - [ ] 合并 `link_check.py` 的断链检测功能
- [ ] 创建 `.brain/` 目录结构
- [ ] 首次编译全库图谱

### Phase 2: 检索协议 (Day 1-2)

- [ ] 编写 `retrieval-profiles.yaml`
- [ ] 实现 `synapse retrieve --task "..."` 命令（关键词匹配 Profile）
- [ ] 创建 Git pre-commit hook
- [ ] 将 `link_check.py` 和旧 `BrainMap.mermaid` 标记为 DEPRECATED

### Phase 3: 冷启动集成 (Day 2-3, 可选)

- [ ] 在 SOUL.md Part V 增加 Synapse v2 检索步骤
- [ ] 编写 `synapse retrieve` 的使用说明加入 AGENTS.md
- [ ] 清理 `asset-registry.md` 中的旧路径（可选：用 synapse 数据自动生成）

---

## 9. 验收标准 (Success Metrics)

- [ ] **M-1**: `synapse build` 完成编译，生成完整 graph.json (节点数 ≥ 100, 边数 ≥ 200)
- [ ] **M-2**: `synapse validate` 在断链率 = 0% 时返回成功，断链时返回失败
- [ ] **M-3**: `synapse health` 生成的 health.md 包含统计、孤岛、热点、层级违规四个维度
- [ ] **M-4**: `synapse retrieve --task "创建标准"` 返回 ≤ 10 个推荐文件，与人工判断的重合率 ≥ 80%
- [ ] **M-5**: 编译耗时 < 3 秒 (150 文件规模)
- [ ] **M-6**: Git pre-commit hook 成功阻止含断链的提交
- [ ] **M-7**: `retrieval-profiles.yaml` 覆盖 ≥ 8 种常见任务类型

---

## 10. 结项评价 (Post-Implementation Review)

*(此章节在实施完成后填写)*
- **实际效果**: ...
- **偏差分析**: ...
- **V1→V2 断链率变化**: ...
- **Agent 冷启动效率变化**: ...

---

## 附录 A: 与 Synapse v1 的差异对照

| 维度 | v1 | v2 |
| :--- | :--- | :--- |
| 核心目标 | 断链检测 + 语义锚点 | 知识图谱 + 智能检索 |
| 输出物 | Mermaid 图 + 终端报告 | `.brain/` 目录 (JSON + MD + Mermaid + YAML) |
| 触发方式 | 手动执行 | Git hook + 冷启动自动 + 手动 |
| 层级感知 | 无 | 七级推演链 (L-2 ~ L4) |
| 检索能力 | 无 | 任务→文件的 Profile 匹配 |
| 维护成本 | 手动运行脚本 | 近零 (自动编译) |
| 外部依赖 | 无 | **无** (保持不变) |

---

**Submitted for Review**: 2026-02-15
**Requested Reviewers**: @Board (B.D.S.K.)