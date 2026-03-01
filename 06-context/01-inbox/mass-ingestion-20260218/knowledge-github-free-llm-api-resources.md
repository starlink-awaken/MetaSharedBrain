---
owner: '@Worker-Antigravity'
status: DRAFT
created: '2026-02-19'
integration_target: SharedBrain Sensor/Actuator Network
genomic_role: BRIDGE
repository: cheahjs/free-llm-api-resources
version: main
Status: DRAFT
Version: 1.0
Owner: TBD
Created: 2026-02-20
Layer: L3
Type: Documentation
Authority: 06-context/INDEX.md
---


# free-llm-api-resources: Model Availability Bridge

## L0: Formal Logic (Type & Contract Definitions)

### Core Abstraction
```
LLMResourceRegistry ≝ {
  providers: Provider[],
  models: Model[],
  trial_credits: TrialCredit[],
  pricing_cache: PricingData,
  availability_index: AvailabilityIndex,
  last_sync: Timestamp
}

Provider ≝ {
  name: string,
  website: URL,
  api_endpoint: URL,
  auth_type: API_KEY | OAUTH | TOKEN,
  rate_limit: RateLimit,
  supported_models: Model[],
  pricing: PricingModel,
  trial_available: boolean,
  status: ACTIVE | DEPRECATED | RATE_LIMITED | DOWN
}

Model ≝ {
  identifier: string,  // e.g. "gpt-4", "claude-3-opus"
  provider: Provider,
  context_window: TokenCount,
  vision_capable: boolean,
  reasoning_capable: boolean,
  cost_input: Price,  // per 1M tokens
  cost_output: Price,
  latency_p50: Duration,
  latency_p99: Duration,
  availability_pct: Percentage
}

TrialCredit ≝ {
  provider: Provider,
  model_access: Model[],
  credit_amount: Amount,
  expiration: Timestamp,
  requirements: AccessRequirement[],  // e.g. credit card
  duration_days: Integer
}

AvailabilityIndex ≝ {
  timestamp: ISO8601,
  online_models: Model[],
  offline_models: Model[],
  rate_limited: Provider[],
  avg_latency: Duration,
  global_qps: QueryPerSecond
}
```

### State Machine
```
IDLE -> SYNCING: sync_provider_status()
SYNCING -> CACHED: all_providers_checked()
CACHED -> STALE: cache_timeout_exceeded()
STALE -> SYNCING: auto_sync_trigger()
SYNCING -> DEGRADED: some_providers_down()
DEGRADED -> CACHED: recovery_detected()
```

### Guarantees
- **Completeness**: Registry covers all major free/trial LLM APIs (50+ providers)
- **Freshness**: Availability index updated hourly via scheduled sync
- **Accuracy**: Pricing data auto-generated from official provider APIs
- **Consistency**: No duplicate model entries; canonical identifier per model

---

## L1: Interface (API Contracts & Methods)

### Primary Registry Interface
```python
class LLMResourceRegistry:
  def __init__(self, 
    auto_sync: bool = True,
    sync_interval: Duration = Duration(hours=1),
    cache_backend: CacheBackend = "sqlite"
  ) -> LLMResourceRegistry
  
  async def get_available_models(
    filters: Optional[ModelFilter] = None
  ) -> List[Model]
    Preconditions:
      - registry synchronized (or cache valid)
    Postconditions:
      - returns list of currently available models
      - sorted by availability_pct descending
    Parameters:
      - filters.vision_capable: optional filter
      - filters.max_cost_per_mtok: optional price ceiling
      - filters.min_context: optional context window minimum
    Returns: List[Model] with pricing, latency, provider info
  
  async def find_cheapest_model(
    requirement: ModelRequirement,
    budget: Optional[Amount] = None
  ) -> Model
    Preconditions:
      - requirement.task in [TEXT, VISION, REASONING]
      - budget (if set) > 0
    Postconditions:
      - returns single cheapest compliant model
      - or raises NoViableModel if budget exceeded
    Returns: Model with best cost for capability level
  
  async def get_trial_opportunities() -> List[TrialCredit]
    Returns: active trial credits not yet claimed
    Filters: removes expired, requires manual verification
  
  async def check_provider_status(
    provider_name: str
  ) -> ProviderStatus
    Returns: {status: ACTIVE|DOWN, latency_ms: int, qps_available: int}
    Throws: ProviderNotFound if name not registered
  
  async def sync_providers() -> SyncResult
    Preconditions: network available
    Postconditions: pricing, availability, latency updated
    Returns: {providers_checked: int, updates: int, errors: int}
  
  def estimate_cost(
    model: Model,
    input_tokens: int,
    output_tokens: int
  ) -> Amount
    Returns: estimated cost = (input_tokens * model.cost_input / 1e6) 
                             + (output_tokens * model.cost_output / 1e6)
```

