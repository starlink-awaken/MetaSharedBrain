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



# 🔭 SharedBrain Observability Dashboard

Streamlit dashboard for visualizing metrics collected by OTel and stored in Prometheus.

## 依赖

- `streamlit`
- `pandas`
- `requests`

## 启动

确保 Prometheus 正在运行 (默认 `localhost:9090`)。

```bash
cd Infrastructure/Observability
streamlit run dashboard.py
```

## 功能

- **LLM Metrics**: 请求速率、P95 延迟、Token 消耗。
- **RAG Metrics**: 检索请求速率。
- **System Health**: CPU/Memory 使用率 (需 OTel Collector hostmetrics)。
