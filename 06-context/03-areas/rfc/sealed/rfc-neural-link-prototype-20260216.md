---
Type: RFC
ID: RFC-NEURAL
Status: DRAFT
Strategy: Cognition
Pack: SIGMA-v04
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 06-context/INDEX.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L3
---

## 0. 形式化摘要 ≝

```
Rfc neural link prototype 20260216 ≝ { ... }
```



> Meta-Mechanism Reference: 06-context/30-areas/rfc/active/rfc-discussion-to-protocol-mechanism-20260216.md

# RFC: NL-1 Neural Link Prototype

## Abstract

Neural Link is a **context-aware intent prediction system** that proactively suggests actions based on injected context. This RFC defines the prototype architecture for monitoring external context sources, predicting user intent, and providing proactive suggestions to the SharedBrain system.


---

## Problem Statement

### Current Limitations

1. **Reactive Only**: SharedBrain waits for explicit user input before acting
2. **Context Blind**: No awareness of user's current work, clipboard, or files
3. **High Friction**: Users must manually describe context each time
4. **Missed Opportunities**: System could help earlier but doesn't know it's needed

### User Impact

- Repetitive context descriptions
- Slower workflow due to manual context transfers
- Reduced serendipitous discovery
- Higher cognitive load on users

---

## Solution Overview

### Three-Layer Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     PROACTIVE LAYER                       │
│              (Suggestion Engine + UI)                      │
└─────────────────────────────────────────────────────────────┘
                            ▲
                            │ predictions, confidence
                            │
┌─────────────────────────────────────────────────────────────┐
│                    PREDICTION LAYER                        │
│          (Intent Classifier + Heuristics)                   │
└─────────────────────────────────────────────────────────────┘
                            ▲
                            │ raw context
                            │
┌─────────────────────────────────────────────────────────────┐
│                   INJECTION LAYER                          │
│         (File Watcher | Clipboard | API)                    │
└─────────────────────────────────────────────────────────────┘
```

---

## Component 1: Context Injection

### Purpose

Capture raw context from external sources and normalize it for processing.

### Mechanisms

#### 1.1 File Watching (PRIMARY)

**What**: Monitor specific files/directories for changes

**Configuration**:
```yaml
watch_targets:
  - path: "./07-memory/01-feedback/"
    pattern: "*.md"
    events: [created, modified]
  - path: "./SOUL.md"
    events: [modified]
```

**Implementation**:
- Use Python `watchdog` library
- Debounce changes (500ms window)
- Emit normalized events: `{type: "file", path: "...", content: "...", timestamp: "..."}`

**Example Workflow**:
```
User edits: 07-memory/01-feedback/session_note.md
  → File Watcher detects change
  → Extracts content
  → Injects into Neural Link
  → Predictor analyzes
  → Suggestion: "Create RFC based on this feedback?"
```

#### 1.2 Clipboard Monitoring (OPTIONAL v2)

**What**: Monitor clipboard for text changes

**Configuration**:
```yaml
clipboard:
  enabled: false  # Requires user consent
  debounce_ms: 1000
  max_history: 10
```

**Implementation**:
- Platform-specific clipboard access (macOS: `pbpaste`, Linux: `xclip`)
- Poll every 1 second when enabled
- Filter: Only capture text > 50 chars (reduce noise)

**Example Workflow**:
```
User copies error message to clipboard
  → Clipboard Monitor detects
  → Injects text
  → Predictor recognizes: "Python traceback"
  → Suggestion: "Search for solution in Knowledge Base?"
```

#### 1.3 API Endpoint (ADVANCED)

**What**: REST endpoint for programmatic context injection

**Specification**:
```yaml
api:
  enabled: true
  port: 8765
  endpoints:
    - POST /context
      body: {source: "...", type: "...", content: "..."}
    - GET /recent
      response: {contexts: [...]}
```

**Use Cases**:
- Browser extensions inject active tab
- IDE plugins inject selected code
- External tools inject results

### Normalized Context Schema

All injection mechanisms produce:

```typescript
interface InjectedContext {
  id: string;              // UUID
  source: "file" | "clipboard" | "api";
  type: "text" | "code" | "error" | "url";
  content: string;
  metadata: {
    path?: string;         // For files
    timestamp: string;
    length: number;
    language?: string;     // For code
  };
}
```

---

## Component 2: Intent Prediction

### Purpose

Analyze injected context and predict what the user wants to do next.

### Strategy: Hybrid Approach

#### Phase 1: Rule-Based Heuristics (MVP)

**Why**: Fast, deterministic, explainable, no LLM needed

**Implementation**:

```python
# Intent categories
INTENTS = {
    "research": ["research", "search", "find", "what is", "explain"],
    "create_rfc": ["proposal", "change", "architecture", "design"],
    "create_task": ["todo", "task", "fix", "implement"],
    "knowledge_query": ["remember", "where", "when", "how"],
    "code_assist": ["function", "bug", "optimize", "refactor"],
}

