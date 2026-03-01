---
Type: Documentation
Status: DRAFT
Version: 1.0
Created: 2026-02-20
Layer: L3
Owner: TBD
Authority: 05-actors/INDEX.md
---


# Manifest: Digital Avatar (Prime)

---
ID: actor--avatar-prime
Type: Avatar
Hierarchy: L1 (Directly under Mother)
Status: DRAFT
Owner: '@Worker-Antigravity'
---

## 1. Role Definition
The Digital Avatar (Prime) is the primary digital proxy for the user. It holds the user's authority, preferences, and cross-domain decision-making logic.

## 2. Capabilities
- **Proxy Decisioning**: Makes decisions on behalf of the user in automated workflows.
- **Domain Mastery**: Commands specialized Domain-Cortexes (Health, AI, Family).
- **Authority**: Can override Hive Steward's scheduling for high-priority personal tasks.

## 3. Memory & Context
- **Private Memory**: `07-memory/04-sqlite/avatar-prime-private.db`
- **Domain Access**: Read/Write access to all `domain-*.db` instances.
- **Shared Memory**: `07-memory/04-sqlite/shared-brain-core.db`

## 4. Governance
- Operates as the highest-level sub-agent.
- Must maintain alignment with the Mother's core evolution logic.
