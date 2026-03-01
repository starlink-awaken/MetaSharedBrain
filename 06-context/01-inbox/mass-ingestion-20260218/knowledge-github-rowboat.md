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


# Rowboat: Reverse Modeling Analysis

## L1: Core Capabilities

### 1.1 Knowledge Management System
- **Local-First Architecture**: All data stored as plain Markdown, no hosted lock-in
- **Obsidian-Compatible Vault**: Standard Markdown with backlinks for graph structure
- **Knowledge Graph Building**: Automatic relationship extraction from emails/notes
- **Persistent Context Accumulation**: Long-lived memory that compounds over time
- **Transparent Memory**: User can inspect, edit, delete any note anytime

### 1.2 AI Coworker Functions
- **Meeting Preparation**: Extract prior decisions, open questions, threads
- **Email Drafting**: Ground responses in history + prior commitments
- **Document Generation**: Create briefs, decks (PDF), project updates from context
- **Action Item Tracking**: Capture decisions, owners, deadlines
- **Voice Memo Integration**: Record voice notes → automatic transcription + graph update

### 1.3 Integration Points
- **Email**: Gmail integration for context gathering
- **Calendar**: Google Calendar for meeting context
- **Drive**: Google Drive for document context
- **Meeting Notes**: Granola, Fireflies integration
- **Search**: Brave, Exa web search integration
- **Voice**: Deepgram for voice-to-text transcription
- **Model Flexibility**: Ollama (local), OpenAI, Anthropic, any API provider

### 1.4 Extensibility Model
- **Model Context Protocol (MCP)**: 30+ tool integrations (Slack, GitHub, Linear, etc.)
- **Background Agents**: Automated workflows that run without user request
- **Custom Tools**: Can add custom integrations via MCP standard
- **Local Tool Execution**: Create files, run scripts with explicit approval

---

## L2: Design Patterns & Architecture

### 2.1 Knowledge Graph Architecture

```
Email/Calendar/Drive
    ↓
Data Ingestion Layer
    ↓
Entity Extraction (people, projects, decisions)
    ↓
Knowledge Graph Building
    ↓
Markdown Vault
    (with backlinks for relationships)
```

### 2.2 Memory Structure Pattern

```
Vault/
├── People/
│   ├── Alex.md       # Decisions with Alex, context, preferences
│   ├── Bob.md
├── Projects/
│   ├── Q2-Roadmap.md # Timeline, decisions, blockers
├── Decisions/
│   ├── Tech-Stack-2024.md  # Decision, rationale, date
├── Meeting-Prep/
│   └── 2024-02-19-alex.md  # Generated brief from graph
└── Archive/
    ├── Emails/       # Snapshot of key discussions
    └── Notes/        # User-added context
```

### 2.3 User Interaction Pattern

**Three Modes**:

1. **Synchronous**: User asks Rowboat for immediate help
   - Query knowledge graph
   - Search emails/calendar
   - Generate output (brief, draft, doc)

2. **Background Agents**: Scheduled/automated workflows
   - Morning briefing generation
   - Email draft generation queue
   - Knowledge graph update from new emails

3. **Manual Editing**: User directly edits vault
   - Add context notes
   - Update decisions
   - Link documents explicitly

### 2.4 Prompt Engineering Pattern

**Context Assembly**:
```
User Query
    ↓
Search Knowledge Graph (vector search + backlinks)
    ↓
Extract Relevant Context
    (people involved, decisions, timelines, commitments)
    ↓
Augment Prompt
    {context} + {user_instruction}
    ↓
Generate Response
    (grounded in history, not hallucinated)
```

**Key Insight**: RAG-like pattern but with **structured knowledge** (graph) instead of documents

### 2.5 Integration Architecture

#### MCP Server Pattern
```
Tool Integration
    ↓
MCP Server Adapter
    (standardized tool interface)
    ↓
Rowboat System
    (request routing, response handling)
```

Examples:
- Slack: Send messages, get thread context
- GitHub: Query PRs, issues, create feedback
- Linear: Update project status, create tasks
- ElevenLabs: Generate voice outputs

### 2.6 Local Execution Pattern

