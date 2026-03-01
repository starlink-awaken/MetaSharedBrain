---
owner: '@Worker-Antigravity'
status: DRAFT
created: 2026-02-18
Status: DRAFT
Version: 1.0
Owner: TBD
Created: 2026-02-20
Layer: L3
Type: Documentation
Authority: 06-context/INDEX.md
---


# Unstract: Reverse Modeling Analysis

## L1: Core Capabilities

### 1.1 Data Extraction & Retrieval
- **Unstructured Document Processing**: Transforms raw documents (PDF, images, text) into structured JSON/CSV
- **LLM-Powered Extraction**: Uses prompt engineering with OpenAI, Anthropic, Azure, VertexAI, Bedrock
- **No-Code Prompt Studio**: Visual interface for iterating extraction prompts with real-time validation
- **Multi-format Support**: PDF, DOCX, images, scanned documents via X2Text service
- **Vector Embedding Integration**: Supports Qdrant, Weaviate, Pinecone, Milvus, pgvector for semantic search
- **Hybrid Search**: Combines keyword + semantic search for precise retrieval

### 1.2 Pipeline Architecture
- **Workflow Studio**: Drag-and-drop ETL/API pipeline builder
- **Task Queuing**: RabbitMQ-based async processing with specialized queues
- **Scaling Model**: Horizontal scaling via microservices, auto-scaling worker pools
- **State Management**: PostgreSQL with pgvector for embedding storage + metadata
- **Caching Layer**: Redis for session management, log streaming, rate limiting

### 1.3 Security & Compliance
- **Zero-Trust Model**: In-memory data processing, no permanent persistence of sensitive data
- **Containerized Tools**: Each processing tool runs in isolated container with least-privilege sandbox
- **Dynamic Resource Management**: Ephemeral containers (create → execute → destroy)
- **Encryption at Rest**: Credential management with encrypted storage
- **Multi-tenancy**: Schema-based isolation via PostgreSQL

### 1.4 Integration Capabilities
- **LLM Provider Abstraction**: Unified SDK bridge supporting multiple providers with automatic failover
- **Connector Framework**: 15+ connectors (S3, GCS, Snowflake, BigQuery, databases)
- **REST API**: Full Django DRF API for workflow management and execution
- **SDK/Tool Framework**: Language-agnostic tool development via standardized manifest contracts

---

## L2: Design Patterns & Architecture

### 2.1 System Layering

```
Application Layer (Frontend + 6 Backend Services)
    ↓
Persistence Layer (PostgreSQL + Redis + RabbitMQ + MinIO)
    ↓
Tool Execution Layer (Containerized Processing)
    ↓
External Integrations (LLMs, VectorDBs, ETL Connectors)
```

### 2.2 Service Architecture

| Service | Role | Tech Stack | Port |
|---------|------|-----------|------|
| **Frontend** | Prompt/Workflow Studios | React 18 + Ant Design | 3000/80 |
| **Backend** | Multi-tenant API, Workflow orchestration | Django 4.2 + DRF | 8000 |
| **Platform Service** | Tool config, usage tracking, auth gateway | Flask | 3001 |
| **Prompt Service** | LLM orchestration, SDK bridge | Flask | custom |
| **Runner Service** | Container lifecycle management | Python + Docker API | 5002 |
| **X2Text Service** | Document format conversion | Flask | custom |
| **Tool Sidecar** | Real-time logging, health monitoring | Python | container |

### 2.3 Data Flow Pattern

```
Document Input
    ↓
X2Text Service (Format Conversion)
    ↓
Prompt Studio/LLM Processing
    ↓
Structure Tool (Schema Enforcement)
    ↓
Classifier Tool (Categorization)
    ↓
Vector Embedding + Storage
    ↓
Output (JSON/CSV/API Deployment)
```

### 2.4 Tool Execution Lifecycle

1. **Registration**: Tool manifest discovery via container registry
2. **Container Spawning**: Fresh ephemeral container with resource limits
3. **Input Protocol**: JSON stdin payload with document + config
4. **Real-time Monitoring**: Sidecar streams logs to Redis, detects hangs
5. **Output Protocol**: Structured JSON stdout response
6. **Cleanup**: Immediate container destruction, resource release

### 2.5 Async Task Architecture

**Celery Queues** (auto-scaling workers):
- `celery logs`: High-throughput log streaming
- `celery api deployments`: API execution tasks
- `celery pipelines`: ETL pipeline runs
- `celery pipeline files`: Batch file processing

### 2.6 Key Design Patterns

| Pattern | Implementation | Benefit |
|---------|---|---------|
| **Microservices** | 6+ independent services + orchestrator | Horizontal scaling, isolation |
| **Async Processing** | Celery + RabbitMQ | Non-blocking pipelines, queue management |
| **Containerization** | Docker for every tool | Security, reproducibility, resource limits |
| **Schema Multi-tenancy** | PostgreSQL org-level isolation | Data security, scaling efficiency |
| **Provider Abstraction** | Unified SDK layer | Vendor lock-in prevention, cost optimization |
| **Real-time Monitoring** | Sidecar + Redis pub/sub | Observability without isolation compromise |

---

## L3: Integration Hooks & Extension Points

### 3.1 API Contracts

#### Workflow Execution API
```
POST /api/workflow/{id}/execute
Content-Type: application/json

{
  "documents": [{
    "id": "doc_123",
    "path": "s3://bucket/file.pdf",
    "config": {...}
  }],
  "callback_url": "https://yourapp.com/webhook"
}

Response:
{
  "execution_id": "exec_456",
  "status": "queued",
  "task_id": "celery_789"
}
```