### Supported Providers & Models

**Tier 1: Flagship Models (Free Trial)**
```
OpenRouter          → 200+ models (aggregator)
Google AI Studio    → Gemini 2.0, PaLM 2
Groq               → LLaMA 3.1, Mixtral 8x7B (fastest)
Mistral             → Mistral-7B, Mistral-Large
Claude (Anthropic)  → Limited trial via cloud console
OpenAI              → GPT-4 mini trial credits
```

**Tier 2: Open Source Models (Free)**
```
Hugging Face        → Inference API (rate-limited)
Together            → Open source model endpoints
Ollama              → Local inference (on-premise)
LM Studio           → Desktop LLM runner
Replicate           → Model inference marketplace
```

**Tier 3: Enterprise (Freemium/Trial)**
```
AWS Bedrock         → 30-day trial + free tier
Azure OpenAI        → $200 free credits (30 days)
Cohere              → Trial endpoint access
LLaMA 2 via Meta    → Direct download + local
```

### Output Contract
```json
{
  "registry_snapshot": {
    "timestamp": "2026-02-19T14:32:00Z",
    "total_providers": 52,
    "online_providers": 48,
    "total_models": 1247,
    "available_models": 1198
  },
  "recommended_for_budget": {
    "task": "reasoning_expensive",
    "budget_usd": 10.00,
    "options": [
      {
        "model": "gpt-4-turbo",
        "provider": "openrouter",
        "cost_per_mtok_input": 0.01,
        "cost_per_mtok_output": 0.03,
        "context_tokens": 128000,
        "availability_pct": 99.8,
        "estimated_cost_per_query": 0.15,
        "max_queries_in_budget": 66
      },
      {
        "model": "claude-3-opus",
        "provider": "anthropic",
        "cost_per_mtok_input": 0.015,
        "cost_per_mtok_output": 0.075,
        "context_tokens": 200000,
        "availability_pct": 99.9,
        "estimated_cost_per_query": 0.30,
        "max_queries_in_budget": 33
      },
      {
        "model": "mixtral-8x7b",
        "provider": "groq",
        "cost_per_mtok_input": 0.0,
        "cost_per_mtok_output": 0.0,
        "context_tokens": 32768,
        "availability_pct": 98.5,
        "estimated_cost_per_query": 0.0,
        "max_queries_in_budget": "unlimited",
        "note": "Rate-limited to 30 req/min"
      }
    ]
  },
  "trial_opportunities": [
    {
      "provider": "Google AI Studio",
      "models": ["gemini-2.0-flash", "gemini-1.5-pro"],
      "credit_amount": "$300",
      "duration_days": 60,
      "requirements": ["Gmail account", "Agree to ToS"],
      "expiration": "2026-04-20"
    }
  ]
}
```

---

## L2: Narrative (Integration Stories & Workflows)

### Bridge Role in SharedBrain

**Purpose**: Model availability intelligence layer. Dynamically routes inference workloads to optimal LLM providers based on cost, latency, and capability requirements.

**Data Flow**:
```
Input (inference request: query + constraints)
  ↓
[BRIDGE] free-llm-api-resources.find_cheapest_model(requirement)
  ├─→ Query availability index
  ├─→ Filter by capability (vision, reasoning, context)
  ├─→ Filter by budget constraint
  ├─→ Rank by latency + cost tradeoff
  ↓
Selected model: {provider: groq, model: mixtral-8x7b, cost: $0}
  ↓
Output (routing decision + authentication)
  ↓
[DOWNSTREAM] cortex.invoke_llm(model, query)
           or AstrBot.process_user_input(model, query)
           or RAG-Anything.rerank_results(model)
```

### Integration Story: Cost-Optimized Inference Pipeline

**Scenario**: Cortex needs to run 10k inference queries today. Budget = $50.

**Workflow**:
1. **Budget planning phase**:
   ```python
   available_budget = 50.00  # USD
   expected_queries = 10000
   avg_tokens_per_query = 500  # input + output
   
   # Find optimal strategy
   models = await free_llm_resources.get_available_models(
     filters={
       "max_cost_per_mtok": available_budget / (expected_queries * avg_tokens_per_query * 1e6),
       "min_availability": 0.95
     }
   )
   
   # Results: Groq (free) + OpenRouter (fallback)
   ```

