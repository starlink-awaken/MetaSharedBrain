---
Type: Capability
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Created: 2026-02-20
Layer: L3
Authority: 06-context/INDEX.md
---

# Capability: Operations Pillar (Immune System & CI/CD)

## 1. Overview
The Operations Pillar provides autonomous observability, self-healing, and closed-loop evolution for SharedBrain. It moves the system from static monitoring to an active "Digital Immune System".

## 2. Core Abilities
| Ability | Layer | Implementation | Description |
|---------|-------|----------------|-------------|
| **Causality Tracing** | L4 | event_log.py | DNA-level tracing using lineage_hash and intent_id. |
| **Danger Sensing** | L4 | health_manager.py | Real-time "Pain" signals for resource and rule violations. |
| **Anomaly Triage** | L2 | t_helper.py | Automated root cause analysis via event lineage. |
| **Autonomous Healing** | L3 | b_cell.py | Patch generation and 7-stage PLC execution. |
| **Integrity Auditing** | L2 | proxy_trap.py | Mandatory physical audit of all IO bound to intent. |

## 3. Integration Points
- **Upstream**: L1 Vision (defines coherence baseline).
- **Downstream**: L4 Memory (persists lineage data).
- **Cross-Layer**: L2 Governance (intercepts actions via ProxyTrap).

## 4. Health Metrics
- **System Coherence**: Alignment between L4 state and L2 rules.
- **Immune Latency**: Time from Anomaly Detection to Patch Proposal.
- **Audit Coverage**: % of IO operations with valid intent_id.
