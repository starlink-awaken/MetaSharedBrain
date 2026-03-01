import time
from datetime import datetime, timedelta

import pandas as pd
import requests
import streamlit as st

# Page Config
st.set_page_config(page_title="SharedBrain Observability", page_icon="🔭", layout="wide")

st.title("🔭 SharedBrain Observability Dashboard")

# Sidebar Configuration
st.sidebar.header("Configuration")
prometheus_url = st.sidebar.text_input("Prometheus URL", "http://localhost:9090")
time_range_minutes = st.sidebar.slider("Time Range (Minutes)", 5, 60, 30)
refresh_interval = st.sidebar.number_input("Refresh Interval (seconds)", 5, 60, 10)

def query_prometheus(query, start_time, end_time, step=15):
    """
    Query Prometheus API for range data.
    """
    try:
        response = requests.get(
            f"{prometheus_url}/api/v1/query_range",
            params={
                "query": query,
                "start": start_time.timestamp(),
                "end": end_time.timestamp(),
                "step": step
            }
        )
        response.raise_for_status()
        data = response.json()

        if data["status"] != "success":
            st.error(f"Prometheus Query Failed: {data.get('error')}")
            return pd.DataFrame()

        results = []
        for result in data["data"]["result"]:
            metric = result["metric"]
            # Create a label string from metric tags
            label = ", ".join([f"{k}={v}" for k, v in metric.items() if k != "__name__"])
            if not label:
                label = "value"

            for value in result["values"]:
                results.append({
                    "time": datetime.fromtimestamp(float(value[0])),
                    "value": float(value[1]),
                    "label": label
                })

        return pd.DataFrame(results)

    except Exception as e:
        st.error(f"Error querying Prometheus: {e}")
        return pd.DataFrame()

# Time Calculation
end_time = datetime.now()
start_time = end_time - timedelta(minutes=time_range_minutes)

# Tabs
tab1, tab2, tab3 = st.tabs(["🤖 LLM Metrics", "📚 RAG Metrics", "🖥️ System Health"])

with tab1:
    st.header("LLM Performance")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("LLM Request Rate (req/min)")
        # Query: Rate of requests per minute by model
        df_req = query_prometheus(
            "sum(rate(llm_requests_total_total[1m])) by (model) * 60",
            start_time, end_time
        )
        if not df_req.empty:
            st.line_chart(df_req, x="time", y="value", color="label")
        else:
            st.info("No data for LLM Request Rate")

    with col2:
        st.subheader("LLM P95 Latency (ms)")
        # Query: P95 Latency
        df_lat = query_prometheus(
            "histogram_quantile(0.95, sum(rate(llm_request_duration_bucket[5m])) by (le, model))",
            start_time, end_time
        )
        if not df_lat.empty:
            st.line_chart(df_lat, x="time", y="value", color="label")
        else:
            st.info("No data for LLM Latency")

    st.subheader("Token Usage (Total)")
    # Query: Total tokens used
    df_tokens = query_prometheus(
        "sum(increase(llm_usage_total_tokens_total[1m])) by (model)",
        start_time, end_time
    )
    if not df_tokens.empty:
        st.bar_chart(df_tokens, x="time", y="value", color="label")
    else:
        st.info("No data for Token Usage")

with tab2:
    st.header("RAG Retrieval Performance")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("RAG Queries (req/min)")
        df_rag_q = query_prometheus(
            "sum(rate(rag_query_total_total[1m])) by (kb) * 60",
            start_time, end_time
        )
        if not df_rag_q.empty:
            st.line_chart(df_rag_q, x="time", y="value", color="label")
        else:
            st.info("No data for RAG Queries")

    with col2:
        st.subheader("Avg Documents Retrieved")
        # Need to implement a histogram or counter for retrieved count to average properly
        # For now, let's just show total count if available as a metric
        pass

with tab3:
    st.header("System Health")
    st.markdown("Metrics from OTel Collector Hostmetrics Receiver")

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("CPU Usage (%)")
        df_cpu = query_prometheus(
            "100 - (avg by (cpu) (rate(system_cpu_time_seconds_total{state='idle'}[1m])) * 100)",
            start_time, end_time
        )
        if not df_cpu.empty:
            st.line_chart(df_cpu, x="time", y="value", color="label")

    with col2:
        st.subheader("Memory Usage (Bytes)")
        df_mem = query_prometheus(
            "system_memory_usage_bytes{state='used'}",
            start_time, end_time
        )
        if not df_mem.empty:
            st.line_chart(df_mem, x="time", y="value", color="label")

# Auto-refresh logic (basic)
time.sleep(1) # just to yield
st.empty() # Placeholder