2. **Intelligent routing**:
   ```python
   async def cost_optimized_inference(queries: List[str]):
     for query in queries:
       try:
         # Try free tier first (Groq)
         result = await groq_connector.invoke(
           model="mixtral-8x7b",
           prompt=query,
           timeout=2.0
         )
       except (RateLimitError, TimeoutError):
         # Fallback to paid (OpenRouter)
         result = await openrouter_connector.invoke(
           model="gpt-4-turbo",
           prompt=query,
           budget_remaining=budget_tracker.remaining()
         )
       
       yield result
   
   # Budget tracking
   total_spent = 0
   async for result in cost_optimized_inference(queries):
     total_spent += estimate_cost(result.model, result.tokens)
     if total_spent > available_budget * 0.95:
       logger.warn(f"Budget 95% consumed. Stopping inference.")
       break
   ```

3. **Outcome**:
   ```
   - 7,200 queries via Groq (free)
   - 2,800 queries via OpenRouter ($42.00)
   - Total queries: 10,000
   - Total cost: $42.00 (16% under budget)
   - Latency: avg 340ms (Groq), avg 1.2s (OpenRouter)
   ```

### Integration Story: Real-Time Model Availability Monitoring

**Scenario**: AstrBot needs to respond to user queries. Choose best model for quality vs. speed.

**Workflow**:
1. **User asks**: "Summarize this 50-page PDF in technical detail."
   ```
   Complexity: HIGH (technical, length)
   Speed required: MEDIUM (user can wait 10 sec)
   Budget: $0.50 max
   ```

2. **Cortex analyzes availability**:
   ```python
   status = await free_llm_resources.check_provider_status("openrouter")
   # Result: {status: ACTIVE, latency_p50: 1200ms, qps_available: 45}
   
   status = await free_llm_resources.check_provider_status("groq")
   # Result: {status: RATE_LIMITED, reason: "user@example has 2 req/min left"}
   
   status = await free_llm_resources.check_provider_status("google-ai")
   # Result: {status: ACTIVE, latency_p50: 800ms, qps_available: "unlimited"}
   ```

3. **Decision logic**:
   ```
   IF (budget >= $0.30 AND latency_p50 < 1.5s AND qps_available > 0):
     USE "google-ai/gemini-2.0-flash" (fast + free trial)
   ELSE IF (budget >= $0.50):
     USE "openrouter/gpt-4-turbo" (best quality)
   ELSE:
     USE "groq/mixtral-8x7b" (rate-limited but cheap)
   ```

4. **Execution**:
   ```python
   chosen_model = "google-ai/gemini-2.0-flash"
   
   response = await cortex.invoke_llm(
     model=chosen_model,
     prompt=pdf_summary_prompt,
     max_tokens=2000
   )
   
   # If Google AI down, fallback triggered automatically
   if response.status == "provider_error":
     chosen_model = "openrouter/gpt-4-turbo"
     response = await cortex.invoke_llm(model=chosen_model, ...)
   ```

### Integration Story: Trial Credit Harvesting & Expiration Management

**Scenario**: Free trial credits are valuable but time-limited. Maximize usage before expiration.

**Workflow**:
1. **Scan for expiring credits**:
   ```python
   expiring_soon = await free_llm_resources.get_trial_opportunities(
     filters={"expiring_within_days": 7}
   )
   
   # Result: Google AI trial expires 2026-02-26 (7 days)
   #         Azure OpenAI trial expires 2026-02-25 (6 days, $200 unused)
   ```

2. **Prioritization**:
   ```python
   for trial in expiring_soon:
     credit_value = trial.credit_amount.usd
     time_remaining_hours = (trial.expiration - now()).total_seconds() / 3600
     priority_score = credit_value * (1 / time_remaining_hours)
     
     # Azure: $200 / 144 hours = 1.39 (HIGH PRIORITY)
     # Google: $300 / 168 hours = 1.79 (HIGHER PRIORITY)
   
   # Execute inference workload using Azure first
   ```

3. **Utilization**:
   ```python
   async def drain_trial_credits():
     while remaining_credits > 0:
       batch = await cortex.get_pending_inference_batch()
       
       for query in batch:
         result = await azure_openai_connector.invoke(
           model="gpt-4",
           prompt=query,
           budget=min(remaining_credits, 50)  # chunk budget
         )
         remaining_credits -= result.cost
   
   # Run drain every 6 hours until credit exhaustion
   scheduler.schedule(drain_trial_credits, interval=Duration(hours=6))
   ```

