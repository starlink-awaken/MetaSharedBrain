---
Type: Knowledge
Status: ACTIVE
Version: 1.0
Owner: '@Prime'
Created: 2026-02-18
Layer: L4
Authority: 09-output/INDEX.md
---


# Total Unification Plan: External Links Deep Dive Synthesis

**Sources Analyzed**: Rowboat (GitHub), Active-Zero (arXiv 2602.11241), Industry Standards (2026 agentic workflows)  
**Output Format**: Three Actionable Briefs

---

## 1. INTEGRATION BRIEF: Rowboat → Automated Feedback Loop

### The Rowboat Insight

**Problem Rowboat Solves**: 
Most AI systems reconstruct context cold every time (RAG, search, retrieval). Rowboat maintains **long-lived knowledge graphs** where feedback compounds and backlinks create relationships.

**Current SharedBrain State**:
- Feedback is MANUALLY written to `07-memory/01-feedback/`
- EvolutionEngine must manually parse these artifacts
- Loop is NOT closed (feedback sits idle)

**Rowboat's Architecture Pattern** (Key Principles):
1. **Plain text first** (Markdown + backlinks, not hidden in DB)
2. **Automatic updates** (new info → graph updates immediately)
3. **Background agents** (routine tasks run without human trigger)
4. **RAG-grounded** (retrieval uses compound context, not fresh search)

### Implementation: Three-Phase Automation

#### Phase 1: Feedback Graph Standard

```yaml
Feedback Entity Model:
  - Source: (agent_id, task_id, timestamp)
  - Failure Type: (tool-error, context-loss, routing-fail, timeout, escalated)
  - Root Cause: (detailed explanation)
  - Solution Attempted: (what was tried)
  - Outcome: (success | partial | failed)
  - Confidence: (0.0-1.0 - how certain are we?)
  - Similar To: [backlinks to past errors]
  - Resolved By: [backlinks to solution patterns]

Relationships:
  - failed_on → (task, domain, task_type)
  - similar_to → (past_errors in 07-memory/)
  - resolved_by → (solution techniques in learned-patterns/)
  - caused_by → (root technical cause)
```

#### Phase 2: Background Feedback Evaluation Agent

```
ROLE: Automated Feedback Classifier
INPUT: Execution logs (from 05-actors/04-tasks/ runs)
PROCESS:
  1. Detect failures in real-time
  2. Classify: (type, severity, confidence)
  3. Link to similar past errors (search 07-memory/)
  4. Check if solution already exists
  5. If new: flag for EvolutionEngine review
ACTIONS:
  - Create/update feedback entity in 07-memory/01-feedback/
  - Update backlinks to related errors
  - Trigger notification if high-confidence novel failure
OUTPUT: Enriched feedback graph
GOVERNANCE: 04-governance/02-protocols/feedback-classification.md
```

#### Phase 3: Feedback Query API
**Used By**: EvolutionEngine, Workers, RFC process

```
API Examples:

1. Get Recent Errors in Domain:
   query:
     domain: "API_integration"
     confidence: >=0.8
     lookback: "7d"
   returns: [error1, error2, ...] ranked by recency + confidence

2. Find Similar Errors:
   query:
     error_type: "tool-error"
     tool_name: "fetch_url"
     include_solutions: true
   returns: [similar_errors with known fixes]

3. Pattern Recognition:
   query:
     recurring_failure: true
     count: >=3
     timespan: "30d"
   returns: [patterns that need root cause fix]
```

### Rowboat Integration Payoff

| Before (Manual) | After (Rowboat Pattern) |
|---|---|
| Feedback written once, sits idle | Feedback auto-classified, linked, searchable |
| EvolutionEngine manually scans `01-feedback/` | EvolutionEngine queries feedback graph API |
| Relationships hidden in prose | Backlinks make patterns explicit |
| No context accumulation | Compound feedback (similar errors cross-link) |
| High human overhead | Background agents eliminate manual review |


