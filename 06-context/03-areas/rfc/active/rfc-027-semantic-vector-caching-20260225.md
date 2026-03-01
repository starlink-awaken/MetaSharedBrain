---
Version: 1.0
Type: RFC
ID: RFC-027
Title: Semantic Vector Caching & Incremental Indexing Protocol
Status: IMPLEMENTED
Author: '@Gemini-Agent'
Owner: '@Prime'
Created: '2026-02-25'
Updated: '2026-02-25'
Implementation-Note: "Fixed use_cache=False bug in synapse.py hybrid_retrieve. Embeddings table in HIVE_CORE.db. SemanticEngine handles SHA256 hash-based cache invalidation."
Layer: L3
Pillars: [07-memory, 08-infrastructure]
Authority: 06-context/INDEX.md
---

# 🧠 RFC-027: 语义向量缓存与增量索引协议

## 0. 形式化摘要 ≝

```
VectorCache : Mechanism
内涵  ≝ {PersistentStorage, HashValidation, BatchIndexing}
外延  ≝ {v | v is Embedding ∧ v.source ∈ KnowledgeGraph}
规则  ≝
    (R1) query(Embedding) ⊢ check(Cache)
    (R2) if hash(Content) != hash(Cache) → trigger(Re-indexing)
    (R3) build(Graph) → batch_update(VectorStore)
    (R4) search(Hybrid) ⊢ load(AllVectorsFromCache)
状态  🟡 DRAFT
```

---

## 1. 背景与驱动 (Context & Drivers)

### 1.1 现状痛点
当前的 `synapse.py` 在执行 `hybrid_retrieve`（混合检索）时，会针对知识图谱中的**每一个节点**实时调用 Ollama 计算 Embedding。
- **性能低下**：对于 1000+ 节点的图谱，单次检索耗时超过 10 秒。
- **资源浪费**：即使文档内容未发生变化，也会重复进行昂贵的 GPU/CPU 向量计算。
- **体验破碎**：搜索响应速度无法满足实时交互需求。

### 1.2 目标
实现**向量持久化缓存**。将检索响应速度从“秒级”提升至“毫秒级”，并支持增量更新。

---

## 2. 架构规范 (Specification)

### 2.1 向量存储 (Vector Store)
- **物理路径**：`.brain/vectors.json` (MVP 阶段) 或 `07-memory/03-vector/embeddings.sqlite` (长期)。
- **数据结构**：
  ```json
  {
    "path/to/file.md": {
      "hash": "sha256_of_content",
      "vector": [0.12, -0.05, ...],
      "timestamp": "ISO8601"
    }
  }
  ```

### 2.2 增量索引逻辑 (Incremental Indexing)
在 `synapse build` 过程中：
1.  计算文档（标题+路径）的当前 Hash。
2.  对比缓存中的 Hash。
3.  **仅当 Hash 不匹配时**，调用 `SemanticSovereigntyEngine` 获取新向量。
4.  更新缓存文件。

### 2.3 高速检索 (Flash Search)
在 `hybrid_retrieve` 过程中：
1.  一次性加载 `vectors.json` 到内存。
2.  在内存中进行余弦相似度（Cosine Similarity）矩阵计算。
3.  跳过所有对 Ollama 的实时文档向量请求。

---

## 3. 实施计划 (Implementation)

1.  **[P0] 缓存核心**：在 `08-infrastructure/02-systems/cortex/semantic_engine.py` 中实现 `VectorCache` 类。
2.  **[P1] 构建集成**：修改 `synapse.py` 的 `scan_all_files` 或 `build` 流程，增加向量同步步骤。
3.  **[P2] 检索优化**：重构 `hybrid_retrieve` 以支持批量缓存读取。
4.  **[P3] 验证**：对比缓存前后的检索耗时。

---

## 4. 验收标准 (Acceptance)

- [ ] `synapse build` 运行后生成或更新 `.brain/vectors.json`。
- [ ] 多次执行 `./brain find` 时，除第一次外，后续检索不再触发 Ollama 的 Embedding 请求（除非内容改变）。
- [ ] 1000+ 节点的检索耗时控制在 500ms 以内。

---

_"记忆的价值在于检索的速度，而主权的记忆必须永恒且高效。"_

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
