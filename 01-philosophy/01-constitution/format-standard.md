---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 01-philosophy/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L-1
Constraint: AXIOM-LOCKED
---

# L-1 格式标准 (Format Standard)


---

## 0. 形式化摘要 ≝

```
L1-Format-Standard : FileFormatSpecification
内涵  ≝ { header, body, footer, metadata }
外延  ≝ { f | is_l1_file(f) }
公理  ≝
    (F1) ∀f ∈ Files: has_header(f)
    (F2) ∀f ∈ Dimension: has_formal_summary(f)
    (F3) ∀f ∈ Files: has_constraint_tag(f)
依赖  ⊣ _naming-convention.md
衍化  ⊢ { _catalog.md, _test-suite.md }
```

---

## 1. 文件结构

### 1.1 三层结构

```
L-1 文件标准结构：
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

┌─────────────────────────────────────────────┐
│ Layer 0: 元数据头部                          │
│ ─────────────────────────────────────────  │
│ title: 文件标题                              │
│ status: ACTIVE | DEPRECATED | ARCHIVED     │
│ version: x.x                                │
│ created: YYYY-MM-DD                        │
│ layer: L-1                                  │
│ authority: ...                               │
│ constraint: 🔴 | 🟠 | ⚠️ | 🟢 | 🔵 | ⚫    │
└─────────────────────────────────────────────┘
                      ↓
┌─────────────────────────────────────────────┐
│ Layer 1: 形式化摘要 (必须)                  │
│ ─────────────────────────────────────────  │
│ ≝ 使用形式化符号定义概念                     │
│ ∀ ∃ □ ◇ 逻辑运算符                         │
└─────────────────────────────────────────────┘
                      ↓
┌─────────────────────────────────────────────┐
│ Layer 2: 详细解释 (按需)                    │
│ ─────────────────────────────────────────  │
│ ## 1. ## 2. ## 3. ...                     │
│ 自由格式                                     │
└─────────────────────────────────────────────┘
```

### 1.2 各层级要求

| 层级 | 必需 | 内容 | 长度 |
|:---|:---:|:---|:---|
| **Layer 0** | 🔴 | 元数据 | ~10行 |
| **Layer 1** | 🔴 | 形式化摘要 | ~30 tokens |
| **Layer 2** | ⚠️ | 详细解释 | 按需 |

---

## 2. 元数据头部

### 2.1 标准格式

```yaml
---
title: {文件标题}
status: ACTIVE | PENDING | DEPRECATED | ARCHIVED
version: {x.x}
created: {YYYY-MM-DD}
modified: {YYYY-MM-DD}
layer: L-1
authority: {权威来源}
constraint: {🔴|🟠|⚠️|🟢|🔵|⚫}
---
```

### 2.2 示例

```yaml
---
title: 本体论 (Ontology)
status: ACTIVE
version: 1.0
created: 2026-02-14
modified: 2026-02-14
layer: L-1 Philosophy / Being
authority: L-2 Framework Standards
constraint: 🔴 MANDATORY
---
```

### 2.3 字段说明

| 字段 | 必填 | 说明 |
|:---|:---:|:---|
| title | ✅ | 文件标题 |
| status | ✅ | ACTIVE/PENDING/DEPRECATED/ARCHIVED |
| version | ✅ | 语义版本 (x.x) |
| created | ✅ | 创建日期 (YYYY-MM-DD) |
| modified | ✅ | 修改日期 (YYYY-MM-DD) |
| layer | ✅ | 层级标识 |
| authority | ✅ | 权威来源 |
| constraint | ✅ | 约束标签 |

---

## 3. 形式化摘要

### 3.1 必需元素

```markdown
## 0. 形式化摘要 ≝

{概念名} : {类型}
内涵  ≝ {属性集合}
外延  ≝ {条件表达式}
公理  ≝
    (A1) {公理表达式}
依赖  ⊣ {依赖文件}
衍化  ⊢ {衍化文件}
冲突  ⊕ {冲突文件}
```

### 3.2 形式化符号

