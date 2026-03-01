---
Type: Task
Status: ACTIVE
Version: 2.0
Owner: '@Prime'
Created: 2026-02-19
Updated: 2026-02-27
Layer: L3
Authority: 06-context/INDEX.md
---

# GLOBAL_TODO

System-wide critical task tracking for Epoch Beta v5.2 (The Hive Sovereignty).

**SSOT**: This file is the Single Source of Truth for P0/P1 tasks.
**Archive**: Completed tasks are moved to `history/archive-20260225.md`.

## 🔴 P0: Security & Architecture Remediation (RFC-011/012/013/014)

> Initiated 2026-02-27 after full architecture audit. Three-phase programme.
> **⚠️ OPERATOR ACTION REQUIRED**: Rotate all 7 API keys leaked in git history (see RFC-011).

### Phase 0: Security Baseline ✅ (Completed 2026-02-27)
- [x] **RFC-011**: Remove `.env` from git tracking + add to `.gitignore`
- [x] **RFC-011**: Fix `encryption.py` — replace SHA-256 with proper PBKDF2+salt (600K iterations)
- [x] **RFC-011**: Fix `key_manager.py` — raise `SovereignKeyMissingError` instead of silent fallback
- [x] **RFC-011**: Delete `sovereign/zk_poa.py` (v1, vulnerable `default_entropy_seed` fallback)
- [x] **RFC-011**: Remove v1 ZK-PoA fallback chain from bridge files; v2-only path

### Phase 1: Activate Core Intelligence (RFC-012) ✅
- [x] **Wire `ask()` to LLM router**: Connect `sharedbrain-interface.py:ask()` → `cortex/hybrid/router.py` → actual LLM call (currently returns "Query injected" without calling any model)
- [x] **Consolidate ReActLoop**: Delete `governance/agentic/react_loop.py` (NotImplementedError stub), confirm `react-loop.py` has real impl
- [x] **GENE Pack SQLite migration**: Move `CapabilityPack` hardcoded registry → `capability_packs` SQLite table
- [x] **DB consolidation inventory**: Catalog all SQLite files, tag for merge/archive/keep

### Phase 2.5: Infrastructure Hardening (RFC-014) ✅ COMPLETED 2026-02-27
> Closes Phase 2 open items + fixes 4 critical defects from deep architecture review.

- [x] **RFC-014 2.5-A**: Fix `pyproject.toml` + create `lib/bootstrap.py` (centralized path setup, replaces 338 sys.path hacks)
- [x] **RFC-014 2.5-B**: DB deduplication — archive `neural-bus.db`, `system-state.db`, `02-state/hive_memory.db`
- [x] **RFC-014 2.5-C**: Fix `ask()` blocking `input()` — `sys.stdin.isatty()` guard in both bridge files
- [x] **RFC-014 2.5-D**: EventBus deprecation warning + caller migration guide
- [x] **RFC-014 2.5-E**: Archive `genesis-cortex/` + `hybrid-cortex/` → `09-output/02-archive/`
- [x] **RFC-014 2.5-F**: Bridge mixin baseline tests — 27 tests in tests/test_bridge_mixins.py ✅ 2026-02-27

### Phase 3: Governance & Memory Integrity (RFC-015) ✅ COMPLETED 2026-02-27
- [x] **3-A**: Fix In-Situ Governor stubs — real `SystemHealthManager` + `InterruptManager`
- [x] **3-B**: 3PC atomic commit — DLQ + retry (3×) + exponential backoff + crash recovery
- [x] **3-C**: synapse.py backward-compat aliases: `build_graph`, `query_graph`, `health_report`
- [x] **3-D**: Command dispatch 49-elif → `commands/` registry (42 tests pass)

