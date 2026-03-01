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


**Status**: ACTIVE
**Version**: v1.0
**Created**: 2026-02-13
**Authority**: RFC_Three_Realms_Architecture v2.0 §8
**Layer**: L0 天道层 (The Dao)
**Protected**: Ring 1 — 核心标准

# Standards Directory Contract

## 1. 定义 (Definition)
本目录存放 SharedBrain 系统的核心标准文档。标准是对系统"静态规则"的定义，描述"是什么" (What) 和 "不仅是什么" (Must Be)。

## 2. 约束 (Constraints)

### 2.1 命名规范
- 文件名必须使用 `PascalCase` (大驼峰命名法)。
- 必须以 `.md` 结尾。

### 2.2 元数据 (Metadata)
所有标准文档必须包含以下 YAML Frontmatter 或类似格式的元数据块：
- `Status`: [DRAFT, ACTIVE, DEPRECATED]
- `Version`: 版本号 (e.g., v1.0)
- `Author`: 作者 ID

### 2.3 内容结构 (Content Structure)
文档正文 **必须包含 (Must include)** 以下章节：
- **定义 (Definition, 设计哲学)**: 明确说明本标准定义了什么。
- **规范 (Specification, 接口总览)**: 具体的核心规则。
- **运营保障 (GovernanceOps)**: 必须包含 `Standards/GovernanceOps.md §1` 定义的七项必答 (O-1 ~ O-7)。

## 3. 变更控制
- 修改本目录下的 ACTIVE 文档需要通过 RFC 流程。
