---
Type: RFC
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: 02-heaven/05-fabrication/architecture.md
Created: '2026-02-27'
Updated: '2026-02-27'
Layer: L2
Maturity: 85
Constraint: REQUIRED
---

# RFC-016: Neural Pulsar Daemon & Cognitive Loop Closure

## Summary

Phase 4 of the SharedBrain deep refactoring roadmap. Creates the
`neural-pulsar-daemon.py` that was specified in `neural-pulsar-spec.md` and
`architecture-3-pc-pulsar.md` but never implemented. The daemon starts in
**SOFT_MODE** (observe only, no writes/external actions) as required by the
safety constraint established in RFC-015.

## Prerequisite Verification

✅ RFC-015 3-A: Governor uses real `SystemHealthManager` + `InterruptManager`  
✅ RFC-015 3-B: 3PC EventLog has atomic DLQ commits

## Implementation

**File created**: `08-infrastructure/02-systems/pao/neural-pulsar-daemon.py`

### Architecture

```
NeuralPulsarDaemon
  │
  ├── run()  ─────────────────────────────────────────────────────────────────
  │    └── loop: _run_cycle() → sleep(remaining of 300s) → _run_cycle() ...
  │
  └── _run_cycle()
       ├── P1: _phase_sense()    — bulletin, matrix age, Governor health check
       ├── P2: _phase_align()    — governance gate (degraded = load > 0.95)
       ├── P3: _phase_act()      — SOFT_MODE: no-op; ACTIVE_MODE: task queue
       ├── P4: _phase_eval()     — property-based checks (matrix freshness, log)
       └── P5: _phase_evolve()   — write pulse pattern to 07-memory/05-knowledge/patterns/
```

### Safety Design

| Feature | Implementation |
|---------|----------------|
| Default mode | `SOFT_MODE` — all ACT writes are skipped |
| Degraded gate | If `health.load > 0.95` or status=critical, P3 is blocked |
| Safety cut-off | 3 consecutive failures → daemon stops, logs critical |
| Governor required | ACTIVE_MODE checks `self.governor is not None` |
| PID file | `pao/logs/pulsar.pid` — allows `brain status` to detect the daemon |
| Heartbeat SSOT | `pao/logs/heartbeat.json` — last 100 pulses |
| Pattern recording | `07-memory/05-knowledge/patterns/pulse_<id>.json` per cycle |

### Verified Output (SOFT_MODE test run)

```
Neural Pulsar initialising — mode=SOFT_MODE
Governor loaded: real implementation
Neural Pulsar started — PID 73881, cycle=300s
──── Pulse 20260227T060029-c1 start ────
P1 SENSE: health=healthy load=0.34
P2 ALIGN: OK (healthy/0.34) — ACT permitted=False
P3 ACT: SOFT_MODE — observe only, no writes
P4 EVAL: 2/2 checks passed
P5 EVOLVE: 1 learning item(s) recorded
Cycle 1 done in 0.0s; sleeping 300s
```

### Bug Fix: DLQ corrupted JSON

`event_log.py` `_recover_dlq()` now handles corrupted DLQ JSON gracefully:
resets the file to `[]` and warns instead of crashing.

## Usage

```bash
# Start in SOFT_MODE (safe default)
python3 08-infrastructure/02-systems/pao/neural-pulsar-daemon.py --mode soft

# Start in ACTIVE_MODE (requires Governor + manual approval)
python3 08-infrastructure/02-systems/pao/neural-pulsar-daemon.py --mode active

# Check if running
cat 08-infrastructure/02-systems/pao/logs/pulsar.pid
tail -f 08-infrastructure/02-systems/pao/logs/pulsar.log
```

## RFC Series

| RFC | Title | Status |
|-----|-------|--------|
| RFC-014 | Phase 2 Closure & Infrastructure Hardening | ✅ DONE |
| RFC-015 | Governance Integrity & Memory Atomicity | ✅ DONE |
| RFC-016 | Neural Pulsar Daemon & Cognitive Loop Closure | ✅ DONE |
| RFC-017 | Phase 3 Runtime Integration | 🔜 NEXT |
| RFC-018 | Economy-RL Fusion & Active-Zero | ⏳ pending |
| RFC-019 | Sovereignty Protocol Hardening | ⏳ pending |

---
*Meta-Mechanism: 06-context/30-areas/rfc/sealed/pack--egmp-meta-mechanisms--20260216**
