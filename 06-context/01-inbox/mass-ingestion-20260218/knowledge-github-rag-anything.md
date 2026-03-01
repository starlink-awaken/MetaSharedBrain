---
owner: '@Worker-Antigravity'
status: DRAFT
created: '2026-02-19'
integration_target: SharedBrain Sensor/Actuator Network
genomic_role: SENSOR
repository: HKUDS/RAG-Anything
version: main
Status: DRAFT
Version: 1.0
Owner: TBD
Created: 2026-02-20
Layer: L3
Type: Documentation
Authority: 06-context/INDEX.md
---


# RAG-Anything: Multimodal Document Sensor

## L0: Formal Logic (Type & Contract Definitions)

### Core Abstraction
```
RAGEngine ≝ {
  parser: DocumentParser,
  analyzer: ContentAnalyzer,
  knowledge_graph: KnowledgeGraph,
  embedder: TextEmbedder,
  retriever: VectorRetriever,
  index_state: EMPTY | INDEXING | READY | REBUILDING,
  documents: Document[]
}

Document ≝ {
  id: UUID,
  source_type: PDF | IMAGE | TABLE | EQUATION | OFFICE | TEXT | WEBPAGE,
  content: ParsedContent,
  metadata: DocumentMetadata,
  embeddings: Vector[],
  created_at: ISO8601,
  indexed_at: ISO8601,
  last_updated: ISO8601
}

ParsedContent ≝ {
  text: string,
  images: Image[],
  tables: Table[],
  equations: Equation[],
  graphs: Graph[],
  layout: DocumentLayout,
  structure: HeadingHierarchy
}

Image ≝ {
  data: Base64,
  format: FORMAT_TYPE,  // PNG, JPG, GIF, SVG
  ocr_text: Optional[string],
  description: Optional[string],
  detected_objects: DetectedObject[],
  embedding: Vector
}

Table ≝ {
  headers: string[],
  rows: string[][],
  inferred_schema: Schema,
  natural_language_description: string,
  embedding: Vector
}

Equation ≝ {
  latex: string,
  mathml: string,
  description: string,
  numeric_value: Optional[float],
  embedding: Vector
}

KnowledgeGraph ≝ {
  entities: Entity[],
  relations: Relation[],
  attributes: Attribute[],
  semantic_index: SemanticIndex,
  entity_type_hierarchy: TypeHierarchy
}

Entity ≝ {
  id: UUID,
  name: string,
  type: ENTITY_TYPE,  // PERSON, ORGANIZATION, CONCEPT, PRODUCT, etc
  description: string,
  attributes: Attribute[],
  source_documents: Document[],
  confidence: Percentage
}

Relation ≝ {
  id: UUID,
  source_entity: Entity,
  target_entity: Entity,
  relation_type: string,  // "mentions", "collaborates_with", "owns", etc
  evidence_documents: Document[],
  confidence: Percentage
}

QueryResult ≝ {
  query: string,
  matched_documents: (Document, RelevanceScore)[],
  matched_entities: (Entity, RelevanceScore)[],
  matched_relations: (Relation, RelevanceScore)[],
  synthesis: string,  // LLM-generated coherent answer
  citations: Citation[]
}
```

### State Machine
```
EMPTY -> INDEXING: add_documents(docs)
INDEXING -> READY: index_complete()
READY -> REBUILDING: optimize_index()
READY -> INDEXING: add_documents(new_docs)
REBUILDING -> READY: rebuild_complete()
READY -> READY: query(q)  # no state change
```

### Guarantees
- **Completeness**: All document content extracted (text, images, tables, equations)
- **Consistency**: Knowledge graph reflects all parsed documents
- **Precision**: Entity extraction with confidence scores
- **Multimodal**: Unified retrieval across text, image, table, equation modalities
- **Auditability**: All retrieved results traced to source documents

---

## L1: Interface (API Contracts & Methods)

