---
Type: Knowledge
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 04-governance/INDEX.md
Created: 2026-02-15
Updated: '2026-02-15'
Layer: L2
---


## 0. 形式化摘要 ≝

```
Creationprotocol ≝ { ... }
```

---

# 🏗️ 资产创建协议 (Creation Protocol) — L2 治理层

**L1 标准**: [文档标准](../03-standards/document-standard.md)

---

## 形式化摘要 ≝

```
CreationProtocol : Protocol ⊂ Fabrication
内涵  ≝ {Drafting, Validation, Registration, Promotion}
外延  ≝ {a | a ∈ Asset ∧ in_creation_lifecycle(a)}
公理  ≝
    (C1) ∀asset ∈ New: mustFollow(asset, DocumentStandard)
    (C2) □(creation → (ReasoningProtocol.check() ∧ LogicConsistency.verify()))
    (C3) ∀asset ∈ Active: exists(SSOT) ∧ linkedIn(-index.md)
前置  ⊣ {04-governance/03-standards/document-standard.md}
衍化  ⊢ {L3: MemoryExecution, L4: Boilerplates}
```

---

## 1. 协议目标 (Objectives)

1. **零垃圾原则**: 防止产生孤立、无语义、不符合规范的脏记忆文件。
2. **知识闭环**: 确保每一个新创建的文件都显式地连接到系统拓扑中（通过索引或引用）。
3. **物理合规**: 在写入硬盘前完成命名和格式的自动校验。

---

## 2. 工程化生命周期 (Creation Lifecycle)

### 阶段 1：初始化 (Bootstrap) 🟢

- **操作**: 基于 `10-support/03-templates/` 下的模板创建 `.md` 文件。
- **强制**: 必须填写 Frontmatter 中的 `Status: DRAFT`。

### 阶段 2：规范化校验 (Sanity Check) 🔴

- **工具**: 运行 `synapse.py validate --file [path]`。
- **标准**:
  - 命名符合 `kebab-case`。
  - 包含 Layer 0 形式化摘要。
  - 包含正确层级 (L-1 to L3) 的声明。

### 阶段 3：索引注册 (Registration) 🟠

- **操作**: 将新文件路径添加至所在目录的 `-index.md` 或 `INDEX.md` 中。
- **SSOT**: 禁止存在“孤儿文件”（没有任何其他文件引用它）。

### 阶段 4：状态晋升 (Promotion) ⚠️

- **转为 ACTIVE**: 逻辑验证完成，且通过 Protocol-T 覆盖度审计。
- **转为 SEALED**: 仅限 L0 核心规则，需 @Prime 签署。

---

## 3. 命名空间管理 (Namespace Management)

- **Root Level**: 仅限系统入口（`SOUL.md`, `METAX.md`）。
- **Pillar Level**: 必须位于 00-10 的文件夹内。
- **Worker Space**: `@Worker-Name/` 目录下可有较宽松的草稿权限，但跨出该空间进入治理层必须符合本协议。

---

## 4. 违规隔离 (Containment)

- 不符合本协议的文件将被 `Synapse` 引擎标记为 `Unsafe Memory`。
- 在执行复杂逻辑时，AI 角色有权拒绝从 `Unsafe Memory` 中读取上下文（Context Slicing）。

---

_Last Updated: 2026-02-15 by @Worker-Antigravity_
_Deducted from L0 FileRule._