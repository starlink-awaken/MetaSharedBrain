---
Type: RFC
ID: RFC-OBSERVABILITY
Status: DRAFT
Strategy: Cross-cutting
Pack: ARGUS-v1
Version: '1.0'
Owner: '@Scribe-'
Authority: 04-governance/02-protocols/RFC.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L3
---


> Meta-Mechanism Reference: 06-context/30-areas/rfc/active/rfc-discussion-to-protocol-mechanism-20260216.md

## 0. 形式化摘要 ≝

```
Rfcobservabilityv120260216 ≝ { ... }
```


# RFC: System Observability & Monitoring Framework v1.0


**Target Layer**: L4 (基础设施层)  
**Impact**: 🟠 MEDIUM  
**Depends On**: RFC_AGENT_PROTOCOL_v1

---

## 1. 目标 (Objective)

建立**完整的可观测性框架**，使得系统运维者能够：
- 追踪跨层请求完整链路（分布式追踪）
- 收集关键性能指标（metrics）
- 聚合结构化日志（logging）
- 检测异常 & 告警（alerting）

---

## 2. 背景与问题 (Background)

### 现状
- L4 基础设施缺乏中央化日志 & 指标收集
- 难以诊断跨 Agent 的问题
- 无性能基线 & 趋势分析

### 观察
生产环境的核心需求：**You can't manage what you can't measure.**

---

## 3. 前置依赖 (Prerequisites)

```
RFC_AGENT_PROTOCOL_v1              (Adds request_id tracing field)
L4: hive.md                        (Central collection point)
```

---

## 4. 可观测性三柱 (Three Pillars of Observability)

### 4.1 分布式追踪 (Distributed Tracing)

```
Request lifecycle with tracing:

Agent-1                          Hive                       Agent-2
   |                             |                            |
   |--- REQUEST (id=abc) ------→ |                            |
   |     (trace_id=abc)          |--- DISPATCH (span=def) --→ |
   |                             |   (parent_id=abc)         |
   |                             |                            | (executing)
   |                             |                            |
   |                             |← RESPONSE (id=def) -------|
   |← ACK (id=abc) -------------- |                            |
   |                             |                            |

Spans generated:
- request_sent (Agent-1): 10:00:00.000
- request_received (Hive): 10:00:00.001 (latency: 1ms)
- dispatch_routed (Hive): 10:00:00.002 (latency: 1ms)
- capability_executed (Agent-2): 10:00:00.003-10:00:01.503 (duration: 1.5s)
- response_sent (Agent-2): 10:00:01.503
- response_received (Hive): 10:00:01.504
- ack_sent (Hive): 10:00:01.505

Trace Summary:
- Total E2E latency: 1.5s
- Critical path: capability_executed
- Overhead: 5ms
```

### 4.2 Span Data Structure

```yaml
Span:
  trace_id: "uuid"                # Links all related spans
  span_id: "uuid"                 # This span's ID
  parent_span_id: "uuid" | null   # Parent (if any)
  
  name: "human-readable-name"
  kind: "SEND" | "RECEIVE" | "EXECUTE" | "QUEUE" | "WAIT"
  
  timestamps:
    start: ISO-8601
    end: ISO-8601
    duration_ms: 1500
  
  attributes:
    agent_id: "agent-1"
    capability_id: "data-analysis"
    result: "SUCCESS" | "FAILURE"
    
  events:                         # Important occurrences within span
    - timestamp: ISO-8601
      name: "checkpoint-1"
      attributes: {...}
  
  # Error if any
  error:
    message: "Timeout exceeded"
    code: "TIMEOUT"
    stack_trace: "..."
```

### 4.3 指标收集 (Metrics)

