---
Type: Documentation
Status: DRAFT
Version: 1.0
Created: 2026-02-20
Layer: L3
Owner: TBD
Authority: 06-context/INDEX.md
---


# Epoch Beta RFC Classification Guide

**Generated**: 2026-02-19  
**Total RFCs**: 113  
**Purpose**: Classify 50+ active RFCs into DO/DEFER/DROP categories for Epoch Beta execution

---

## Executive Summary

| Status | Count | % | Action |
|--------|-------|---|--------|
| **IMPLEMENTED** | 50 | 44.2% | ✓ DONE - Archive/Reference |
| **APPROVED** | 2 | 1.8% | ✓ Ready for DO |
| **REVIEW** | 18 | 15.9% | ⚠ Needs decision |
| **DRAFT** | 29 | 25.7% | ⚠ Needs decision |
| **ACTIVE** | 10 | 8.8% | ⚠ In progress |
| **Other** | 4 | 3.5% | ⚠ Special handling |
| **TOTAL** | **113** | **100%** | |

---

## Classification Framework

### DO (Execute in Epoch Beta)
- **APPROVED** RFCs: Ready to implement
- **REVIEW** RFCs: High-priority, near-complete
- **ACTIVE** RFCs: Already in progress, continue
- **IMPLEMENTED** RFCs: Already done, reference only

**Criteria**:
- Aligned with Epoch Beta mission
- Clear implementation path
- Unblocked dependencies
- Resource availability

### DEFER (Post-Epoch Beta)
- **DRAFT** RFCs: Incomplete, needs refinement
- **REVIEW** RFCs: Low-priority, can wait
- **Blocked** RFCs: Waiting for dependencies

**Criteria**:
- Valuable but not critical
- Blocked by other work
- Needs more research/design
- Can be revisited later

### DROP (Archive/Obsolete)
- Superseded by newer RFCs
- No longer aligned with vision
- Duplicate efforts
- Technical debt

**Criteria**:
- Explicitly obsolete
- Replaced by better approach
- No stakeholder interest
- Maintenance burden

---

## Key RFCs by Category

### APPROVED (Ready to DO)
1. **RFC_Pack_Phase2_Results/review-request.md** - Phase 3 实施计划
2. **rfc-role-governance-system-20260217.md** - Role Governance System

### HIGH-PRIORITY REVIEW (Recommend DO)
1. **rfc-comprehensive-audit-system-20260217.md** - Comprehensive Audit System
2. **rfc-audit-framework-20260216.md** - Audit Framework Proposal
3. **rfc-self-check-hardening-package-20260217.md** - Self-Check Hardening Package
4. **rfc-self-check-hardening-p1-p2-20260217.md** - Self-Check Hardening P1/P2
5. **rfc-residual-hygiene-and-legacy-links-remediation-20260217.md** - Residual Hygiene & Legacy Links

### ACTIVE (Continue)
- **reviews/rfc-009-aiworker-review-20260217.md** - AIWorker Role Review
- **reviews/rfc-technical-debt-governance-multi-role-review-20260217.md** - Technical Debt Governance
- **reviews/comprehensive-audit-system-review-20260217.md** - Comprehensive Audit System Review
- **reviews/self-check-hardening/** (6 files) - Self-Check Hardening Reviews

### DRAFT (Recommend DEFER)
1. **proposals/rfc--auto-refactor-matrix--*.md** (3 versions) - Auto-Refactor Matrix
2. **proposals/rfc-linear-rag-integration-20260218.md** - LinearRAG Integration
3. **rfc-agent-protocol-v1-20260216.md** - Agent Communication Protocol
4. **rfc-agentic-workflow-enhancement-v1-20260216.md** - Agentic Workflow Enhancement
5. **rfc-capability-system-v1-20260216.md** - Agent Dynamic Capability System
6. **rfc-grand-unification-protocol-20260216.md** - Grand Unification Protocol
7. **rfc-neural-link-prototype-20260216.md** - Neural Link Prototype
8. **rfc-skillforge-marketplace-v1-20260216.md** - SkillForge Marketplace

### IMPLEMENTED (Archive/Reference)
- **50 RFCs** across packs and reviews
- Key implementations:
  - RFC Pack Genesis v2 (6 modules)
  - RFC Pack SIGMA v0.4 (complete)
  - RFC Pack Phase2 Results
  - RFC Pack Droid Protocols
  - Core governance RFCs

---

## Detailed RFC Inventory

See **RFC_INVENTORY_EPOCH_BETA.csv** for complete list with:
- Filename
- Relative Path
- Title
- Current Status
- Last Modified Date
- Classification (to be filled)
- Priority (to be filled)
- Notes (to be filled)

---

## Next Steps

1. **Review** this classification guide
2. **Open** RFC_INVENTORY_EPOCH_BETA.csv in spreadsheet editor
3. **Fill** Classification column: DO / DEFER / DROP
4. **Add** Priority: P0 (critical) / P1 (high) / P2 (medium) / P3 (low)
5. **Document** reasoning in Notes column
6. **Validate** with stakeholders
7. **Execute** DO items in priority order

---

## Quick Reference: Status Definitions

| Status | Meaning | Action |
|--------|---------|--------|
| IMPLEMENTED | Completed, in production | Reference/Archive |
| APPROVED | Reviewed, ready to execute | DO |
| REVIEW | Under review, near completion | DO or DEFER |
| DRAFT | Early stage, incomplete | DEFER or DROP |
| ACTIVE | Currently being worked on | Continue (DO) |
| CONSOLIDATED MULTI-ROLE REVIEW | Multi-stakeholder review complete | DO |
| REQUIRED VALIDATION | Blocking other work | DO (urgent) |
| REQUIRED FOR RFC-013 APPROVAL | Dependency for RFC-013 | DO (urgent) |

---

## Contact & Questions

For classification decisions, refer to:
- **SOUL.md** - System values & principles
- **AGENTS.md** - System architecture & roles
- **global-todo.md** - Current priorities
- **Epoch Beta Whitepaper** - Mission & objectives