# Pattern matching
def predict_intent(context: InjectedContext) -> IntentPrediction:
    text = context.content.lower()

    # Check for error messages
    if "error" in text or "exception" in text or "traceback" in text:
        return IntentPrediction(
            intent="debug",
            confidence=0.8,
            reasoning="Detected error indicators",
            suggestion="Analyze error and suggest fix"
        )

    # Check for code
    if context.type == "code":
        return IntentPrediction(
            intent="code_assist",
            confidence=0.7,
            reasoning="Code content detected",
            suggestion="Review and suggest improvements"
        )

    # Check for research keywords
    if any(kw in text for kw in INTENTS["research"]):
        return IntentPrediction(
            intent="research",
            confidence=0.6,
            reasoning="Research keywords detected",
            suggestion=f"Research: {context.content[:50]}..."
        )

    # Default
    return IntentPrediction(
        intent="general",
        confidence=0.3,
        reasoning="No strong signal",
        suggestion="Summarize and store in memory"
    )
```

**Intent Categories**:
- `research`: Search knowledge base, web
- `create_rfc`: Propose architectural changes
- `create_task`: Add to global todo
- `knowledge_query`: Query memory system
- `code_assist`: Code review, refactoring
- `debug`: Error analysis
- `general`: Fallback

#### Phase 2: LLM-Based (Future v2)

**Why**: Better nuance, handles ambiguity

**Implementation**:
```python
# Using Claude API or local LLM
def predict_intent_llm(context: InjectedContext) -> IntentPrediction:
    prompt = f"""
Context: {context.content}
Type: {context.type}

Predict user intent from these categories:
{", ".join(INTENTS.keys())}

Response: JSON with intent, confidence (0-1), reasoning
"""

    response = llm_client.predict(prompt)
    return IntentPrediction(**response)
```

### Prediction Schema

```typescript
interface IntentPrediction {
  id: string;              // UUID
  context_id: string;      // Reference to injected context
  intent: string;          // Intent category
  confidence: number;       // 0.0 to 1.0
  reasoning: string;        // Why this prediction
  suggestion: string;       // Actionable suggestion
  timestamp: string;
}
```

### Confidence Thresholds

| Confidence | Action |
|------------|--------|
| > 0.7 | **Auto-suggest**: Present suggestion immediately |
| 0.4-0.7 | **Queue**: Store for manual review |
| < 0.4 | **Ignore**: No action (too uncertain) |

---

## Component 3: Proactive Suggestion Interface

### Purpose

Present predictions to users in an actionable, non-intrusive way.

### Interface Design

#### 3.1 CLI Notification (v1 MVP)

**Format**:
```
[Neural Link] Suggestion:
📌 Create RFC for "Memory system optimization"
   Based on: feedback in 07-memory/01-feedback/
   Confidence: 0.8

Commands:
  • Accept: neural accept
  • Ignore: neural ignore
  • Details: neural info <suggestion-id>
```

**Implementation**:
- Broadcast to `08-infrastructure/01-hive/Bulletin.md`
- Add metadata to Hive messages
- Simple CLI for responses

#### 3.2 TUI Dashboard (v2)

**Format**:
```
┌─────────────────────────────────────┐
│        Neural Link Dashboard        │
├─────────────────────────────────────┤
│ Recent Suggestions                 │
│ • [0.8] Create RFC...     [✓]   │
│ • [0.6] Research topic...   [ ]   │
│ • [0.9] Debug error...    [✗]   │
├─────────────────────────────────────┤
│ Context Sources Active             │
│ ✓ File Watcher                    │
│ ✓ API Endpoint (localhost:8765)  │
│ ✗ Clipboard Monitor               │
└─────────────────────────────────────┘
```

#### 3.3 Web UI (v3)

- Real-time suggestions via WebSocket
- Accept/reject with one click
- Historical view of suggestions
- Confidence tuning

### Suggestion Lifecycle

```
[Context Injected]
      ↓
[Predict Intent] → Confidence Check
      ↓                        ↓
  [Confidence > 0.4]    [Ignore]
      ↓
[Queue Suggestion]
      ↓
[Present to User] → [User Action]
      ↓                    ↓        ↓
   [Accept]          [Ignore]   [Modify]
      ↓
[Execute Action]
```

### Action Mapping

Each intent maps to specific actions:

```python
ACTION_MAP = {
    "research": lambda ctx: search_knowledge_base(ctx.content),
    "create_rfc": lambda ctx: create_rfc_draft(ctx.content),
    "create_task": lambda ctx: add_global_todo(ctx.content),
    "knowledge_query": lambda ctx: query_memory(ctx.content),
    "code_assist": lambda ctx: review_code(ctx.content),
    "debug": lambda ctx: analyze_error(ctx.content),
    "general": lambda ctx: store_in_memory(ctx.content),
}
```

---

## Architecture

### Directory Structure

```
08-infrastructure/02-systems/neural_link/
├── README.md                    # This RFC (symlink)
├── injector.py                  # Context injection CLI
├── predictor.py                 # Intent predictor
├── suggester.py                 # Suggestion engine
├── config.yaml                  # Configuration
├── requirements.txt              # Dependencies
└── tests/
    ├── test_injector.py
    ├── test_predictor.py
    └── test_e2e.py
