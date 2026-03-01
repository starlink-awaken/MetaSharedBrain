---
ID: RFC-20260218-LRAG-01
Type: Proposal
Status: ACTIVE
Strategy: Cognition
Pack: CROSS-ARCH
Owner: '@Worker-Antigravity'
Created: 2026-02-18
Version: 1.0
Layer: L3
Authority: 06-context/INDEX.md
---


# 📜 RFC: LinearRAG 语义检索集成 (LinearRAG Integration)

## 0. 形式化摘要 ≝

```
Integration(LinearRAG) ⊢ { Enhanced_Recall, Zero_Token_Graph, Linear_Scalability }
Cortex ⊕ LinearRAG → Intuitive_Reasoning
```

## 1. 背景与动机
当前系统的 `MemoryEngine` 采用基于关键词的静态检索，对于跨文档的复杂逻辑关联感知能力不足。通过集成 **LinearRAG** 理念，我们将实现：
1.  **无显式拓扑建图**：摆脱 LLM 建图的高昂成本，利用实体传播自动建立逻辑链。
2.  **三元图结构**：在内存中建立 {实体, 句子, 段落} 的关联矩阵。
3.  **零 Token 演化**：利用轻量级 NER 提升检索精度而不增加算力负担。

## 2. 机制 (Mechanisms)
- **实体激活 (Entity Activation)**: 在 `MemoryEngine.recall` 中引入实体提取层。
- **语义传播 (Semantic Propagation)**: 实现简单的权值扩散算法，连接相关文档碎片。
- **全局排序 (Importance Ranking)**: 使用增强的 PageRank 算法对检索结果进行重排。

## 3. 实施路径
1.  **Phase 1**: 在 `08-infrastructure/02-systems/memory` 下创建 `linear_rag_core.py`。
2.  **Phase 2**: 升级 `MemoryEngine` 以支持“实体扩散”检索模式。
3.  **Phase 3**: 更新 Matrix 审计规则，验证检索连通性。

## 4. 风险评估
- **内存压力**: 三元图常驻内存可能增加 `Cortex` 运行时的内存占用。
- **冷启动**: 存量文档的实体提取需要一次全量预扫描。