---

## 2. ACTIVE-ZERO IMPLEMENTATION PATH: Self-Evolving EvolutionEngine

### The Active-Zero Insight (arXiv 2602.11241)

**Research Finding**: Vision-language models using self-play waste 60% effort on:
- Trivial samples (already mastered → no improvement)
- Impossible samples (beyond current ability → frustrating)
- Random difficulty → no curriculum

**Active-Zero Solution**: Three co-evolving agents:
1. **Searcher**: "Find tasks at our frontier (40-60% success rate)"
2. **Questioner**: "Create new tasks at exactly this difficulty"
3. **Solver**: "Improve through reward signal"


### How to Apply to SharedBrain EvolutionEngine

**Current State** (Implied):
- EvolutionEngine updates prompts/rules (scripted, reactive)
- No systematic way to find "what to improve next"
- Improvement is ad-hoc, not curriculum-driven

**Active-Zero State** (Proposed):

```
┌─────────────────────────────────────────────────────────────┐
│        ACTIVE-ZERO EVOLUTION CYCLE (Weekly)                │
└─────────────────────────────────────────────────────────────┘

TIER 1: CAPABILITY FRONTIER ASSESSMENT
├─ Question: "Where are we really growing?"
├─ Measurement:
│  ├─ Domain: API_integration, workflow_planning, memory_mgmt, etc.
│  ├─ Task Type: read-only, write-safe, write-risky, orchestration
│  ├─ Complexity Band: basic (1-3 steps), moderate (4-6), complex (7+)
│  └─ Metric: (success_count / total_attempts) per band
├─ Target: Identify bands at 40-60% success (GROWTH ZONE)
│  ├─ <40%: too hard, skip for now
│  ├─ 40-60%: OPTIMAL (next frontier)
│  ├─ 60-85%: maturing
│  └─ >85%: LOCK (prevent regression)
└─ Output: `CAPABILITY_FRONTIER.md` (weekly update)

TIER 2: ACTIVE TASK SEEKING (Searcher Agent)
├─ Question: "What tasks should we practice?"
├─ Process:
│  ├─ Query: task repository for:
│  │  ├─ Similar to ✓recently solved tasks
│  │  ├─ But +1 difficulty notch harder
│  │  ├─ New variations of mastered patterns
│  │  └─ Not in LOCK zone (already mastered)
│  ├─ Rank by: (novelty, relevance to frontier, cost-to-solve)
│  └─ Budget: Select TOP 20 tasks for week
├─ Agent: `Searcher` (05-actors/03-workers/)
└─ Output: `FRONTIER_TASK_QUEUE.md` (weekly)

TIER 3: TASK SYNTHESIS (Questioner Agent)
├─ Question: "Can we create tasks at frontier difficulty?"
├─ Process:
│  ├─ Input: Frontier bands at 40-60% success
│  ├─ Generate novel tasks by:
│  │  ├─ Combining mastered subtasks in new ways
│  │  ├─ Adding 1 dimension of complexity:
│  │  │  ├─ More steps (2→3→4 tool calls)
│  │  │  ├─ More branches (if/else logic)
│  │  │  ├─ Harder state management
│  │  │  └─ Tighter constraints (latency, cost)
│  │  └─ Validate cost-to-solve stays within budget
│  ├─ Quantity: Generate 5-10 synthetic tasks/week
├─ Agent: `Questioner` (05-actors/03-workers/)
└─ Output: `SYNTHETIC_FRONTIER_TASKS.md`

TIER 4: FOCUSED LEARNING (Execution)
├─ Run all frontier + synthetic tasks
├─ Measure:
│  ├─ Success rate (did we solve it?)
│  ├─ Efficiency (steps, latency, cost)
│  ├─ Patterns (what technique worked?)
│  └─ Failures (what broke? why?)
├─ Feedback: Log everything in 07-memory/01-feedback/
├─ Decision:
│  ├─ IF success > 65%: Frontier moves UP (harder tasks next week)
│  ├─ IF success 40-65%: Stay at same difficulty (need more practice)
│  └─ IF success < 40%: Frontier moves DOWN (too hard, was miscalibrated)
└─ Output: Updated capability_frontier.md

TIER 5: LOCK & REGRESSION (Stability)
├─ Tasks at >85% success: LOCK (add to regression suite)
├─ Weekly regression run (prevent catastrophic forgetting)
├─ Document: Solution patterns → 07-memory/05-knowledge/
├─ Pattern Template:
│  ├─ Problem: "When user asks for X..."
│  ├─ Solution: "Use approach Y because..."
│  ├─ Prerequisites: "Requires capability Z"
│  ├─ Confidence: 0.85+ (only lock high-confidence)
│  └─ Counter-examples: "Don't use if..."
└─ Update: 02-heaven/05-fabrication/ (meta-rules)
```

