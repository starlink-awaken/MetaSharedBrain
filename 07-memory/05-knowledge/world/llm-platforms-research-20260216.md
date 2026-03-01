---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Claude'
Authority: 07-memory/INDEX.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L4
Constraint: STRATEGIC
---

# 行业深度调研：LLM应用开发与多智能体平台

> 调研时间: 2026-02-16
> 来源: GitHub (Hands-On-LLM, MiroFish, Unstract, Rowboat)

---

## 0. 形式化摘要 ≝

```
LLMApp ≝ {PromptEngineering, RAG, MultiAgent, KnowledgeGraph}
Platform ≝ {Unstract, Rowboat, MiroFish}
Insight ≝ LLMApp ∧ Platform → SharedBrainOptimization
```

---

## 1. 核心观点提炼

### 1.1 项目总览

| 项目 | 核心定位 | Stars | 技术栈 |
|:---|:---|:---:|:---|
| **Hands-On LLM** | LLM 实战教程 | 21.4k | Python/Jupyter |
| **MiroFish** | 多智能体预测引擎 | - | Python/Vue |
| **Unstract** | 无代码 LLM 平台 | - | Python/Docker |
| **Rowboat** | AI 协作者 (知识图谱) | 7.1k | TypeScript |

### 1.2 行业趋势

| 趋势 | 来源 | 核心洞察 |
|:---|:---|:---|
| **LLM 民主化** | Hands-On LLM | 降低 LLM 使用门槛 |
| **多智能体** | MiroFish | 群体智能模拟 |
| **无代码** | Unstract | Prompt Studio + ETL |
| **本地优先** | Rowboat | 隐私优先 + 知识图谱 |

---

## 2. Hands-On LLM 分析

### 2.1 项目概述

O'Reilly 出版的《Hands-On Large Language Models》官方代码仓库，被评为"LLM  Illustrated Book"。

### 2.2 核心内容

| 章节 | 主题 | 与 SharedBrain 结合点 |
|:---|:---|:---|
| Ch1-2 | 语言模型入门、Tokens 与嵌入 | 知识表示 |
| Ch3-4 | Transformer 内部机制 | 理解 LLM 原理 |
| Ch5-6 | 文本分类与聚类 | 内容理解 |
| Ch7-8 | 提示工程、高级文本生成 | Prompt 优化 |
| Ch9-10 | 语义搜索与 RAG | 知识检索 ✅ |
| Ch11-12 | 多模态、微调技术 | 能力扩展 |

### 2.3 技术特点

```
- 100% Jupyter Notebook
- 近 300 幅可视化图表
- Google Colab 友好
- 环境管理: conda/pip
```

### 2.4 与 SharedBrain 结合

| 当前实现 | Hands-On LLM 借鉴 | 优先级 |
|:---|:---|:---|
| 记忆系统 | RAG 增强 | P0 |
| Worker 技能 | Prompt 工程 | P1 |
| 知识检索 | 语义搜索 | P1 |

---

## 3. MiroFish 分析

### 3.1 项目概述

**多智能体预测引擎** - 通过提取现实世界种子信息，自动构建平行数字世界。

### 3.2 核心功能

| 功能 | 说明 |
|:---|:---|
| **种子信息提取** | 上传报告/小说，自动提取 |
| **平行世界构建** | 高保真数字世界模拟 |
| **群体智能模拟** | 成千上万智能体交互 |
| **预测报告生成** | 自动生成预测报告 |
| **深度互动** | 与任意智能体对话 |

### 3.3 技术架构

```
输入源 → 图谱构建 → 环境搭建 → 模拟运行 → 报告生成 → 深度互动
           ↓           ↓          ↓           ↓
        GraphRAG    实体抽取   双平台并行   ReportAgent
```

### 3.4 技术栈

| 组件 | 技术 | 作用 |
|:---|:---|:---|
| **多智能体** | CAMEL-AI OASIS | 仿真引擎 |
| **知识图谱** | GraphRAG | 实体关系 |
| **长期记忆** | Zep Cloud | 记忆管理 |
| **LLM** | 阿里百炼 qwen-plus | 推理能力 |

### 3.5 与 SharedBrain 结合

| 当前实现 | MiroFish 借鉴 | 优先级 |
|:---|:---|:---|
| AgentCoordinator | 多智能体仿真 | P1 |
| 记忆系统 | GraphRAG 增强 | P1 |
| 单一 Worker | 群体智能 | P2 |

---

## 4. Unstract 分析

### 4.1 项目概述

**无代码 LLM 平台** - 将非结构化文档结构化的 API/ETL 管道。

### 4.2 核心功能

| 功能 | 说明 |
|:---|:---|
| **Prompt Studio** | 可视化 Prompt 构建 |
| **LLM Challenge** | 双模型验证 |
| **SinglePass Extraction** | 减少 80% token |
| **Summarized Extraction** | 减少 60% token |
| **Human-In-The-Loop** | 人工审核 |

### 4.3 技术特点

