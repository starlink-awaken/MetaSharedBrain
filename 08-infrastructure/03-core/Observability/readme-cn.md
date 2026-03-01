---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Codex'
Authority: 08-infrastructure/INDEX.md
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: L4
Constraint: REQUIRED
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



# M6 可观测性平面模块中文说明文档

> **模块编号**: M6  
> **模块名称**: Observability Plane (可观测性平面)  
> **负责人**: @Worker-Trae  
> **创建时间**: 2026-02-13  
> **状态**: 开发中  

---

## 模块概述

M6 可观测性平面模块是 SharedBrain 生物神经系统的遥测基础设施，提供统一的指标、追踪和日志收集能力。该模块基于 OpenTelemetry 标准，实现对系统运行状态的全面监控和度量。

### 核心目标

- **系统可见性**: 提供系统运行状态的实时可见性
- **性能监控**: 监控关键性能指标和延迟
- **质量度量**: 量化系统决策质量和知识指标
- **异常检测**: 自动检测和告警系统异常

---

## 架构设计

### 统一遥测架构

```
┌─────────────────────────────────────────────────────┐
│                Application Layer                    │
│  ┌─────────────────────────────────────────────┐   │
│  │  Instrumentation Points                     │   │
│  │  - LLM Calls (Tokenize/Prompt/Infer/Post)  │   │
│  │  - Vector DB Queries (k, latency, dist)    │   │
│  │  - Agent Runs (decisions, tools, success)  │   │
│  └─────────────────────────────────────────────┘   │
├─────────────────────────────────────────────────────┤
│                Collection Layer                     │
│  ┌─────────────────────────────────────────────┐   │
│  │  OpenTelemetry Collector                    │   │
│  │  - OTLP Receiver                           │   │
│  │  - Prometheus Exporter                     │   │
│  │  - Batch Processing                        │   │
│  └─────────────────────────────────────────────┘   │
├─────────────────────────────────────────────────────┤
│                Backend Layer                        │
│  ┌─────────────────────────────────────────────┐   │
│  │  Storage & Processing                       │   │
│  │  - Metrics: Prometheus / VictoriaMetrics   │   │
│  │  - Traces: Jaeger                          │   │
│  │  - Logs: SQLite Audit Log                  │   │
│  └─────────────────────────────────────────────┘   │
├─────────────────────────────────────────────────────┤
│                Presentation Layer                   │
│  ┌─────────────────────────────────────────────┐   │
│  │  Visualization & Alerting                   │   │
│  │  - Dashboard: Streamlit / Textual          │   │
│  │  - Alerts: macOS Notifications             │   │
│  │  - Reports: Nightly Validation             │   │
│  └─────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────┘
```

---

## 核心功能

### 1. 指标收集 (Metrics Collection)

**功能描述**: 收集系统运行的各项指标

**技术实现**:
- OpenTelemetry 指标收集
- Prometheus 格式导出
- 自定义业务指标

**指标分类**:
- **治理健康**: RFC 合规率, 策略违规次数, 审计日志完整性
- **决策质量**: 检索准确率, 一致性分数, 幻觉率
- **知识指标**: 索引大小, 检索成功率, 陈旧内容比率, 增长率
- **Agent 进化**: 任务成功率, 协作效率, 平均响应时间

**接口**:
```python
from opentelemetry import metrics

meter = metrics.get_meter(__name__)
request_counter = meter.create_counter("sb.requests.total")
request_counter.add(1, {"method": "POST", "endpoint": "/query"})
```

### 2. 调用追踪 (Distributed Tracing)

**功能描述**: 追踪请求在系统中的完整调用链

**技术实现**:
- OpenTelemetry 追踪
- 分段追踪 (Tokenize/Prompt/Inference/Post)
- 跨服务追踪上下文传递

**追踪点**:
- LLM 调用分段追踪
- 向量数据库查询追踪
- Agent 执行追踪
- RAG 检索追踪

**接口**:
```python
from opentelemetry import trace

tracer = trace.get_tracer(__name__)
with tracer.start_as_current_span("llm_inference") as span:
    span.set_attribute("model", "qwen2.5-3b")
    span.set_attribute("input_tokens", len(input_text))
    # 执行推理
```

### 3. 质量验证 (Quality Validation)

**功能描述**: 定期验证系统质量指标

