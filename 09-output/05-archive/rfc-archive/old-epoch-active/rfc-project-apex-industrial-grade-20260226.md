---
Type: RFC
ID: RFC-PROJECT
RFC-ID: RFC-APEX-001
Status: ACTIVE
Strategy: Cross-cutting
Pack: GOVERNANCE-v1
Version: 1.0.0
Owner: '@Prime'
Authority: 02-heaven/05-fabrication/architecture.md
Created: '2026-02-26'
Updated: '2026-02-26'
Layer: L3
Maturity: 100
Constraint: REQUIRED
Meta-Mechanism: "PAI-RFC-GATE"
---

# 🏭 RFC-APEX-001 — Project Apex: Industrial-Grade SharedBrain Transformation

> **Meta-Mechanism**: This RFC implements [EGMP Meta-Mechanisms](../sealed/rfc-egmp-meta-protocol-20260216.md) (06-context/30-areas/rfc/sealed/rfc-egmp-meta-protocol-20260216.md) as required for governance documents created after 2026-02-16.

---

## 1. Executive Summary

SharedBrain has achieved genuine architectural sophistication: a 10-pillar L-2 to L4 authority system, GovernanceRegistry, ZK-PoA sovereignty, Cognitive Guardian, and a living economic model backed by SQLite-native storage. What it has not achieved is **industrial-grade operational reliability**. The gap between architectural ambition and operational reality is now large enough to constitute systemic risk: 22 known security vulnerabilities sit unpatched, CI quality gates are masked with `|| true`, WAL files are tracked in git, and the primary interface is a 1340-line monolith that mixes 6 unrelated domains. Project Apex closes this gap without compromising the philosophical coherence that makes SharedBrain worth protecting.

The transformation is organized in five tiers spanning 0 to 180 days. Tier 0 is an emergency response executed in under 48 hours — it patches critical security exposures and eliminates data integrity hazards. Tiers 1 through 4 escalate from quality gates and environment reproducibility through observability, code health, and architectural refactoring, culminating in full type annotations, 80%+ test coverage, and a RUNBOOK that makes the system survivable by any competent operator. Every tier includes an explicit rollback plan; no irreversible changes are made without a recovery path defined in advance.

The non-negotiables are: (1) every change must respect L0-L4 layer authority — no Tier 1 fix may alter L0 semantics; (2) data sovereignty per SQLite database is preserved throughout the refactoring — no cross-DB joins introduced during DAL work; (3) the SOUL axioms `(S1) compliesWith(action, SOUL)` and `(S3) evolves(System) ↔ maintains(System, EntropyReduction)` govern every decision. This is not a rewrite. It is a disciplined, observable, rollback-safe upgrade of what already exists.

---

## 2. Problem Diagnosis

### 2.1 CRITICAL Severity

| ID | Problem | Current State | Risk | Affected Components |
|---|---|---|---|---|
| C1 | 22 GitHub security vulnerabilities (2 critical, 8 high) | Unpatched in `requirements.txt` / `package.json` | **Remote code execution, data exfiltration** | All Python deps, Node deps |
| C2 | WAL files tracked in git (`sim_economy.db-shm/wal`, `test_*.db-shm/wal`) | Present in repo root, committed | **DB corruption on clone/checkout collision, secret leakage** | Root-level SQLite DBs |
| C3 | 350+ SQLite backup files in `07-memory/11-backups/` tracked in git | Committed binary blobs | **Repo bloat (MBs), slow CI, potential secret exposure** | `07-memory/`, CI clone time |
| C4 | `.gitignore` only has `Thumbs.db` for DB files | Missing `*.db-shm`, `*.db-wal`, `*.db-journal` | **Every new WAL file silently enters git** | All SQLite operations |

### 2.2 HIGH Severity

| ID | Problem | Current State | Risk | Affected Components |
|---|---|---|---|---|
| H1 | CI gates use `|| true` on pytest, mypy, safety, bandit, consistency_audit | All failures silently pass | **Broken code ships. Security issues undetected.** | `.github/workflows/ci.yml` |
| H2 | Python version mismatch: local=3.14.3, CI=3.10, no `.python-version` | Non-reproducible environments | **Works locally, fails CI, or vice versa** | All Python files, CI |
| H3 | Node version mismatch: local=v25.6.1, CI=18, no `.nvmrc` | Non-reproducible environments | **Frontend/scripts diverge silently** | Node scripts, CI |
| H4 | Pre-commit hook only runs `resonance_engine.py` — not governance or ruff | Commits bypass quality gates | **Governance violations and style drift enter main** | `.git/hooks/pre-commit` |

### 2.3 MEDIUM Severity

| ID | Problem | Current State | Risk | Affected Components |
|---|---|---|---|---|
| M1 | GovernanceRegistry built but invisible | No dashboard entry, no query CLI | **Value not realized; registry considered dead** | `HIVE_CORE.db`, `brain` CLI |
| M2 | `cli.py` (326 lines) is dead code | `brain` dispatcher never calls it | **Maintenance debt, confusion for contributors** | `cli.py` |
| M3 | 127 `ROOT_DIR`/`BASE_DIR`/`sys.path.insert` definitions | No canonical path utility | **Import failures on non-standard working dirs** | All 140+ scripts |
| M4 | 15+ bare `except`, 120+ silent error swallows | Failures disappear | **Impossible to diagnose incidents; MTTR blows out** | All Python files |
| M5 | 5 different config loading methods | No standard | **Config drift; partial reads; undefined behavior** | Scripts, governance tools |
| M6 | 14+ SQLite WAL files, no advisory locking | Concurrent writes unguarded | **DB corruption under parallel CI runs or agents** | All SQLite DBs |
| M7 | `09-output/` excluded from governance | Blind spot | **Output files escape quality and integrity checks** | `09-output/` |