### Primary RAG Interface
```python
class RAGEngine:
  def __init__(self,
    embedding_model: str = "default",
    kg_backend: str = "networkx",
    max_context_window: int = 200000
  ) -> RAGEngine
  
  async def add_documents(
    documents: List[Document] | List[Path],
    parse_options: Optional[ParseOptions] = None
  ) -> IndexingResult
    Preconditions:
      - documents not empty
      - each document accessible/readable
    Postconditions:
      - documents parsed and embedded
      - knowledge graph updated
      - index refreshed
    Returns: {documents_added: int, entities_extracted: int, relations_found: int}
    Throws: DocumentParseError, InvalidFormatError
  
  async def query(
    query: str,
    modality_filter: Optional[List[str]] = None,
    top_k: int = 10,
    include_synthesis: bool = True
  ) -> QueryResult
    Preconditions:
      - query not empty
      - index ready (index_state == READY)
      - top_k > 0
    Postconditions:
      - matched documents ranked by relevance
      - synthesis generated (if requested)
      - citations included
    Parameters:
      - modality_filter: e.g. ["text", "image"] to filter modality types
      - top_k: number of documents to retrieve
      - include_synthesis: whether to generate coherent answer
    Returns: QueryResult with rankings and synthesis
    Throws: QueryError, NotReady
  
  async def entity_search(
    entity_type: Optional[str] = None,
    entity_name_pattern: Optional[str] = None
  ) -> List[Entity]
    Returns: entities matching filters
    Preconditions: knowledge graph populated
  
  async def relation_search(
    source_entity: Optional[Entity] = None,
    relation_type: Optional[str] = None
  ) -> List[Relation]
    Returns: relations matching filters
  
  async def export_knowledge_graph(
    format: str = "json"  // "json", "rdf", "csv"
  ) -> str
    Returns: serialized knowledge graph
  
  async def rebuild_index() -> None
    Preconditions: documents added
    Postconditions: index optimized, state = READY
  
  def get_index_stats() -> IndexStats
    Returns: {total_documents, total_entities, total_relations, index_size_mb, avg_query_latency_ms}
```

### Supported Document Types

**Text**:
```
- Plain text (.txt)
- Markdown (.md)
- reStructuredText (.rst)
- YAML/JSON (.yaml, .json)
```

**Office Documents**:
```
- PDF (.pdf) - with layout preservation
- Word (.docx) - with styles
- Excel (.xlsx) - table extraction
- PowerPoint (.pptx) - text + slide images
```

**Images**:
```
- PNG, JPG, GIF, SVG, WEBP
- OCR for text recognition
- Object detection (YOLO)
- Diagram analysis (flowcharts, UML)
```

**Specialized**:
```
- LaTeX equations (.tex, .pdf with math)
- Code files (.py, .js, .java, etc) - syntax aware
- Web content (.html, .epub) - semantic parsing
```

### Output Contract
```json
{
  "query": "What machine learning models are mentioned?",
  "query_embedding_computed": true,
  "search_results": {
    "documents": [
      {
        "document_id": "doc_abc123",
        "source": "research_paper.pdf",
        "relevance_score": 0.94,
        "matched_content": "We compare three models: ResNet-50, Vision Transformer, and CLIP...",
        "modality": "text",
        "page_number": 3
      },
      {
        "document_id": "doc_abc124",
        "source": "benchmark_results.xlsx",
        "relevance_score": 0.87,
        "matched_content": "(table) Model | Accuracy | Latency\nResNet-50 | 0.92 | 45ms",
        "modality": "table",
        "table_index": 2
      },
      {
        "document_id": "doc_abc125",
        "source": "architecture_diagram.png",
        "relevance_score": 0.76,
        "matched_content": "[Image shows neural network architecture with 5 layers]",
        "modality": "image",
        "ocr_extracted_text": "Transformer Encoder Layer..."
      }
    ],
    "entities": [
      {
        "name": "ResNet-50",
        "type": "TECHNICAL_MODEL",
        "relevance": 0.95,
        "source_documents": ["doc_abc123", "doc_abc124"]
      },
      {
        "name": "Vision Transformer",
        "type": "TECHNICAL_MODEL",
        "relevance": 0.92,
        "source_documents": ["doc_abc123"]
      }
    ],
    "synthesis": "The documents mention three primary machine learning models: **ResNet-50** (convolutional approach, 92% accuracy), **Vision Transformer** (attention-based), and **CLIP** (multimodal). Benchmark comparisons show ResNet-50 achieves 0.92 accuracy with 45ms latency, making it suitable for real-time applications."
  },
  "knowledge_graph": {
    "graph_snippet": {
      "entities_found": 24,
      "relations_found": 18,
      "sample_relation": "ResNet-50 -[achieves_accuracy]-> 0.92"
    }
  }
}
```

---

## L2: Narrative (Integration Stories & Workflows)

### Sensor Role in SharedBrain

**Purpose**: Deep document understanding layer. Parses heterogeneous documents (PDF, images, tables, equations) into unified semantic representation (knowledge graph + embeddings). Enables semantic search across multimodal content.

