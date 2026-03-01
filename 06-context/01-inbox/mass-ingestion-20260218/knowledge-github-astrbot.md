---
owner: '@Worker-Antigravity'
status: DRAFT
created: '2026-02-19'
integration_target: SharedBrain Sensor/Actuator Network
genomic_role: ACTUATOR
repository: AstrBotDevs/AstrBot
version: master
Status: DRAFT
Version: 1.0
Owner: TBD
Created: 2026-02-20
Layer: L3
Type: Documentation
Authority: 06-context/INDEX.md
---


# AstrBot: Multi-Platform Chat Actuator

## L0: Formal Logic (Type & Contract Definitions)

### Core Abstraction
```
ChatEngine ≝ {
  protocol_adapters: ProtocolAdapter[],
  llm_interface: LLMInterface,
  plugin_registry: PluginRegistry,
  message_queue: MessageQueue,
  conversation_state: ConversationState[],
  state: IDLE | RUNNING | PAUSED | ERROR
}

ProtocolAdapter ≝ {
  platform: PLATFORM_TYPE,  // QQ, Telegram, Discord, Slack, etc
  name: string,
  connection: PlatformConnection,
  message_formatter: MessageFormatter,
  auth_method: AUTH_TYPE,
  rate_limit: RateLimit,
  webhook_url: Optional[URL]
}

Message ≝ {
  id: UUID,
  platform: PLATFORM_TYPE,
  user_id: string,
  user_name: string,
  channel_id: string,
  content: string,
  media: Optional[MediaAttachment[]],
  timestamp: ISO8601,
  conversation_context: ConversationContext
}

ConversationContext ≝ {
  conversation_id: UUID,
  platform_user_id: string,
  previous_messages: Message[],
  context_window_size: int,
  personality_profile: PersonalityProfile,
  knowledge_base: Optional[KnowledgeBase]
}

LLMResponse ≝ {
  content: string,
  model_used: string,
  tokens_input: int,
  tokens_output: int,
  reasoning: Optional[string],  // for reasoning models
  citations: Optional[Citation[]],
  confidence: Percentage
}

Plugin ≝ {
  name: string,
  identifier: string,
  version: string,
  capability: CAPABILITY_TYPE,  // WEB_SEARCH, IMAGE_GENERATION, CODE_EXECUTION, etc
  api_endpoint: URL,
  requires_auth: boolean,
  enabled: boolean
}

PersonalityProfile ≝ {
  name: string,
  system_prompt: string,
  tone: TONE_TYPE,  // FORMAL, CASUAL, TECHNICAL, CREATIVE
  language: LANGUAGE_CODE,
  emoji_usage: Percentage,
  verbose_level: 0..1
}
```

### State Machine
```
IDLE -> RUNNING: listen_platforms()
RUNNING -> PAUSED: pause_listening()
RUNNING -> ERROR: connection_lost()
PAUSED -> RUNNING: resume_listening()
RUNNING -> IDLE: shutdown()
ERROR -> IDLE: reset()
```

### Guarantees
- **Message Atomicity**: Each incoming message processed exactly once
- **Order Preservation**: Responses delivered in conversation order per platform
- **Plugin Safety**: Plugin execution sandboxed; isolation enforced
- **Context Consistency**: Conversation history maintained per user per platform
- **Multi-tenancy**: Multiple personality profiles isolated by conversation_id

---

## L1: Interface (API Contracts & Methods)

