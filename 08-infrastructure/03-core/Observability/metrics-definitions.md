---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 08-infrastructure/INDEX.md
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: L4
Constraint: REQUIRED
Author: '@Worker-Trae'
Context: RFC 3RA / RFC Synapse Protocol
D-1: Partially implemented (LLM errors tracked).
D-2: Implemented (LLM Latency, Throughput).
D-3: Implemented (Token usage).
D-4: Pending Phase 2 (Feedback Loop).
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



# 📊 Blueprint D-1~D-4 Metrics Definition (M6-5)

> **Status**: APPROVED  
> **Version**: 1.0  
> **Author**: @Worker-Trae  
> **Context**: RFC 3RA / RFC Synapse Protocol

本文档定义了 SharedBrain 生物神经系统的关键健康指标 (Vital Signs)，对应 Blueprint 的 D-1 至 D-4 维度。

---

## D-1: Stability (稳定性)

**目标**: 确保系统核心功能可用，错误率在可控范围内。

| Metric ID | Name | Prometheus Query | Threshold (Alert) |
|-----------|------|------------------|-------------------|
| **STAB-01** | **LLM Error Rate** | `sum(rate(llm_requests_total{status="error"}[5m])) / sum(rate(llm_requests_total[5m]))` | > 5% |
| **STAB-02** | **Agent Action Failure Rate** | `sum(rate(agent_action_exceptions_total[5m])) / sum(rate(agent_action_total[5m]))` | > 10% |
| **STAB-03** | **Collector Up** | `up{job="otel-collector"}` | == 0 |

---

## D-2: Performance (性能)

**目标**: 确保系统响应迅速，满足交互需求。

| Metric ID | Name | Prometheus Query | Threshold (Warning) |
|-----------|------|------------------|---------------------|
| **PERF-01** | **LLM P95 Latency** | `histogram_quantile(0.95, sum(rate(llm_request_duration_bucket[5m])) by (le))` | > 5000ms |
| **PERF-02** | **RAG Retrieval Latency** | `histogram_quantile(0.95, sum(rate(rag_query_duration_bucket[5m])) by (le))` | > 1000ms |
| **PERF-03** | **Throughput (RPM)** | `sum(rate(llm_requests_total[1m])) * 60` | N/A |

---

## D-3: Cost & Resource (成本与资源)

**目标**: 监控资源消耗，控制 Token 成本。

| Metric ID | Name | Prometheus Query | Threshold |
|-----------|------|------------------|-----------|
| **COST-01** | **Token Consumption Rate** | `sum(rate(llm_usage_total_tokens_total[1h])) * 60 * 60` | > 1M/hour |
| **RES-01** | **Memory Usage** | `process_resident_memory_bytes{service="sharedbrain"}` | > 2GB |
| **RES-02** | **CPU Usage** | `rate(process_cpu_seconds_total{service="sharedbrain"}[1m])` | > 80% |

---

## D-4: Quality (质量)

**目标**: 评估输出质量与相关性（Phase 1 阶段主要依赖人工/后处理）。

| Metric ID | Name | Implementation Note |
|-----------|------|---------------------|
| **QUAL-01** | **Retrieval Relevance** | 需结合 User Feedback 或 Golden Set 测试。 |
| **QUAL-02** | **Task Completion Rate** | 需在 Agent 层面埋点 `task.status` (Success/Fail)。 |

---

## Implementation Status

- [x] **D-1**: Partially implemented (LLM errors tracked).
- [x] **D-2**: Implemented (LLM Latency, Throughput).
- [x] **D-3**: Implemented (Token usage).
- [ ] **D-4**: Pending Phase 2 (Feedback Loop).