**Data Flow**:
```
Input (document corpus: PDFs, images, tables, code, web pages)
  ↓
[PARSER] RAG-Anything.parse_documents(documents)
  ├─→ Text extraction (OCR for images)
  ├─→ Table structure recovery
  ├─→ Equation recognition (LaTeX → MathML)
  ├─→ Image analysis (objects, layout)
  ├─→ Code syntax analysis
  ↓
[ANALYZER] Extract entities, relations, key concepts
  ├─→ Named entity recognition
  ├─→ Relation extraction
  ├─→ Concept linking
  ↓
[EMBEDDER] Generate vector embeddings
  ├─→ Text chunks → embeddings
  ├─→ Images → embeddings (CLIP)
  ├─→ Tables → embeddings
  ├─→ Equations → embeddings
  ↓
[INDEX] Knowledge graph + vector database
  ├─→ Entity graph created
  ├─→ Semantic index built
  ↓
Output (searchable knowledge base)
  ↓
[DOWNSTREAM] User queries, LLM context retrieval, threat analysis
```

### Integration Story: Security Incident Investigation

**Scenario**: SOC team discovers suspicious activity. Need to correlate with historical documentation, code, and threat intelligence reports.

**Workflow**:
1. **Document corpus ingestion**:
   ```python
   docs_to_analyze = [
     "incident_reports_2024.pdf",          # 500 pages
     "threat_intelligence_db.xlsx",        # 10k threat profiles
     "internal_code_audit_findings.md",    # vulnerability catalog
     "suspicious_ip_lookup.png",           # screenshot with IPs
     "network_architecture_diagram.pdf",   # infrastructure map
   ]
   
   result = await rag.add_documents(docs_to_analyze)
   # Result: 1,247 entities extracted, 3,891 relations found
   ```

2. **Query for incident context**:
   ```python
   incident_query = "What recent incidents involved compromised credentials?"
   
   matches = await rag.query(
     query=incident_query,
     top_k=15,
     include_synthesis=True
   )
   ```

3. **Results with multimodal retrieval**:
   ```
   MATCHED DOCUMENTS (top 5):
   
   1. incident_reports_2024.pdf (p. 234)
      "Feb 10: Credential compromise detected in AWS account SEC-POD-03"
      Relevance: 0.98
   
   2. threat_intelligence_db.xlsx (row 4521)
      Table: [IP: 203.45.1.7 | Threat: Credential harvester | First seen: 2025-11-15]
      Relevance: 0.91
   
   3. suspicious_ip_lookup.png (OCR)
      Screenshot text: "203.45.1.7 - MALICIOUS - CrowdStrike: 45 alerts"
      Relevance: 0.87
   
   4. internal_code_audit_findings.md (section 4.2)
      "Hardcoded credentials in deploy.sh (auth_token = 'sk-...').
       Exposed in git history. Recommend rotation."
      Relevance: 0.84
   
   SYNTHESIZED ANSWER:
   "Recent incidents involving compromised credentials include:
   - Feb 10 AWS credential compromise in account SEC-POD-03
   - Active credential harvester from IP 203.45.1.7 (flagged by CrowdStrike)
   - Hardcoded credentials in deploy.sh exposed in git history
   
   Recommended actions:
   1. Rotate AWS credentials immediately
   2. Block IP 203.45.1.7 at firewall
   3. Audit git history, regenerate tokens"
   ```

4. **Knowledge graph navigation**:
   ```
   Query: Find all entities related to compromised credentials
   
   Entity graph:
   IP_203.45.1.7 -[associated_with]-> ThreatProfile_Harvester
   ThreatProfile_Harvester -[targets]-> AWS_Credentials
   AWS_Credentials -[located_in]-> Account_SEC-POD-03
   Account_SEC-POD-03 -[incident_reported]-> Incident_Feb10
   deploy.sh -[contains]-> Hardcoded_Token_sk-xxx
   Hardcoded_Token_sk-xxx -[exposed_in]-> Git_History
   ```

5. **Downstream action**: Cortex consumes this and triggers hummingbot safety checks (stop trading if credentials compromised).

### Integration Story: Research Paper Analysis Pipeline

**Scenario**: Data scientist wants to analyze 100 research papers on LLM inference optimization. Generate comparative analysis.

**Workflow**:
1. **Batch indexing**:
   ```python
   papers = glob.glob("research_papers/*.pdf")  # 100 files
   
   result = await rag.add_documents(papers)
   # Result: 100 docs, 2,345 entities (authors, methods, benchmarks)
   #         1,892 relations (cites, proposes, outperforms)
   ```

