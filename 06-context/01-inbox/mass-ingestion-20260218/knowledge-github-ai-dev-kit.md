---
owner: '@Worker-Antigravity'
status: DRAFT
created: '2026-02-19'
integration_target: SharedBrain Sensor/Actuator Network
genomic_role: BRIDGE
repository: databricks-solutions/ai-dev-kit
version: main
Status: DRAFT
Version: 1.0
Owner: TBD
Created: 2026-02-20
Layer: L3
Type: Documentation
Authority: 06-context/INDEX.md
---


# ai-dev-kit: Databricks Development Bridge

## L0: Formal Logic (Type & Contract Definitions)

### Core Abstraction
```
DatabricksDevKit ≝ {
  mcp_server: MCPServer,
  tools_registry: ToolsRegistry,
  spark_connector: SparkConnector,
  workspace_client: WorkspaceClient,
  job_orchestrator: JobOrchestrator,
  model_serving: ModelServingManager,
  rag_pipeline: RAGPipeline,
  state: IDLE | CONNECTED | EXECUTING | ERROR
}

MCPServer ≝ {
  name: string,
  version: string,
  capabilities: Capability[],
  tools: Tool[],
  transports: Transport[],  // stdio, http, websocket
  max_concurrent_requests: int,
  state: READY | BUSY | UNAVAILABLE
}

Tool ≝ {
  name: string,
  description: string,
  input_schema: JSONSchema,
  output_schema: JSONSchema,
  handler: Callable,
  requires_auth: AuthLevel,
  timeout: Duration,
  rate_limit: RateLimit
}

SparkSession ≝ {
  cluster_id: string,
  spark_version: string,
  node_type: string,
  num_workers: int,
  initialized: boolean,
  state: STARTING | RUNNING | TERMINATING | TERMINATED
}

Job ≝ {
  job_id: UUID,
  name: string,
  task_definition: TaskDefinition,
  schedule: Optional[ScheduleSpec],
  parameters: JobParameter[],
  state: NEW | PENDING | RUNNING | SUCCEEDED | FAILED | CANCELLED,
  created_at: ISO8601,
  updated_at: ISO8601
}

Dashboard ≝ {
  id: UUID,
  name: string,
  queries: Query[],
  visualizations: Visualization[],
  refresh_schedule: Duration,
  shared_with: User[]
}

Model ≝ {
  model_name: string,
  version: int,
  framework: FRAMEWORK_TYPE,  // PYFUNC, SKLEARN, SPARK_ML
  input_schema: Schema,
  output_schema: Schema,
  registered_timestamp: ISO8601,
  uri: ModelURI,
  tags: Tag[]
}

RAGConfig ≝ {
  documents: DocumentSource[],
  embedding_model: string,
  vector_store: VectorStoreConfig,
  llm_model: string,
  chunk_size: int,
  overlap: int,
  retriever_top_k: int
}
```

### State Machine
```
IDLE -> CONNECTED: authenticate(credentials)
CONNECTED -> EXECUTING: execute_tool(tool_request)
EXECUTING -> CONNECTED: tool_complete()
EXECUTING -> ERROR: tool_failure()
CONNECTED -> IDLE: disconnect()
ERROR -> CONNECTED: retry()
```

### Guarantees
- **Authentication**: OAuth2/PAT verified for all workspace access
- **Atomicity**: Spark jobs execute atomically; no partial commits
- **Auditability**: All API calls logged with user, timestamp, action
- **Resource Isolation**: Jobs confined to allocated cluster resources
- **Reproducibility**: RAG pipelines versioned, datasets immutable

---

## L1: Interface (API Contracts & Methods)

### MCP Tool Interface (Claude/Cursor/Windsurf Compatible)