### Phase 4: Neural Pulsar Daemon (RFC-016) ✅ COMPLETED 2026-02-27
- [x] **4-A**: `neural-pulsar-daemon.py` — 5-phase SOFT_MODE loop, Governor wired
- [x] **4-B**: Synapse-Matrix wired — `SpreadingActivationEngine` auto-instantiated in `GeneMaster`
- [x] **4-C**: Evo-Loop auto-patch — `governance/evo_loop.py` OBSERVE→CLUSTER→PROPOSE→VALIDATE→APPLY→LOG; wired into Pulsar P5 EVOLVE

### Phase 5: Context Bus & Phase 3 Integration (RFC-017) ✅ COMPLETED 2026-02-27
- [x] **5-A**: `phase3/bus/bridge.py` — `EventBusBridge` drop-in, dual-path router (22 tests)
- [x] **5-B**: Phase-Gate/KPI runtime — `phase3/runtime/task_executor.py` G0→G4 fail-closed
- [x] **5-C**: EventBus callers migrated — brain_core_mixin, sharedbrain-interface, telemetry_api, test files

### Phase 6: Economy-RL Fusion (RFC-018) ✅ COMPLETED 2026-02-27
- [x] **6-A**: `economy/reward_bridge.py` — NectarLedger → SkillDistiller reward wiring via EventBusBridge
- [x] **6-B**: Active-Zero ε-greedy + UCB1 selection in `skillforge/distiller.py`
- [x] **6-C**: `skillforge/bio_pipeline.py` — IEU Triplets → `GeneMaster.add_gene()` → `07-memory/05-knowledge/gene_library.json`


- [x] **Task 1: Sovereign Guardrail Closure (v5.2 blocker)**: Ship Ethics-Override (interactive CLI), Physic-Guard (ILS path leak prevention), and AST/Compile preflight gate in `brain.ts`. ✅
- [x] **GENE Pack Persistence**: GeneRegistry SQLite API with add/remove/list_capability_packs + 16 tests ✅ 2026-02-27
- [x] **Distributed SkillForge**: MEMRL→SovereignRelay bridge implemented in skillforge/distributed.py ✅ 2026-02-27
- [x] **Gene Library Expansion**: Distill and archive at least 10 high-utility Genes from diverse sessions. (10/10) ✅ 2026-02-27

---
## 📝 P2: Medium Priority (Optimization & Expansion)

### From .sisyphus Plans (Status Updates)

#### Sprint 0 Calibration - Complete ✅ 2026-02-27
- [x] Complete `test_sprint0_calibration.py` — installed freezegun, 75/75 tests pass ✅ 2026-02-27
- [x] Implement timeout tests (48h/72h) using freezegun — all timeout classes pass ✅ 2026-02-27
- [x] Verify SOFT_MODE audit logging — all risk scenarios (RISK-001 to RISK-005 soft mode) pass ✅ 2026-02-27
- **Reference**: `.sisyphus/plans/sprint-0-calibration-execution.md`

#### V5 Post-MVP Hardening - Complete ✅ 2026-02-27
- [x] Review `HiveMemory` — 675-line thread-safe impl, 46 tests pass (connection pool, RLock, EXCLUSIVE tx) ✅ 2026-02-27
- [x] Verify ZK-PoA Handshake — Schnorr ZKP (RFC-3526 Group-14) implemented, 18 tests pass ✅ 2026-02-27
- [x] Review ResidualExtractor — sanitize+extract pipeline with documented LLM mock, 2 tests pass ✅ 2026-02-27
- [x] Update plan status — ReActLoop P2 review complete ✅ 2026-02-27
- **Reference**: `.sisyphus/plans/v5-post-mvp-hardening.md`

#### Agentic Workflow Phase 1 - Complete ✅ 2026-02-27
- [x] Verify `ReActLoop` controller implementation — real 602-line impl, 22 tests in tests/test_react_loop.py ✅ 2026-02-27
- [x] Review unit tests for state transitions, timeout, error handling — 22 tests in test_react_loop.py ✅ 2026-02-27
- [x] Document ReActLoop LLM stub integration points — _default_reasoning/_action/_observe have wiring comments ✅ 2026-02-27
- [x] Update plan status — ReActLoop P2 review complete ✅ 2026-02-27
- **Reference**: `.sisyphus/plans/agentic-workflow-phase1.md`