### Implementation Roadmap (6 Weeks)

**Week 1-2: Foundation**
- Create `05-actors/04-tasks/CAPABILITY_FRONTIER.md`
  - Schema: (domain, task_type, complexity_band) → success_rate
  - Historical data: timestamp → success_rate (track trends)
- Run baseline: 100 diverse tasks, categorize outcomes
- Establish first frontier profile

**Week 2-3: Searcher Agent**
- Build task agent:
  ```
  ROLE: Find frontier-aligned tasks
  INPUT: Capability frontier (domains at 40-60%)
  PROCESS:
    1. Query task repository (05-actors/04-tasks/global-todo.md)
    2. Filter: similar to ✓solved + harder
    3. Score: (novelty + relevance - cost)
    4. Top-N selection (20 tasks/week)
  OUTPUT: FRONTIER_TASK_QUEUE.md
  LOOP: Weekly (Monday morning)
  ```

**Week 3-4: Questioner Agent**
- Build synthesis agent:
  ```
  ROLE: Synthesize frontier tasks
  INPUT: Mastered patterns + frontier bands
  PROCESS:
    1. Identify mastered patterns (>85% success)
    2. Generate combinations (2-3 patterns together)
    3. Add +1 complexity dimension
    4. Verify cost-to-solve is reasonable
  OUTPUT: SYNTHETIC_FRONTIER_TASKS.md (5-10 tasks/week)
  LOOP: Weekly (Tuesday)
  ```

**Week 4-5: Integration with Execution**
- Connect Frontier Assessment → Task Selection → Execution
  ```
  Daily workflow:
    1. Morning: Searcher selects frontier tasks (+ synthetic if available)
    2. Day: Workers execute frontier task queue
    3. Evening: Log results → 07-memory/01-feedback/
    4. End-of-week: Update capability frontier
  ```

**Week 5-6: Lock & Regression**
- Build regression suite:
  - Tasks at >85% success → regression pool
  - Weekly run (Friday) to verify no decay
  - Automated failure detection (if >85% tasks drop below 80% → alert)

### Why Active-Zero Matters

| Traditional | Active-Zero |
|---|---|
| Improvement is ad-hoc ("fix what broke") | Curriculum is systematic (frontier-driven) |
| Trivial tasks waste resources | Frontier zone optimizes effort (40-60% zone) |
| No way to tell if good enough | Clear frontier markers (85% = master) |
| Improvement plateaus | Continuous frontier advancement (compound learning) |
| Catastrophic forgetting risk | Regression suite prevents decay |

**Key Insight**: Active-Zero doesn't make you "smarter" at everything. It makes you **strategically improve** at the exact skills that matter most right now.

---

## 3. WORKFLOW QUALITY STANDARDS: Five Non-Negotiable Rules

### Research Consensus (2026 Industry Standards)

Production agentic systems fail silently: agents loop, lose context, make wrong tool calls, exceed budgets, then fail upward without clear errors. 


---

### STANDARD 1: Task Success (Behavioral)