2. **Multi-query comparative analysis**:
   ```python
   queries = [
     "What optimization techniques are proposed?",
     "What are the latency improvements achieved?",
     "Which papers benchmark on GPT-scale models?",
     "What quantization methods are discussed?"
   ]
   
   results = []
   for q in queries:
     result = await rag.query(q, top_k=20, include_synthesis=True)
     results.append(result)
   ```

3. **Synthesis generation** (for each query):
   ```
   Query: "What optimization techniques are proposed?"
   
   EXTRACTED TECHNIQUES (from knowledge graph):
   - Speculative decoding (6 papers)
   - KV-cache optimization (12 papers)
   - Token pruning (4 papers)
   - Mixed precision inference (8 papers)
   - Kernel fusion (5 papers)
   
   SYNTHESIZED SUMMARY:
   "The analyzed papers propose diverse inference optimization techniques:
   
   **Caching Strategies** (12 papers):
   - KV-cache quantization reduces memory 4-8x
   - PagedAttention improves throughput 2-3x
   
   **Decoding Methods** (6 papers):
   - Speculative decoding reduces latency 1.5-2.5x
   - Best with draft model branch
   
   **Quantization** (8 papers):
   - INT8 minimal accuracy loss (< 1%)
   - INT4 more aggressive (2-5% loss)
   
   **Kernel Fusion** (5 papers):
   - FlashAttention reduces memory bandwidth 2-3x
   - Achieves 60-80% of theoretical peak FLOPS"
   ```

4. **Table extraction and comparison**:
   ```
   Query: "Benchmark results: latency and throughput"
   
   MATCHED TABLES:
   Table from paper_23.pdf:
   | Technique | Baseline | Optimized | Speedup |
   | Vanilla | 100ms | - | 1.0x |
   | Speculative | 50ms | 2.0x |
   | KV-Cache | 60ms | 1.67x |
   | Combined | 25ms | 4.0x |
   
   Table from paper_47.pdf:
   | Model | FP32 | INT8 | INT4 |
   | LLaMA-7B | 120ms | 80ms | 50ms |
   | LLaMA-13B | 240ms | 160ms | 100ms |
   
   SYNTHESIS: Optimal approach combines speculative decoding + KV-cache
   quantization, achieving 3-4x speedup with minimal accuracy loss.
   ```

5. **Citation tracking**:
   ```
   Entity: "Speculative Decoding"
   Introduced in: Chen et al., "Accelerating Large Language Model Decoding..."
   Cited by: 18 papers in corpus
   Citation chain: Original -> Paper_B -> Paper_C -> ... (10 hops)
   ```

### Integration Story: Threat Intelligence Integration

**Scenario**: Security team maintains threat database. AstrBot user asks: "What's the latest threat targeting our industry?"

**Workflow**:
1. **Continuous threat doc ingestion** (automated):
   ```python
   # Scheduled daily job
   threat_docs = [
     fetch_latest_malware_reports(),
     fetch_cisa_alerts(),
     fetch_darktrace_bulletins(),
     fetch_internal_ir_reports()
   ]
   
   await rag.add_documents(threat_docs)
   ```

2. **AstrBot query forwarding**:
   ```
   User: "What's the latest threat targeting financial services?"
   
   AstrBot forwards to RAG:
   query = "financial services threats latest vulnerabilities attacks"
   ```

3. **Multimodal threat retrieval**:
   ```
   RESULTS:
   
   Text match (CISA alert):
   "Alert AA26-019A: MOVEit Transfer Authentication Bypass
   Affects financial institutions. CVSS 9.8. Patch available."
   Relevance: 0.97
   
   Table match (threat_db.xlsx):
   [Threat | Target | Industry | Date | Severity]
   [MOVEit | Finance | Critical | Feb 19 | 9.8]
   Relevance: 0.94
   
   Image match (malware_analysis_report.png):
   Screenshot showing MOVEit exploit chain
   Relevance: 0.89
   
   SYNTHESIS:
   "The latest critical threat is MOVEit Transfer authentication bypass
   (CVE-2026-XXXXX, CVSS 9.8). Directly impacts financial services.
   
   **IOCs**: Exploit requests to /transfer/download endpoint
   **Remediation**: Update to MOVEit 15.3 or later
   **Affected systems**: Finance sector globally
   
   References: CISA AA26-019A, internal IR report IR-2026-058"
   ```

4. **Downstream cortex action**:
   ```python
   threat_data = await rag.query("MOVEit vulnerability")
   
   # Check if ShareBrain uses MOVEit
   if is_vulnerable("MOVEit", threat_data.severity):
     await cortex.alert_security_team(threat_data)
     await cortex.trigger_incident_response()
   ```