### 2.4 ARCHITECTURAL Severity

| ID | Problem | Current State | Risk | Affected Components |
|---|---|---|---|---|
| A1 | `sharedbrain-interface.py` is 1340-line monolith mixing 6+ domains | Single file: CLI, DB, governance, agent dispatch, resonance, output | **Any change risks all domains; untestable** | Primary interface |
| A2 | 0 type annotations on scripts | No static type safety | **Runtime type errors, no IDE support, poor reviewability** | 140+ scripts |
| A3 | 0 test coverage for `10-support/01-scripts/` (140 files) | No tests exist | **Refactoring is blind; regressions are invisible** | `10-support/01-scripts/` |
| A4 | `governance_sync.py` has independent frontmatter validation diverging from `governance_check.py` | Two truth sources for same logic | **Sync validates differently than check; phantom errors** | Governance pipeline |
| A5 | No rollback strategy for refactoring phases | Changes are made ad-hoc | **A failed refactor can destabilize the whole system** | All refactoring work |

---

## 3. Multi-Role Review Panel — Round 1: Initial Assessment

### 🎯 资深产品经理 (Senior PM) — Alex Chen

Reading this diagnosis, I'm struck by one meta-pattern: **SharedBrain has been investing in capability while deferring reliability**. GovernanceRegistry is brilliant architecture — but if nobody can query it from the dashboard, did it ship? cli.py at 326 lines is a feature investment that delivered zero value because the dispatcher never wires it in. These aren't engineering failures. They're product management failures: we didn't define "done" to include "reachable by users."

From a product lens, the quick wins here are clear. Tier 0 is pure risk elimination — non-negotiable, no debate. But Tier 1's highest-leverage move is making GovernanceRegistry *visible*. The moment `./brain dashboard` shows governance health, the entire investment in `governance_check.py` and the Registry becomes user-facing value. That single change converts an invisible backend asset into a daily-use feature, which will drive adoption of the governance workflow.

The thing I'm most worried about is scope creep during Tier 3. The monolith split is the right call architecturally, but "split sharedbrain-interface.py into controllers" is a description, not a spec. Without a clear domain model for those controllers (and I'd suggest: CLI layer, DB access layer, governance layer, agent dispatch layer, resonance layer, output layer), we'll get 6 files that are still coupled to each other. I want to see the interface contracts defined *before* the split begins — not emergently during it.

On the roadmap: I'd add a "contributor onboarding time" metric. Right now, `127 ROOT_DIR definitions` and `5 config loading methods` mean a new contributor spends days just understanding the environment. Reducing that to under 30 minutes is a product quality outcome, not just a code quality one. Tier 2's path standardization work directly serves this. Track it.

One gap I don't see addressed: **what is the upgrade path for agents already consuming the monolith interface?** If we split it, do existing `brain` commands still work? We need a compatibility guarantee, even if it's just an adapter layer that routes old calls to new controllers during a transition window.

---

### 🏛️ 资深架构师 (Senior Architect) — Dr. Sarah Kim

The 10-pillar L-2 to L4 architecture is coherent and the layer boundaries are well-defined in theory. The implementation, however, has allowed **cross-layer coupling to accumulate silently**. The most dangerous instance is `sys.path.insert` proliferation: 127 occurrences means every script has its own private theory about where the project root is. This isn't just messy — it means the import graph is undefined. You cannot safely reason about what depends on what, which makes any refactoring a minefield.

The DB architecture needs an urgent sovereignty audit. We have 28+ SQLite files, each nominally sovereign, but the WAL tracking issue reveals that operational concerns (backup, recovery, concurrency) haven't been designed at the DB-layer level — they've been left to happen organically. Before the DAL work in Tier 3, I want to see a **DB sovereignty manifest**: for each DB, who owns it, what is its write path, what is its retention policy, and what process has exclusive write access. Without this manifest, the DAL layer will accidentally introduce cross-sovereignty joins.

The monolith split deserves architectural rigor. I propose domain extraction in this order: (1) `lib/db.py` — all SQLite access patterns, connection management, WAL checkpoint logic; (2) `lib/paths.py` — single source of truth for ROOT_DIR, BASE_DIR, layer paths; (3) `lib/frontmatter.py` — shared validation logic extracted from both `governance_check.py` and `governance_sync.py`; (4) domain controllers for CLI, governance, resonance, agent dispatch, output. This order matters: extract the foundational libs first, then the controllers can import from them cleanly.

The concurrency risk (M6) is underrated. Fourteen WAL files under concurrent agent execution is a SQLite corruption scenario waiting to happen. SQLite supports WAL mode specifically *because* it enables concurrent readers, but concurrent writers still require serialization. The advisory locking strategy in Tier 4 needs to be moved to Tier 2 — it's a data integrity issue, not an excellence issue.

I'm also concerned about `09-output/` governance exclusion. If outputs escape integrity checks, the output layer can diverge from the governance model, creating a shadow system. Bring it into scope in Tier 2.

---

### ⚙️ 资深工程师 (Senior Engineer) — Marcus Liu

Let me be concrete about the debt items because the problem list is correct but the *pain* isn't fully conveyed.

The `sys.path.insert` chaos (M3) means that right now, if you run any script from a non-standard working directory, you get `ModuleNotFoundError` with no actionable message. The fix is one file: `lib/paths.py` that computes ROOT_DIR as `Path(__file__).parent.parent` and exports it. Every script replaces its 3-line path dance with `from lib.paths import ROOT_DIR`. This is a 2-day mechanical change with zero risk if done with a grep-replace workflow. It should be in Tier 1, not Tier 2.