### Primary Chat Interface
```python
class AstrBot:
  def __init__(self,
    llm_config: LLMConfig,
    plugin_directory: Path = "./plugins",
    max_conversation_history: int = 100
  ) -> AstrBot
  
  async def register_platform(
    platform_type: str,
    credentials: PlatformCredentials,
    message_handler: Callable = None
  ) -> ProtocolAdapter
    Preconditions:
      - platform_type in ["qq", "telegram", "discord", "slack", "feishu", "dingtalk", "wechat"]
      - credentials valid
    Postconditions:
      - adapter connected and listening
      - message_handler registered for incoming messages
    Returns: ProtocolAdapter instance
    Throws: PlatformConnectionError, InvalidCredentials
  
  async def send_message(
    platform: str,
    channel_id: str,
    content: str,
    media: Optional[MediaAttachment[]] = None
  ) -> MessageReceipt
    Preconditions:
      - platform registered
      - channel_id valid for platform
      - content not empty
    Postconditions:
      - message delivered to platform
      - audit log created
    Returns: {message_id, platform, timestamp, delivery_status}
    Throws: PlatformError, RateLimitError
  
  async def process_message(
    message: Message,
    personality: Optional[PersonalityProfile] = None
  ) -> LLMResponse
    Preconditions:
      - message valid and complete
      - platform adapter active
    Postconditions:
      - LLM invoked with conversation context
      - response formatted for platform
    Parameters:
      - personality: override default profile
    Returns: LLMResponse with formatting applied
    Throws: LLMError, ContextError
  
  async def register_plugin(
    plugin_file: Path,
    metadata: PluginMetadata
  ) -> Plugin
    Preconditions:
      - plugin_file exists
      - metadata valid
      - plugin not already loaded
    Postconditions:
      - plugin loaded and registered
      - available for use in conversations
    Returns: Plugin instance
    Throws: PluginValidationError, PluginConflictError
  
  def get_plugin(name: str) -> Plugin
    Returns: plugin by name or raises PluginNotFound
  
  async def invoke_plugin(
    plugin_name: str,
    arguments: Dict[str, Any],
    user_context: Optional[Message] = None
  ) -> PluginResult
    Preconditions:
      - plugin registered and enabled
      - arguments match plugin signature
    Postconditions:
      - plugin executed in sandbox
    Returns: PluginResult with output data
    Throws: PluginExecutionError, ArgumentValidationError
```

### Supported Platforms
```
Primary Platforms:
  - QQ (Chinese, largest user base)
  - Telegram (global, high adoption)
  - Discord (gaming, developer communities)
  - Slack (enterprise)
  - WeChat/Enterprise WeChat (corporate)

Secondary Platforms:
  - Feishu/Lark (Bytedance ecosystem)
  - DingTalk (Alibaba ecosystem)
  - Wechat Official Account
  - Matrix/Element (decentralized)
  - IRC (legacy support)
```

### Built-in Plugins (900+)
```
Web Integration:
  - Google Search
  - Wikipedia API
  - ArXiv (research papers)
  - Stock quotes (Yahoo Finance)
  - Weather API

Content Generation:
  - Image generation (Stable Diffusion)
  - Code execution (Python sandbox)
  - URL preview/scraping
  - Markdown rendering

Platform-Specific:
  - QQ group management
  - Telegram inline keyboards
  - Discord embeds
  - Slack app integration
  
Knowledge Management:
  - Vector search (RAG)
  - Citation generation
  - Document indexing
  - Memory persistence
```

### Output Contract
```json
{
  "conversation_id": "conv_abc123",
  "message_in": {
    "platform": "telegram",
    "user_id": "12345",
    "content": "Summarize the weather forecast for NYC this week",
    "timestamp": "2026-02-19T14:32:10Z"
  },
  "processing": {
    "model_selected": "gpt-4-turbo",
    "plugins_invoked": ["weather_api"],
    "plugin_results": [
      {
        "plugin": "weather_api",
        "status": "success",
        "data": {
          "location": "NYC",
          "forecast": ["Rain Mon-Wed", "Sunny Thu-Fri"]
        }
      }
    ],
    "total_latency_ms": 1243
  },
  "response": {
    "content": "🌤️ **NYC Weather Forecast** (Feb 19-25)\n\n📅 **Monday-Wednesday**: Rainy, High 45°F\n☀️ **Thursday-Friday**: Sunny, High 52°F\n\nBring an umbrella early week!",
    "model_tokens": {"input": 245, "output": 78},
    "citations": [],
    "formatted_for_platform": "telegram"
  }
}
```