### Deployment Pattern: Continuous Knowledge Base

**Architecture**:
```
Document Sources
  ├─→ Security reports (CISA, vendor advisories)
  ├─→ Research papers (arXiv, GitHub)
  ├─→ Internal documentation (policies, findings)
  ├─→ Code repositories (audit trails, diffs)
  └─→ Threat intelligence feeds
        ↓
  [INGESTION] Scheduled batch + real-time streaming
        ↓
  [RAG-ANYTHING] Multimodal parser + KG builder
        ├─→ Text extraction
        ├─→ Image OCR + object detection
        ├─→ Table structure recovery
        ├─→ Equation analysis
        ↓
  [INDEX] Vector DB + Knowledge Graph
        ↓
  [RETRIEVAL] User queries + LLM context feeding
        │
        └─→ AstrBot, Cortex, Threat Analysis
```

**Pseudo-code**:
```python
# In cortex.py
async def continuous_knowledge_indexing():
  while True:
    # Fetch new documents from all sources
    new_docs = await fetch_latest_documents([
      "cisa_alerts",
      "vendor_advisories", 
      "internal_security_reports",
      "research_papers"
    ])
    
    if new_docs:
      result = await rag.add_documents(new_docs)
      logger.info(f"Indexed {result.documents_added} docs, "
                  f"{result.entities_extracted} entities")
    
    # Optimize index periodically
    if await rag.should_optimize():
      await rag.rebuild_index()
    
    # Wait before next sync
    await asyncio.sleep(Duration(hours=1))

async def threat_aware_user_query(user_query: str):
  """Route user queries through RAG for threat intelligence."""
  
  # Expand query with threat-related keywords
  expanded_query = await cortex.expand_threat_query(user_query)
  
  # Retrieve from knowledge base
  matches = await rag.query(
    query=expanded_query,
    top_k=10,
    include_synthesis=True
  )
  
  # Generate response with citations
  response = format_threat_response(matches)
  
  return response
```

### Performance & Scalability

**Throughput**:
- **Document parsing**: 10-50 pages/sec (varies by format)
- **Embedding generation**: 500-2000 tokens/sec
- **Query latency**: 100-500ms (depends on corpus size and top_k)
- **Index rebuild**: ~1 min per 10k documents

**Resource Constraints**:
- Memory: ~1GB per 100k documents (embeddings cached)
- Storage: ~10MB per document (parsed + embeddings + KG)
- Network: 10-50 Mbps during batch ingestion

**Scalability**:
- Supports 1M+ documents with proper sharding
- Vector DB backends: Milvus, Pinecone, Qdrant
- Knowledge graph: Neo4j, NetworkX for small-scale

---

## L3: SharedBrain Integration Touchpoints

| Component | Interaction | Data Flow |
|-----------|------------|-----------|
| **Cortex** | Context retrieval for reasoning | Query → Documents → LLM context |
| **AstrBot** | Threat query answering | User question → RAG → Response |
| **Knowledge Graph** | Entity/relation population | Parsed docs → Nodes/edges |
| **free-llm-api-resources** | Model selection for synthesis | Document summary → Model choice |
| **hummingbot** | (Future) Trade analysis documents | Trade data → RAG indexing |

---

## Configuration & Deployment

**Docker Compose**:
```yaml
rag-anything:
  image: rag-anything/rag-anything:latest
  environment:
    EMBEDDING_MODEL: "bge-large-en-v1.5"
    VECTOR_DB: "milvus"
    MAX_CONTEXT_WINDOW: 200000
    ENABLE_OCR: "true"
  volumes:
    - ./documents:/app/documents
    - ./index:/app/index
    - ./kg:/app/knowledge_graph
  expose:
    - 8080
```

**SharedBrain Activation**:
```yaml
sensors:
  - name: rag-anything
    image: rag-anything/rag-anything:latest
    role: document-understanding
    triggers:
      - cortex.document_added
      - cortex.query_received
    resources:
      memory_mb: 512
      gpu_enabled: true  # for embedding acceleration
```

---

## Genomic Contribution

**Organ Type**: Sensory receptor (optical/auditory cortex analog)

**Biological Analogy**: Like visual cortex hierarchically processing images (edges → shapes → objects → scenes), RAG-Anything hierarchically processes documents (characters → words → sentences → concepts → knowledge graph), enabling semantic search across multimodal content.

**Frequency**: Continuous (queries) + periodic (document ingestion)

**Signal Strength**: High - used for most downstream reasoning tasks requiring grounded knowledge.
