---
Type: RFC
ID: RFC-AUTONOMY
Status: ACTIVE
Strategy: Evolution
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
Rfc autonomy protocol v1 ≝ { ... }
```



> Meta-Mechanism Reference: 06-context/30-areas/rfc/active/rfc-discussion-to-protocol-mechanism-20260216.md

# RFC: Autonomy Protocol - The "Curiosity Loop" (Cortex 2.0)

## 1. Vision & Objectives
The goal of **Autonomy Protocol** is to transition the **Hybrid Cortex** from a passive "Request-Response" engine to an active "OODA Loop" (Observe-Orient-Decide-Act) system.

**Objectives:**
1.  **Self-Detection**: Identify when information is missing or ambiguous ("I don't know X").
2.  **Self-Correction**: Autonomously trigger `Argus` (Sensor Layer) to fill knowledge gaps.
3.  **Self-Evolution**: Update the internal `Mnemosyne` (Knowledge Graph) with new findings.
4.  **Recursive Reasoning**: Re-evaluate the original query with the new context.

## 2. Core Concept: The Curiosity Loop
The new execution flow will replace the linear `Think -> Answer` model with a cyclic `Think -> Detect Gap -> Research -> Re-Think -> Answer` model.

```mermaid
graph TD
    User[User Input] --> Router(L1 Router)
    Router --> Reasoning(L3 Reasoning)
    Reasoning -- "Gap Detected?" --> GapDetector{Is Info Missing?}
    
    GapDetector -- Yes --> Scheduler(Task Scheduler)
    Scheduler --> Argus(Sensor Layer)
    Argus -- "New Knowledge" --> Mnemosyne(L2 Memory)
    Mnemosyne --> Reasoning
    
    GapDetector -- No --> Response(Final Answer)
```

## 3. Architecture Upgrade (Cortex 2.0)

### 3.1. New Module: `GapDetector` (L3)
- **Role**: Analyzes the initial reasoning output for uncertainty markers.
- **Mechanism**: LLM-based reflection or heuristic keywords (e.g., "I don't have access to...", "my knowledge cutoff is...").
- **Output**: `KnowledgeGap` object containing:
    - `missing_info`: Description of what's missing.
    - `strategy`: "Search Web", "Read Doc", "Ask User".
    - `priority`: High/Medium/Low.

### 3.2. New Module: `AutonomousScheduler` (L4)
- **Role**: Manages the "Pause & Resume" capability of the Cortex.
- **Mechanism**:
    1.  Suspend current reasoning thread.
    2.  Dispatch async task to `Argus`.
    3.  Wait for `Argus` callback or poll for completion.
    4.  Inject new context and resume reasoning.

### 3.3. Enhanced `ReasoningEngine`
- **Current**: Single-pass generation.
- **New**: Multi-pass generation with `max_loops` constraint (to prevent infinite curiosity).

## 4. Implementation Phases

### Phase 1: The "Reflective" Loop (Sprint 6)
- [ ] Implement `GapDetector` logic in `L3_Reasoning`.
- [ ] Modify `HybridCortex.process()` to handle a simple 2-step loop:
    1.  Attempt to answer.
    2.  If answer contains "I don't know", trigger `Argus` search.
    3.  Re-generate answer with search results.

### Phase 2: The "Strategic" Loop (Sprint 7)
- [ ] Implement `AutonomousScheduler` for complex, multi-step research.
- [ ] Integrate with `NeuroFlow` (Playbooks) for structured research plans (e.g., "Deep Dive on Topic X").

### Phase 3: The "Continuous" Loop (Epoch 2)
- [ ] Enable background "daemon" mode where Cortex proactively researches topics in `global-todo.md` during idle time.

## 5. Specific Tasks for Phase 1

1.  **Modify L3 Engine**: Add `detect_gap(response: str) -> bool` method.
2.  **Update Cortex Main Loop**:
    ```python
    response = engine.think(query)
    if engine.detect_gap(response):
        search_query = engine.formulate_search(query)
        knowledge = sensor_adapter.acquire(search_query)
        memory.save(knowledge)
        response = engine.think(query, context=knowledge)
    return response
    ```
3.  **Prompt Engineering**: Update system prompts to encourage explicit admission of ignorance (to trigger the detector).

## 6. Risks & Mitigations
- **Infinite Loops**: Cortex keeps researching without answering. -> **Mitigation**: Strict `max_loops=3` limit.
- **Hallucinated Gaps**: Cortex invents gaps to avoid answering. -> **Mitigation**: Tuning the `GapDetector` threshold.
- **Cost**: Increased token usage. -> **Mitigation**: User confirmation required for "Deep Research" mode.

## 7. Success Criteria
- Cortex can answer: "What is the latest version of React?" by autonomously searching the web, without explicit `/research` command.
- Cortex can answer: "Summarize this PDF" by detecting the file path and invoking `Docling`.

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
