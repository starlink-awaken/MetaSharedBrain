---
Status: WIP
Version: 2.0
Owner: '@Worker-Generic'
Type: Report
Authority: 08-infrastructure/02-systems/pao/intent_predictor.py
Auditor: '@Sisyphus-Junior'
Date: 2026-02-16
Category: CODE_QUALITY
Severity: HIGH
Created: '2026-02-16'
Layer: L4
---

# 🔍 Critical Audit: IntentPredictor.predict_next_intent

## 📋 Executive Summary

Finding: The `IntentPredictor` implementation is **PLACEHOLDER CODE**, not production-ready.

**Current State**: Lines 28-39 contain placeholder comments masquerading as functional logic. The "2026 Optimization: Multi-step trajectory" is a fiction—the code still implements a simple 1-step Markov chain.

Impact: - ❌ No semantic similarity matching (Intent Clusters undefined)
- ❌ No trajectory prediction (multi-step look-ahead missing)
- ❌ No cold-start handling (crashes on empty command history)
- ❌ No integration with Synapse/Vector DB
- ❌ Single point of failure: relies entirely on frequency transition

---

## 1. GAP ANALYSIS: Vision vs. Reality

### 1.1 Trajectory Prediction Vision

**Expected Capability** (from comments):
```
"2026 Optimization: Multi-step trajectory"
```

Should predict not just the NEXT command, but a **sequence** of future intents:
- User does: `analyze_file` → Predict: `["format_output", "archive", "notify"]`
- Multi-step reasoning based on intent patterns, not just command frequency

**Actual Implementation**:
```python
# Line 28-39: Placeholder comments only
# Line 39: return predicted  # Returns ONE command, not trajectory
```

Gap: 0% → Placeholder only, no trajectory logic.

---

### 1.2 Semantic Intent Clustering (Synapse Integration)

**Expected Capability**:
> "In production, we would use Synapse to find semantic neighbors and predict based on 'Intent Clusters'."

Should group semantically similar commands:
- `["write", "append", "modify"]` → Same intent cluster ("Edit")
- `["read", "search", "query"]` → Same intent cluster ("Retrieve")
- Use vector/keyword similarity from Synapse hybrid retrieval

**Actual Implementation**:
- Lines 20-26: Naive string-based transition counting
- No semantic grouping, no keyword/vector similarity
- Intent clusters are hardcoded strings, not semantic vectors

Gap: Synapse integration = 0%. Using string equality only.

---

### 1.3 Cold-Start Scenario Handling

**Expected Capability**: Gracefully handle:
- First command ever (no history)
- Empty/sparse history
- Frequency ties (multiple commands equally likely)

**Actual Implementation**:
```python
if len(commands) < 2:
    return None  # ← Fails silently, no fallback
```

Gap: Returns `None` (silent failure). No fallback to:
- Default intents
- Most common commands overall
- Semantic similarity ranking

---

### 1.4 Production Readiness Checklist

| Aspect | Expected | Actual | Status |
|--------|----------|--------|--------|
| **Semantic Similarity** | Synapse hybrid (BM25 + vector) | String equality | ❌ Missing |
| **Trajectory Prediction** | Multi-step look-ahead (N > 1) | Single-step Markov (N=1) | ❌ Missing |
| **Intent Clustering** | Semantic groups + similarity scoring | None | ❌ Missing |
| **Cold-Start Handling** | Fallback to global statistics | Silent None return | ❌ Broken |
| **Error Resilience** | Typed exceptions, logging | None | ❌ Missing |
| **Observability** | Confidence scores, metadata | None | ❌ Missing |

---

## 2. ROOT CAUSE ANALYSIS

### Issue 1: Comment-Driven Development

**Lines 28-30**:
```python
# 2. Semantic Trajectory Analysis (Placeholder for Vector Search)
# In production, we would use Synapse to find semantic neighbors
# and predict based on 'Intent Clusters'.
```

👎 **Anti-Pattern**: Comments describe *future* code, not actual code.
- Whoever wrote this knew what *should* happen
- But shipped the placeholder instead
- No actual Synapse/Vector integration

### Issue 2: Insufficient Data Model

**The transition dict is TOO SIMPLE**:
```python
transitions[current][next_cmd] = count
```

Problems:
1. **No context**: Treats all "read" commands as identical
2. **No semantics**: `["read", "fetch", "query"]` are different strings
3. **No confidence**: No way to express "likely but not certain"
4. **No history depth**: Only tracks 1-step Markov, not N-step sequences