#### Tool Manifest Contract
```json
{
  "name": "text-extractor",
  "display_name": "PDF Text Extractor",
  "input_types": ["application/pdf", "image/*"],
  "output_types": ["application/json"],
  "variables": {
    "ocr_language": {
      "type": "string",
      "default": "eng"
    }
  }
}
```

### 3.2 SDK Integration Points

- **LLM SDK**: OpenAI, Anthropic, Azure, Vertex, Bedrock clients
- **Vector SDK**: Qdrant, Weaviate, Pinecone, pgvector, Milvus
- **Connector SDK**: S3, GCS, Snowflake, BigQuery, PostgreSQL, MySQL
- **Tool Registry**: Custom tool registration + discovery

### 3.3 Plugin Architecture

#### Custom Tool Development
- **Language Agnostic**: Any language via Docker
- **Input/Output**: JSON stdin/stdout protocol
- **Configuration**: Environment variables + JSON config injection
- **Manifest**: YAML descriptor for UI registration
- **Scaling**: Auto-scaling worker pool integration

#### Prompt Studio Extension
- Custom validators for extraction output
- Custom formatters for structured output
- Custom visualizers for preview pane

### 3.4 Observable Hooks

**Metrics/Events**:
- Tool execution duration, success rate, cost per document
- LLM token usage, embedding costs
- Queue depth, worker utilization
- Extraction accuracy metrics

**Webhooks**:
- Workflow completion (success/failure)
- Document processing milestones
- Error notifications with context

### 3.5 Configuration Schema

```yaml
# connector_auth_v2: Multi-provider credential management
connector:
  type: "s3" | "gcs" | "snowflake" | ...
  credentials:
    encrypted: true
    provider: "aws_secrets_manager" | "vault"

# tool_instance_v2: Tool deployment configuration
tool_instance:
  tool_id: "text-extractor"
  config:
    ocr_language: "eng"
    max_pages: 100

# pipeline_v2: ETL workflow definition
pipeline:
  name: "invoice_extraction"
  steps:
    - tool: "text-extractor"
      inputs: { document: "$.file" }
    - tool: "classifier"
      inputs: { text: "$.extraction_output.text" }
    - connector: "snowflake"
      query: "INSERT INTO invoices VALUES (...)"
```

---

## L4: Phase 4 Retrieval Optimization Insights

### **CRITICAL FOR PHASE 4**: Extraction-to-Retrieval Pipeline

**Problem**: Traditional RAG searches unstructured text. Unstract solves **structured extraction → semantic search → retrieval**.

### 4.1 Enhanced Retrieval through Structured Extraction

1. **Pre-extraction Structuring**: Documents → extracted JSON (key fields, relationships)
2. **Semantic Embeddings**: Structured data → vector embeddings
3. **Hybrid Queries**: Keyword (on structured fields) + semantic (on embeddings)
4. **Relationship Graph**: Entity linking between extracted documents

**Phase 4 Application**:
```
SharedBrain Retrieval Pipeline
  ↓
Unstract Extraction
  (PDFs/images → structured JSON + embeddings)
  ↓
Vector Store (pgvector/Qdrant)
  (Indexed structured data + embeddings)
  ↓
Hybrid Search
  (Query against structured + semantic indices)
  ↓
Context Window Optimization
  (Only return relevant structured fields)
```

### 4.2 Cost Optimization via Extraction

- **Token Reduction**: Extract → embed structured fields, not raw text
- **Embedding Reuse**: Cached embeddings for stable documents
- **Batching**: Process multiple documents in worker pools
- **Provider Switching**: Cost-aware provider selection (Claude for low-cost extractions)

### 4.3 Prompt Engineering for Extraction Fidelity

**Unstract Patterns**:
- Few-shot examples in prompts
- Schema validation (output must match JSON schema)
- Chain-of-thought prompts for complex extractions
- Multi-pass extraction (rough → refinement)

**Phase 4 Integration**:
- Use Prompt Studio for domain-specific extraction templates
- Maintain library of tested prompts for document types
- Implement extraction validation via classifier tools

### 4.4 Containerized Tool Pattern for Phase 4

**Reusable Pattern**: Unstract's tool framework enables custom Phase 4 processing:

```
Custom Phase 4 Tool (Python container)
  ├── Input: { document_id, text, metadata }
  ├── Process: LLM-based extraction + classification
  └── Output: { structured_fields, confidence_scores, embedding_vector }
```

Deploy Phase 4 tools as:
- Docker containers in SharedBrain runner
- Registered with tool manifest
- Auto-scaling worker integration
- Real-time monitoring via sidecar

---

## Key Takeaways

1. **Architecture is modular**: Each service has single responsibility → easy to extend
2. **Security by default**: In-memory processing, container isolation, multi-tenancy
3. **LLM abstraction pattern**: Unified SDK for provider switching → cost optimization
4. **Tool framework**: Language-agnostic processing → Phase 4 custom tools
5. **Async-first**: All work queued → scalable pipeline architecture
6. **Observability built-in**: Real-time logging, metrics, webhooks

---

## Implementation Notes for SharedBrain

- **Adoption Point**: Use Unstract's Prompt Studio pattern for Phase 4 extraction templates
- **Tool Registry**: Implement SharedBrain tool registration similar to Unstract manifest contract
- **Hybrid Search**: Replicate Unstract's keyword + semantic hybrid search for retrieval
- **Scaling Model**: Copy Unstract's Celery + RabbitMQ queue pattern for async workflows
- **Cost Tracking**: Use Unstract's usage tracking pattern (connectors, tools, embeddings)