#### LLM Integration ✅ COMPLETED 2026-02-27
- [x] Complete `ModelRouter` integration into `/api/chat` FastAPI backend. ✅ 2026-02-27
- [x] Verify SSE streaming works end-to-end with Chat UI. ✅ 2026-02-27
- [x] Update all model adapters (Anthropic, OpenAI, Ollama) to use streaming consistently. ✅ 2026-02-27
- [x] Update plan status once integration is verified. ✅ 2026-02-27
- **Reference**: `.sisyphus/plans/llm-integration.md`

---
## 📝 P2: Medium Priority (Optimization & Expansion)

- [x] **Visual Coherence UI (Phase 2)**: EU flow + DNA residuals nodes + /api/coherence/data endpoint + CoherenceGraph3D Phase 2 ✅ 2026-02-27
- [x] **Persistent GEP Fingerprinting**: Two-tier (SHA-256 fingerprint DB + name fallback) + register_gene_fingerprint() ✅ 2026-02-27
- [x] **Mockable Sovereignty Layer**: MockConnectivityMonitor (presets: online/offline/degraded, set_status) ✅ 2026-02-27

---
## 🔬 P3: Research & Future (Reserve)

- [ ] **Research: Phase 3 Sovereign Evolution**: Investigate CRDT-based state reconciliation for multi-terminal sync.
- [ ] **Track 12 (Future)**: Research **Wasm Runtime Isolation (Tier C)**.
- [ ] **Track 14 (Sync)**: **Sovereignty Synchronization (RFC-013)**. Investigate CRDT-based state reconciliation for multi-terminal hive sync.
- [ ] **EvoMap (GEP) Integration**: Build `EvoMapConnector` for capability sharing/assimilation when external ecosystem matures.

- [x] **Task 1: Sovereign Guardrail Closure (v5.2 blocker)** — duplicate; implemented (see line 69) ✅
- [x] **RFC-014 Refinement**: Ethics-Override interactive CLI implemented in brain_analysis_mixin.py ✅ 2026-02-27
- [x] **GENE Pack Persistence**: GeneRegistry SQLite API with add/remove/list_capability_packs + 16 tests ✅ 2026-02-27
- [x] **System-wide Audit Hardening** — duplicate; implemented (see line 69) ✅
- [x] **Distributed SkillForge**: MEMRL→SovereignRelay bridge implemented in skillforge/distributed.py ✅ 2026-02-27
- [x] **Gene Library Expansion**: Distill and archive at least 10 high-utility Genes from diverse sessions. (10/10) ✅ 2026-02-27

## 📝 P2: Medium Priority (Optimization & Expansion)

- [x] **Visual Coherence UI (Phase 2)**: EU flow + DNA residuals nodes + /api/coherence/data endpoint + CoherenceGraph3D Phase 2 ✅ 2026-02-27
- [x] **Persistent GEP Fingerprinting**: Two-tier (SHA-256 fingerprint DB + name fallback) + register_gene_fingerprint() ✅ 2026-02-27
- [x] **Mockable Sovereignty Layer**: MockConnectivityMonitor (presets: online/offline/degraded, set_status) ✅ 2026-02-27

## 🔬 P3: Research & Future (Reserve)

- [ ] **Research: Phase 3 Sovereign Evolution**: Investigate CRDT-based state reconciliation for multi-terminal sync.
- [ ] **Track 12 (Future)**: Research **Wasm Runtime Isolation (Tier C)**.
- [ ] **Track 14 (Sync)**: **Sovereignty Synchronization (RFC-013)**. Investigate CRDT-based state reconciliation for multi-terminal hive sync.
- [ ] **EvoMap (GEP) Integration**: Build `EvoMapConnector` for capability sharing/assimilation when external ecosystem matures.