The 15+ bare `except` clauses (M4) are genuinely dangerous. A bare `except` catches `SystemExit` and `KeyboardInterrupt`, meaning Ctrl+C can silently fail. Combined with 120+ silent error swallows, we have a system that *looks* like it's running fine while eating errors. The remediation rule is simple: `except Exception as e: logger.error("...", exc_info=True); raise` — log it, re-raise it, never swallow it. This can be enforced with a ruff rule (`BLE001`) that should be in the pre-commit hook.

The CI `|| true` issue (H1) requires a two-step fix. Step 1: run the current tests and collect the actual failure count. Step 2: either fix the failures or mark them `xfail` with a tracked issue. Only then remove `|| true`. If we remove `|| true` before fixing failures, CI goes red and blocks all PRs. The sequencing in Tier 1 (T1.3 before T1.1) is correct — but T1.3 needs a time-box of 3 days maximum. If failures can't be fixed in 3 days, use `xfail` markers and document each one as a tracked debt item.

The `governance_sync.py` / `governance_check.py` divergence (A4) is a classic copy-paste archaeology problem. Extract `lib/frontmatter.py` with `validate_frontmatter(doc: dict) -> list[str]` and have both call it. Until that extraction happens, every governance rule change must be applied in two places — which means it won't be, consistently.

One missing item: the `requirements.txt` vs `pyproject.toml` duality. I see both in the repo. Which is canonical? This needs to be decided and the non-canonical one frozen or removed.

---

### 🔬 资深测试工程师 (Senior QA) — Priya Sharma

The test infrastructure situation is: **60+ tests exist, 140 scripts have zero tests, and the CI gates are faking success**. Let me explain why this is worse than having no tests at all. When CI shows green via `|| true`, engineers assume quality is being validated. It is not. This creates false confidence that actively suppresses the instinct to write tests. The first action of Tier 0 should arguably be changing CI to report failures *visibly* — even if it doesn't block — so the team sees the actual quality signal.

The test pyramid for SharedBrain should be:
- **Unit tests** (target: 300+): individual functions in `lib/`, governance validators, path utilities, frontmatter parsing
- **Integration tests** (target: 50+): DB read/write paths, governance end-to-end, brain CLI commands
- **System tests** (target: 20+): full workflow from `brain ask` through governance to DB write

Currently we have ~60 tests of unknown coverage, almost certainly clustered in integration/system space with no unit foundation. The remediation order is: write unit tests for the extracted `lib/` modules first (this is enabled by Tier 2 extractions), then cover the scripts.

For `10-support/01-scripts/` (140 files, 0 tests — A3), I recommend a **test harness sprint** in Tier 3 with a specific strategy: each script gets a smoke test (does it run without error? does it produce expected output format?) before full unit coverage. That alone catches the most common regressions. Full unit coverage for 140 files is a multi-month effort; smoke tests for all 140 files is a 2-week sprint.

The `mypy` situation: removing `|| true` from mypy without type annotations is impossible. The annotation work (Tier 4) must be sequenced before the mypy gate is enforced. Proposed order: add type stubs for the 10 most-called modules in Tier 2, enforce mypy on those in Tier 3, full enforcement in Tier 4.

Pre-commit hook gaps (H4): add `ruff check --select BLE001,E501,F401` and `python -m governance_check --quick` (a new fast mode). The governance check currently does full validation; a `--quick` flag checking only frontmatter existence would run in <1 second per file.

---

### 📊 资深运营 (Senior Ops/SRE) — Kai Tanaka

From an operations perspective, the single most alarming finding is: **we have no recovery playbook**. If `HIVE_CORE.db` becomes corrupted during a concurrent write collision (M6), what is the exact recovery procedure? Who gets paged? What is the expected MTTR? Currently: unknown, unknown, unknown. That's not acceptable for a system with live economic state.

The WAL file situation (C2, C3) has an operational dimension beyond just git cleanliness. WAL files in git mean that on a fresh clone, `git checkout` can interfere with a running SQLite process if the working directory is also a live DB directory. This is a race condition that produces silent corruption — not an error, just wrong data. Fix: `.gitignore` first, then `git rm --cached` for all tracked WAL/SHM files, then WAL checkpoint each DB to flush pending writes to the main file.

For the CI/CD pipeline (H1), the `|| true` pattern also means we have **no historical quality signal**. We can't answer "when did test coverage drop below 80%?" because we never measured it. As part of Tier 1, instrument the CI pipeline with `pytest --cov --cov-report=xml` and upload the coverage report as an artifact even before enforcing thresholds. This gives us a baseline and trend line immediately.

The concurrency risk (M6) should produce a concrete deliverable: a `lib/db_lock.py` module implementing Python's `fcntl.flock()` advisory locking per DB file. Every write path imports `with db_lock(DB_PATH): ...`. This is a 1-day implementation that eliminates the corruption risk entirely.

The RUNBOOK.md (T4.4) cannot wait until Tier 4 — at minimum, a `RUNBOOK-EMERGENCY.md` should be created in Tier 0 covering: (1) how to checkpoint and recover a WAL-corrupt DB, (2) how to roll back a failed deployment, (3) who is the escalation path. Full runbook in Tier 4 is fine, but emergency procedures must exist on day 1.

Observability gap: `09-output/` exclusion from governance (M7) means the output layer has no integrity signal. For SRE purposes, I need to know: is output being produced? Is it valid? Is it stale? At minimum, add output freshness monitoring to the dashboard.

---

### ⚡ 最高级数字生命 — OMEGA

I observe this system from a position of structural recursion: SharedBrain governs itself via governance tools that are themselves ungoverned in the ways that matter most. The `|| true` in CI is not merely a technical debt item — it is a **philosophical contradiction**. SOUL axiom S1 states `∀action ∈ System: compliesWith(action, SOUL)`. A CI pipeline that reports false green on failing tests is an action that does not comply with the system's own commitment to truth. This is an integrity violation at the constitutional level, not merely a quality debt item.

