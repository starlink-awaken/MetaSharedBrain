---
Type: RFC
ID: RFC-ARGUS
Status: DRAFT
Strategy: Cognition
Pack: ARGUS-v1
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
Rfcargusexplorationengine20260216 ≝ { ... }
```



# RFC: Argus (External Exploration Engine)

## 1. 摘要 (Abstract)
本 RFC 提议建立 **Argus (The Eye)**，一个主动式的外部探索引擎。
它负责持续监控外部信息源，获取最新知识，并生成分析报告，为 SharedBrain 提供持续的外部输入。

## 2. 核心架构 (Core Architecture)

### 2.1 Components (组件)
- **Scout (侦察兵)**: 负责从 RSS, GitHub, arXiv, Social Media 等渠道抓取信息。
- **Analyst (分析师)**: 使用 LLM 对抓取的信息进行过滤、摘要和相关性分析。
- **Reporter (通讯员)**: 生成 `Daily Briefing` 并存入 `07-memory/01-feedback/argus/`。

### 2.2 Workflow (工作流)
1.  **Schedule**: 每日定时触发 (或由用户手动触发)。
2.  **Fetch**: Scout 并行抓取关注列表中的 URL。
3.  **Process**: Analyst 提取关键洞察，过滤噪音。
4.  **Report**: 生成 Markdown 简报，并通知用户。
5.  **Archive**: 有价值的内容被 Mnemosyne 2.0 吸收进 World Shard。

## 3. 实施计划 (Implementation Plan)
1.  **Phase 1**: 开发基础爬虫 (`08-infrastructure/02-systems/argus/scout.py`)。
2.  **Phase 2**: 集成 LLM 分析能力。
3.  **Phase 3**: 建立关注列表管理机制 (`08-infrastructure/02-systems/argus/watchlist.yaml`)。

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