**Core Rule**: Measure end-to-end goal achievement, not LLM accuracy.


```yaml
Definition:
  Task Success = Goal Reached ✓ + All Steps Executed ✓ + Context Preserved ✓ + Budget Respected ✓

Measurement (Multi-Dimensional):
  - Goal Achievement: Did agent reach stated objective? (yes/no)
  - End-to-End Completion: Did all steps execute in proper sequence? (yes/no/partial)
  - State Preservation: Was context maintained across turns? (yes/no/degraded)
  - Tool Correctness: Were external calls made with correct parameters? (yes/no/recovered)
  - Resource Efficiency: 
    * Latency: ≤ threshold (realtime: 2s, async: 30s, batch: 5m)
    * Tokens: ≤ 10k total per task (input ≤4k, output ≤500)
    * Cost: ≤ budget (if applicable)

Success Criteria:
  - PRODUCTION READY: ≥85% pass (all dimensions)
  - GROWTH ZONE: 70-85% pass (frontier tasks)
  - BLOCKED: <70% pass (investigate root cause)

Classification:
  ✓ SUCCESS: Goal reached, all steps OK, resources OK
  ~ PARTIAL: Goal reached, resources exceeded (investigate efficiency)
  ✗ FAILED: Goal not reached (root cause analysis required)
  ⚠️ ESCALATED: Correctly routed to human (this is NOT failure)

Metrics To Track:
  - Weekly success rate per domain
  - Success rate by task type (read, write, orchestration)
  - Resource utilization trend (are we getting more efficient?)
  - Escalation rate (is human-in-the-loop needed often?)

Governance:
  - Measure: All tasks logged with outcome
  - Report: 07-memory/02-state/ (weekly dashboard)
  - Review: B.D.S.K. board quarterly
  - Action: If success <70% → halt task type until root cause fixed
```

---

### STANDARD 2: Tool-Use Correctness & Safety

**Core Rule**: Agents must use tools correctly, interpret results, recover gracefully, escalate when uncertain.


```yaml
Tool-Use Correctness (Before Call):
  1. Parameter Validation
     - Check parameter types match tool signature
     - Validate ranges (e.g., ID must exist)
     - Handle optional parameters correctly
     - RULE: Never send malformed parameters

  2. State Awareness
     - Agent knows what state it's in (before/after previous call)
     - Agent doesn't repeat tool calls unnecessarily
     - Agent detects circular dependencies
     - RULE: Prevent >3 consecutive identical calls

  3. Error Recovery Strategy
     - Agent plans what to do if call fails
     - For retryable errors: retry ≤3 times with backoff
     - For permanent errors: escalate immediately
     - RULE: Don't spin on errors; escalate early

  4. Result Interpretation
     - Agent interprets tool response (not just passes through)
     - Validates response matches expectations
     - Extracts needed info correctly
     - RULE: Never assume tool succeeded without verification

Tool Safety Constraints:
  
  Read-Only Tools:
    - No special guards needed (reads can't corrupt)
    - Still must handle errors gracefully
  
  Write-Safe Tools (create, modify non-critical):
    - Use dry-run first if available
    - Log before-state + after-state
    - Implement rollback if possible
    - Max: 3 writes per task (prevent explosion)
  
  Write-Risky Tools (delete, modify critical, financial):
    - REQUIRE human approval before execution
    - Implement strict confirmation workflow
    - 100% audit trail (WHO approved WHAT WHEN)
    - Rollback capability mandatory

External System Calls (API, network):
  - Timeout: ≤10s (fail fast)
  - Retry Budget: ≤3 attempts (backoff: 1s, 2s, 4s)
  - Rate Limit Compliance: Check headers, respect limits
  - Clear Failure Message: Not just "error occurred"

Metrics:
  - Tool Success Rate: % of calls producing expected result
  - Parameter Correctness: % of calls with valid parameters
  - Recovery Rate: % of retryable errors agent recovered from
  - Escalation Accuracy: % of escalations that were necessary
```