---

## L2: Narrative (Integration Stories & Workflows)

### Actuator Role in SharedBrain

**Purpose**: Multi-platform message dispatch layer. Converts cortex decisions into user-facing chat responses across 7+ social/messaging platforms.

**Data Flow**:
```
Input (user query on Telegram/QQ/Discord)
  ↓
[ADAPTER] ProtocolAdapter.receive_message(platform_msg)
  ├─→ Parse platform-specific format
  ├─→ Extract user context
  ├─→ Map to canonical Message type
  ↓
[PROCESSOR] cortex.process_user_query(message)
  ├─→ Retrieve conversation history
  ├─→ Determine required plugins
  ├─→ Invoke LLM (via free-llm-api-resources)
  ├─→ Invoke plugins (web search, image gen, etc)
  ↓
[FORMATTER] AstrBot.format_response(llm_response, platform)
  ├─→ Markdown → Platform markup (Discord embeds, QQ formatting)
  ├─→ Truncate if platform length limits
  ├─→ Generate inline keyboard (Telegram) or buttons (QQ)
  ↓
[DISPATCHER] ProtocolAdapter.send_message(formatted_response)
  ├─→ Serialize to platform API
  ├─→ Rate limit compliance
  ├─→ Delivery confirmation
  ↓
Output (response received on user's platform)
```

### Integration Story: Cross-Platform Threat Intelligence Brief

**Scenario**: SecurityOperationsCenter user asks AstrBot same query across QQ (internal) and Telegram (external). Want unified narrative.

**Workflow**:
1. **QQ query** (internal, technical):
   ```
   User: "@AstrBot analyze CVE-2026-XXXXX impact"
   
   AstrBot processes:
   - Invokes ArXiv plugin (research papers)
   - Invokes GitHub plugin (exploit repos)
   - Personality: TECHNICAL, verbose=0.8
   
   Response: "⚠️ **CVE-2026-XXXXX Analysis**
   
   **CVSS Score**: 9.8 (Critical)
   **Attack Vector**: Network, Unauthenticated
   
   **Affected Systems**: Linux kernel 5.x - 6.x
   **Exploit Status**: Public PoC available
   
   **Mitigation**: Patch to 6.7+ or apply backport
   **Timeline**: Patches available Feb 19-20"
   ```

2. **Telegram query** (external, casual):
   ```
   User: "is CVE-2026-XXXXX dangerous?"
   
   AstrBot processes (same query, different personality):
   - Personality: CASUAL, emoji_usage=0.6
   - Tone: ACCESSIBLE (non-technical)
   
   Response: "🔴 **Pretty serious vulnerability**
   
   **The short version**: Yes, it's bad. Affects many Linux systems.
   
   **What to do**:
   1️⃣ Check if you're affected (Linux 5.x-6.x)
   2️⃣ Update to latest kernel
   3️⃣ If you can't update, ask your admin for patches
   
   ✅ No zero-days in the wild yet."
   ```

3. **Knowledge graph enrichment**:
   ```
   Both conversations contribute to CVE knowledge base:
   - Entity: CVE-2026-XXXXX
   - Edges to: Linux, Kernel, Security exploit
   - Conversation: qua123, tg456 (separate threads)
   - Timestamp: 2026-02-19
   ```

### Integration Story: Code Review Request Across Platforms

**Scenario**: Developer on Slack wants code review. TeamLead on Discord wants summary. AstrBot coordinates.

**Workflow**:
1. **Slack request** (primary):
   ```
   User: "Review this function (file attached)"
   [code_snippet.py]
   
   AstrBot invokes:
   - Code execution plugin (syntax check)
   - LLM (Claude-3-opus, reasoning model)
   - Document indexing (for later search)
   
   Response: "✅ **Code Review** (Slack format with thread replies)
   
   **Overall**: Good structure, 2 issues found
   
   **Issue 1**: Missing null check line 15
   [inline code snippet]
   
   **Issue 2**: Inefficient loop at line 28
   Suggestion: Use list comprehension instead
   
   **Refactored snippet**:
   ```python
   results = [process(x) for x in items if x]
   ```"
   ```