```
支持:
- LLM: OpenAI/VertexAI/Azure/Anthropic/Ollama/Bedrock
- 向量库: Qdrant/Weaviate/Pinecone/PostgreSQL/Milvus
- 提取器: Unstructured.io/LlamaIndex
- 部署: Docker
```

### 4.4 与 SharedBrain 结合

| 当前实现 | Unstract 借鉴 | 优先级 |
|:---|:---|:---|
| MCP Registry | Prompt Studio | P1 |
| 记忆系统 | SinglePass 优化 | P2 |
| Worker 验证 | Human-In-The-Loop | P1 |

---

## 5. Rowboat 分析

### 5.1 项目概述

**AI 协作者** - 将工作内容转化为知识图谱并基于此采取行动。

> 7.1k Stars, 本地优先, 隐私优先

### 5.2 核心功能

| 功能 | 说明 |
|:---|:---|
| **智能文档生成** | 基于知识图谱生成 PDF |
| **会议准备** | 整合过往决策生成简报 |
| **知识图谱可视化** | Markdown 格式查看/编辑 |
| **语音备忘** | 语音提取要点 |
| **后台智能体** | 自动化重复任务 |

### 5.3 技术特点

| 特性 | 实现 |
|:---|:---|
| **本地优先** | 纯 Markdown 存储 |
| **Obsidian 兼容** | 双向链接笔记 |
| **模型灵活** | Ollama + 托管模型 |
| **透明可审计** | 显式关系可见 |
| **MCP 集成** | 外部工具连接 |

### 5.4 架构设计

```
输入源 (邮件/会议)
       ↓
   知识图谱构建
       ↓
  长期记忆积累 ←──────┐
       ↓               │
   工作上下文 ←────────┘
       ↓
   行动执行 (文档/邮件)
```

### 5.5 与 SharedBrain 结合

| 当前实现 | Rowboat 借鉴 | 优先级 |
|:---|:---|:---|
| 记忆系统 | 知识图谱化 | P0 |
| Worker 协作 | 本地优先架构 | P1 |
| 文档生成 | 智能文档生成 | P1 |
| 任务执行 | 后台智能体 | P1 |

---

## 6. 综合洞察

### 6.1 技术趋势总结

| 趋势 | 代表项目 | 核心价值 |
|:---|:---|:---|
| **LLM 民主化** | Hands-On LLM | 降低使用门槛 |
| **多智能体** | MiroFish | 群体智能 |
| **无代码** | Unstract | Prompt Studio |
| **本地优先** | Rowboat | 隐私优先 |

### 6.2 共同点

1. **知识图谱优先** - 都将知识结构化作为核心
2. **RAG 增强** - 检索增强生成是标配
3. **多智能体** - 群体协作是趋势
4. **本地/隐私** - 数据控制权回归用户

### 6.3 与 SharedBrain 对比

| 维度 | 当前 SharedBrain | 行业方案 | 优化方向 |
|:---|:---|:---|:---|
| **记忆** | 分层存储 | 知识图谱 | GraphRAG |
| **推理** | ReAct 循环 | 多模型验证 | 双模型确认 |
| **执行** | 固定工作流 | 后台智能体 | 自动化 |
| **部署** | 代码部署 | Docker/无代码 | 灵活部署 |

---

## 7. 实施建议

### 7.1 短期 (1周)

| 优化项 | 来源借鉴 | 预期收益 |
|:---|:---|:---|
| **知识图谱化** | Rowboat | 关系可视化 |
| **RAG 增强** | Hands-On LLM | 检索精度 |
| **Prompt Studio** | Unstract | 可视化配置 |

### 7.2 中期 (2周)

| 优化项 | 来源借鉴 | 预期收益 |
|:---|:---|:---|
| **多智能体扩展** | MiroFish | 群体协作 |
| **Human-In-Loop** | Unstract | 质量保证 |
| **后台智能体** | Rowboat | 自动化 |

### 7.3 长期 (4周)

| 优化项 | 来源借鉴 | 预期收益 |
|:---|:---|:---|
| **本地优先架构** | Rowboat | 隐私保护 |
| **Docker 部署** | Unstract | 快速部署 |
| **无代码集成** | Unstract | 降低门槛 |

---

## 8. 参考资料

1. Hands-On LLM: https://github.com/HandsOnLLM/Hands-On-Large-Language-Models (21.4k Stars)
2. MiroFish: https://github.com/666ghj/MiroFish (多智能体预测)
3. Unstract: https://github.com/Zipstack/unstract (无代码 LLM 平台)
4. Rowboat: https://github.com/rowboatlabs/rowboat (7.1k Stars, 知识图谱)

---

## 9. 总结

| 维度 | 关键洞察 | SharedBrain 行动 |
|:---|:---|:---|
| **知识管理** | 知识图谱 > 简单存储 | 引入 GraphRAG |
| **推理质量** | 双模型验证 > 单模型 | LLM Challenge |
| **执行模式** | 后台智能体 > 手动触发 | 自动化工作流 |
| **架构选择** | 本地优先 > 云端 | 隐私优先设计 |

---

*知识沉淀完成 - 可用于指导 SharedBrain 架构优化*