**Background Agent Execution**:
1. **Trigger**: Scheduled (daily), event-based (new email), or manual
2. **Planning**: Determine what actions to take
3. **Execution**: Run tools with user approval
4. **Persistence**: Write results to Markdown vault
5. **Monitoring**: User sees exactly what happened

---

## L3: Integration Hooks & Extension Points

### 3.1 API/Integration Contracts

#### MCP Tool Definition
```json
{
  "tool": {
    "name": "send_email",
    "description": "Send email via Gmail",
    "inputSchema": {
      "type": "object",
      "properties": {
        "to": { "type": "string" },
        "subject": { "type": "string" },
        "body": { "type": "string" },
        "draft": { "type": "boolean" }
      },
      "required": ["to", "subject", "body"]
    }
  }
}
```

#### Knowledge Graph Query API
```python
# Search vault by semantic similarity
context = rowboat.search_graph(
    query="decisions about authentication",
    top_k=5,
    entity_types=["decision", "discussion"]
)

# Get related entities
related = rowboat.get_related(
    entity_id="decision_123",
    relationships=["involved_people", "related_projects"]
)

# Add to vault
rowboat.add_note(
    title="Q2 Planning",
    content="...",
    tags=["planning", "2024-q2"],
    links={"project": "project_123"}
)
```

### 3.2 Model Abstraction Layer

```python
# Abstract model interface - swap anytime
model = rowboat.get_model()

# Local model (Ollama)
model = rowboat.set_model(
    provider="ollama",
    model_name="mistral",
    base_url="http://localhost:11434"
)

# Or API-based
model = rowboat.set_model(
    provider="anthropic",
    model_name="claude-3-opus"
)

# Same interface for all
response = model.generate(prompt, context)
```

### 3.3 Configuration Schema

```yaml
# ~/.rowboat/config/rowboat.json
{
  "vault_path": "~/Documents/rowboat-vault",
  "model": {
    "provider": "anthropic",  # or "ollama", "openai"
    "model_name": "claude-3-opus",
    "api_key": "sk-..."
  },
  "integrations": {
    "gmail": {
      "enabled": true,
      "sync_frequency": "hourly"
    },
    "calendar": {
      "enabled": true,
      "scope": "all_events"
    },
    "slack": {
      "enabled": true,
      "mcp_server": "file:///path/to/slack-mcp"
    }
  },
  "background_agents": {
    "morning_briefing": {
      "schedule": "0 8 * * *",  # 8 AM daily
      "script": "briefing_agent.md"
    }
  }
}
```

### 3.4 Background Agent Definition

```markdown
# Morning Briefing Agent

Triggered: Daily at 8 AM

## Steps

1. Query knowledge graph for today's meetings
2. Get participants from vault (notes on each person)
3. Search emails for recent context from those people
4. Generate voice note summarizing:
   - Meeting agenda
   - Key context per person
   - Open questions to raise
5. Write brief to vault as: `Meeting-Prep/{date}-{person}.md`

## Fallback
If no meetings: Generate daily priorities from project updates
```

### 3.5 Observable Hooks

**Metrics**:
- Knowledge graph size (nodes, edges, entity types)
- Search quality (precision of retrieved context)
- Generation quality (user satisfaction with drafts)
- Integration health (sync errors, API latency)
- Background agent execution (success rate, runtime)

**Events**:
- New entity discovered (person, project, decision)
- Relationship created/updated
- Integration sync completed
- Agent execution triggered/completed
- User approval needed (for file creation, etc.)

---

## L4: Phase 4 Retrieval Integration Insights

### **CRITICAL FOR PHASE 4**: Knowledge Graph as Retrieval Mechanism

Rowboat's pattern offers **alternative to vector search**: **structured knowledge graph retrieval**.

### 4.1 Graph-Based Retrieval vs Vector Search

**Traditional RAG (Vector Search)**:
```
Query → Embed → Vector Search → Unstructured Results
```

**Rowboat Pattern (Graph-Based)**:
```
Query → Entity Extraction → Graph Traversal → Structured Context
```

**Hybrid Approach for Phase 4**:
```
Query
  ↓
Vector Search (fast, general)
  +
Graph Traversal (accurate, structured)
  ↓
Rerank by relevance + relationship strength
  ↓
Return structured context + relationships
```