---

### STANDARD 3: Workflow Efficiency

**Core Rule**: Keep workflows tight; every step must earn its place.


```yaml
Step Count (Minimize Unnecessary Steps):
  - Ideal: 3-5 steps per task (fast, focused)
  - Acceptable: 5-8 steps (some complexity OK)
  - Red Flag: >8 steps (likely looping, redundancy, or poor planning)
  - Action: If >8 steps: analyze → simplify or split into subtasks

Latency Budget (By Task Type):
  - Realtime (user-facing, synchronous): ≤2s total
  - Async (background, non-blocking): ≤30s total
  - Batch (nightly/weekly): ≤5m total
  - Monitoring: Track p50, p95, p99 latencies

Token Budget (LLM Consumption):
  - Input tokens per step: ≤4,000 (keep context tight)
  - Output tokens per step: ≤500 (concise reasoning)
  - Total per task: ≤10,000 tokens
  - Monitoring: Track token usage trend (are we bloating?)

Complexity Control (Prevent Architectural Bloat):
  - Max Sub-Agent Nesting: ≤2 levels deep
    * Agent A can delegate to Agent B
    * Agent B cannot delegate further (prevent deep hierarchies)
  - Max Parallel Calls: ≤5 concurrent tool invocations
    * Prevents resource explosion
    * Keeps debugging tractable
  - Loop Detection: Prevent >3 consecutive identical tool calls
    * If loop detected: escalate immediately
  - State Size: Task context ≤100KB
    * Prevents memory bloat
    * Keeps retrieval fast

Efficiency Score (Composite Metric):
  score = (success_rate × 100) / (steps × latency_factor × cost_factor)
  
  goal: Improve efficiency 5-10% monthly through workflow optimization

Reporting:
  - Daily: Efficiency dashboard (median steps, latency p95, token usage)
  - Weekly: Efficiency trends (are we improving or degrading?)
  - Monthly: Workflow optimization review (bottleneck identification)
```

---

### STANDARD 4: Observability & Debugging

**Core Rule**: Every failure is reproducible; every decision is traceable.


```yaml
Mandatory Logging (Structured Format):

  Log Entry:
    {
      "timestamp": "ISO-8601",
      "session_id": "UUID",
      "agent_id": "agent_name",
      "step_number": 1,
      "action_type": "reasoning | tool_call | delegation | escalation",
      
      "input": { ... },
      "reasoning": "Why did agent choose this action?",
      "decision": "what_was_decided",
      
      "output": { ... },
      "success": true/false,
      "error_code": null | "ERROR_TYPE",
      "latency_ms": 145,
      "cost_tokens": 320
    }

Mandatory Log Dimensions:

  1. Decision Trace
     - What did the agent decide at each step?
     - Why? (reasoning chain)
     - Alternatives considered?
  
  2. Tool Calls
     - Which tool? (name)
     - Parameters sent?
     - Result received?
     - Latency + cost?
  
  3. State Changes
     - What context was added/modified/removed?
     - Why? (justification)
     - What is now true that wasn't before?
  
  4. Failures
     - Exception type + message
     - Recovery action attempted?
     - Did recovery work?
  
  5. Escalations
     - Why escalated? (confidence <70%, novel situation, etc.)
     - Context provided to human?

Debugging Capabilities (Must Support):

  1. Replay
     - From logs, reconstruct entire workflow
     - Verify determinism (same inputs → same outputs)
  
  2. Breakpoint
     - Pause at any step
     - Inspect full state
     - Modify and resume (for testing)
  
  3. Counterfactual
     - "What if agent chose X instead of Y?"
     - Explore alternate paths
  
  4. Attribution
     - Trace any output back to:
       * Which decision led to this?
       * What inputs drove that decision?
       * How confident was the agent?

Log Retention:
  - Successful workflows: 30 days (cheaper tier)
  - Failed workflows: 90 days (for learning)
  - Escalated workflows: 180 days (audit compliance)

Observability Dashboards:
  - Daily: Error rates by agent/type
  - Weekly: Escalation reasons (top 5)
  - Monthly: Failure pattern analysis
```

