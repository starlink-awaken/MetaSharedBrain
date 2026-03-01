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


# Compound Engineering Plugin: Reverse Modeling Analysis

## L1: Core Capabilities

### 1.1 Compound Development Workflow
- **Plan → Work → Review → Compound Cycle**: Systematic development process with agents
- **Cross-IDE Support**: Claude Code, Cursor, OpenCode, Codex, Droid, Pi, Gemini, Copilot, Kiro
- **Conversion CLI**: Convert Claude plugins to other AI tool formats
- **Knowledge Codification**: Document learnings to make future work easier
- **Quality-First**: 80% planning/review, 20% execution

### 1.2 Workflow Commands

| Command | Purpose | Input | Output |
|---------|---------|-------|--------|
| `/workflows:plan` | Feature → Implementation Plan | Idea, requirements | Detailed plan with decisions |
| `/workflows:work` | Execute plan with tracking | Plan, git branch | Implementation + commits |
| `/workflows:review` | Multi-agent code review | Code, plan | Issues, learnings, quality score |
| `/workflows:compound` | Document learnings | Review findings | Knowledge artifact for future |

### 1.3 Agent Types

- **Planning Agent**: Break down features into tasks, create detailed plans
- **Review Agents**: Security, performance, correctness, style reviewers (multi-agent)
- **Compound Agent**: Extract reusable patterns, document decisions
- **Work Agent**: Execute plans with git + task tracking

### 1.4 Integration Capabilities
- **MCP Support**: Connect external tools (GitHub, Slack, Jira, etc.)
- **Git Integration**: Automatic branching, committing, PR creation
- **Worktree Support**: Isolated feature branches for parallel work
- **Skill Syncing**: Distribute knowledge to other AI tools
- **Personal Config Sync**: Backup and share ~/.claude/ settings

---

## L2: Design Patterns & Architecture

### 2.1 Compounding Development Cycle

```
Cycle 1: Feature A
├── Plan: Design architecture, define tests
├── Work: Implement with git tracking
├── Review: 5-agent review (security, perf, correctness, style, architecture)
├── Compound: Extract patterns, document decisions
└── Knowledge: Save to reusable skill library

Cycle 2: Feature B
├── Plan: Leverages Cycle 1 patterns → faster, more accurate plan
├── Work: Better code (patterns are known)
├── Review: Catches more issues (knows past mistakes)
└── Compound: Add new patterns → library grows
```

### 2.2 Planning Agent Pattern

**Input**: Feature idea + requirements

**Output Structure**:
```markdown
# Implementation Plan: [Feature Name]

## Requirements Analysis
- [Parsed requirements with success criteria]

## Architecture Decision
- [High-level design]
- [Technology choices with rationale]
- [Trade-offs considered]

## Detailed Tasks
1. [Task 1]
   - Subtasks
   - Dependencies
   - Effort estimate
2. [Task 2]
   ...

## Risk Analysis
- [Identified risks]
- [Mitigation strategies]

## Success Criteria
- [Measurable outcomes]
- [Testing strategy]

## Knowledge Requirements
- [What needs to be learned]
- [Reference materials]
```

**Key Pattern**: Plan includes rationale for all decisions (aids future reviews)

### 2.3 Multi-Agent Review Pattern

**5 Parallel Reviews**:

1. **Security Review**: Authentication, injection, secret handling, permissions
2. **Performance Review**: Complexity, caching, database queries, memory usage
3. **Correctness Review**: Logic errors, edge cases, error handling, tests
4. **Style Review**: Code organization, naming, documentation, consistency
5. **Architecture Review**: Layering, modularity, reusability, patterns

**Aggregation**:
```
Per Issue:
├── Severity: P0 (blocking) | P1 (fix this week) | P2 (nice-to-have)
├── Confidence: (0-100%)
├── Evidence: [code snippet + explanation]
└── Recommendation: [fix or rationale for not fixing]

Overall Score:
├── Security: 85/100
├── Performance: 72/100
├── Correctness: 91/100
├── Style: 88/100
├── Architecture: 79/100
└── OVERALL: 83/100
```

### 2.4 Compound/Knowledge Extraction Pattern

**Input**: Review findings + code changes

**Output: Reusable Skill**

