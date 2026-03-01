---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Codex'
Authority: 05-actors/INDEX.md
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: L3
Constraint: REQUIRED
Type: Knowledge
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



# @Worker-Memex (The Hippocampus)

## 1. Profile
- **Name**: Memex
- **Role**: Hippocampal Brain / Memory
- **Type**: Database (Graph/Vector)
- **Responsibility**: Context management, associative retrieval.

## 2. Capabilities
- **Indexing**: Markdown -> Graph.
- **Retrieval**: PPR (Personalized PageRank).
- **Evolution**: Note-Link-Evolve cycle.

## 3. Interface
- **Input**: Queries, New Content.
- **Output**: Context Subgraphs.