### Deployment Pattern: Dynamic Model Selection Middleware

**Architecture**:
```
SharedBrain Cortex
  │
  ├─→ [Inference Request] cortex.invoke_llm(prompt, capability_level, budget)
  │
  └─→ [BRIDGE] free-llm-api-resources
       ├─→ Load availability index (hourly sync)
       ├─→ Filter models by capability + budget
       ├─→ Rank by latency + cost pareto frontier
       ├─→ Route to selected provider API
       │
       └─→ [Provider Connectors]
           ├─→ OpenRouter (aggregator)
           ├─→ Groq (fast free)
           ├─→ Google AI (trial)
           ├─→ Azure (trial)
           └─→ Hugging Face (fallback)
```

**Pseudo-code**:
```python
# In cortex.py

async def intelligent_llm_router(
  prompt: str,
  capability_level: "FAST" | "BALANCED" | "QUALITY",
  budget: Amount,
  timeout_sec: int = 5
) -> LLMResponse:
  """
  Route inference to optimal LLM based on real-time availability.
  """
  
  # Fetch current index
  index = await free_llm_resources.get_availability_index()
  
  # Filter candidates
  if capability_level == "FAST":
    models = [m for m in index.online_models 
              if m.latency_p50 < 1.0]  # sub-second
  elif capability_level == "BALANCED":
    models = [m for m in index.online_models 
              if m.latency_p50 < 3.0 and m.cost_estimate < budget]
  else:  # QUALITY
    models = [m for m in index.online_models 
              if m.reasoning_capable and m.cost_estimate < budget]
  
  # Rank by Pareto frontier (latency vs cost vs quality)
  models = sorted(models, 
    key=lambda m: (m.latency_p50, m.cost_estimate, -m.reasoning_capable)
  )
  
  # Try models in order with fallback
  for model in models:
    try:
      connector = get_connector(model.provider)
      response = await asyncio.wait_for(
        connector.invoke(model, prompt),
        timeout=timeout_sec
      )
      return response
    except (TimeoutError, ProviderError) as e:
      logger.warning(f"{model.provider} failed: {e}. Trying next...")
      continue
  
  # If all fail, raise
  raise AllProvidersFailedError(f"No viable models for {capability_level}")
```

### Performance & Scalability

**Throughput**:
- **Model lookups**: ~10ms (in-memory index)
- **Provider status checks**: ~500ms per provider (parallel)
- **Inference routing**: ~2ms overhead (decision + connector selection)

**Resource Constraints**:
- Memory: ~50MB for full registry + pricing cache
- Network: 1-5 Mbps for sync operations (hourly)
- CPU: Minimal (index queries are O(n), n ≈ 1200 models)

**Availability**:
- Hourly sync ensures < 1 hour staleness
- Fallback to cached index if sync fails
- Manual override available for real-time updates

---

## L3: SharedBrain Integration Touchpoints

| Component | Interaction | Data Flow |
|-----------|------------|-----------|
| **Cortex** | Model selection queries | Capability → Model routing |
| **AstrBot** | User query inference | Query → Selected model → Response |
| **RAG-Anything** | Reranking via LLM | Documents → Model → Ranked docs |
| **Knowledge Graph** | Model performance logging | Inference → Latency/cost metrics |
| **hummingbot** | (Future) Trade analysis narratives | Trade data → LLM analysis |

---

## Configuration & Deployment

**Docker Compose**:
```yaml
free-llm-resources:
  image: free-llm-resources:latest
  environment:
    AUTO_SYNC: "true"
    SYNC_INTERVAL_HOURS: 1
    CACHE_BACKEND: "sqlite"
    SQLITE_PATH: "/data/llm_registry.db"
  volumes:
    - ./data:/data
  expose:
    - 8080
```

**SharedBrain Activation**:
```yaml
bridges:
  - name: free-llm-resources
    image: free-llm-resources:latest
    role: model-availability-bridge
    dependencies:
      - cortex
      - astrbot
    triggers:
      - cortex.inference_request_received
      - free_llm_resources.sync_interval_exceeded
```

---

## Genomic Contribution

**Organ Type**: Sensory bridge (metabolic regulation system)

**Biological Analogy**: Like hormone-mediated signaling that routes energy/resources to different organs based on current demand and availability, free-llm-api-resources routes compute workloads to optimal inference providers based on cost/latency/capability constraints.

**Frequency**: Continuous (every inference request) + hourly background sync

**Signal Strength**: Indirect influence (affects routing decisions that impact response quality and cost).
