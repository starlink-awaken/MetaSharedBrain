---
Type: RFC
Status: DONE
Version: 1.0.0
Owner: '@Prime'
Authority: 04-governance/INDEX.md
Created: 2026-02-27
Updated: 2026-02-27
Layer: L4
Maturity: 100
---

# RFC-018 — Economy-RL Fusion & Active-Zero ε-greedy

| Field       | Value                                    |
|-------------|------------------------------------------|
| **RFC-ID**  | RFC-018                                  |
| **Title**   | Economy-RL Fusion & Active-Zero ε-greedy |
| **Status**  | Accepted                                 |
| **Authors** | @Worker-Claude, @Worker-Copilot          |
| **Created** | 2025-07-23                               |
| **Depends** | RFC-004, RFC-009, RFC-010, RFC-015, RFC-017-A |

---

## 1. Problem Statement

Two key intelligence subsystems were **completely disconnected**:

| System | What it does | What was missing |
|---|---|---|
| `NectarLedger` | Tracks EU rewards earned per task | No RL signal emitted |
| `SkillDistiller` | Tracks skill execution stats | Never received economy signals |
| `Active-Zero` (`EvolutionEngine`) | Selects strategies for uncertain tasks | Used hard confidence threshold, not a real RL policy |

The result: skills that earned EU rewards received **no reinforcement signal**,
and low-confidence strategy selection had **no principled exploration budget**.

---

## 2. Before / After

### Before (disconnected)

```
NectarLedger.mint_reward()  ──bus──▶  [reward_minted event]
                                            │
                                            ▼  (nobody subscribed to this)
                                          void

SkillDistiller.log_execution()  ◀──  called only by ad-hoc code
                                      (no economy signal)

EvolutionEngine.active_zero_learning()
    if confidence < 0.7 → explore variants  ← hard threshold, not ε-greedy
    else                → exploit current   ← no UCB1 confidence bound
```

### After (wired via RFC-018)

```
NectarLedger.mint_reward(bus=bus)
        │
        ▼ publishes "reward_minted" on EventBusBridge
        │
   RewardBridge._on_event()          ← NEW: 08-infrastructure/02-systems/economy/reward_bridge.py
        │
        ├─ extracts skill_id from payload
        ├─ normalises eu_reward → coherence_gain  (÷ EU_REWARD_SCALE=2.0)
        │
        ▼
SkillDistiller.log_execution(skill_id, success, coherence_gain)
        │
        ▼ updates skill_stats.json
        │
        ├─ epsilon_greedy_selection(skills, ε=0.1)   ← NEW
        └─ ucb1_selection(skills, counts, N)          ← NEW
```

---

## 3. Reward Flow Diagram (ASCII)

```
  ┌─────────────────────────────────────────────────────────────────────┐
  │                        TASK EXECUTION CYCLE                         │
  └─────────────────────────────────────────────────────────────────────┘
           │
           ▼
  ┌─────────────────────┐   stake()     ┌────────────────────┐
  │   Task Executor     │ ─────────────▶│   NectarLedger     │
  │   (any agent)       │               │   (economy.py)     │
  └─────────────────────┘               └────────────────────┘
           │                                      │
           │  task succeeds                       │ mint_reward(bus=bus)
           │                                      │
           ▼                                      ▼
  ┌─────────────────────┐        ┌────────────────────────────┐
  │  Utility Score      │        │   EventBusBridge           │
  │  (UtilityScoringEng)│        │   intent: "reward_minted"  │
  └─────────────────────┘        │   payload: {agent_id,      │
                                 │            reward, ic,     │
                                 │            skill_id}       │
                                 └────────────────────────────┘
                                              │
                                              ▼
                                 ┌────────────────────────────┐
                                 │   RewardBridge             │  ← RFC-018-A NEW
                                 │   subscriber: reward_bridge│
                                 └────────────────────────────┘
                                              │
                                              │ eu → coherence_gain
                                              │ min(1.0, eu / 2.0)
                                              ▼
                                 ┌────────────────────────────┐
                                 │   SkillDistiller           │
                                 │   log_execution(           │
                                 │     skill_id,              │
                                 │     success,               │
                                 │     coherence_gain)        │
                                 └────────────────────────────┘
                                              │
                              ┌───────────────┴──────────────┐
                              ▼                              ▼
                   ┌─────────────────────┐    ┌─────────────────────────┐
                   │ epsilon_greedy_     │    │ ucb1_selection(         │
                   │ selection(skills,   │    │   skills, counts, N)    │
                   │ epsilon=0.1)        │    │                         │
                   │                    │    │ UCB1 = x̄ + √(2 ln N/n) │
                   │ ε → explore (rand) │    │                         │
                   │ 1-ε → exploit (max)│    └─────────────────────────┘
                   └─────────────────────┘                  ← RFC-018-B NEW
```