2. **Discord notification** (secondary):
   ```
   DevLead receives notification in Discord channel:
   
   "📝 Code review ready in Slack
   
   👤 Developer: alice@company.com
   📄 File: analytics.py (145 lines)
   
   ⚡ Summary: 2 issues (1 critical, 1 optimization)
   ✅ Tests passing: 98/100
   
   [Click to review in Slack]"
   ```

3. **Multi-platform workflow**:
   ```python
   # In cortex.py
   async def handle_code_review_request(
     message: Message,
     platform: str
   ):
     # Primary platform: Slack
     if platform == "slack":
       review_result = await astrbot.invoke_plugin(
         "code_analysis",
         {"code": message.media[0].content}
       )
       
       slack_response = format_code_review(
         review_result,
         platform="slack",
         style="threaded"
       )
       
       await astrbot.send_message("slack", message.channel_id, slack_response)
       review_id = hash(message.content)
       
       # Secondary platform: Discord notification
       await astrbot.send_message(
         platform="discord",
         channel_id="code-reviews-channel",
         content=f"📝 New code review: {review_id}\n{review_result.summary}"
       )
   ```

### Integration Story: Multi-Bot Delegation (Federated Agents)

**Scenario**: AstrBot working with hummingbot. User asks: "What's my trading performance today?"

**Workflow**:
1. **User query on AstrBot** (Telegram):
   ```
   User: "What trading performance today?"
   ```

2. **AstrBot delegates to cortex**:
   ```python
   # AstrBot forwards to cortex
   await cortex.query_handler.invoke(
     query="trading_performance_today",
     user_context=Message(...),
     required_services=["hummingbot", "knowledge_graph"]
   )
   ```

3. **Cortex orchestrates**:
   ```python
   # Cortex queries trading actuator
   perf_data = await hummingbot.get_portfolio_state()
   # Result: {pnl: $324.67, trades_today: 47, win_rate: 0.62}
   
   # Cortex queries knowledge graph
   historical = await knowledge_graph.query(
     "trading_metrics WHERE date = TODAY"
   )
   # Result: {avg_trades_per_day: 35, avg_pnl: $200}
   ```

4. **Response generation**:
   ```python
   response = await astrbot.process_message(
     Message(
       content="Trading performance today",
       context={
         "trading_data": perf_data,
         "historical_context": historical
       }
     ),
     personality=PersonalityProfile(
       tone="FINANCIAL",
       verbose_level=0.7
     )
   )
   ```

5. **Final response to user**:
   ```
   "📊 **Trading Performance - Feb 19, 2026**
   
   **Today's Results**:
   💵 P&L: +$324.67 (+3.25%)
   📈 Trades: 47 (win rate 62%)
   
   **vs. Historical Average**:
   📊 Avg trades/day: 35 (you: +34% above avg)
   💵 Avg daily P&L: $200 (you: +62% above avg)
   
   ✅ Excellent day! Keep it up."
   ```

### Deployment Pattern: Multi-Protocol Message Gateway

**Architecture**:
```
User Platforms
  ├─→ Telegram [user query]
  ├─→ QQ [user query]
  ├─→ Discord [user query]
  └─→ Slack [user query]
        ↓
  [ADAPTER LAYER] Protocol converters
        ↓
  [ASTRBOT] Unified message processor
        ├─→ Conversation context retriever
        ├─→ Plugin invoker
        ├─→ LLM router (free-llm-api-resources)
        ├─→ Personality mapper
        ├─→ Response formatter
        ↓
  [OUTPUT LAYER] Platform serializers
        ↓
  User Platforms
  ├─→ Telegram [response]
  ├─→ QQ [response]
  ├─→ Discord [response]
  └─→ Slack [response]
```