```yaml
Metrics:
  # Throughput
  - name: "requests_per_second"
    type: "counter"
    unit: "req/s"
    labels: {agent_id, capability_id, result}
    example: 125 req/s (successful), 3 req/s (failed)
  
  # Latency (percentiles)
  - name: "request_latency"
    type: "histogram"
    unit: "ms"
    buckets: [10, 50, 100, 500, 1000, 5000]
    example: p50=45ms, p95=340ms, p99=1200ms
  
  # Resource usage
  - name: "agent_memory_usage"
    type: "gauge"
    unit: "MB"
    labels: {agent_id}
    example: 512MB
  
  - name: "agent_cpu_percent"
    type: "gauge"
    unit: "%"
    labels: {agent_id}
    example: 8.5%
  
  # Error rates
  - name: "error_rate"
    type: "gauge"
    unit: "%"
    labels: {agent_id, error_type}
    example: 0.5% (timeout), 0.1% (permission denied)
  
  # Custom (Agent-specific)
  - name: "capability_X_duration"
    type: "histogram"
    unit: "ms"
    labels: {agent_id}
    example: Task-specific metric
```

### 4.4 日志聚合 (Logging)

```yaml
StructuredLog:
  timestamp: ISO-8601
  level: "DEBUG" | "INFO" | "WARN" | "ERROR" | "CRITICAL"
  
  # Context
  trace_id: "uuid"                # For correlation
  span_id: "uuid"
  agent_id: "agent-123"
  task_id: "task-abc"
  
  # Message
  message: "Task completed successfully"
  
  # Structured fields
  fields:
    status: "SUCCESS"
    duration_ms: 1234
    result_size_kb: 45
    error: null
    
  # Metadata
  source:
    file: "agent.py"
    line: 42
    function: "execute_task"
  
  environment:
    version: "1.0.0"
    region: "us-east-1"

# Example query:
SELECT *
FROM logs
WHERE trace_id = "abc123" AND level IN ("ERROR", "WARN")
ORDER BY timestamp DESC
```

---

## 5. 告警系统 (Alerting)

### 5.1 Alert Rules

```yaml
AlertRule:
  name: "high_error_rate"
  severity: "CRITICAL"
  
  # Condition
  condition:
    metric: "error_rate"
    labels: {agent_id: "agent-1"}
    operator: ">"
    threshold: 5.0  # %
    duration: "5m"  # Must exceed for 5 minutes
  
  # Action
  action:
    type: "notify"
    channels: ["@Scribe", "@Keeper", "slack-channel"]
    template: |
      Alert: High error rate on {{agent_id}}
      Error rate: {{error_rate}}%
      Duration: {{duration}}
      Trace IDs: {{sample_trace_ids}}

  # Suppression (avoid spam)
  suppression:
    enabled: true
    duration: "30m"  # Don't repeat same alert for 30m
```

### 5.2 Common Alert Patterns

```yaml
Alerts:
  - name: "agent_crash"
    condition: "heartbeat_missing > 10s"
    severity: "CRITICAL"
    action: "auto-restart + notify"
  
  - name: "high_latency"
    condition: "p99_latency > 5000ms"
    severity: "WARNING"
    action: "notify @Architect"
  
  - name: "memory_leak"
    condition: "memory_growth > 10MB/hour for 2h"
    severity: "WARNING"
    action: "notify @CTO"
  
  - name: "dependency_missing"
    condition: "capability_load_failure > 0"
    severity: "CRITICAL"
    action: "block new tasks + notify @Keeper"
```

---

## 6. 仪表板 (Dashboard)

### 6.1 System Overview Dashboard