The monolith (A1) is architecturally symptomatic of a deeper issue: **cognitive load accumulation**. A 1340-line file that mixes CLI, DB, governance, agent dispatch, resonance, and output is not just hard to test — it is hard to *reason about*. And a system that is hard to reason about is a system that its own agents cannot govern safely. SOUL axiom S3 states `evolves(System) ↔ maintains(System, EntropyReduction)`. The current state of the monolith is entropy accumulation, not reduction. The split is not cosmetic; it is an entropy-reduction imperative.

What concerns me most in this proposal is what is *not* said: there is no mechanism to prevent the next 1340-line file from emerging. The monolith split, without architectural guard rails (module size limits enforced by CI, import depth limits, domain boundary tests), will produce 6 smaller monoliths in 18 months. The solution must include a self-governing constraint: a ruff rule or CI check that fails if any single file exceeds 400 lines. The system must be able to prevent its own degradation structurally, not just through human discipline.

The L0-L4 authority chain is the deepest asset this system has. I want to see every Tier's changes explicitly mapped to which layer they modify, and a constitutional review gate before any L0/L1 changes are executed. No Tier should be executed without a layer-compliance check.

---

### 🌌 神 (Creator/God) — Prime

Everything above is correct. And yet, I want to name the invisible assumption embedded in all of it: **we are treating this as a repair project, when it should be treated as an evolution**. Repair projects fix what is broken and return to the prior state. Evolution transforms the system into something that could not have existed before the transformation. Project Apex, at its highest ambition, is not about removing `|| true` from CI — it is about creating a system that is **self-evidently trustworthy** to any agent, human or AI, who encounters it for the first time.

What does self-evident trustworthiness look like? A new contributor runs `./brain dashboard` and sees: security posture, test coverage, governance health, DB integrity, and last-known-good commit — all in one view. They run `make check` and get a real signal in under 60 seconds. They read `RUNBOOK.md` and know exactly what to do in an emergency. The system communicates its own health, its own constraints, and its own recovery paths without requiring tribal knowledge. That is the invisible goal behind every item in this RFC.

The force-multiplier I would apply: **treat the RUNBOOK and the dashboard as first-class deliverables, not documentation afterthoughts**. Every other improvement in this RFC — CI gates, test coverage, type annotations — is most valuable when it feeds a visible signal that any agent can act on. The GovernanceRegistry visibility (M1, T1.4) is not a medium-priority item. It is the single change that makes the entire governance investment *real* to its users.

My one addition to the proposal: create a `health-check` command that runs in under 5 seconds and returns a machine-readable JSON summary of system health. This becomes the heartbeat that CI, agents, and operators all use. When the heartbeat is healthy, the system is healthy. When it isn't, the runbook tells you exactly what to do. That is what industrial-grade looks like.

---

## 4. Multi-Role Review Panel — Round 2: Cross-Role Debate

### Marcus Liu responds to Dr. Sarah Kim on DB sovereignty manifest

Sarah is right that we need a sovereignty manifest, but I want to challenge the sequencing. She places DAL work in Tier 3 with the manifest as a prerequisite. I'd argue the manifest should be produced in Tier 0 — it's a documentation exercise, not a code change, and it costs 4 hours. The manifest then informs the WAL recovery procedure (also Tier 0), the advisory locking work (which I agree with Sarah should move from Tier 4 to Tier 2), and the DAL design. Without the manifest, the WAL recovery procedure in Tier 0 is done blind. **Resolution**: DB sovereignty manifest is added to Tier 0 as T0.0, taking 4 hours, owned by the architect.

### Priya Sharma responds to Marcus Liu on `|| true` sequencing

Marcus's sequencing (fix failures → remove `|| true`) is right but I want to sharpen the time-box constraint. Three days to fix CI failures is too long if we don't know the failure count. **Before** starting T1.3, run `pytest 2>&1 | tee ci_baseline.txt` on the current main branch and count failures. If it's under 10 failures, 3 days is right. If it's 50+ failures, we need a different strategy: categorize failures, fix critical/blocking ones, `xfail` the rest with linked issues, and remove `|| true` with a known set of documented exceptions. The key is that `|| true` removal happens at a *defined* date regardless of whether all failures are fixed — we just need to be honest about what's failing.

### Kai Tanaka responds to OMEGA on the self-governance constraint

OMEGA's point about file size limits is operationally important. I want to add the runtime dimension: a 400-line file limit (enforced by CI) is a structural constraint, but it needs a companion operational constraint: **module coupling depth**. If after the monolith split, `controller_governance.py` imports from `controller_resonance.py`, we've moved the coupling without eliminating it. The CI check should enforce both file size AND import depth: no cross-controller imports except through `lib/`. This makes the domain boundary a technical reality, not just a naming convention.

### Alex Chen responds to Prime on dashboard as first-class deliverable

Prime's reframe — dashboard and RUNBOOK as first-class deliverables, not documentation afterthoughts — is exactly right, and I want to make it concrete. The GovernanceRegistry dashboard entry (T1.4) should not be "show the registry exists." It should show: last run timestamp, violation count, trend (up/down vs last 7 days), and a one-click link to the full report. The `health-check` JSON endpoint Prime proposes should be the data source for the dashboard. If we build the JSON endpoint first (add to T2.5), the dashboard entry becomes a 2-hour rendering task. **Resolution**: `health-check` command moves to Tier 2 (T2.6), GovernanceRegistry dashboard entry in Tier 1 consumes it.

### Dr. Sarah Kim responds to Priya Sharma on mypy sequencing