**Pseudo-code**:
```python
# In astrbot/engine.py
async def unified_message_processor():
  while True:
    # Collect messages from all platform adapters
    msg = await message_queue.get()
    
    # Convert to canonical Message type
    canonical_msg = await msg.adapter.parse_to_canonical(msg)
    
    # Retrieve conversation context
    context = await conversation_store.get(canonical_msg.conversation_id)
    
    # Invoke cortex for intelligence
    analysis = await cortex.analyze_user_intent(
      query=canonical_msg.content,
      context=context
    )
    
    # Route to appropriate handlers
    if analysis.requires_plugin:
      plugin_result = await invoke_plugin(analysis.plugin_name, analysis.args)
      analysis.plugin_data = plugin_result
    
    # Generate LLM response
    llm_response = await cortex.invoke_llm(
      prompt=canonical_msg.content,
      context=context,
      plugin_data=analysis.plugin_data
    )
    
    # Format for target platform
    formatted = await format_for_platform(
      response=llm_response,
      platform=msg.platform,
      personality=context.personality
    )
    
    # Send via platform adapter
    await msg.adapter.send_message(canonical_msg.channel_id, formatted)
    
    # Log to knowledge graph
    await knowledge_graph.ingest({
      "user_message": canonical_msg,
      "bot_response": llm_response,
      "plugins_used": analysis.plugins_used,
      "model": llm_response.model_used,
      "timestamp": now()
    })
```

### Performance & Scalability

**Throughput**:
- **Message processing**: ~100-500ms (LLM latency dominates)
- **Platform delivery**: ~50-200ms (platform API latency)
- **Plugin execution**: ~500ms-5s (varies by plugin)

**Resource Constraints**:
- Memory: ~200MB per 1000 active conversations
- Network: 1-5 Mbps per platform (depends on volume)
- CPU: Minimal (mostly I/O and LLM latency)

**Scalability**:
- Horizontal: Deploy multiple AstrBot instances behind load balancer
- Platform support: 7+ platforms simultaneously
- Plugins: 900+ plugins available, limited only by plugin directory size

---

## L3: SharedBrain Integration Touchpoints

| Component | Interaction | Data Flow |
|-----------|------------|-----------|
| **Cortex** | Query processing | User message → Analysis → Response |
| **free-llm-api-resources** | LLM model selection | Query → Model routing → LLM |
| **hummingbot** | Trading queries | User query → Portfolio data → Response |
| **RAG-Anything** | Context retrieval | Query → Document search → Citations |
| **Knowledge Graph** | Conversation logging | Message/Response → Node creation |

---

## Configuration & Deployment

**Docker Compose**:
```yaml
astrbot:
  image: astrbot/astrbot:latest
  environment:
    PLATFORMS: "telegram,qq,discord,slack"
    LLM_MODEL: "gpt-4-turbo"
    PLUGIN_DIRECTORY: "/app/plugins"
    MAX_CONVERSATION_HISTORY: 100
  volumes:
    - ./plugins:/app/plugins
    - ./conversations:/app/data
  expose:
    - 8080
    - 5000  # webhook for platforms
```

**SharedBrain Activation**:
```yaml
actuators:
  - name: astrbot
    image: astrbot/astrbot:latest
    role: chat-dispatcher-bridge
    dependencies:
      - cortex
      - free-llm-api-resources
    resources:
      memory_mb: 256
      timeout_sec: 30
    triggers:
      - cortex.user_response_ready
      - platform_webhook.message_received
```

---

## Genomic Contribution

**Organ Type**: Multi-sensory actuator (hands, mouth, vocal cords)

**Biological Analogy**: Like vocal cords and gestures coordinating across multiple communication channels (speech, writing, sign language), AstrBot dispatches coherent responses across 7+ messaging platforms simultaneously, adapting tone and format to each channel's norms.

**Frequency**: Event-driven (response to each user message)

**Signal Strength**: Direct user impact; every user-facing response flows through AstrBot.