```python
class DatabricksMCPServer:
  def __init__(self,
    workspace_url: str,
    token: str,
    debug: bool = False
  ) -> DatabricksMCPServer
  
  # SPARK EXECUTION TOOLS
  
  async def execute_spark_query(
    cluster_id: str,
    query: str,
    language: str = "sql"  # "sql", "python", "scala"
  ) -> QueryResult
    Description: Execute query on Databricks cluster
    Preconditions:
      - cluster active
      - query not empty
      - language valid
    Postconditions:
      - query executed
      - results cached
    Returns: QueryResult with schema and data
    Throws: ClusterNotReady, QueryError
  
  # JOB MANAGEMENT TOOLS
  
  async def create_databricks_job(
    name: str,
    cluster_id: str,
    task: TaskDefinition,
    schedule: Optional[ScheduleSpec] = None
  ) -> Job
    Description: Create and schedule Databricks job
    Returns: Job with ID
  
  async def get_job_runs(
    job_id: UUID,
    max_results: int = 50
  ) -> List[JobRun]
    Description: Retrieve run history for job
  
  # DASHBOARD & BI TOOLS
  
  async def create_dashboard(
    name: str,
    queries: List[QueryDefinition],
    refresh_interval: Duration = Duration(hours=1)
  ) -> Dashboard
    Description: Create BI dashboard from queries
    Returns: Dashboard with URL
  
  async def list_dashboards() -> List[Dashboard]
    Description: List accessible dashboards
  
  # MODEL SERVING TOOLS
  
  async def register_model(
    model_uri: str,
    model_name: str,
    framework: str
  ) -> Model
    Description: Register model in MLflow
  
  async def deploy_model_endpoint(
    model_name: str,
    version: int,
    compute_config: ComputeConfig
  ) -> ModelEndpoint
    Description: Deploy model as REST API endpoint
    Returns: Endpoint URL
  
  async def invoke_model(
    endpoint_name: str,
    input_data: Dict
  ) -> Dict
    Description: Call deployed model endpoint
  
  # RAG PIPELINE TOOLS
  
  async def configure_rag_pipeline(
    config: RAGConfig
  ) -> RAGPipeline
    Description: Set up RAG with documents, embeddings, LLM
    Returns: RAGPipeline ready for queries
  
  async def rag_query(
    pipeline_id: str,
    query: str,
    include_sources: bool = True
  ) -> RAGResult
    Description: Query RAG system
    Returns: Answer with citations
  
  # NOTEBOOK TOOLS
  
  async def create_notebook(
    path: str,
    language: str = "python",
    content: str = ""
  ) -> Notebook
    Description: Create Databricks notebook
  
  async def execute_notebook(
    notebook_path: str,
    parameters: Dict = {}
  ) -> NotebookResult
    Description: Execute notebook with parameters
  
  # FILE SYSTEM TOOLS
  
  async def upload_to_dbfs(
    local_path: str,
    dbfs_path: str
  ) -> FileUploadResult
    Description: Upload file to Databricks File System
  
  async def download_from_dbfs(
    dbfs_path: str,
    local_path: str
  ) -> FileDownloadResult
    Description: Download file from DBFS
```

### Supported Frameworks & Connectors

**Data Processing**:
```
- Apache Spark 3.x (DataFrame, SQL)
- Delta Lake (ACID transactions)
- Spark Streaming
- Structured Streaming
```

**ML/AI**:
```
- MLflow (model tracking)
- Model Serving (REST endpoints)
- AutoML (hyperparameter tuning)
- Databricks AI/BI (SQL-based ML)
```

**LLM Integration**:
```
- Foundational Models (LLaMA 2, Mistral)
- Model Serving with LLMs
- Vector stores (Pinecone, Milvus)
- LangChain integration
```

**IDE Compatibility**:
```
- Claude (via MCP)
- Cursor (MCP client)
- Windsurf (MCP client)
- VS Code (extension)
```

### Output Contract
```json
{
  "execution_context": {
    "cluster_id": "cluster-abc123",
    "workspace_url": "https://adb-abc.cloud.databricks.com",
    "execution_time_sec": 12.4,
    "timestamp": "2026-02-19T14:32:10Z"
  },
  "query_result": {
    "query": "SELECT COUNT(*) as transaction_count FROM transactions WHERE date > '2026-02-01'",
    "language": "sql",
    "rows_returned": 1,
    "schema": [
      {
        "name": "transaction_count",
        "type": "BIGINT"
      }
    ],
    "data": [
      {
        "transaction_count": 145230000
      }
    ]
  },
  "performance_metrics": {
    "compile_time_ms": 234,
    "execution_time_ms": 11840,
    "bytes_scanned": 5368709120,
    "bytes_returned": 8
  }
}
```

---

## L2: Narrative (Integration Stories & Workflows)

### Bridge Role in SharedBrain

**Purpose**: Data infrastructure abstraction layer. Bridges SharedBrain cortex/analysis to Databricks compute, model serving, and BI infrastructure. Enables seamless execution of complex data pipelines within IDE or chat environment.

**Data Flow**:
```
Input (user request: "Analyze trading performance")
  ↓
[IDE Integration] Claude/Cursor/Windsurf receives request
  ├─→ User invokes ai-dev-kit MCP tool
  ↓
[BRIDGE] ai-dev-kit.execute_spark_query()
  ├─→ Connect to Databricks workspace
  ├─→ Route query to active cluster
  ├─→ Execute (Spark SQL, Python, or Scala)
  ├─→ Fetch results
  ↓
[ANALYSIS] Return results to IDE
  ├─→ Display in editor
  ├─→ Create visualization dashboard
  ├─→ Generate insights via LLM
  ↓
Output (analysis dashboard + narrative insights)
```

