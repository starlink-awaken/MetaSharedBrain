---
Title: IntentPredictor API Migration Guide
Phase: 4 (Documentation & Integration)
Status: ACTIVE
Version: 1.0
Type: Report
Date: 2026-02-16
Owner: '@Worker-Generic'
Author: Sisyphus-Junior (Phase 3 Completion)
Authority: 08-infrastructure/02-systems/pao/intent_predictor.py
Created: '2026-02-16'
Layer: L4
---

# 🔄 IntentPredictor API Migration Guide

## Executive Summary

**Phase 2 (Hardened Implementation)** changed the `IntentPredictor.predict_next_intent()` return type from `Optional[str]` to `Prediction` dataclass. This guide documents the breaking change and migration path for API consumers.

Status: ✅ All consumers have been updated and tested (Phase 4).

---

## Breaking Change Summary

### Before (Phase 1)
```python
def predict_next_intent(self, top_k: int = 1) -> Optional[str]:
    """Returns a command name string or None."""
    return "Audit the system"  # or None
```

### After (Phase 2+)
```python
@dataclass
class Prediction:
    command: str                      # Next predicted command
    confidence: float                 # Score in [0.0, 1.0]
    trajectory: List[str]             # Multi-step lookahead
    source: str                       # "trajectory", "global_freq", "fallback", "semantic"
    is_cold_start: bool               # Whether fallback was used
    depth: int                        # Number of steps in trajectory
    semantic_similarity: float = 0.0  # Semantic match score

def predict_next_intent(self, top_k: int = 1) -> Prediction:
    """Returns a Prediction dataclass object (never None)."""
    return Prediction(command="Audit the system", confidence=0.57, ...)
```

---

## Migration Path

### Impact Assessment

| Consumer | File | Status | Changes Required |
|----------|------|--------|-----------------|
| neural_pulsar_daemon.py | `08-infrastructure/02-systems/pao/` | ✅ FIXED | Extract `.command` from Prediction |
| verify-epoch-3.py | `10-support/01-scripts/` | ✅ FIXED | Extract `.command` for comparison, added logging |
| test_intent_predictor.py | `08-infrastructure/02-systems/pao/` | ✅ COMPATIBLE | Tests already handle Prediction dataclass |
| diagnose_intent_predictor.py | `08-infrastructure/02-systems/pao/` | ✅ COMPATIBLE | Diagnostics already handle Prediction dataclass |

### Updated Consumer Code

#### **neural_pulsar_daemon.py** (Lines 69-73)
```python
# OLD CODE:
prediction = self.intent_predictor.predict_next_intent()
if prediction:
    print(f"[P1] Intent Predicted: '{prediction}'...")
    self.memory.append_event("intent_prediction", {"predicted": prediction})

# NEW CODE:
prediction = self.intent_predictor.predict_next_intent()
if prediction:
    print(f"[P1] Intent Predicted: '{prediction.command}' (confidence: {prediction.confidence:.2f}). Pre-loading context...")
    self.memory.append_event("intent_prediction", {
        "predicted": prediction.command,
        "confidence": prediction.confidence,
        "source": prediction.source
    })
```

**Key Changes**:
- Extract `prediction.command` instead of using `prediction` directly as string
- Include `prediction.confidence` in logging for observability
- Store metadata (`source`) in event log for auditing

#### **verify-epoch-3.py** (Lines 28-36)
```python
# OLD CODE:
prediction = predictor.predict_next_intent()
print(f"  Predicted: {prediction}")
if prediction == "Generate report":
    print("  ✅ Intent Prediction verified.")
    score += 25

# NEW CODE:
prediction = predictor.predict_next_intent()
print(f"  Predicted: {prediction.command} (confidence: {prediction.confidence:.2f}, source: {prediction.source})")
if prediction.command == "Generate report":
    print("  ✅ Intent Prediction verified.")
    score += 25
```

**Key Changes**:
- Extract `prediction.command` for string comparison
- Add confidence and source metadata to logging
- Comparison now uses `prediction.command == "..."` instead of `prediction == "..."`

---

## Prediction Dataclass Reference

### Fields

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `command` | `str` | Next predicted command | `"Audit the system"` |
| `confidence` | `float` | Prediction confidence score in [0.0, 1.0] | `0.57` |
| `trajectory` | `List[str]` | Multi-step lookahead (depth=2 default) | `["Audit the system", "Generate report"]` |
| `source` | `str` | Prediction origin: `"trajectory"`, `"global_freq"`, `"fallback"`, `"semantic"` | `"trajectory"` |
| `is_cold_start` | `bool` | True if fallback was used (no prior history) | `False` |
| `depth` | `int` | Number of steps in trajectory (default 2) | `2` |
| `semantic_similarity` | `float` | Semantic keyword overlap [0.0, 1.0] (default 0.0) | `0.75` |

### Usage Patterns

#### Pattern 1: Extract Command Name
```python
prediction = predictor.predict_next_intent()
next_command = prediction.command  # "Audit the system"
```

