---
Type: Standard
Status: ACTIVE
Version: 1.0
Owner: '@Board'
Created: '2026-02-26'
Layer: L2
Authority: 04-governance/INDEX.md
---

# 🧠 SharedBrain Structured Memory Standard (RFC-028)

## 1. 核心理念 (Core Philosophy)
SharedBrain 的“持久化记忆”必须优先考虑结构化完整性与检索效率。凡是需要跨会话调用的逻辑资产（向量、意图、审计），严禁使用庞大的非结构化 JSON，必须采用 **SQLite** 作为标准后端。

## 2. 语义内存架构 (Semantic Memory)
- **存储路径**: `07-memory/03-vector/embeddings.sqlite`。
- **存储格式**: 向量必须采用 64-bit BLOB 编码（struct 'd'）以防止精度漂移。
- **检索协议**:
    - **Flash Search**: 优先从 SQLite 预加载全量向量到内存进行 Cosine 计算。
    - **Incremental Check**: 基于内容 Hash 的路径级校验，避免冗余计算。

## 3. 连接与并发规范 (Concurrency)
- **Ring 2 隔离**: 严禁在 Ring 4 (Scripts) 直接打开数据库，必须通过 `VectorStoreManager` 或 `HiveMemory` 包装器。
- **连接池化**: 系统服务应维持持久连接，单次查询延迟必须控制在 0.1ms 以内。
- **原子性**: 涉及状态变更的操作必须使用 `ON CONFLICT` 或显式事务。

## 4. 迁移与兼容性
- **Bridge Pattern**: 新型存储上线时，必须提供 `Migrator` 类用于摄取旧版 JSON 缓存。
- **SSOT**: 数据库内容是运行时的 Truth，Git 文档是逻辑的 Truth。系统必须定期执行 `synapse build` 确保两者相干。

---
*Status: REQUIRED | Authority: RFC-028*

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