```markdown
# Skill: Handle Pagination Safely

## Problem
Large dataset queries fail without pagination. Offset pagination has cursor stability issues.

## Solution
Use cursor-based pagination with encoded position markers.

## When to Use
- Fetching large result sets (>1000 items)
- Real-time data where position can change
- High-throughput APIs

## Implementation Pattern
```python
def paginate_cursor_based(query, cursor=None, limit=50):
    """Cursor-based pagination pattern.
    
    Cursor is base64(id=last_item_id, direction=asc|desc)
    This is stable across insertions/deletions.
    """
    if cursor:
        last_id = decode_cursor(cursor)
        query = query.filter(Item.id > last_id)
    
    items = query.limit(limit + 1).all()
    has_more = len(items) > limit
    
    if has_more:
        next_cursor = encode_cursor(items[-1].id)
    else:
        next_cursor = None
    
    return items[:limit], next_cursor
```

## Related Patterns
- [Offset pagination (when to avoid)]
- [Keyset pagination (alternative)]

## Review Findings
- Prevents N+1 queries
- Handles concurrent inserts safely
- More efficient than offset pagination
```

### 2.5 Plugin Marketplace Format

**Plugin Structure**:

```
compound-engineering-plugin/
├── agents/
│   ├── planning-agent.md         # Detailed agent instructions
│   ├── review-agent.md
│   ├── compound-agent.md
│   └── work-agent.md
├── skills/
│   ├── planning-patterns.md      # Reusable planning patterns
│   ├── review-patterns.md        # Common issues to look for
│   ├── compound-patterns.md      # How to extract knowledge
│   └── domain-specific/
│       ├── react-components.md
│       ├── database-design.md
│       └── api-design.md
├── commands/
│   ├── plan.md                   # /workflows:plan command
│   ├── work.md                   # /workflows:work command
│   ├── review.md                 # /workflows:review command
│   └── compound.md               # /workflows:compound command
└── README.md                      # Installation + overview
```

### 2.6 Cross-IDE Plugin Conversion

**Conversion Pattern**:

```
Claude Code Plugin Format
    ↓
Abstract Intermediate Format
    ↓
Target Format (OpenCode, Codex, Droid, Pi, Gemini, Copilot, Kiro)
```

**Mapping**:
- Claude commands → OpenCode agents/skills
- Markdown + YAML → Each platform's format
- MCP servers → Platform-specific equivalents
- Tool definitions → Target tool syntax

---

## L3: Integration Hooks & Extension Points

### 3.1 API/Command Contracts

#### Planning Command
```markdown
/workflows:plan

Input:
- Feature description (text)
- Requirements (list)
- Constraints (time, dependencies)
- Context (related features)

Output:
- Implementation plan (structured markdown)
- Task list with effort estimates
- Risk assessment
- Decision rationale
```

#### Review Command
```markdown
/workflows:review

Input:
- Code to review (file/directory)
- Plan/spec (for correctness check)
- Test results (optional)

Output:
- 5 review reports (security, perf, correctness, style, architecture)
- Consolidated severity scores
- Actionable recommendations
- Quality metrics
```

#### Compound Command
```markdown
/workflows:compound

Input:
- Review findings
- Implementation code
- Test results
- Decision history

Output:
- Extracted skill/pattern
- Usage guidelines
- Related patterns
- Stored in knowledge library
```

### 3.2 Skill Library Integration

```javascript
// Load existing skills for planning
const patterns = loadSkills('planning-patterns.md');
const plan = planningAgent.create(feature, patterns);

// Load existing patterns for code generation
const codePatterns = loadSkills('react-components.md');
const code = workAgent.implement(plan, codePatterns);

// Load past review findings
const reviewHistory = loadSkills('review-patterns.md');
const review = reviewAgent.execute(code, reviewHistory);
```

### 3.3 Git Integration Contract

```bash
# Create worktree for feature
git worktree add feature/user-auth origin/main

# Work agent commits with semantic messages
git add .
git commit -m "feat: implement JWT authentication

- Add JWT token generation with 24h expiration
- Implement refresh token rotation
- Add token validation middleware
- Covers edge cases: expired tokens, revoked tokens, malformed JWT

Risk handled: Token replay (nonce tracking)
Tested: 12 test cases, 100% coverage"

# Create PR with compound findings
gh pr create \
  --title "feat: implement JWT authentication" \
  --body "$(cat review_summary.md)" \
  --reviewer @alice @bob
```