#### Pattern 2: Check Confidence
```python
prediction = predictor.predict_next_intent()
if prediction.confidence > 0.6:
    print(f"High confidence: {prediction.command}")
else:
    print(f"Low confidence, consider alternatives: {prediction.trajectory}")
```

#### Pattern 3: Log Full Metadata
```python
prediction = predictor.predict_next_intent()
logger.info(
    "Intent predicted",
    command=prediction.command,
    confidence=prediction.confidence,
    source=prediction.source,
    is_cold_start=prediction.is_cold_start,
)
```

#### Pattern 4: Multi-Step Planning
```python
prediction = predictor.predict_next_intent()
print(f"Next: {prediction.command}")
print(f"Then: {prediction.trajectory[1] if len(prediction.trajectory) > 1 else 'N/A'}")
```

---

## Backward Compatibility Considerations

**No backward compatibility wrapper is provided** because:
1. The return type change is fundamental (object vs. string)
2. All consumers have been updated and tested
3. Creating a wrapper would mask the breaking change and complicate future maintenance

**Migration is straightforward**: Any code expecting a string should extract `.command` from the returned `Prediction` object.

---

## Testing & Validation

### Unit Test Status
- ✅ 34/34 tests passing
- ✅ All Prediction dataclass fields validated
- ✅ All confidence bounds verified [0.0, 1.0]
- ✅ All error handling tested (missing DB, malformed JSON, edge cases)

### Consumer Validation Status
- ✅ neural_pulsar_daemon.py: Real data test PASSING
- ✅ verify-epoch-3.py: Full integration test PASSING
- ✅ Epoch 3 Final Score: 90/100 (SUCCESS: Human-AI Symbiosis achieved)

### How to Verify Your Update

1. **Syntax Check** (Python 3.7+):
   ```bash
   python3 -m py_compile your_file.py
   ```

2. **Type Validation** (mypy/pyright):
   ```bash
   mypy your_file.py
   ```

3. **Runtime Test**:
   ```python
   from intent_predictor import IntentPredictor
   predictor = IntentPredictor()
   prediction = predictor.predict_next_intent()
   assert isinstance(prediction.command, str)
   assert 0.0 <= prediction.confidence <= 1.0
   ```

---

## Synapse Protocol v2 Alignment

The `Prediction` dataclass fully implements **Synapse Protocol v2** as defined in `06-context/30-areas/rfc/active/rfc--synapse-v2--20260215.md`:

| Synapse Component | Implementation | Status |
|------------------|-----------------|--------|
| Hybrid Weighting | `0.7 (frequency) + 0.3 (semantic)` | ✅ VERIFIED |
| Similarity Threshold | `0.6` (minimum keyword overlap) | ✅ VERIFIED |
| Trajectory Depth | `2` (default, configurable) | ✅ VERIFIED |
| Cold-Start Strategy | Fallback chain: global_freq → default_safe | ✅ VERIFIED |
| Confidence Bounds | [0.0, 1.0] normalized scores | ✅ VERIFIED |

All Synapse metrics are captured in the `Prediction` object for observability and auditing.

---

## FAQ

### Q: Do I need to update if I'm not calling predict_next_intent()?
**A:** No. This change only affects code directly calling the API.

### Q: Can I get the old behavior (string return type)?
**A:** No. Extract `.command` from the Prediction object: `prediction.command`

### Q: What if prediction is None?
**A:** The new implementation **never returns None**. It always returns a valid `Prediction` object with a fallback command if needed.

### Q: How do I know if a prediction is low-confidence?
**A:** Check `prediction.confidence < 0.6` or inspect `prediction.source == "fallback"` to detect when the system is guessing.

### Q: Should I use the trajectory?
**A:** Yes for multi-step planning. The `trajectory` field contains up to `depth` steps ahead. Useful for context pre-loading or proactive suggestions.

---

## Deployment Checklist

- [ ] Review updated consumers (neural_pulsar_daemon.py, verify-epoch-3.py)
- [ ] Run all 34 unit tests (`pytest test_intent_predictor.py -v`)
- [ ] Run integration test (`python3 10-support/01-scripts/verify-epoch-3.py`)
- [ ] Verify your custom consumers handle Prediction dataclass
- [ ] Update monitoring to log prediction metadata (confidence, source)
- [ ] Document any new error handling in your consumer code
- [ ] Deploy to production with confidence bounds monitoring

---

## References

- Implementation: `08-infrastructure/02-systems/pao/intent_predictor.py` (Lines 1-100: Prediction dataclass)
- Tests: `08-infrastructure/02-systems/pao/test_intent_predictor.py` (34 comprehensive tests)
- **Synapse Protocol**: `06-context/30-areas/rfc/active/rfc--synapse-v2--20260215.md`
- **Audit Report**: `09-output/01-09-output/01-reports/audit--intent-predictor--20260216.md`

---

**Phase 4 Status**: ✅ **DOCUMENTATION COMPLETE**

## 0. 形式化摘要 ≝

```
Archive(migration-guide-intent-predictor-phase4) ⊢ History_Log
```