### 4.2 Structured Context Assembly

**Rowboat Model** (applicable to Phase 4):

1. **Entity Extraction**: Identify key entities in query
   ```
   Query: "What did we decide about caching in Q1?"
   Entities: decision, caching, Q1
   ```

2. **Graph Traversal**: Find related nodes
   ```
   decision → {people_involved, date, context_docs}
   caching → {related_decisions, implementation_status}
   Q1 → {projects_active, meetings, decisions}
   ```

3. **Context Assembly**: Gather related information
   ```
   - Decision record (date, reasoning, participants)
   - Related discussions (email threads, meeting notes)
   - Implementation status (if any)
   - Open questions remaining
   ```

4. **Structured Augmentation**: Add to LLM context
   ```
   System: You are a knowledge assistant.
   
   Relevant Context:
   - Decision (date: Jan 10): Implement Redis caching
   - Participants: Alice, Bob
   - Rationale: Performance optimization
   - Status: In progress (Alice leading)
   - Related: Issue #234 (implementation tracking)
   
   User Query: What did we decide about caching?
   ```

### 4.3 Knowledge Graph for SharedBrain Phase 4

**Entities to Track**:
```
Phase 4 Entity Types:
├── Document          (source, type, extracted_fields)
├── Entity            (person, org, concept, extracted from docs)
├── Relationship      (mentions, cites, depends_on)
├── Query             (user question, context used, answer)
├── Retrieval         (retrieved_doc, rank, similarity_score)
├── Decision          (what, why, when, who)
└── Context           (project, timeline, constraints)
```

**Graph Edges**:
- `Document → contains → Entity`
- `Query → retrieves → Document`
- `Document → references → Document` (implicit relationships)
- `Entity → related_to → Entity`
- `Decision → affects → Context`

### 4.4 Memory Compounding Pattern

**Rowboat Insight**: Each query improves future retrieval

```
Query 1: "How does Phase 4 work?"
  → User corrects/refines answer
  → Vault updated with correct info
  → Future queries find better context

Query 2: "What's the Phase 4 architecture?"
  → Leverages refined context from Query 1
  → Higher quality answer
```

**Implementation**: Save retrieved documents + feedback → refine graph over time

### 4.5 Voice Memo Integration Pattern

**For Phase 4**: Capture context via voice

```
User Voice Memo: "Phase 4 needs to handle streaming responses"
  ↓
Transcription: "phase four needs to handle streaming responses"
  ↓
Entity Extraction: Phase_4, feature:streaming
  ↓
Graph Update: Add capability request to Phase 4 node
  ↓
Future Retrieval: When querying Phase 4, include streaming requirement
```

### 4.6 Background Context Maintenance

**Automated Knowledge Graph Updates**:

```
Daily Agent: "Update Phase 4 knowledge from logs"

1. Check recent commits for Phase 4 changes
2. Scan Slack #phase-4 for decisions
3. Extract decisions → add to graph
4. Link to related documents
5. Update implementation status
6. Alert if decisions conflict with existing graph

Result: Phase 4 context always up-to-date
```

---

## Key Takeaways

1. **Local-first data**: Plain Markdown vault enables transparency + ownership
2. **Knowledge graphs work**: Structured relationships improve retrieval over pure vector search
3. **Memory compounds**: Context accumulates → better future assistance
4. **MCP standard**: Extensible tool integration without tight coupling
5. **Background agents**: Automate routine context gathering
6. **Model flexibility**: Can swap LLMs without losing knowledge

---

## Implementation Notes for SharedBrain Phase 4

- **Adopt Vault Pattern**: Store retrieved documents + context as queryable Markdown
- **Build Knowledge Graph**: Track entities (documents, concepts, decisions) + relationships
- **Hybrid Retrieval**: Vector search + graph traversal (not just one or the other)
- **Memory Refinement**: Save user corrections → improve future retrieval
- **Background Agents**: Automate Phase 4 index updates from logs/commits
- **Local Execution**: Run custom Phase 4 processing on user machine, with approval
- **Observable Memory**: User can inspect/edit knowledge graph anytime
