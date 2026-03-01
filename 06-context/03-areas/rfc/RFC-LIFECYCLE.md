---
Type: Protocol
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Created: 2026-02-23
Updated: 2026-02-23
Layer: L2
Maturity: 100
Authority: 04-governance/INDEX.md
---

# V5.0 RFC Lifecycle & PDD Workflow

The Proposal-Driven Development (PDD) loop is the core engine for evolving the SharedBrain V5.0 Beehive Sovereignty Blueprint. All significant architectural changes must go through this 5-step lifecycle.

## The 5-Step PDD Loop

### 1. Draft (起草)
- **Actor**: Any Agent or User
- **Action**: Create a new RFC draft in `04-governance/01-rfc/drafts/` using the `RFC-TEMPLATE.md`.
- **Requirement**: Must clearly map to the V5.0 Blueprint (Phase 1, 2, or 3) and define Ecological Health Metrics.

### 2. Review (评审)
- **Actor**: The Hive Council (Oracle, Metis, Momus) or `@Prime`
- **Action**: Review the draft for architectural alignment, security risks, and feasibility.
- **Outcome**: Approved (move to `04-governance/01-rfc/approved/`), Rejected, or Needs Revision.

### 3. Execute (执行)
- **Actor**: Sisyphus (Worker)
- **Action**: Implement the approved RFC.
- **Requirement**: Follow the step-by-step implementation plan. Create a `.sisyphus/plans/` execution plan if the RFC is complex.

### 4. Verify (验证)
- **Actor**: Momus (Reviewer) or Sisyphus
- **Action**: Run tests and validate against the Acceptance Criteria defined in the RFC.
- **Requirement**: Must prove positive or neutral impact on the three Ecological Health Metrics (Sovereignty Integrity, Metabolic Activity, Cognitive Resonance Rate).

### 5. Feedback (反馈)
- **Actor**: Sisyphus / The Hive Council
- **Action**: 
  - If successful: Update RFC status to `Implemented` and move to `04-governance/01-rfc/implemented/`.
  - If failed: Trigger Rollback Strategy.
  - Generate a learning report in `07-memory/06-learnings/` detailing what worked, what failed, and how the system evolved.

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
