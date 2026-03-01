---
Type: Template
Status: ACTIVE
Version: 2.0.0
Owner: '@Prime'
Created: 2026-02-23
Updated: 2026-02-27
Layer: L2
Maturity: 100
Authority: 04-governance/INDEX.md
---

# RFC-XXX: [Proposal Title]

## 1. Meta (Frontmatter Reference)

The YAML frontmatter for every RFC should follow this schema:

```yaml
---
# ── CORE (required) ──────────────────────────────────────────────
ID: RFC-XXX
Type: RFC
Status: DRAFT          # DRAFT | REVIEW | ACTIVE | EXECUTING | DONE | SEALED | CANCELLED
Title: "Title of proposal"
Owner: '@Prime'
Layer: L3
Authority: 04-governance/INDEX.md
Created: 'YYYY-MM-DD'
Updated: 'YYYY-MM-DD'

# ── STRATEGY (optional) ──────────────────────────────────────────
Strategy: Evolution    # Cognition | Interaction | Evolution | Sovereignty | Cross-cutting

# ── RELATIONSHIPS (optional) ────────────────────────────────────
Depends-On:            # blocks this RFC from ACTIVE until listed are DONE
  - RFC-XXX
Blocks:                # RFCs unblocked when this is DONE
  - RFC-YYY
Pack: null             # RFC Pack group name (e.g. SIGMA-v04)

# ── ECONOMY (auto-set by ./brain rfc complete) ──────────────────
Cost-ECU: 0

# ── LIFECYCLE TIMESTAMPS (auto-set) ────────────────────────────
Promoted-At: null
Completed-At: null
---
```

## 2. Content

- **RFC ID**: RFC-XXX
- **Title**: [Short, descriptive title]
- **Author**: [Your Name/Agent ID]
- **Status**: DRAFT → REVIEW → ACTIVE → EXECUTING → DONE
- **Target Layer**: L0 | L1 | L2 | L3 | L4
- **Target Realm**: God | System | User

## 2. Context & Motivation
*Why are we doing this? What problem does it solve in the context of the V5.0 Beehive Sovereignty Blueprint?*
- **Current State**: ...
- **Problem**: ...
- **Proposed Solution**: ...

## 3. Architecture & Design
*How does this fit into the Ten-Pillar Matrix? What are the core mechanisms?*
- **Mechanism Design**: ...
- **Data Flow / Communication**: ...
- **Security / Sovereignty Impact**: ...

## 4. Implementation Plan
*Step-by-step execution guide for Sisyphus/Workers.*
- [ ] Step 1: ...
- [ ] Step 2: ...
- [ ] Step 3: ...

## 5. Verification & Metrics
*How do we know it works? Tie back to Ecological Health Metrics.*
- **Acceptance Criteria**: ...
- **Metrics Impact**: (e.g., Sovereignty Integrity, Metabolic Activity, Cognitive Resonance Rate)

## 6. Rollback Strategy
*Graceful degradation plan if this fails.*
- **Trigger Condition**: ...
- **Rollback Steps**: ...