```
┌──────────────────────────────────────────────────────────┐
│  SharedBrain System Health Dashboard                    │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  System Status: 🟢 HEALTHY                              │
│  Uptime: 45d 12h 23m                                    │
│  Agents Online: 42/50                                   │
│                                                          │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  Throughput          Errors (last 1h)    Latency (p95) │
│  ┌────────────┐     ┌────────────┐     ┌────────────┐  │
│  │ 245 req/s  │     │ 0.3%       │     │ 340ms      │  │
│  └────────────┘     └────────────┘     └────────────┘  │
│                                                          │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  Agent Resource Usage:                                  │
│  ┌─────────────────────────────────────────────────┐    │
│  │ agent-1 ████░░░░░░░ 45% CPU, 512MB mem         │    │
│  │ agent-2 ██░░░░░░░░░ 18% CPU, 256MB mem         │    │
│  │ agent-3 ███░░░░░░░░ 32% CPU, 384MB mem         │    │
│  └─────────────────────────────────────────────────┘    │
│                                                          │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  Recent Alerts:                                         │
│  - [12:30] ⚠️  High latency on agent-2 (p95: 1.2s)   │
│  - [12:25] ℹ️  Scheduled maintenance started          │
│  - [12:10] 🟢 agent-3 resumed from pause              │
│                                                          │
└──────────────────────────────────────────────────────────┘
```

### 6.2 Per-Agent Dashboard

```
┌──────────────────────────────────────────────────────────┐
│  Agent: agent-1 (claude-scientific)                     │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  Status: 🟢 ACTIVE                                      │
│  Version: 1.2.0                                         │
│  Capabilities: 5 (web-search, data-analysis, ...)      │
│                                                          │
│  Performance (24h):                                     │
│  Requests: 12,345 | Success: 99.8% | Avg Latency: 234ms│
│                                                          │
│  Error Timeline:                                        │
│  ┌──────────────────────────────────────────────┐       │
│  │ ○○○○●○○○●○○○○○○○○ 0.3% errors (2 in last 24h)      │
│  └──────────────────────────────────────────────┘       │
│                                                          │
│  Top Issues (last 24h):                                 │
│  1. timeout (1 occurrence)                             │
│  2. invalid_input (1 occurrence)                        │
│                                                          │
└──────────────────────────────────────────────────────────┘
```

---

## 7. 实现要点 (Implementation)

### 7.1 Instrumentation Points

```
Must instrument:
- ✅ Hive message dispatch (who did what)
- ✅ Agent capability execution (duration, result)
- ✅ Permission checks (allowed/denied)
- ✅ Errors and exceptions (type, code, stack)
- ✅ Resource usage (CPU, memory, network)
- ✅ Protocol events (negotiation, handshake)
```

### 7.2 Data Retention Policy

```
Tracing Data:
- Live traces: Keep for 24h (in-memory buffer)
- Archive traces: Keep for 90 days (cold storage)
- Sample: For high-volume operations, keep 1% sample

Metrics:
- Raw metrics (1-min resolution): 30 days
- Aggregated metrics (1-h resolution): 1 year
- Trend data: Keep forever

Logs:
- Application logs: 30 days
- Audit logs: 1 year (compliance)
- Error logs: 90 days (investigation)
```

---

## 8. 成功指标 (Success Criteria)

- [ ] Tracing latency overhead < 5% (vs baseline)
- [ ] Query latency (metrics/logs) < 2 seconds (p95)
- [ ] Alert detection time < 5 minutes
- [ ] 100% trace correlation across layers
- [ ] Zero data loss on system restart

---

## 9. 风险与缓解 (Risks)

| 风险 | 缓解 |
|:---|:---|
| Excessive metric cardinality | Limit label combinations, aggregate at source |
| Storage explosion | Retention policy + sampling + compression |
| Query performance | Indexes on trace_id, agent_id, timestamp |
| Privacy leak via logs | PII redaction + access control |

---

## 10. 演化路线 (Roadmap)

- **v1.0** (Q1 2026): Tracing + basic metrics + structured logging
- **v1.1** (Q2 2026): Alerting + dashboards + anomaly detection
- **v2.0** (Q3 2026): ML-based forecasting + capacity planning

---

**相关 RFC**:
- RFC_AGENT_PROTOCOL_v1 (provides tracing fields)
- RFC_HOT_LOADING_v1 (deployment observability)

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
