---
owner: '@Worker-Antigravity'
status: DRAFT
created: '2026-02-19'
integration_target: SharedBrain Sensor/Actuator Network
genomic_role: SENSOR
repository: kaifcodec/user-scanner
version: 1.3.0
Status: DRAFT
Version: 1.0
Owner: TBD
Created: 2026-02-20
Layer: L3
Type: Documentation
Authority: 06-context/INDEX.md
---


# user-scanner: OSINT Email/Username Sensor

## L0: Formal Logic (Type & Contract Definitions)

### Core Abstraction
```
ScannerEngine ≝ {
  platforms: Platform[],
  async_executor: AsyncPool,
  result_buffer: Result[],
  state: IDLE | SCANNING | PAUSED | COMPLETE
}

Platform ≝ {
  name: string,
  endpoint: URL,
  check_method: POST | GET,
  timeout: Duration,
  rate_limit: RateLimit,
  result_parser: Parser
}

ScanRequest ≝ {
  query: string,           // email or username
  platforms: Platform[],   // target platforms
  proxy: Optional[Proxy],  // routing override
  output_format: JSON | CSV | TXT
}

ScanResult ≝ {
  query: string,
  platform: Platform,
  found: boolean,
  account_url: Optional[URL],
  response_time: Duration,
  timestamp: ISO8601
}
```

### State Machine
```
IDLE -> SCANNING: scan_request(req)
SCANNING -> PAUSED: pause()
SCANNING -> COMPLETE: all_platforms_checked()
PAUSED -> SCANNING: resume()
SCANNING -> IDLE: cancel()
COMPLETE -> IDLE: reset()
```

### Guarantees
- **Atomicity**: Each platform check is independent, no cross-platform state mutation
- **Eventual Consistency**: Results accumulate; final state reflects all platform responses
- **Rate Limit Compliance**: Respects per-platform rate limits via backoff strategy
- **Privacy**: No credential storage; only query strings transmitted

---

## L1: Interface (API Contracts & Methods)

### Primary Scanner Interface
```python
class UserScanner:
  def __init__(self, 
    platforms: List[str] = ["all"],
    proxy: Optional[ProxyConfig] = None,
    timeout: int = 10,
    concurrent_requests: int = 5
  ) -> UserScanner
  
  async def scan(
    query: str,
    output_format: str = "json"
  ) -> List[ScanResult]
    Preconditions:
      - query not empty
      - query length <= 256 chars
      - output_format in ["json", "csv", "txt"]
    Postconditions:
      - returns results for all enabled platforms
      - each result has timestamp
    Throws:
      - ValueError: invalid query format
      - TimeoutError: platform unresponsive
  
  def set_proxy(proxy_url: str) -> None
    Preconditions:
      - proxy_url is valid URL
    Postconditions:
      - all subsequent requests route via proxy
  
  def get_supported_platforms() -> List[Platform]
    Returns: list of all scannable platforms
```

### Supported Platform Adapters
```
Email Platforms:
  - Gmail (address verification)
  - Outlook
  - ProtonMail
  - Yahoo Mail

Social Media:
  - GitHub
  - Twitter/X
  - Reddit
  - Instagram
  - LinkedIn
  - TikTok
  - dev.to
  
Developer:
  - Stack Overflow
  - npm (username in packages)
  - Docker Hub
  - PyPI
```

### Output Contract
```json
{
  "query": "username@example.com",
  "results": [
    {
      "platform": "github",
      "found": true,
      "url": "https://github.com/username",
      "response_time_ms": 245,
      "timestamp": "2026-02-19T14:32:10Z"
    },
    {
      "platform": "twitter",
      "found": false,
      "response_time_ms": 310,
      "timestamp": "2026-02-19T14:32:11Z"
    }
  ],
  "scan_duration_ms": 2500
}
```

---

## L2: Narrative (Integration Stories & Workflows)

### Sensor Role in SharedBrain

**Purpose**: Reconnaissance layer for identity discovery. Enables rapid enumeration of online presence for targets without direct system access.

**Data Flow**:
```
Input (search query)
  ↓
[SENSOR] user-scanner.scan(query)
  ├─→ Platform adapters (parallel)
  ├─→ Rate limiter (backoff)
  ├─→ Proxy router (privacy)
  ↓
Result aggregator
  ↓
Output (dossier of online accounts)
  ↓
[DOWNSTREAM] RAG-Anything (knowledge indexing)
           or AstrBot (profile synthesis)
           or SharedBrain Knowledge Graph
```

### Integration Story: Threat Intelligence Pipeline

**Scenario**: SharedBrain receives suspicious username in security alert.