**技术实现**:
- 夜间批处理验证
- Precision@k, Recall@k, MRR 计算
- 嵌入漂移检测

**验证任务**:
- 每日验证查询 → precision@k, recall@k, MRR
- 均值 NN 距离、范数分布、PCA 投影变化检测

**接口**:
```python
quality_validator = QualityValidator()
metrics = quality_validator.validate_retrieval_quality(
    queries=test_queries,
    k_values=[5, 10, 20]
)
```

### 4. 仪表盘 (Dashboard)

**功能描述**: 提供可视化的系统状态展示

**技术实现**:
- Streamlit 或 Textual 界面
- 实时指标展示
- 历史趋势分析

**展示内容**:
- 系统健康状态
- 关键指标趋势
- 告警信息
- 性能瓶颈分析

### 5. 告警机制 (Alerting)

**功能描述**: 异常检测和告警通知

**技术实现**:
- 阈值告警
- macOS 通知系统
- 告警聚合和抑制

**告警类型**:
- 性能下降告警
- 错误率上升告警
- 资源使用告警
- 安全事件告警

---

## 度量维度映射

根据 Blueprint §4 的 4 个度量维度：

| Blueprint 维度 | 采集指标 | 审计频率 | 说明 |
|---------------|---------|---------|------|
| D-1 治理健康 | RFC 合规率, 策略违规次数, 审计日志完整性 | 每日 | 治理框架执行情况 |
| D-2 决策质量 | 检索准确率, 一致性分数, 幻觉率 | 每 6 小时 | 系统智能水平 |
| D-3 知识指标 | 索引大小, 检索成功率, 陈旧内容比率, 增长率 | 每日 | 知识库健康度 |
| D-4 Agent 进化 | 任务成功率, 协作效率, 平均响应时间 | 每小时 | Agent 能力发展 |

---

## 快速开始

### 环境准备

```bash
# 安装依赖
pip install opentelemetry-sdk opentelemetry-exporter-otlp prometheus-client

# 启动可观测性后端 (开发模式)
docker-compose -f observability-dev.yml up -d
```

### 基本使用

```python
from Infrastructure.Observability.setup import setup_telemetry

# 初始化遥测
setup_telemetry(
    service_name="sharedbrain-core",
    endpoint="http://localhost:4317"
)

# 使用预配置的指标和追踪
from Infrastructure.Observability.metrics import get_metrics
from Infrastructure.Observability.tracing import traced_function

# 记录自定义指标
metrics = get_metrics()
metrics.record_llm_call(model="qwen2.5-3b", tokens=512, latency=0.8)

# 添加追踪装饰器
@traced_function("rag_query")
def perform_rag_query(query: str):
    # 执行 RAG 查询
    pass
```

---

## 配置选项

| 配置项 | 默认值 | 说明 |
|--------|--------|------|
| OTEL_EXPORTER_OTLP_ENDPOINT | http://localhost:4317 | OTLP 导出端点 |
| METRICS_COLLECTION_INTERVAL | 30s | 指标收集间隔 |
| TRACE_SAMPLING_RATIO | 1.0 | 追踪采样比例 |
| DASHBOARD_REFRESH_INTERVAL | 10s | 仪表盘刷新间隔 |
| ALERT_EVALUATION_INTERVAL | 1m | 告警评估间隔 |

---

## 最佳实践

1. **分层埋点**: 在不同层次添加遥测点
2. **业务指标**: 定义与业务目标相关的指标
3. **告警阈值**: 设置合理的告警阈值避免噪音
4. **数据保留**: 管理遥测数据的保留策略
5. **性能影响**: 平衡遥测详细程度与性能影响

---

## 故障排除

### 常见问题

**Q: 遥测数据未显示**
A: 检查 OTLP 端点是否可达，确认遥测配置正确

**Q: 性能下降明显**
A: 检查追踪采样率，考虑降低采样率或异步收集

**Q: 告警过于频繁**
A: 调整告警阈值和评估频率

### 调试命令

```bash
# 检查遥测服务状态
python -m Infrastructure.Observability.health_check

# 查看当前指标
curl http://localhost:8000/metrics

# 启动本地仪表盘
python -m Infrastructure.Observability.dashboard
```

---

**文档更新时间**: 2026-02-13  
**模块负责人**: @Worker-Trae  
**遥测标准版本**: v1.0
**格式优化**: 2026-02-14 (TC-4)