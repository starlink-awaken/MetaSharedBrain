---
Type: RFC
ID: RFC-OPEN
Status: ACTIVE
Strategy: Interaction
Pack: GOVERNANCE-v1
Version: 1.3
Owner: '@Worker-Antigravity'
Authority: 04-governance/02-protocols/rfc-protocol.md
Created: '2026-02-17'
Updated: '2026-02-17'
Layer: L3
---

## 0. 形式化摘要 ≝

```
Rfc  open source documentation system  20260217 ≝ { ... }
```



## 2.6 自动化流水线增强 (Post-Audit Addendum)

1. **深度递归同步**: `generate_ssot_indexes.py` 必须支持多级子系统（如 `08/02/01`）的递归发现。
2. **MkDocs 动态导航**: 导航树应根据 Pillar 结构动态生成，严禁手动维护长列表。
3. **多语言支持 (L10n)**: 默认支持中英双语索引，`layermap.yaml` 需增加 `description_en` 字段。

---

# RFC: 开源风格文档体系 — 动态Wiki系统

> **ID**: RFC-20260217-006
> **Type**: Standard (标准制定)
> **Status**: REVIEW
> **Author**: @Worker-Claude
> **Reviewer**: @Worker-Claude
> **Priority**: P2
> **Layer**: L2
> **Deadline**: 2026-03-01
> **Meta-Mechanism Reference**: 06-context/30-areas/rfc/active/rfc-discussion-to-protocol-mechanism-20260216.md

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守

---

## 1. 提案 (Proposal)

### 1.1 背景

**开源项目标准文档结构**：
```
project/
├── README.md           # 项目首页
├── LICENSE            # 许可证
├── CONTRIBUTING.md    # 贡献指南
├── CODE_OF_CONDUCT.md # 行为准则
├── CHANGELOG.md       # 变更日志
├── docs/              # 文档目录
│   ├── architecture/  # 架构文档
│   ├── guides/        # 指南
│   ├── api/           # API文档
│   └── concepts/      # 概念文档
└── mkdocs.yml         # 文档配置
```

**SharedBrain 当前问题**：
- 缺乏标准入口文档（README等）
- 文档分散在各个十柱目录
- 没有统一门户
- 缺乏动态生成机制

### 1.2 目标 (Goals)

1. **建立标准入口**：README.md, CONTRIBUTING.md 等开源标配
2. **构建Wiki门户**：统一的文档门户（docs/目录）
3. **动态化生成**：部分文档从代码/配置自动生成
4. **与SSOT整合**：利用RFC-005的layermap.yaml作为信息源

---

## 2. 解决方案 (Solution)

### 2.1 文档体系架构

```
┌─────────────────────────────────────────────────────────────────┐
│                        文档门户入口                                 │
│                                                              │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │ README.md   │  │  docs/      │  │ mkdocs.yml │         │
│  │ (入口)      │  │  (Wiki)     │  │ (配置)     │         │
│  └─────────────┘  └─────────────┘  └─────────────┘         │
│         │                │                │                   │
│         └────────────────┼────────────────┘                   │
│                          ▼                                    │
│  ┌───────────────────────────────────────────────────────┐   │
│  │              动态文档生成引擎                            │   │
│  │   ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  │   │
│  │   │ from Code   │  │ from Config │  │ from SSOT   │  │   │
│  │   │ (代码注释)   │  │ (yaml/json) │  │ (layermap) │  │   │
│  │   └─────────────┘  └─────────────┘  └─────────────┘  │   │
│  └───────────────────────────────────────────────────────┘   │
│                          │                                    │
│                          ▼                                    │
│  ┌───────────────────────────────────────────────────────┐   │
│  │              唯一真实信源 (SSOT)                         │   │
│  │         layermap.yaml (RFC-005)                        │   │
│  └───────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

### 2.2 文档分类

| 类别 | 文档 | 生成方式 | 位置 |
|:---|:---|:---|:---|
| **入口** | README.md | 模板+SSOT | 根目录 |
| **入口** | LICENSE | 静态 | 根目录 |
| **入口** | CONTRIBUTING.md | 模板 | 根目录 |
| **概念** | architecture/*.md | SSOT | docs/ |
| **概念** | concepts/*.md | SSOT | docs/ |
| **指南** | guides/*.md | 手动 | docs/ |
| **参考** | api/*.md | 代码注释 | docs/ |
| **变更** | CHANGELOG.md | git log | 根目录 |

### 2.3 动态生成策略

#### 2.3.1 从SSOT生成（利用RFC-005）

```python
# generate_from_ssot.py
def generate_from_layermap():
    """从 layermap.yaml 生成文档"""
    for dir in ["00-origin", "02-heaven", ...]:
        yaml = load_yaml(f"{dir}/.layermap.yaml")
        md = template.render(
            purpose=yaml.semantic_index.purpose,
            description=yaml.semantic_index.description,
            entry_files=yaml.semantic_index.entry_files,
            ...
        )
        write(f"docs/concepts/{dir}.md", md)
```

#### 2.3.2 从代码注释生成

```python
# generate_api_docs.py
def generate_from_code():
    """从代码注释生成API文档"""
    for py_file in glob("**/*.py"):
        docs = extract_docstrings(py_file)
        md = render_openapi(docs)
        write(f"docs/api/{py_file}.md", md)