### 3.4 Skill Syncing Configuration

```bash
# Sync from Claude Code to OpenCode
bunx @every-env/compound-plugin sync --target opencode

# This syncs:
# ~/.claude/skills/ → ~/.config/opencode/skills/ (as symlinks)
# ~/.claude/settings.json → ~/.config/opencode/mcp.json
# ~/.claude/agents.md → ~/.config/opencode/agents/ (converted to .md)

# Result: Skills available in OpenCode immediately
```

### 3.5 Configuration Schema

```yaml
# ~/.claude/compound-config.yaml
compound:
  philosophy: "Each unit of work makes future work easier"
  
  planning:
    include_risk_analysis: true
    estimate_effort: true
    document_decisions: true
    
  review:
    agent_count: 5
    min_confidence_threshold: 75
    auto_fail_on_security_p0: true
    
  compound:
    auto_extract_patterns: true
    store_location: "~/.claude/skills/compound-patterns/"
    
  git:
    auto_create_worktrees: true
    semantic_commits: true
    auto_create_pr: true
    
  sync:
    targets: ["opencode", "copilot"]
    frequency: "on_save"
```

### 3.6 Observable Hooks

**Metrics**:
- Plan quality (how many review issues found per lines of code)
- Compounding effect (pattern reuse rate over time)
- Review severity distribution (P0 vs P1 vs P2)
- Skill library growth (new patterns extracted)
- Time saved (cycles get faster as library grows)

**Events**:
- Plan created/updated
- Work started/completed
- Review completed with findings
- Compound pattern extracted
- Skill added to library

---

## L4: Phase 4 Retrieval Integration Insights

### **CRITICAL FOR PHASE 4**: Compound Development for Retrieval Systems

Compound engineering pattern directly applies to Phase 4 development.

### 4.1 Phase 4 Development Workflow

**Cycle 1: Basic Retrieval**
```
Plan:
- Define document ingestion pipeline
- Choose embedding model
- Set up vector store

Work:
- Implement document parsing
- Implement embedding generation
- Implement vector similarity search

Review:
- Security: Secrets management in credentials
- Perf: Batch embedding for cost optimization
- Correctness: Handle malformed documents
- Architecture: Modular extraction pipeline

Compound:
- Skill: Document extraction pipeline
- Skill: Cost optimization via batching
- Decision: Which embedding model + why
```

**Cycle 2: Hybrid Retrieval**
```
Plan:
- Builds on Cycle 1 patterns
- Adds keyword search component
- Adds reranking logic

Work:
- Implement BM25 indexing
- Implement reranking algorithm
- Integrate with Cycle 1 vector search

Review:
- Leverages Cycle 1 review findings
- Adds: Ranking quality metrics
- Adds: Precision/recall evaluation

Compound:
- Skill: Hybrid search implementation
- Skill: Reranking strategies
- Decision: BM25 vs other algorithms
```

**Result**: Phase 4 gets progressively better as library grows

### 4.2 Extraction of Phase 4 Patterns

**From Planning**:
```markdown
# Pattern: Cost-Optimized Embedding Pipeline

## Problem
Embedding all documents with OpenAI API is expensive ($0.02 per 1M tokens).

## Solution
Batch documents, cache embeddings, use cheaper models for low-priority docs.

## Implementation
1. Use sentence-transformers (free) for low-value documents
2. Reserve OpenAI for critical documents
3. Cache results in pgvector
4. Batch requests (50 docs at a time)

## Cost Analysis
- Naive approach: 1M docs × $0.02 = $20,000
- Optimized: 100K critical × $0.02 + 900K cheap = $2,000 → 90% savings
```

**From Review**:
```markdown
# Pattern: Handle Extraction Failures Gracefully

## Issue Found
If embedding generation fails for 1 document, entire batch fails.

## Solution
Implement per-document retry + partial results handling.

## Code
def batch_embed_with_fallback(documents):
    results = {}
    for doc in documents:
        try:
            embedding = embed(doc)
            results[doc.id] = embedding
        except RateLimitError:
            # Retry with exponential backoff
            results[doc.id] = retry_with_backoff(doc)
        except Exception:
            # Fallback to cached embedding
            results[doc.id] = get_cached_embedding(doc.id)
    return results
```