| 符号 | 含义 | 示例 |
|:---|:---|:---|
| ≝ | 定义 | `EXISTENCE ≝ { entity, relation }` |
| ∀ | 全称量词 | `∀x: P(x)` |
| ∃ | 存在量词 | `∃x: P(x)` |
| □ | 必然 | `□P` |
| ◇ | 可能 | `◇P` |
| ⊢ | 衍化 | `A ⊢ B` |
| ⊣ | 依赖 | `A ⊣ B` |
| ⊕ | 冲突 | `A ⊕ B` |
| ⇸ | 验证 | `A ⇸ B` |
| ⟲ | 循环 | `A ⟲ B` |

### 3.3 示例

```markdown
## 0. 形式化摘要 ≝

Ontology : Dimension
内涵  ≝ { being, entity, identity, existence }
外延  ≝ { o | o ∈ L1-Dimensions ∧ addresses(o, "什么是存在") }
公理  ≝
    (O1) ∀b ∈ Being: has_identity(b)
    (O2) ∃e ∈ Entity: foundational(e)
依赖  ⊣ _primitives.md
衍化  ⊢ dynamics.md, cognition.md
```

---

## 4. 详细解释

### 4.1 章节结构

```markdown
## 1. {主题1}
### 1.1 {子主题}

## 2. {主题2}
### 2.1 {子主题}

## 3. {主题3}
```

### 4.2 推荐章节

| 章节 | 约束 | 说明 |
|:---|:---|:---|
| 0. 形式化摘要 | 🔴 | 必须 |
| 1. 定义 | 🟠 | 推荐 |
| 2. 原理 | 🟠 | 推荐 |
| 3. 应用 | ⚠️ | 按需 |
| 4. 示例 | ⚠️ | 按需 |
| 5. 关系 | 🟠 | 推荐 |
| N. 参考 | 🔵 | 可选 |

---

## 5. 约束标签

### 5.1 标签定义

| 标签 | 符号 | 含义 | 行为 |
|:---|:---|:---|:---|
| MANDATORY | 🔴 | 完全不可违反 | 100%执行 |
| STRICT | 🟠 | 必须遵守，可申请豁免 | 严格遵守 |
| REQUIRED | ⚠️ | 按要求执行 | 按要求 |
| FLEXIBLE | 🟢 | 灵活选择 | 可选择 |
| OPTIONAL | 🔵 | 按需执行 | 可选 |
| FORBIDDEN | ⚫ | 禁止行为 | 绝对禁止 |

### 5.2 使用位置

```yaml
---
constraint: 🔴 MANDATORY
---

# 或在章节中

> **本节约束**: 🔴 MANDATORY — 必须遵守
```

---

## 6. 特殊文件格式

### 6.1 索引文件 (-index.md)

```markdown
# {目录名} 索引

## 文件清单

| 文件 | 描述 | 状态 |
|:---|:---|:---|
| {file}.md | {desc} | ACTIVE |

## 概述

{目录功能简述}

## 关键概念

- {concept1}
- {concept2}
```

### 6.2 根目录文件

```markdown
# {文件名}


---

## 0. 形式化摘要 ≝
...
```

---

## 7. 验证清单

### 7.1 格式检查

```
□ 是否有元数据头部？
□ 头部是否包含所有必需字段？
□ 是否使用 Layer 0/1/2 结构？
□ 形式化摘要是否使用 ≝ 符号？
□ 形式化摘要是否使用 ∀∃□◇ 符号？
□ 约束标签是否正确？
□ 章节编号是否连续？
```

---

## 8. 约束层级

| 规则 | 约束 | 违反后果 |
|:---|:---|:---|
| 元数据头部 | 🔴 MANDATORY | 文件不合规 |
| 形式化摘要 | 🔴 MANDATORY | 文件不合规 |
| 使用形式化符号 | 🟠 STRICT | 建议遵守 |
| 章节结构 | ⚠️ REQUIRED | 推荐遵守 |

---

*Last Updated: 2026-02-14*

*遵循 L-2 三元结构：存在-认知-约束*