```

### Data Flow

```
User Activity (File Edit / Clipboard / API)
                ↓
        injector.py (Capture)
                ↓
        Normalized Context
                ↓
        predictor.py (Analyze)
                ↓
        Intent Prediction
                ↓
        suggester.py (Queue)
                ↓
        Hive Bulletin / CLI
                ↓
        User (Accept/Ignore)
                ↓
        Action Execution
```

### Integration Points

1. **Memory System** (`07-memory/`): Store context, predictions
2. **Hive System** (`08-infrastructure/01-hive/`): Broadcast suggestions
3. **Task System** (`05-actors/04-tasks/`): Auto-create todos
4. **RFC System** (`06-context/30-areas/rfc/`): Auto-generate drafts

---

## Implementation Plan

### Phase 1: MVP (This RFC)

- [x] RFC documentation
- [ ] File watching injection
- [ ] Rule-based intent prediction
- [ ] CLI suggestion interface
- [ ] Basic action mapping

### Phase 2: Enhancement (v2)

- [ ] Clipboard monitoring
- [ ] API endpoint
- [ ] LLM-based prediction
- [ ] TUI dashboard
- [ ] Confidence learning (user feedback)

### Phase 3: Production (v3)

- [ ] Web UI
- [ ] Multi-source context fusion
- [ ] Real-time suggestion streaming
- [ ] Privacy controls (opt-in sources)

---

## Testing Strategy

### Unit Tests

```python
# Test file watching
def test_file_watcher_detects_change():
    assert injector.detect_change("test.md") == True

# Test intent prediction
def test_predict_error_content():
    ctx = InjectedContext(content="Error: FileNotFoundError", type="text")
    pred = predictor.predict(ctx)
    assert pred.intent == "debug"
    assert pred.confidence > 0.7
```

### Integration Tests

```python
# Test end-to-end
def test_inject_to_suggest():
    # Inject context
    injector.inject_file("test_file.md")

    # Wait for prediction
    time.sleep(0.5)

    # Verify suggestion
    suggestions = suggester.get_recent()
    assert len(suggestions) > 0
    assert suggestions[0].confidence > 0
```

### Manual Testing

1. Edit a file in `07-memory/01-feedback/`
2. Run `python injector.py --watch`
3. Observe CLI suggestion
4. Accept suggestion with `neural accept`
5. Verify action executed

---

## Privacy & Security

### Data Handling

**Context Data**:
- Stored locally in `07-memory/02-state/neural_link/`
- Never transmitted to external services (unless LLM v2)
- Retained for 7 days, then auto-purged

**User Consent**:
- Clipboard monitoring requires explicit opt-in
- API endpoint can be disabled
- All actions require user confirmation

### Access Control

- Only local filesystem access
- No network calls (v1)
- Sandbox execution of actions

---

## Success Metrics

### Technical Metrics

- **Latency**: < 100ms from injection to prediction
- **Accuracy**: > 70% of high-confidence predictions accepted
- **Coverage**: 100% of watched files detected

### User Metrics

- **Adoption**: Users enable file watching
- **Utility**: Suggestions save time vs manual workflow
- **Satisfaction**: Low false-positive rate

---

## Open Questions

1. **LLM Provider**: Which LLM for v2? (Claude API, local Ollama, etc.)
2. **Privacy Model**: Should context be encrypted at rest?
3. **Scope**: Which files to watch by default?
4. **Feedback**: How to capture user acceptance/rejection for learning?

---

## References

- **SharedBrain Architecture**: `02-heaven/05-fabrication/architecture.md`
- **Memory System**: `07-memory/README.md`
- **Hive System**: `08-infrastructure/01-hive/README.md`
- **Task System**: `05-actors/04-tasks/README.md`

---

## Appendix: Example Sessions

### Session 1: RFC Creation

```
[User edits: 07-memory/01-feedback/performance_issue.md]

[Neural Link] Suggestion:
📌 Create RFC: "Memory System Performance Optimization"
   Based on: performance_issue.md
   Confidence: 0.85
   Reasoning: Feedback about system performance

Commands:
  • Accept: neural accept
  • Ignore: neural ignore

[User runs: neural accept]

[System]: Created draft RFC at 06-context/30-areas/rfc/active/rfc-memory-perf.md
```

### Session 2: Error Debugging

```
[User copies to clipboard]
Traceback (most recent call last):
  File "app.py", line 42, in <module>
    connect_database()
ConnectionError: Database unreachable

[Neural Link] Suggestion:
🔧 Analyze and fix database connection error
   Based on: Clipboard content
   Confidence: 0.9
   Reasoning: Detected Python traceback

Commands:
  • Accept: neural accept
  • Ignore: neural ignore

[User runs: neural accept]

[System]:
  1. Checking database status...
  2. Checking connection config...
  3. Suggestion: Ensure DATABASE_URL is set in .env
```

---

**EOF**

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