### Integration Story: Interactive Data Analysis in IDE

**Scenario**: Data analyst uses Claude Code with ai-dev-kit to explore trading dataset interactively.

**Workflow**:
1. **User opens IDE** (e.g., VS Code with ai-dev-kit):
   ```
   User prompt: "What are the top 10 trading strategies by ROI?"
   ```

2. **Claude invokes ai-dev-kit tools**:
   ```python
   # Claude automatically calls:
   await databricks_mcp.execute_spark_query(
     cluster_id="prod-cluster-1",
     query="""
     SELECT 
       strategy_name,
       COUNT(*) as trade_count,
       AVG(pnl) as avg_pnl,
       SUM(pnl) / SUM(ABS(entry_amount)) * 100 as roi_pct
     FROM trading_history
     GROUP BY strategy_name
     ORDER BY roi_pct DESC
     LIMIT 10
     """,
     language="sql"
   )
   ```

3. **Results streamed to IDE**:
   ```
   ┌─────────────────────┬────────────┬──────────┬────────────┐
   │ strategy_name       │ trade_count│ avg_pnl  │ roi_pct    │
   ├─────────────────────┼────────────┼──────────┼────────────┤
   │ market_making_btc   │ 4,523      │ $234.50  │ 8.7%       │
   │ arb_eth_uniswap     │ 2,134      │ $120.30  │ 6.4%       │
   │ trend_following_alt │ 1,897      │ $87.20   │ 4.2%       │
   └─────────────────────┴────────────┴──────────┴────────────┘
   ```

4. **Claude analyzes and creates dashboard**:
   ```python
   # Claude calls dashboard creation
   await databricks_mcp.create_dashboard(
     name="Trading Strategy Performance",
     queries=[
       {
         "title": "ROI by Strategy",
         "query": "SELECT strategy_name, roi_pct FROM..."
       },
       {
         "title": "Daily P&L Trend",
         "query": "SELECT DATE(trade_date), SUM(pnl) FROM..."
       }
     ]
   )
   ```

5. **IDE displays results**:
   ```
   ✅ Dashboard created: https://adb-abc.cloud.databricks.com/sql/dashboards/abc123
   
   Top insights:
   - market_making_btc: 8.7% ROI (4,523 trades, avg +$234.50)
   - arb_eth_uniswap: 6.4% ROI (2,134 trades)
   - trend_following_alt: 4.2% ROI (1,897 trades)
   
   Recommendation: Focus on market making strategies.
   ```

### Integration Story: Automated ML Pipeline with RAG

**Scenario**: ML engineer wants to build automated retraining pipeline that documents itself.

**Workflow**:
1. **Create ML job via IDE**:
   ```python
   # Claude helps write/execute job creation
   await databricks_mcp.create_databricks_job(
     name="trading_model_retraining",
     cluster_id="ml-cluster",
     task={
       "type": "spark_python_task",
       "python_file": "/Workspace/ml/retrain_pipeline.py",
       "parameters": {
         "train_days": "30",
         "test_days": "7"
       }
     },
     schedule={
       "quartz_cron_expression": "0 0 * * *",  # daily at midnight
       "timezone_id": "America/New_York"
     }
   )
   ```

2. **Pipeline auto-logs documentation** (via RAG):
   ```python
   # In pipeline:
   pipeline_docs = f"""
   # Trading Model Retraining Pipeline
   
   ## Input Data
   - Training period: last 30 days
   - Test period: 7 days
   - Features: price_momentum, volatility, correlation
   
   ## Model
   - Algorithm: LightGBM
   - Hyperparameters: max_depth=8, num_leaves=31
   
   ## Results
   - Train AUC: 0.847
   - Test AUC: 0.821
   - Baseline AUC: 0.812
   
   ## Deployment
   - Model registered as: trading_model_v{version}
   - Endpoint deployed: trading-predictions
   - Expected latency: 45ms
   """
   
   # RAG indexing
   await databricks_mcp.rag_pipeline.index_document(
     name="trading_model_docs",
     content=pipeline_docs
   )
   ```

3. **Query documentation via RAG**:
   ```python
   # User asks: "What features does the trading model use?"
   await databricks_mcp.rag_query(
     pipeline_id="trading_docs_rag",
     query="What features does the trading model use?",
     include_sources=True
   )
   
   # Response:
   # "The trading model uses three main features:
   #  1. price_momentum - tracks 30-day price trend
   #  2. volatility - measures price dispersion
   #  3. correlation - tracks correlation with major indices
   #  
   #  Source: trading_model_docs/pipeline_results_2026-02-19"
   ```