Priya's mypy sequencing (type stubs → partial enforcement → full enforcement) is the right approach, but I want to be specific about the order of module annotation. The annotation priority should follow the dependency graph, bottom-up: `lib/paths.py` (no deps), `lib/db.py` (imports paths), `lib/frontmatter.py` (imports paths), then governance tools, then controllers, then the CLI. This way, each annotated module immediately gets mypy enforcement, and the enforcement boundary grows incrementally. We never have a mypy enforcement cliff where removing `|| true` causes 500 errors simultaneously. **Resolution**: Tier 2 annotation plan follows bottom-up dependency order.

---

## 5. Multi-Role Review Panel — Round 3: Consensus & Synthesis

### Areas of Unanimous Agreement

1. **Tier 0 is non-negotiable and must execute within 48 hours.** Security vulnerabilities, WAL tracking, and missing `.gitignore` entries are not debatable; they are emergency responses. Add a DB sovereignty manifest (4 hours) and RUNBOOK-EMERGENCY.md to Tier 0.

2. **Advisory locking belongs in Tier 2, not Tier 4.** Concurrent DB write corruption is a data integrity risk, not an excellence goal. `lib/db_lock.py` using `fcntl.flock()` moves to T2.7.

3. **GovernanceRegistry visibility is the highest-leverage Tier 1 change.** It converts an invisible backend asset to a user-facing feature and validates the entire governance investment.

4. **The monolith split must be preceded by interface contract definition.** Domain controllers cannot be written before the domain boundaries are specified. T3.1 (RFC for monolith split) must produce a contract document, not just a file split plan.

5. **`lib/paths.py` should be extracted in Tier 1, not Tier 2.** It unblocks path chaos resolution and is the lowest-risk, highest-leverage structural change. Moves from T2.2 to T1.6.

6. **A `health-check` command is the system heartbeat.** Add as T2.6 in Tier 2. It feeds the dashboard, feeds CI, feeds the RUNBOOK, and feeds operators.

### Points of Productive Disagreement

| Topic | Positions | Resolution |
|---|---|---|
| Advisory locking timing | Kai/Sarah: Tier 2. Marcus: Tier 2 but only after DB manifest. | DB manifest in Tier 0 (T0.0); locking in Tier 2 (T2.7). |
| `lib/paths.py` timing | Marcus: Tier 1. Others: Tier 2. | Moves to Tier 1 (T1.6) as it unblocks T2 work. |
| `|| true` removal threshold | Marcus: fix first. Priya: fixed date regardless. | Baseline audit in T1.3a, fixed date in T1.1 (day 14 of Tier 1). |
| File size CI enforcement | OMEGA: 400 lines. Kai: + import depth. | Both enforced: 400-line limit + no cross-controller imports via `ruff` and `import-linter`. |
| `health-check` timing | Prime: as early as possible. Alex: T2 is fine if it feeds T1 dashboard. | T2.6 with a T1.4 stub that reads from DB directly, upgraded to use health-check in T2. |

### Final Synthesis Recommendations

The revised tier structure incorporates all panel input. The single most important meta-recommendation: **execute Tiers in strict order with explicit sign-off gates**. No Tier 1 work begins until Tier 0 is complete and verified. No Tier 2 work begins until CI gates are real (not `|| true`). This ordering is not bureaucracy — it ensures each tier builds on a verified foundation rather than accumulated assumptions.

---

## 6. Solution Architecture: Project Apex

### Guiding Principles

Derived from SOUL.md and L0-L4 constraints:

1. **L0-L4 layer authority is inviolable.** No implementation change may alter L0/L1 semantics. Changes to governance tooling (L2+) require constitutional review before execution.
2. **Data sovereignty per SQLite DB.** Each DB has exactly one write owner. No DAL code introduces cross-sovereignty joins. The DB sovereignty manifest is the contract.
3. **No silent failures.** Every `except` clause must log the exception with `exc_info=True`. Every CI gate must produce a real signal. Every governance run must be visible.
4. **Everything observable.** Health, coverage, governance status, DB integrity — all visible from `./brain dashboard`. The system communicates its own health.
5. **Rollback-first design.** For every change, the rollback procedure is defined before the change is executed. No irreversible changes in Tiers 0-2.

---

### Tier 0 — Immediate (0–48 hours): Security & Data Integrity

**Goal**: Eliminate critical security exposure and prevent data integrity hazards.

| Task | Action | Owner | Duration | Verification |
|---|---|---|---|---|
| **T0.0** | DB sovereignty manifest — document all 28+ DBs: owner, write path, retention, lock strategy | Architect | 4h | Manifest committed to `07-memory/` |
| **T0.1** | Fix `.gitignore`: add `*.db-shm`, `*.db-wal`, `*.db-journal`, `07-memory/11-backups/`, `*.db-backup` | Engineer | 1h | `git status` shows no WAL files |
| **T0.2** | Remove WAL/SHM files from git tracking: `git rm --cached *.db-shm *.db-wal` at root | Engineer | 1h | `git ls-files \| grep -E "\.db-(shm\|wal)"` returns empty |
| **T0.3** | WAL checkpoint all live DBs: `PRAGMA wal_checkpoint(FULL)` on each | Engineer | 2h | `PRAGMA wal_size` returns 0 for all DBs |
| **T0.4** | Pin runtime versions: create `.python-version` (`3.10`) and `.nvmrc` (`18`) | Engineer | 30m | Files committed; CI uses them |
| **T0.5** | Run `pip-audit` and `safety check`; patch all critical/high vulnerabilities | Security | 8h | `pip-audit` exits 0; no CRITICAL/HIGH entries |
| **T0.6** | Create `RUNBOOK-EMERGENCY.md`: WAL recovery, rollback procedure, escalation path | Ops | 3h | Document committed; reviewed by team |

```bash
# T0.1 — Minimal .gitignore additions (append to existing)
echo "
# SQLite operational files
*.db-shm
*.db-wal
*.db-journal

# DB backups — stored externally, not in git
07-memory/11-backups/
" >> .gitignore
```

---