---

### STANDARD 5: Human-In-The-Loop Controls

**Core Rule**: Agents have bounded authority; humans retain override capability.


```yaml
Agent Authority Levels (Hierarchical):

  LEVEL 0 - READ ONLY
    Actions: Query, analyze, report
    Examples: Summarize docs, extract data, propose solutions
    Escalation: None (can't change state)
    Risk: Low
  
  LEVEL 1 - SUGGEST
    Actions: Recommend changes, draft documents, plan workflows
    Examples: Draft email, propose refactoring, outline proposal
    Escalation: Present recommendation → human approves before action
    Risk: Medium (human is gatekeeper)
  
  LEVEL 2 - EXECUTE LOW-RISK
    Actions: Create resources, modify non-critical data
    Examples: Create task, update status, add comment
    Escalation: Execute → log action → human can audit/rollback within 24h
    Risk: Medium-High (reversible)
  
  LEVEL 3 - EXECUTE HIGH-RISK
    Actions: Delete, modify critical systems, financial operations
    Examples: Delete record, modify rules, spend budget
    Escalation: ALWAYS require human approval before execution (blocking)
    Risk: Critical (irreversible)

Agent Declaration:
  - Before executing, agent MUST declare its authority level
  - Agent MUST verify human hasn't restricted this operation
  - System MUST reject unauthorized escalations

Escalation Rules (MANDATORY):

  Always Escalate If:
    1. Confidence < 70%
       - Agent unsure about decision
    2. Novel Situation
       - Not seen before, no historical data
    3. High-Risk Operation
       - Level 3 actions always
    4. Repeated Failures
       - >3 attempts without success (escalate + debug)
    5. Timeout
       - Escalate with partial result + context
    6. Resource Budget Exceeded
       - Latency/token/cost exceeded limit
    7. Ambiguous User Intent
       - Multiple interpretations possible

Escalation Package:
  - What was the task?
  - What did you try?
  - What failed? (why)
  - What can you suggest?
  - What context does human need to decide?

Approval Workflow:

  For Level 1 (Suggest):
    agent → recommend → human reviews → approve/reject
    if reject: agent adjusts and resubmits OR escalates
  
  For Level 2 (Low-Risk Execute):
    agent → execute → log action → await audit
    human can rollback within 24h if needed
    if rollback: incident review to prevent recurrence
  
  For Level 3 (High-Risk Execute):
    agent → escalate with full context → human approves/rejects
    if approved: execute → log with approval reference
    if rejected: agent suggests alternative OR stops

Audit Trail (NON-REPUDIATION):
  - Who: Which agent, human approver
  - What: Exact action taken
  - When: Timestamp
  - Why: Decision reasoning from agent
  - Outcome: Did action succeed? Result?

Metrics:
  - Escalation rate: % of tasks that escalate (goal: <5% for mature agents)
  - Escalation accuracy: % of escalations that needed human (goal: >90%)
  - Approval rate: % of recommendations approved (goal: >80%)
  - Rollback rate: % of Level 2 actions rolled back (goal: <2%)

Monitoring:
  - Daily: Escalation dashboard (by reason, by agent)
  - Weekly: Approval trends (are approvals increasing or decreasing?)
  - Monthly: Audit compliance review
```

---

### Summary: Five Standards (Files to Create)

```
04-governance/03-standards/
├── 01-task-success.md          (Behavioral metrics for goal achievement)
├── 02-tool-use.md              (Correctness + safety rules)
├── 03-efficiency.md            (Step count, latency, token budgets)
├── 04-observability.md         (Logging + debugging + audit trail)
└── 05-human-loop.md            (Authority levels + escalation rules)
```

