---
Type: RFC
ID: RFC-PERCEPTION
Status: ACTIVE
Strategy: Cognition
Pack: ARGUS-v1
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 04-governance/02-protocols/rfc-protocol.md
Created: '2026-02-17'
Updated: '2026-02-17'
Layer: L3
---

## 0. 形式化摘要 ≝

```
Rfc  perception system upgrade  20260217 ≝ { ... }
```



# RFC: 感知系统升级 (Perception System Upgrade - Argus 2.0)

> ID: RFC-20260217-PERC
> Goal: 将 Argus 引擎从 "单次脚本" 升级为 "持续监测服务"。

## 1. 背景

当前的 `argus-engine.py` 仅是一个简单的 curl 封装，无法处理复杂的监控需求，也缺乏持久化的订阅管理。

## 2. 架构设计 (Argus 2.0)

### 2.1 核心组件
1.  **Source Manager**: 管理数据源配置 (config.json)。
2.  **Fetcher Engine**: 多策略抓取 (Direct HTML, RSS, API)。
3.  **Parser Pipeline**: 针对不同源的解析器 (GitHub Trending, ArXiv, TechCrunch etc.)。
4.  **Ingestion Sink**: 将清洗后的数据存入 `07-memory/05-knowledge/world/`。

### 2.2 新增能力
- **RSS 支持**: 原生支持 RSS/Atom 订阅。
- **差异对比 (Diff)**: 仅报告新增条目，避免重复噪音。
- **关键词过滤**: 基于 `meta-rules` 中的关注点进行过滤。

### 2.3 集成点
- **Pulsar P1 (Sense)**: Argus 的 `scan()` 方法必须被 `neural-pulsar-daemon` 在 P1 阶段周期性调用。
- **Rate Limiting**: 必须实现指数退避，避免被目标站点封禁。

## 3. 实施计划

1.  重构 `argus-engine.py`，分离 Fetcher 和 Parser。
2.  引入 `feedparser` (如果可用) 或手写简易 RSS 解析器。
3.  在 `config.json` 中增加 RSS 源（如 Hacker News, TechCrunch）。
4.  更新 `neural-pulsar-daemon.py` 以支持 Argus 2.0 的调用接口。

## 4. 验收标准

- 支持至少 3 种不同类型的数据源 (HTML Scrape, RSS, API)。
- 连续运行 24 小时无崩溃。
- 数据重复率 < 5%。

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