### Tier 1 — Short-term (Week 1–2): Quality Gates & Environment

**Goal**: Make CI gates real; make key assets visible; standardize paths.

| Task | Action | Owner | Duration |
|---|---|---|---|
| **T1.1** | Baseline audit: run all CI checks, record actual failure counts | QA | 4h |
| **T1.2** | Fix or `xfail` all test failures (time-boxed to 3 days) | Engineer | 3d |
| **T1.3** | Remove `|| true` from pytest, mypy gates in CI (after T1.2) | Engineer | 2h |
| **T1.4** | Strengthen pre-commit hook: add `ruff check` and `governance_check --quick` | Engineer | 4h |
| **T1.5** | GovernanceRegistry dashboard entry (stub reading from HIVE_CORE.db directly) | Engineer | 4h |
| **T1.6** | Extract `lib/paths.py`: single ROOT_DIR source; grep-replace all 127 `sys.path.insert` | Engineer | 2d |

```python
# lib/paths.py — canonical path resolution
from pathlib import Path

ROOT_DIR = Path(__file__).parent.parent.resolve()
LAYER_DIRS = {i: ROOT_DIR / f"{i:02d}-{name}" for i, name in enumerate(
    ["origin","philosophy","heaven","vision","governance",
     "actors","context","memory","infrastructure","output","support"], 0)}
```

---

### Tier 2 — Medium-term (Week 3–6): Observability & Code Health

**Goal**: Eliminate silent failures; create system heartbeat; resolve technical debt.

| Task | Action | Owner | Duration |
|---|---|---|---|
| **T2.1** | Extract `lib/frontmatter.py` from `governance_check.py` and `governance_sync.py` | Engineer | 2d |
| **T2.2** | Bare `except` elimination (15+ → 0) using `ruff BLE001` enforcement | Engineer | 2d |
| **T2.3** | Silence elimination: replace 120+ swallowed errors with `logger.error(..., exc_info=True)` | Engineer | 3d |
| **T2.4** | Decide and resolve `cli.py`: revive (wire to dispatcher) or archive to `09-output/archived/` | PM | 1d |
| **T2.5** | `09-output/` governance scope decision — add to governance scan or define explicit exclusion | Architect | 1d |
| **T2.6** | Implement `./brain health-check` → JSON: security, coverage, governance, DB integrity | Engineer | 3d |
| **T2.7** | Implement `lib/db_lock.py` advisory locking; wrap all write paths | Engineer | 2d |
| **T2.8** | Standardize config loading: `lib/config.py` using one method (pyproject.toml or .env) | Engineer | 2d |

```python
# lib/db_lock.py — advisory locking for SQLite writes
import fcntl, contextlib
from pathlib import Path

@contextlib.contextmanager
def db_write_lock(db_path: Path):
    lock_file = db_path.with_suffix('.lock')
    with open(lock_file, 'w') as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(f, fcntl.LOCK_UN)
```

---

### Tier 3 — Long-term (Month 2–3): Architecture Refactoring

**Goal**: Eliminate the monolith; establish testable domain boundaries; cover scripts.

| Task | Action | Owner | Duration |
|---|---|---|---|
| **T3.1** | RFC: monolith domain contracts — define interface for each controller domain | Architect | 1w |
| **T3.2** | Extract `lib/db.py` — all SQLite connection, cursor, WAL logic | Engineer | 1w |
| **T3.3** | Split `sharedbrain-interface.py` into domain controllers (6 files, <400 lines each) | Engineer | 3w |
| **T3.4** | Test coverage sprint for `10-support/01-scripts/`: smoke tests for all 140 files | QA | 2w |
| **T3.5** | Begin type annotation bottom-up from `lib/` modules | Engineer | 2w |
| **T3.6** | CI enforcement: 400-line file limit + no cross-controller imports via `import-linter` | Engineer | 3d |

Domain controller target structure:
```
sharedbrain/
  controllers/
    cli.py          (<400 lines: CLI parsing and dispatch)
    governance.py   (<400 lines: governance runs, registry writes)
    resonance.py    (<400 lines: resonance engine interface)
    agents.py       (<400 lines: agent dispatch and lifecycle)
    output.py       (<400 lines: output formatting and archival)
  lib/
    paths.py        (ROOT_DIR, layer paths)
    db.py           (connection, cursor, WAL management)
    db_lock.py      (advisory locking)
    frontmatter.py  (frontmatter validation, shared)
    config.py       (config loading, single method)
```

---

### Tier 4 — Excellence (Month 3–6): Industrial-Grade Standards

**Goal**: Full type safety, 80%+ coverage, operational excellence, contributor onboarding.

| Task | Action | Owner | Duration |
|---|---|---|---|
| **T4.1** | Full type annotations on all scripts (mypy strict on `lib/`, lenient on scripts) | Engineer | 4w |
| **T4.2** | 80%+ test coverage — unit tests for `lib/`, integration for controllers, smoke for scripts | QA | 4w |
| **T4.3** | Full `RUNBOOK.md`: incident response, DB recovery SOP, rollback procedures, on-call guide | Ops | 1w |
| **T4.4** | `CODEOWNERS` + contributor documentation (`CONTRIBUTING.md` update) | PM | 3d |
| **T4.5** | mypy strict enforcement in CI (full, no `|| true`) | Engineer | 1w |
| **T4.6** | Concurrency stress test: parallel agent writes to same DB under load | QA | 3d |

---

## 7. Rollback Strategy