**Why These Five Matter**:
1. **Task Success**: Answers "Did we solve the problem?"
2. **Tool Use**: Answers "Did we use tools correctly?"
3. **Efficiency**: Answers "Did we use resources wisely?"
4. **Observability**: Answers "Can we trace why it happened?"
5. **Human Loop**: Answers "Who decides final outcomes?"

Together, these standards make workflows **governable, observable, auditable, and recoverable**.

---

## 4. THE TOTAL UNIFICATION LOOP

### How Rowboat + Active-Zero + Standards Connect

```
┌─────────────────────────────────────────────────────────────────┐
│              TOTAL UNIFICATION EXECUTION CYCLE                  │
└─────────────────────────────────────────────────────────────────┘

EXECUTION LAYER (Tasks Run)
├─ Governed by: 04-governance/03-standards/ (5 standards)
├─ Logged to: 07-memory/02-state/ (execution traces)
└─ Feedback: 07-memory/01-feedback/

    ↓↓↓ (Immediate - Real-Time Feedback)

FEEDBACK LAYER (Rowboat Pattern)
├─ Agent: Automated Feedback Classifier (Background)
├─ Process: Failure detection → classification → graph update
├─ Output: 07-memory/01-feedback/ (enriched with backlinks)
├─ Graph: (entities, relationships, confidence scores)
└─ Query API: EvolutionEngine can search feedback

    ↓↓↓ (Weekly - Capability Assessment)

EVOLUTION LAYER (Active-Zero)
├─ Tier 1: Capability Frontier Measurement
│  └─ Update: 05-actors/04-tasks/CAPABILITY_FRONTIER.md
├─ Tier 2: Active Task Seeking (Searcher Agent)
│  └─ Output: FRONTIER_TASK_QUEUE.md
├─ Tier 3: Task Synthesis (Questioner Agent)
│  └─ Output: SYNTHETIC_FRONTIER_TASKS.md
├─ Tier 4: Execute Frontier Tasks
│  └─ Measure: Success, efficiency, patterns
└─ Tier 5: Lock Mastered + Regression Suite

    ↓↓↓ (Continuous - Pattern Learning)

IMPROVEMENT LAYER (Documentation)
├─ Document: Learned solution patterns
├─ Store: 07-memory/05-knowledge/learned-patterns/
├─ Link: To errors they solve (backlinks)
├─ Update: 02-heaven/05-fabrication/ (meta-rules)
└─ RFC: Major changes through governance process

    ↓↓↓ (Loop Closes - New Capability)

EXECUTION LAYER (Harder Tasks)
├─ Workers execute improved workflows
├─ Frontier has shifted UP (harder capabilities unlocked)
├─ Standards still govern (no regression)
└─ Feedback richer (compounds with each cycle)

    [LOOP REPEATS]
```

### Data Flow (How Systems Communicate)

```
Execution → Logs
    ↓
Feedback Classifier → 07-memory/01-feedback/ (enriched entities)
    ↓
Frontier Assessment → 05-actors/04-tasks/CAPABILITY_FRONTIER.md
    ↓
Searcher Agent → Task Repository Query
    ↓
Task Selection → Execute Frontier Tasks
    ↓
Measurement → Success Rate Updates
    ↓
Pattern Documentation → 07-memory/05-knowledge/
    ↓
RFC Process → Updates to 02-heaven/05-fabrication/
    ↓
New Rules Deploy → Workers execute improved workflows
    ↓
[Loop repeats with higher baseline]
```

### Why This Closes the Loop

- Feedback written, sits idle
- Improvement is scripted (manual rule updates)
- No systematic way to find "what to improve"
- No compound learning (each cycle starts fresh)

**After (Total Unification)**:
- Feedback auto-classified, graph-linked, searchable
- Improvement is systematic (Active-Zero frontier)
- Clear targets (40-60% success zones)
- Compound learning (each cycle builds on patterns from all past cycles)

