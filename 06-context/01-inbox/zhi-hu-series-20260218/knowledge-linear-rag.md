---
Type: Knowledge
Status: DRAFT
Owner: '@Worker-Antigravity'
Created: 2026-02-18
Version: 1.0
Layer: L3
Authority: 06-context/INDEX.md
---


## 0. 形式化摘要 ≝

```
Document(LinearRAG) ⊢ Innovative RAG Framework
```

## 1. 形式化接口

### Entities:
- **LinearRAG**: A novel framework for knowledge retrieval.
- **GraphRAG**: Traditional graph-based retrieval model.
- **Tri-Graph**: Core structure of LinearRAG with three node types (Entities, Sentences, Paragraphs).
- **NER (Named Entity Recognition)**: Lightweight entity extraction method.
- **spaCy**: Tool used for NER.

### Behaviors:
- **Entity Activation**: Identifies and activates relevant entities using semantic propagation.
- **Dynamic Pruning**: Filters out irrelevant entities to maintain high-quality reasoning paths.
- **Global Importance Aggregation**: Ranks paragraphs based on overall importance using a personalized PageRank algorithm.
- **Zero-Token Consumption**: Operates without relying on LLMs for graph construction.
- **Linear Search Expansion**: Scales efficiently with dataset size.

### Rules:
1. **No Explicit Relationship Extraction**: Relationships between entities are inferred through semantic propagation.
2. **Tri-Graph Construction**:
   - Sentences ↔ Contained Entities.
   - Paragraphs ↔ Contained Entities.
3. **Two-Stage Search**:
   - Stage 1: Activate entities through local semantic bridges.
   - Stage 2: Rank paragraphs globally based on importance.
4. **Dynamic Pruning Threshold**: Only entities surpassing a relevance threshold are propagated.
5. **Efficiency Focus**: Prioritize zero-token consumption and linear scalability.

## 2. 自然语言说明

LinearRAG represents a paradigm shift in knowledge retrieval by eliminating the need for explicit relationship extraction, a major limitation of traditional GraphRAG models. Instead, it constructs a Tri-Graph structure that connects entities, sentences, and paragraphs without relying on LLMs, achieving zero-token consumption. The framework employs lightweight NER tools like spaCy to identify entities and uses semantic propagation to activate relevant entities dynamically. By combining local semantic bridges with global importance aggregation, LinearRAG ensures high accuracy and efficiency in multi-hop reasoning tasks. This approach not only outperforms existing models in accuracy but also scales linearly with dataset size, making it ideal for large-scale deployments.