---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Codex'
Authority: 06-context/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L3
Constraint: REQUIRED
---

## 0. 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。



# Project Genesis: Phase 2 Execution Plan (Autopoiesis)

## 1. Vision
**From MVP to Life.**
Phase 2 has successfully initialized the core organs (Pulse, Immune, Evolution). The goal of this execution plan is to mature these components from "Scripts" to "Daemons" and from "Templates" to "Intelligence".

**Theme**: **Unattended Autonomy** (无人值守的自主性).

## 2. Roadmap (Sprints)

### Sprint 2.1: The Heartbeat (Daemonization & Stability)
> **Goal**: Ensure the system runs 24/7 without human intervention.
- [ ] **D-4**: Daemonize `Cronos` (Launchd for macOS / Systemd for Linux).
- [ ] **D-5**: Implement `LogRotation` and `HealthMonitor` for the daemon itself.
- [ ] **D-6**: Hardening `Reflex` (Error isolation, so one crashing bot doesn't kill the bus).

### Sprint 2.2: The Immune System (Full Coverage)
> **Goal**: Expand the "Antibody" to cover all governance standards.
- [ ] **E-3**: Implement `LintFixer` (Enforce `DocumentStandard.md`, fix frontmatter).
- [ ] **E-4**: Implement `StructureGuard` (Enforce 10-Pillar directory structure).
- [ ] **E-5**: Implement `QuarantineProtocol` (Move unfixable files to `09-output/02-archive/quarantine`).

### Sprint 2.3: The Evolution (Cognitive Growth)
> **Goal**: Enable `SkillForge` to write actual code, not just templates.
- [ ] **F-3**: Connect `SkillForge` to `Genesis Cortex` (LLM) for code generation.
- [ ] **F-4**: Implement `SkillSandbox` (Automated testing of generated skills).
- [ ] **F-5**: Implement `SkillRegistry` (Auto-registration of verified skills).

### Sprint 2.4: The Memory (Memex)
> **Goal**: Upgrade the system's memory from flat files to a semantic graph.
- [ ] **M-1**: Implement `Memex` Indexer (Graph link builder).
- [ ] **M-2**: Implement `ContextWindow` (Smart context loading for Agents).

## 3. Success Metrics
1.  **Uptime**: Cronos runs for >24 hours without crash.
2.  **Self-Repair**: >90% of broken links and lint errors fixed automatically within 1 hour.
3.  **Evolution**: System generates at least 1 usable Skill without human coding.

## 4. Resource Allocation
- **Commander**: @Worker-Antigravity (Orchestration)
- **Kernel**: @Worker-OpenCode (Daemonization, Infrastructure)
- **Mind**: @Worker-Claude (SkillForge Logic, Memex)

## 5. Risk Management
- **Risk**: Infinite Loops (Auto-fixer triggers file change -> triggers auto-fixer).
- **Mitigation**: Implement `EventDeduplication` and `Cooldown` in Reflex.