### 4.3 Knowledge Library for Phase 4

**Reusable Patterns**:
```
Phase 4 Patterns/
├── Ingestion/
│   ├── batch-document-processing.md
│   ├── format-detection.md
│   └── text-extraction-strategies.md
├── Embedding/
│   ├── cost-optimized-embedding.md
│   ├── fine-tuning-embeddings.md
│   └── embedding-caching.md
├── Retrieval/
│   ├── hybrid-search-implementation.md
│   ├── reranking-strategies.md
│   └── semantic-search-evaluation.md
├── Quality/
│   ├── extraction-quality-metrics.md
│   ├── retrieval-precision-measurement.md
│   └── embedding-quality-evaluation.md
└── Scaling/
    ├── horizontal-scaling-pipeline.md
    ├── batching-strategies.md
    └── cost-optimization-patterns.md
```

### 4.4 Decision Documentation in Phase 4

**Every Phase 4 decision captured**:

```markdown
# Decision: Use sentence-transformers over OpenAI embeddings

## Context
- 1M documents to embed
- Budget constraint
- Real-time retrieval requirement

## Options Considered
1. OpenAI embeddings ($20k cost)
2. Sentence-transformers ($0, self-hosted)
3. Hybrid (mix both)

## Decision
Use sentence-transformers with option to upgrade critical docs to OpenAI

## Rationale
- 95% cost reduction
- Better privacy (no external API)
- Self-hosted control
- Benchmarks show acceptable quality for our use case

## Risks Mitigated
- Quality: Acceptance testing with 100 sample queries
- Latency: Batch embedding doesn't block ingestion
- Flexibility: Can change model later if needed

## Learnings
- Domain-specific fine-tuning can close quality gap
- Caching is more important than model choice
```

### 4.5 Review Checklist for Phase 4

**Security Review**:
- ✓ Credentials not logged
- ✓ Vector DB access controlled
- ✓ API keys rotated
- ✓ Data sanitization before embedding

**Performance Review**:
- ✓ Embedding batched (not per-document)
- ✓ Vector search uses indices
- ✓ Cache hit rate > 80%
- ✓ Latency < 500ms for top-k retrieval

**Correctness Review**:
- ✓ Handles empty documents
- ✓ Handles oversized documents (> chunk limit)
- ✓ Embedding dimension matches model
- ✓ Similarity scores in [0, 1]

### 4.6 Compounding Effect Over Time

```
Month 1: Basic vector search
- Time: 2 weeks of development
- Quality: 75% retrieval accuracy
- Library: 5 patterns documented

Month 2: Hybrid retrieval + reranking
- Time: 1 week (reused Month 1 patterns)
- Quality: 88% accuracy
- Library: 12 patterns

Month 3: Fine-tuned embeddings + cost optimization
- Time: 3 days (mostly pattern application)
- Quality: 92% accuracy
- Library: 20+ patterns

Timeline: Accelerating → Knowledge compounds exponentially
```

---

## Key Takeaways

1. **Quality-first**: Plan + Review before execution
2. **Compounding**: Each cycle should make next cycle easier
3. **Knowledge codification**: Document patterns for reuse
4. **Multi-agent review**: Catch issues planning agent missed
5. **Decision rationale**: Explain decisions for future reference
6. **Cross-tool support**: Skills portable across AI tools

---

## Implementation Notes for SharedBrain Phase 4

- **Adopt Planning Pattern**: Create detailed Phase 4 plans with decision rationale
- **Implement Multi-Agent Review**: 5-point review for Phase 4 code quality
- **Extract Patterns**: Document Phase 4 patterns (embedding, retrieval, optimization)
- **Build Skills Library**: Accumulate reusable Phase 4 skills over time
- **Track Compounding**: Measure how patterns accelerate future cycles
- **Sync Knowledge**: Share Phase 4 patterns with team via skill syncing
- **Document Decisions**: Every Phase 4 decision should explain rationale for future context