### Integration Story: Model Serving for AstrBot

**Scenario**: AstrBot needs to invoke trading models (hosted on Databricks) to answer user queries about market predictions.

**Workflow**:
1. **Register & deploy model** (via IDE):
   ```python
   await databricks_mcp.register_model(
     model_uri="runs:/abc123def456/model",
     model_name="btc_price_predictor",
     framework="sklearn"
   )
   
   endpoint = await databricks_mcp.deploy_model_endpoint(
     model_name="btc_price_predictor",
     version=1,
     compute_config={
       "scale_to_zero_enabled": True,
       "max_provisioned_throughput": 100,
       "num_workers": 2
     }
   )
   # Endpoint: https://adb-abc.cloud.databricks.com/serving-endpoints/btc-price-predictor
   ```

2. **AstrBot queries endpoint**:
   ```
   User (Discord): "Will BTC go up or down in the next hour?"
   
   AstrBot processes:
   - Gathers current market data
   - Invokes Databricks model endpoint
   ```

3. **Model serving inference**:
   ```python
   prediction = await databricks_mcp.invoke_model(
     endpoint_name="btc-price-predictor",
     input_data={
       "price": 45320,
       "volatility": 0.023,
       "momentum": 0.15,
       "volume_ratio": 1.2
     }
   )
   
   # Response:
   # {
   #   "prediction": "UP",
   #   "confidence": 0.73,
   #   "model_version": "1",
   #   "latency_ms": 45
   # }
   ```

4. **AstrBot formats response**:
   ```
   🚀 **BTC Price Prediction (Next Hour)**
   
   **Prediction**: UP 📈
   **Confidence**: 73%
   
   **Reasoning**:
   - Momentum positive (+15%)
   - Volume elevated (1.2x avg)
   - Volatility moderate (2.3%)
   
   ⚠️ Disclaimer: Past performance does not guarantee future results.
   ```

### Integration Story: Spark Job Orchestration

**Scenario**: Cortex needs to run complex multi-step data pipeline (cleaning, feature engineering, aggregation).

**Workflow**:
1. **User via Claude**: "Run daily data pipeline"

2. **Claude orchestrates via ai-dev-kit**:
   ```python
   # Step 1: Execute Spark SQL for data cleaning
   result_1 = await databricks_mcp.execute_spark_query(
     cluster_id="prod-cluster",
     query="""
     CREATE OR REPLACE TEMP VIEW cleaned_trades AS
     SELECT * FROM trades
     WHERE amount > 0
       AND timestamp > CURRENT_TIMESTAMP - INTERVAL '24 hours'
       AND exchange NOT IN ('unknown', 'test')
     """,
     language="sql"
   )
   
   # Step 2: Feature engineering (Python)
   result_2 = await databricks_mcp.execute_spark_query(
     cluster_id="prod-cluster",
     query="""
     import pyspark.sql.functions as F
     
     df_features = spark.sql("SELECT * FROM cleaned_trades")
     df_features = df_features.withColumn(
       "log_amount", F.log(F.col("amount"))
     ).withColumn(
       "hour_of_day", F.hour(F.col("timestamp"))
     )
     
     df_features.write.mode("overwrite").parquet("/dbfs/features/daily")
     """,
     language="python"
   )
   
   # Step 3: Aggregation (SQL)
   result_3 = await databricks_mcp.execute_spark_query(
     cluster_id="prod-cluster",
     query="""
     SELECT
       DATE(timestamp) as trade_date,
       exchange,
       COUNT(*) as trade_count,
       SUM(amount) as total_volume,
       AVG(log_amount) as avg_log_amount
     FROM '/dbfs/features/daily'
     GROUP BY DATE(timestamp), exchange
     """,
     language="sql"
   )
   ```

3. **Results automatically logged**:
   ```
   ✅ Pipeline completed in 3m 24s
   
   - Step 1 (Cleaning): 1,247,000 trades → 1,198,000 valid
   - Step 2 (Features): Added 12 engineered features
   - Step 3 (Aggregation): 47 result rows
   
   Output: /dbfs/aggregates/daily/2026-02-19/
   ```

### Deployment Pattern: IDE-First Development