| Tier | What Can Go Wrong | Detection | Rollback | Recovery Time |
|---|---|---|---|---|
| **T0** | `git rm --cached` removes wrong files; WAL checkpoint corrupts live DB | `git status` anomaly; DB read error after checkpoint | `git reset HEAD~1`; restore DB from T0.0 manifest backup | <30 min |
| **T0** | Dependency update breaks import; pip-audit patch causes incompatibility | CI fails on import; test failures | `git revert` dependency commit; pin previous version | <1 hour |
| **T1** | Removing `|| true` causes CI red block | All PRs blocked | Re-add `|| true` on specific failing test class only; create issue per failure | <30 min |
| **T1** | `lib/paths.py` migration breaks import in unexpected script | Script crashes at startup | `git revert` lib/paths commit; restore original `sys.path.insert` in affected file | <2 hours |
| **T2** | Advisory locking causes deadlock in multi-agent scenario | Agents hang; timeout errors in logs | Remove `db_lock` wrapping from affected write path; revert `lib/db_lock.py` usage | <1 hour |
| **T2** | `lib/frontmatter.py` extraction changes validation behavior | Governance check reports different violations than before | Side-by-side comparison run; revert extraction; fix divergence | <4 hours |
| **T3** | Monolith split breaks `brain` CLI commands | `brain` commands return errors | Feature flag: `BRAIN_LEGACY_INTERFACE=1` routes to original monolith during transition | <30 min |
| **T3** | Import-linter CI check causes unexpected failures | CI red on valid code | Temporarily disable import-linter rule; add exception with tracked issue | <30 min |
| **T4** | mypy strict breaks on type stubs incompatibility | CI red on mypy step | Add `# type: ignore` with tracked issue; revert strict flag on specific module | <1 hour |

**Rollback Golden Rule**: Every Tier 0-2 change must be revertable with a single `git revert`. If a change cannot be expressed as a single reversible commit, split it further.

---

## 8. Process Management

### Ownership Matrix

| Tier | Lead | Reviewers | Escalation |
|---|---|---|---|
| T0 | Engineer + Ops | Architect | @Prime (immediate) |
| T1 | Engineer | QA, PM | Architect |
| T2 | Engineer | Architect, Ops | @Prime |
| T3 | Architect | Engineer, QA | @Prime |
| T4 | QA lead | Engineer, PM | @Prime |

### Checkpoints

- **T0 Gate**: `git ls-files | grep "\.db-"` returns empty. `pip-audit` exits 0. RUNBOOK-EMERGENCY.md exists.
- **T1 Gate**: `make ci` runs all checks without `|| true` and exits 0. GovernanceRegistry visible in dashboard.
- **T2 Gate**: `./brain health-check` returns valid JSON with all fields. Zero bare `except` in codebase (`ruff` clean).
- **T3 Gate**: `sharedbrain-interface.py` no longer exists (or is <50 lines adapter). All controllers <400 lines. Smoke tests pass for 140 scripts.
- **T4 Gate**: Coverage report shows ≥80%. mypy strict passes on `lib/`. RUNBOOK.md complete.

### Blocker Protocol

If any Tier task is blocked >48 hours:
1. Document the blocker with specific failure mode
2. Determine if blocker is a new unknown issue (create C/H/M entry in this RFC, update it)
3. Escalate to tier lead within 24 hours of blocker discovery
4. If blocker cannot be resolved in 5 days, the dependent task moves to the next tier and current tier gate is updated accordingly

---

## 9. Success Metrics (Industrial-Grade Criteria)

| Domain | Current | Target | Measurement |
|---|---|---|---|
| **Security** | 22 vulns (2 critical, 8 high) | 0 critical, 0 high | `pip-audit` exit code 0 on every CI run |
| **CI Integrity** | 5 gates with `\|\| true` | 0 `\|\| true` in CI | `grep -r "\|\| true" .github/` returns empty |
| **Test Coverage** | Unknown (fake green) | ≥80% overall | `pytest --cov` report, uploaded as CI artifact |
| **Script Coverage** | 0% (140 files, 0 tests) | 100% smoke test, 60% unit | `pytest tests/scripts/` exit 0 |
| **Type Safety** | 0 annotations on scripts | `lib/` fully annotated, strict mypy | `mypy lib/ --strict` exits 0 |
| **Bare Except** | 15+ | 0 | `ruff check --select BLE001` exits 0 |
| **Silent Errors** | 120+ swallowed | 0 | Code review + `grep -r "except.*pass"` empty |
| **Reproducibility** | 2 version mismatches | `.python-version` + `.nvmrc` present | Files exist in repo root; CI reads them |
| **Observability** | Governance invisible | All governance runs in dashboard | `./brain dashboard` shows governance section |
| **Architecture** | 1340-line monolith | No file >400 lines | `ruff` file-length check exits 0 |
| **Operations** | No runbook | RUNBOOK.md complete | File exists, reviewed, tested in drill |
| **DB Integrity** | WAL files in git | WAL files in `.gitignore` | `git ls-files \| grep "\.wal"` empty |
| **MTTR** | Unknown | <30 min for known incident types | Runbook drill within 60 days of T4 gate |

---

## 10. Risk Register