**The Magic**: Rowboat handles **feedback automation**, Active-Zero handles **curriculum learning**, Standards handle **governance**. Together they create a **self-improving system with human oversight**.

---

## 5. EIGHT-WEEK IMPLEMENTATION ROADMAP

| Week | Rowboat (Feedback Automation) | Active-Zero (Frontier Learning) | Governance (Standards) |
|:---|:---|:---|:---|
| **1** | Create `feedback-graph-standard.md` | Create `CAPABILITY_FRONTIER.md` | Create all 5 standards files (01-05) |
| **2** | Implement Feedback Classifier agent | Establish baseline (100 tasks) | Draft enforcement workflows |
| **3** | Build Graph Update agent | Build Searcher Agent | Review + iterate with B.D.S.K. |
| **4** | Integrate with task execution logs | Build Questioner Agent | Approve & publish standards |
| **5** | Test automated feedback loop | Wire Frontier Assessment | Live enforcement begins |
| **6** | Optimize feedback entities | Connect Searcher → Executor | Observability dashboards live |
| **7** | Deploy regression suite | Weekly frontier update cycle | Compliance reporting |
| **8** | **✓ LAUNCH Feedback Automation** | **✓ LAUNCH Active Evolution** | **✓ LAUNCH Governed Workflows** |

### Deliverables by End of Week 8

**Rowboat System** (Automated Feedback):
- `04-governance/03-standards/feedback-graph-standard.md`
- Feedback Classifier Agent (autonomous)
- Graph Update Agent (autonomous)
- Feedback Query API (for EvolutionEngine)
- Backlink visualization (shows error patterns)

**Active-Zero System** (Frontier Learning):
- `05-actors/04-tasks/CAPABILITY_FRONTIER.md` (weekly updates)
- Searcher Agent (task seeking)
- Questioner Agent (task synthesis)
- Frontier Update Loop (weekly automation)
- Regression Suite (prevents decay)

**Governance System** (Quality Standards):
- `04-governance/03-standards/01-task-success.md`
- `04-governance/03-standards/02-tool-use.md`
- `04-governance/03-standards/03-efficiency.md`
- `04-governance/03-standards/04-observability.md`
- `04-governance/03-standards/05-human-loop.md`
- Monitoring Dashboards (daily + weekly + monthly)
- Compliance Reporting (for B.D.S.K. board)

---

## CRITICAL VALUE PROPOSITION

### What We Gain

1. **Rowboat**: Closes feedback loop
   - Manual → Automated (saves hours/week)
   - Cold start → Compound context (feedback gets richer)

2. **Active-Zero**: Unlocks unbounded improvement
   - Ad-hoc → Systematic (clear frontier)
   - Plateaued → Curriculum-driven (continuous growth)

3. **Standards**: Provides governance rails
   - Chaos → Observable (every decision traced)
   - Unverifiable → Auditable (full trail)

4. **Together**: Self-evolving, feedback-driven, standards-governed AI system
   - **The loop is truly closed**: Execute → Feedback (richer) → Evolve (better) → Execute (harder)

### Metrics After 8 Weeks

- **Feedback Loop Latency**: <5 min (was: manual, days)
- **Capability Frontier**: Updated weekly (was: ad-hoc, undefined)
- **Task Success Rate**: Baseline established + trending (was: not measured)
- **Standard Compliance**: 100% of workflows logged (was: none)
- **Improvement Velocity**: Systematic (frontier advances predictably)

---

## Next Steps

1. **Share this synthesis** with @Prime + B.D.S.K. board
2. **Approve** the three output categories (Feedback, Evolution, Standards)
3. **Allocate** resources (workers, timeline, priority)
4. **Week 1-2**: Create standard files + bootstrap systems
5. **Weeks 3-8**: Implement agents + integrations
6. **Week 8**: Launch + celebrate Total Unification

---


EOF

## 0. 形式化摘要 ≝

```
Archive(total-unification-synthesis) ⊢ History_Log
```