---

## 4. Sub-task A: Economy ↔ SkillRL Reward Wiring

### 4.1 New File

**`08-infrastructure/02-systems/economy/reward_bridge.py`** (< 150 lines)

### 4.2 Design

- **Event-driven**: subscribes to `EventBusBridge` as receiver `"reward_bridge"`
- **Handles two intents**:
  - `reward_minted` — from `NectarLedger.mint_reward(bus=bus, ...)`
  - `task_finalized` — from `EconomySubscriber.on_task_finalized`
- **Skill routing**: extracts `skill_id` from payload (falls back to `trace_id`)
- **Normalisation**: `coherence_gain = min(1.0, eu_reward / 2.0)`
- **Synchronous API**: `record_skill_reward(agent_id, skill_id, eu_earned, success)` for call-sites that know the skill explicitly

### 4.3 Integration Convention

To ensure skill routing works, callers of `mint_reward` should pass `skill_id`
in the bus payload:

```python
ledger.mint_reward(
    agent_id="@Worker-Alpha",
    utility_score=0.85,
    trace_id="summarise_v2",   # skill_id fallback
    bus=bus,
)
```

Or emit an enriched event:
```python
bus.publish({
    "sender": "task_executor",
    "receiver": "reward_bridge",
    "intent": "reward_minted",
    "payload": {
        "agent_id": "@Worker-Alpha",
        "reward": 1.4,
        "skill_id": "summarise_v2",   # ← explicit routing key
        "ic": 1.0,
    }
})
```

---

## 5. Sub-task B: Active-Zero ε-greedy Real RL

### 5.1 Modified File

**`08-infrastructure/02-systems/skillforge/distiller.py`**

### 5.2 ε-greedy Algorithm

```
Given: skills = [s₁, s₂, ..., sₙ], ε ∈ [0,1]

if uniform_random() < ε:
    return random.choice(skills)          # Explore
else:
    return argmax_i reliability(sᵢ)       # Exploit
    where reliability(sᵢ) = success_i / total_i
          (uninformed prior = 0.5)
```

**Why ε-greedy over threshold pruning?**

| Criterion | Threshold Pruning | ε-greedy |
|---|---|---|
| Handles uncertainty | ❌ No | ✅ Yes (prior = 0.5) |
| Adapts over time | ❌ No | ✅ Yes |
| Recovers from false negatives | ❌ Permanent deletion | ✅ Re-exploration possible |
| Tuneable | ❌ Binary | ✅ Continuous ε |

### 5.3 UCB1 Algorithm

```
Given: skills, counts = {sᵢ: nᵢ}, N = total_rounds

UCB1(sᵢ) = x̄ᵢ + √(2 · ln(N) / nᵢ)

return argmax_i UCB1(sᵢ)
(if nᵢ = 0 → UCB1 = +∞, guaranteeing each skill tried at least once)
```

UCB1 is theoretically optimal (regret = O(√(N ln N))) and preferred when
call counts are tracked per skill selection round.

### 5.4 Deprecation of `prune_low_performers`

`prune_low_performers` is **not removed** (backward compatibility) but now
emits a `DeprecationWarning` directing users to the ε-greedy/UCB1 methods.
It is superseded because:

1. Hard deletion is irreversible — ε-greedy soft-deprioritises instead
2. Threshold is arbitrary — ε-greedy self-calibrates via reliability score
3. No sample-size awareness — ε-greedy's uninformed prior handles cold-start

---

## 6. Testing

```bash
python3 -m pytest tests/ -q --tb=short -k "economy or skill or active" \
  --ignore=tests/test_engine_v5.py
```

All existing tests must pass. New tests can be added for:
- `RewardBridge` subscription and normalisation
- `epsilon_greedy_selection` with mocked stats
- `ucb1_selection` priority ordering

---

## 7. Compatibility & Risks

| Risk | Mitigation |
|---|---|
| NectarLedger doesn't pass `bus` | `mint_reward(bus=None)` — bridge never subscribed, no crash |
| payload has no `skill_id` | `_extract_skill_id` returns None → skip RL update (logged at DEBUG) |
| SkillDistiller stats file missing | `_load_stats` already handles missing file gracefully |
| prune_low_performers callers | DeprecationWarning — no breakage, existing behaviour preserved |

---

## 8. Commit

```
RFC-018-A/B: Economy-RL reward bridge + Active-Zero ε-greedy

Co-authored-by: Copilot <223556219+Copilot@users.noreply.github.com>
```

---
*Meta-Mechanism: 06-context/30-areas/rfc/sealed/pack--egmp-meta-mechanisms--20260216**