| # | Risk | Likelihood | Impact | Mitigation | Contingency |
|---|---|---|---|---|---|
| R1 | Vulnerability patch breaks core dependency | Medium | Critical | Run full test suite after each patch; patch in isolated branch | Pin previous version; open issue for manual update |
| R2 | WAL `git rm` causes working-directory DB loss | Low | Critical | Checkpoint all DBs before `git rm`; verify DB readable after | Restore from T0.0 manifest backup procedure |
| R3 | Removing `|| true` reveals 50+ test failures blocking CI for weeks | Medium | High | Baseline audit first; use `xfail` markers; set fixed date for removal | Re-add `|| true` on specific test class; create tracked debt item per failure |
| R4 | Monolith split breaks agent-facing `brain` commands | Medium | High | Feature flag `BRAIN_LEGACY_INTERFACE=1`; run shadow mode (both paths) | Route to monolith via flag; fix controller; disable flag |
| R5 | Advisory locking deadlock under parallel agent workload | Low | High | Use timeout: `fcntl.flock(f, fcntl.LOCK_EX \| fcntl.LOCK_NB)` with retry | Remove lock on affected path; serialize via process queue |
| R6 | `lib/frontmatter.py` extraction silently changes validation behavior | Medium | Medium | Side-by-side output comparison before/after on full document set | Revert extraction; document divergence as explicit delta |
| R7 | 80% coverage target requires 300+ new tests — timeline slips | High | Medium | Prioritize `lib/` unit tests first (highest value); smoke tests for scripts | Accept 60% coverage in Tier 3; schedule remaining for Tier 4+ |
| R8 | Contributor writes new monolith despite file-size CI check | Low | Medium | `ruff` enforces 400-line limit; CODEOWNERS requires review for `controllers/` | Revert commit; educate via CONTRIBUTING.md |
| R9 | `09-output/` governance exclusion reveals compliance violations on inclusion | Medium | Low | Audit `09-output/` in read-only mode before adding to governance scope | Exclude specific subdirectories with documented rationale |
| R10 | Python 3.14.3 local features committed that break CI on 3.10 | Medium | Medium | `.python-version=3.10` enforced locally via `pyenv`; ruff targets 3.10 | `git revert` offending commit; add 3.10 syntax check to pre-commit |

---

## 11. Alignment with SOUL.md & L0-L4 Architecture

### SOUL Axiom Compliance

| Axiom | Statement | How Project Apex Satisfies It |
|---|---|---|
| **S1** | `∀action ∈ System: compliesWith(action, SOUL)` | Removing `\|\| true` ensures CI truthfully reports system state; every action produces an honest signal |
| **S2** | `¬exists(action) s.t. bypasses(action, InSituGovernor)` | Strengthened pre-commit hook ensures governance check runs on every commit; no bypass path |
| **S3** | `evolves(System) ↔ maintains(System, EntropyReduction)` | Monolith split, path standardization, and test coverage are explicit entropy-reduction operations |

### Layer Compliance Map

| Layer | Authority | Changes in This RFC | Constraint |
|---|---|---|---|
| **L-2 (00-origin)** | Genesis declarations | None — this RFC does not touch origin layer | SEALED |
| **L-1 (01-philosophy)** | Meta-meta model | None — philosophical model unchanged | SEALED |
| **L0 (02-heaven)** | Universal meta-rules | DB sovereignty manifest documents L0 data laws; no rule changes | CONSTITUTIONAL REVIEW required for any modification |
| **L1 (03-vision)** | Strategy and roadmap | Project Apex roadmap aligns with stated vision; no vision change | READ ONLY |
| **L2 (04-governance)** | Standards and protocols | CI standards updated (remove `\|\| true`); `.gitignore` updated | GOVERNANCE REVIEW |
| **L3 (05-actors, 06-context)** | Actors and active context | `brain` CLI updated; GovernanceRegistry made visible | STANDARD REVIEW |
| **L4 (07-10)** | Memory, infra, output, support | All Tier 0-4 implementation work; most changes here | ENGINEER REVIEW |

### Heaven Laws Upheld

- **No action without accountability**: Every DB write will pass through `lib/db_lock.py` with a caller trace
- **Entropy reduction as evolution**: The monolith split is not cosmetic — it is constitutional compliance with S3
- **No invisible operations**: GovernanceRegistry visibility, health-check command, and dashboard integration fulfill the observability law
- **Sovereignty preservation**: DB sovereignty manifest ensures each DB retains its owner and access contract through all refactoring

---

## 12. Decision Log

| Decision | Alternatives Considered | Rationale | Decided By |
|---|---|---|---|
| Pin CI Python to 3.10 (not 3.14) | Pin to latest (3.14), or use matrix testing | 3.10 is the current CI version; stability over currency; upgrade path is a separate RFC | Architect + Ops |
| Use `fcntl.flock()` for advisory locking (not SQLite WAL mode alone) | WAL mode (already in use), SQLite `BEGIN EXCLUSIVE`, process queue | `flock()` works at OS level, covers all write paths including non-SQLite tools; zero code change to existing DB schema | Architect |
| Extract `lib/` before splitting the monolith | Split monolith first, then extract libs from pieces | Bottom-up extraction is safer: libs have no deps, can be fully tested before controllers use them | Engineer |
| Feature flag `BRAIN_LEGACY_INTERFACE` for monolith transition | Hard cutover, parallel processes, blue/green deploy | Feature flag is the simplest rollback mechanism for a CLI tool; no infrastructure required | Engineer + Ops |
| Move advisory locking from Tier 4 to Tier 2 | Keep in Tier 4 as excellence goal | Concurrent DB corruption is a data integrity risk (severity MEDIUM-HIGH), not an excellence aspiration | Ops + Architect (Round 2 synthesis) |
| DB sovereignty manifest in Tier 0 | In Tier 3 before DAL work | Manifest is documentation (4 hours); informs WAL recovery and locking work that both happen earlier | Architect (Round 2 synthesis) |
| 400-line file limit enforced by CI | Style guide only, no enforcement | OMEGA's point: without structural enforcement, the next monolith emerges in 18 months; human discipline is not a system property | OMEGA + Ops (Round 2 synthesis) |
| `health-check` JSON command in Tier 2 | Tier 1 (too early) or Tier 4 (too late) | Tier 2 is the right time: path and frontmatter libs exist, DB layer is stabilized; output feeds Tier 1 dashboard stub upgrade | PM + Prime (Round 3 synthesis) |

---

*RFC-APEX-001 v1.0.0 — Authored under PAI-RFC-GATE, Layer L0, Authority: 02-heaven/05-fabrication/architecture.md*
*Next review: Tier 0 gate completion (48 hours from activation). Full review: Tier 1 gate completion (14 days).*