```

#### 2.3.3 从Git生成

```python
# generate_changelog.py
def generate_changelog():
    """从git历史生成CHANGELOG"""
    commits = git.log("--oneline", "-50")
    md = render_changelog(commits)
    write("CHANGELOG.md", md)
```

### 2.4 文档模板

#### 2.4.1 README.md 模板

```markdown
# {project_name}

{project_description}

## 快速开始

```bash
# 安装
pip install {package_name}

# 使用
{usage_example}
```

## 文档

- [架构文档](./docs/architecture/)
- [概念指南](./docs/concepts/)
- [API参考](./docs/api/)
- [贡献指南](../../../../CONTRIBUTING.md)

## 项目结构

{directory_tree_from_ssot}

## 许可证

{LICENSE_NAME} - see LICENSE file
```

#### 2.4.2 docs/concepts/{layer}.md 模板

```markdown
# {layer_name} — {purpose}

## 概述

{description}

## 核心概念

{key_concepts}

## 关键文件

| 文件 | 用途 |
|:---|:---|
{entry_files_table}

## 相关系统

{related_systems}

## 下游依赖

{evolves_to}
```

### 2.5 工具链

| 工具 | 用途 | 集成 |
|:---|:---|:---|
| **MkDocs** | 静态站点生成 | 文档门户 |
| **mkdocs-material** | Material主题 | 美化 |
| **mike** | 版本化文档 | 多版本 |
| **mdformat** | Markdown格式化 | CI |
| **sphinx** | API文档 | 代码注释 |

---

## 3. 实施计划 (Implementation Plan)

### 3.1 阶段划分

| 阶段 | 时间 | 内容 |
|:---|:---:|:---|
| Phase 1 | Day 1 | 创建基础文档：README.md, CONTRIBUTING.md, LICENSE |
| Phase 2 | Day 2 | 配置 MkDocs + mkdocs-material |
| Phase 3 | Day 3 | 开发 SSOT 生成脚本 |
| Phase 4 | Day 4 | 开发代码注释生成脚本 |
| Phase 5 | Day 5 | 配置 CI 自动生成 |
| Phase 6 | Day 6 | 测试与优化 |

### 3.2 交付物

1. **基础文档**: README.md, CONTRIBUTING.md, LICENSE, CODE_OF_CONDUCT.md
2. **MkDocs配置**: mkdocs.yml, docs/*
3. **生成脚本**:
   - `scripts/generate_docs_from_ssot.py`
   - `scripts/generate_api_docs.py`
   - `scripts/generate_changelog.py`
4. **CI配置**: .github/workflows/docs.yml

---

## 4. 验收标准 (Acceptance Criteria)

- [ ] README.md 包含项目介绍、快速开始、文档链接
- [ ] MkDocs 可本地预览
- [ ] docs/concepts/ 从 layermap.yaml 自动生成
- [ ] docs/api/ 从代码注释自动生成
- [ ] CHANGELOG.md 从 git log 自动生成
- [ ] CI 自动触发文档生成

---

## 5. 影响分析 (Impact Analysis)

### 5.1 正面影响

1. **降低门槛**：新成员可快速了解项目
2. **保持同步**：文档自动更新，不会过时
3. **开源形象**：符合开源项目标准
4. **可发现性**：统一的文档门户

### 5.2 潜在风险

| 风险 | 缓解措施 |
|:---|:---|
| 维护成本 | 自动化生成减少手动维护 |
| 生成质量 | 提供模板规范 |
| CI时间 | 增量生成，只更新有变化的 |

---

## 6. 与其他RFC的关系

| RFC | 名称 | 关系 | 实施顺序 |
|:---|:---|:---|:---|
| **RFC-005** | 索引信息收敛方案 (SSOT) | 信息源 | 1 (先) |
| **RFC-004** | 动态分治索引系统 | 索引覆盖 | 2 (中) |
| **RFC-006** | 本提案 (Wiki系统) | 文档呈现 | 3 (后) |

**依赖说明**：
- 本RFC依赖RFC-005的生成脚本能力
- 本RFC依赖RFC-004的索引覆盖
- **禁止反向依赖**

**脚本统一说明**：
为避免重复建设，文档生成统一使用 `generate_derived_indexes.py`（RFC-005），不单独开发

---

## 7. 讨论 (Discussion)

### 7.1 开放问题

1. **文档工具选择**：MkDocs vs Sphinx？
   - 建议：MkDocs 更适合 Markdown，简洁

2. **托管平台**：GitHub Pages vs 内部？
   - 建议：先本地，最后决定托管

3. **版本策略**：是否需要多版本文档？
   - 建议：先不考虑，MVP阶段

### 7.2 备选方案

1. **纯静态**：所有文档手动维护
2. **完全自动**：一切从代码生成

---

## 8. 审查记录 (Review Log)

| 日期 | 审查者 | 意见 | 状态 |
|:---|:---|:---|:---|
| 2026-02-17 | @Worker-Claude | 第一版起草 | DRAFT |
| 2026-02-17 | @Worker-Claude | 自审修订：优先级P0→P2，修复乱码 | REVIEW |
| 2026-02-17 | @Worker-Claude | 双视角审议修订：明确依赖顺序，统一脚本，降低优先级 | REVISION |

---

*本文档遵循 RFC Protocol v2.0 和 Document Standard v1.0*

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
