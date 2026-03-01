---
Type: RFC
Status: DRAFT
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 04-governance/02-protocols/RFC.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L3
---

> Meta-Mechanism Reference: 06-context/30-areas/rfc/active/rfc-discussion-to-protocol-mechanism-20260216.md

## 0. 形式化摘要 ≝

```
Rfcmnemosyne2.020260216 ≝ { ... }
```



# RFC: Mnemosyne 2.0 (Distributed Agent-based Memory)

## 1. 摘要 (Abstract)
本 RFC 提议将记忆系统从静态的文件存储升级为 **Mnemosyne 2.0**，一个基于 Agent 的分布式记忆系统。
它引入了 **Memory Shards (记忆分片)** 和 **Refinery (提炼厂)** 的概念，实现知识的自动提炼、关联和再加工。

## 2. 核心架构 (Core Architecture)

### 2.1 Memory Shards (记忆分片)
记忆不再是一个单一的池子，而是被划分为多个由独立 Agent 维护的分片：
- **Coding Shard**: 存储代码模式、最佳实践、Bug 记录。
- **Governance Shard**: 存储 RFC、协议、标准。
- **World Shard**: 存储外部知识 (由 Argus 输入)。
- **Personal Shard**: 存储用户偏好、历史交互。

每个 Shard 由一个 **Keeper Agent** 负责维护索引和检索。

### 2.2 Refinery (提炼厂)
一个后台运行的 Agent 循环，负责：
1.  **Distillation (提炼)**: 从 `07-memory/01-feedback` 中提取高价值信息。
2.  **Synthesis (合成)**: 将碎片化信息合成为结构化知识 (`07-memory/05-knowledge`)。
3.  **Graphing (图谱化)**: 建立知识点之间的语义连接 (Semantic Links)。

## 3. 实施计划 (Implementation Plan)
1.  **Phase 1**: 定义 Shard 结构和 Keeper 接口。
2.  **Phase 2**: 开发 Refinery Agent (`08-infrastructure/02-systems/mnemosyne/refinery.py`)。
3.  **Phase 3**: 集成到 Cortex Main Loop，实现周期性提炼。

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