### Issue 3: Silent Failures

**Line 41**: `return None` when history is empty.
- No logging
- No fallback
- Caller must handle None (unsafe)
- No observability into cold-start rate

---

## 3. HARDENED IMPLEMENTATION REQUIREMENTS

### 3.1 Architecture Decision

Instead of a stub, we need:

1. **Semantic Intent Clustering**
   - Use Synapse's `keyword_overlap_score()` + `bm25_score()` pattern
   - Cluster commands by semantic similarity (threshold: 0.6)
   - Group similar intents into "Intent Classes"

2. **Trajectory Prediction Engine**
   - Track N-step sequences (not just 1-step)
   - Use Markov chain with confidence scores
   - Predict next 2-3 intents in order

3. **Cold-Start Fallback**
   - Global command frequency (fallback #1)
   - Most common intent clusters (fallback #2)
   - Default safe commands (fallback #3: ["help", "status"])

4. **Production Hardening**
   - Typed exceptions (`PredictionError`, `ColdStartError`)
   - Confidence scores and metadata
   - Logging at WARN level for cold-start
   - Test coverage for edge cases

### 3.2 Data Model Upgrade

**Current** (naive):
```python
transitions: Dict[str, Dict[str, int]]
```

**Hardened** (semantic):
```python
class TrajectoryNode:
    command: str
    semantic_embedding: List[float]  # from Synapse keyword overlap
    confidence: float  # probability of next command
    count: int  # historical frequency
    metadata: Dict[str, Any]  # context

transitions: Dict[str, List[TrajectoryNode]]  # ordered by confidence
trajectory_sequences: List[Tuple[str, str, str]]  # 3-step patterns
```

---

## 4. INTEGRATION WITH SYNAPSE

The existing `synapse.py` provides the pattern we need:

**Line 1112-1120 (keyword_overlap_score)**:
```python
def keyword_overlap_score(query_terms: list, doc_terms: list) -> float:
    # Jaccard similarity: intersection / union
    return intersection / max(union, 1)
```

**Line 1093-1109 (bm25_score)**:
```python
def bm25_score(query_terms: list, doc_terms: list, avg_dl: float) -> float:
    # BM25 ranking function (IDF-weighted term frequency)
```

**Line 1123-1189 (hybrid_retrieve)**:
```python
def hybrid_retrieve(query: str, nodes: dict, edges: list, config: dict) -> list:
    # Combines BM25 (0.3 weight) + Vector-like (0.7 weight)
    # Returns top_k scored results
```

We should:
1. Extract command terms from each event
2. Use `keyword_overlap_score()` to measure semantic similarity
3. Group commands with score > 0.6 into intent clusters
4. Build trajectory using cluster sequences, not raw commands

---

## 5. IMPLEMENTATION ROADMAP

### Phase 1: Core Hardening
- [ ] Add data type annotations (TrajectoryNode, Prediction)
- [ ] Implement `_get_intent_clusters()` using semantic similarity
- [ ] Implement `_predict_trajectory()` with N-step look-ahead
- [ ] Add error handling and logging

### Phase 2: Cold-Start Resilience
- [ ] Add `_get_global_statistics()` for fallback
- [ ] Implement fallback chain: trajectory → global freq → defaults
- [ ] Log cold-start events at WARN level

### Phase 3: Observability
- [ ] Add confidence scores to predictions
- [ ] Add metadata: `{command, confidence, source, trajectory_depth}`
- [ ] Add unit tests for edge cases

### Phase 4: Synapse Integration
- [ ] Replace naive string matching with `keyword_overlap_score()`
- [ ] Import hybrid retrieval pattern
- [ ] Cache intent clusters for performance

---

## 6. VERDICT

Status: 🔴 **CRITICAL - PLACEHOLDER CODE, NOT PRODUCTION**

Recommendation: Implement hardened version immediately.

Effort: **Medium (2-3 hours)**
- Core logic: 80 lines (trajectory engine)
- Cold-start handling: 40 lines
- Tests: 60 lines
- Total: ~180 lines of actual code

**Risk if Not Fixed**: 
- Silent failures (returns None unexpectedly)
- No multi-step reasoning (defeats "2026 Optimization")
- No semantic intent understanding
- Unpredictable behavior in cold-start scenarios

---

**Next Action**: Proceed to Phase 1 implementation. See `intent_predictor_hardened.py` for complete solution.

## 0. 形式化摘要 ≝

```
Archive(audit-intent-predictor-20260216) ⊢ History_Log
```