**Workflow**:
1. Alert triggered: `threat_actor_username = "darknet_merchant_v3"`
2. Dispatch to user-scanner sensor:
   ```python
   results = await UserScanner().scan(
     query="darknet_merchant_v3",
     platforms=["github", "twitter", "reddit", "dev.to"]
   )
   ```
3. Results feed into RAG-Anything:
   ```
   - Each found account becomes indexable document
   - GitHub repos analyzed for malicious code patterns
   - Twitter timeline scraped for operational security indicators
   - Reddit comments analyzed for co-conspirator mentions
   ```
4. Knowledge graph enriched with relationships:
   ```
   darknet_merchant_v3 -[has_account]-> GitHub(/darknet_merchant_v3)
   darknet_merchant_v3 -[has_account]-> Twitter(@darknet_merchant_v3)
   darknet_merchant_v3 -[collaborates_with]-> other_found_usernames
   ```

### Integration Story: Identity Verification (Access Control)

**Scenario**: New user requests access to SharedBrain. Verify claimed social identity.

**Workflow**:
1. User claims: `github_username = "alice-trusted"`
2. Scan for verification:
   ```python
   results = await UserScanner().scan(
     query="alice-trusted",
     platforms=["github"]
   )
   if results[0].found:
     # Fetch GitHub profile via ai-dev-kit connector
     # Verify reputation metrics (stars, contributions)
     # Grant access tier based on GitHub score
   ```

### Deployment Pattern: Async Sensor Network

**Architecture**:
```
SharedBrain Cortex
  │
  ├─→ [Sensor 1] user-scanner (identities)
  ├─→ [Sensor 2] RAG-Anything (documents)
  ├─→ [Sensor 3] free-llm-api-resources (model availability)
  │
  └─→ Knowledge Graph (unified state)
```

**Pseudo-code**:
```python
# In cortex.py
async def threat_intelligence_loop():
  while True:
    alert = await alert_queue.get()
    
    # Parallel sensor dispatch
    scan_results = await asyncio.gather(
      user_scanner.scan(alert.identifier),
      rag_anything.search(alert.identifier),
      free_llm_resources.find_relevant_models(alert.threat_type)
    )
    
    # Merge into knowledge graph
    knowledge_graph.ingest(scan_results)
    
    # Trigger downstream analysis
    await astrbot.synthesize_brief(scan_results)
```

### Performance & Scalability Considerations

**Throughput**:
- **Single query**: ~2-5 seconds (serial platform checks)
- **Parallel with 5 workers**: ~500ms-2s for 10+ platforms
- **Batch mode** (100 queries): ~250ms/query with connection pooling

**Resource Constraints**:
- Memory: ~50MB for 1000 concurrent scans
- Network: Rate-limited to 1 req/platform/100ms (respecting TOS)
- CPU: Minimal (mostly I/O wait)

**Failure Modes**:
- Platform timeout → graceful degradation (skip, report)
- Proxy failure → fallback to direct (if allowed)
- Rate limit hit → exponential backoff (max 5 retries)

---

## L3: SharedBrain Integration Touchpoints

| Component | Interaction | Data Flow |
|-----------|------------|-----------|
| **Cortex** | Subscription to identity queries | Query → Results |
| **RAG-Anything** | Downstream indexing of discovered accounts | Account URLs → Documents |
| **AstrBot** | Profile synthesis for chat responses | Results → Human-readable briefing |
| **Knowledge Graph** | Entity creation for discovered identities | Account URIs → Nodes |
| **ai-dev-kit** | GitHub verification (profiles/repos) | Account URL → API call |

---

## Configuration & Deployment

**Docker Compose**:
```yaml
user-scanner:
  image: kaifcodec/user-scanner:1.3.0
  environment:
    PROXY_ENABLED: "true"
    TIMEOUT_SEC: 10
    CONCURRENT_WORKERS: 5
  volumes:
    - ./results:/app/output
  expose:
    - 8080
```

**SharedBrain Activation**:
```yaml
sensors:
  - name: user-scanner
    image: kaifcodec/user-scanner:1.3.0
    role: osint-identity
    triggers:
      - threat_intelligence.new_identifier
      - identity_verification.claim_verify
```

---

## Genomic Contribution

**Organ Type**: Sensory receptor (peripheral nervous system)

**Biological Analogy**: Like lateral line organs in fish that detect minute vibrations in water, user-scanner detects distributed presence traces in the digital ecosystem, enabling rapid threat localization.

**Frequency**: Event-driven (triggered by alert or query)

**Signal Strength**: High confidence in positive findings; low false-positive rate when platform responds.