**Architecture**:
```
Developer IDE (Claude/Cursor/Windsurf)
  │
  └─→ [MCP Client] Forwards tool calls
        │
        ├─→ execute_spark_query
        ├─→ create_job
        ├─→ deploy_model
        ├─→ rag_query
        ├─→ create_dashboard
        └─→ invoke_model
              │
              └─→ [ai-dev-kit MCP Server]
                    ├─→ Workspace Authentication
                    ├─→ Spark Cluster Routing
                    ├─→ Job Orchestration
                    ├─→ Model Registry
                    └─→ RAG Pipeline
                          │
                          └─→ Databricks Workspace
                              ├─→ Clusters
                              ├─→ Jobs
                              ├─→ Models
                              ├─→ Dashboards
                              └─→ DBFS
```

**Pseudo-code**:
```python
# In cortex.py
async def databricks_bridge():
  # Initialize connection
  bridge = await DatabricksMCPServer(
    workspace_url="https://adb-abc.cloud.databricks.com",
    token=get_token()
  )
  
  # Subscribe to cortex analysis requests
  while True:
    request = await analysis_queue.get()
    
    # Route to appropriate Databricks tool
    if request.type == "data_query":
      result = await bridge.execute_spark_query(
        cluster_id="default",
        query=request.query,
        language="sql"
      )
    elif request.type == "model_inference":
      result = await bridge.invoke_model(
        endpoint_name=request.model_name,
        input_data=request.features
      )
    elif request.type == "rag_question":
      result = await bridge.rag_query(
        pipeline_id="shared_docs",
        query=request.question
      )
    
    # Return results
    await results_queue.put(result)
```

### Performance & Scalability

**Throughput**:
- **Query execution**: 100ms - 10s (depends on query complexity and cluster size)
- **Model inference**: 20-100ms (REST endpoint)
- **RAG queries**: 200-500ms (retrieval + LLM synthesis)
- **Dashboard refresh**: 1-5 sec (depends on query complexity)

**Resource Constraints**:
- Cluster size: 1-100+ workers (auto-scaling available)
- Job parallelism: Limited by cluster worker count
- Model serving: Scales via endpoint workers

**Availability**:
- Workspace: 99.9% SLA (Databricks managed)
- Clusters: Auto-restart on failure
- Model endpoints: Multi-replica for HA

---

## L3: SharedBrain Integration Touchpoints

| Component | Interaction | Data Flow |
|-----------|------------|-----------|
| **Cortex** | Analytics & BI queries | Analysis request → Spark SQL → Results |
| **hummingbot** | Trade analysis & backtesting | Trade data → Spark → Performance metrics |
| **AstrBot** | Model predictions for user queries | Query → Model endpoint → Response |
| **RAG-Anything** | Document indexing & analysis | Documents → Databricks RAG → Retrieval |
| **free-llm-api-resources** | Model serving integration | Model → Endpoint → API routing |

---

## Configuration & Deployment

**Docker Compose**:
```yaml
ai-dev-kit:
  image: databricks/ai-dev-kit:latest
  environment:
    DATABRICKS_HOST: "https://adb-abc.cloud.databricks.com"
    DATABRICKS_TOKEN: "${DATABRICKS_TOKEN}"
    MCP_TRANSPORT: "stdio"  # or "http"
    DEBUG: "false"
  volumes:
    - ./notebooks:/app/notebooks
    - ./scripts:/app/scripts
  expose:
    - 8080  # HTTP transport (if enabled)
```

**SharedBrain Activation**:
```yaml
bridges:
  - name: ai-dev-kit
    image: databricks/ai-dev-kit:latest
    role: databricks-bridge
    dependencies:
      - cortex
      - hummingbot
      - astrbot
    environment:
      WORKSPACE_URL: "${DATABRICKS_HOST}"
      TOKEN_PATH: "/secrets/databricks_token"
    triggers:
      - cortex.analysis_request
      - cortex.model_inference_request
      - rag_anything.rag_query_requested
```

**IDE Integration**:
```
# VS Code settings.json
{
  "claude.mcpServers": {
    "databricks": {
      "command": "docker",
      "args": ["run", "-it", "--rm", "databricks/ai-dev-kit:latest"],
      "env": {
        "DATABRICKS_HOST": "https://adb-abc.cloud.databricks.com",
        "DATABRICKS_TOKEN": "${env:DATABRICKS_TOKEN}"
      }
    }
  }
}
```

---

## Genomic Contribution

**Organ Type**: Motor actuator + sensory bridge (neural interface to external compute)

**Biological Analogy**: Like the corpus callosum bridging left and right brain hemispheres, ai-dev-kit bridges SharedBrain's cognitive processes to Databricks' external compute infrastructure, enabling delegation of heavy analytical and ML workloads while maintaining unified decision-making.

**Frequency**: Event-driven (on demand for analysis, continuous for model serving)

**Signal Strength**: Critical for complex data analysis and model serving; direct influence on trading decisions and threat analysis.
