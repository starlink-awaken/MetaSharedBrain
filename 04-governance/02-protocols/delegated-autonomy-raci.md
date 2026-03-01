---
Type: Protocol
Status: DRAFT
Version: "0.1"
Owner: "@Worker-Antigravity"
Authority: 04-governance/02-protocols/INDEX.md
Created: "2026-02-21"
Updated: "2026-02-21"
Layer: L2
---

## 0. Formal Summary

```
DelegatedAutonomyRACI ≝ {
  extends: DAP + FinOps + Sprint + Phase3,
  invariant: approver != budget_owner != executor,
  proposal_classes: Standard | Elevated | Strategic | Emergency,
  timeout_escalation: enabled
}
```

# Delegated Autonomy RACI Protocol

## 1. Purpose and Scope

This protocol defines responsibility matrix, approval workflow, and delegation authority for the SharedBrain Autonomous Digital Enterprise. It extends the role authority defined in `04-governance/02-protocols/decision-authorization-protocol.md` and does not replace DAP decision-chain semantics.

Normative context:
- DAP authority levels and escalation baseline: `04-governance/02-protocols/decision-authorization-protocol.md`
- Financial governance and budget discipline: `04-governance/02-protocols/finops-protocol.md`
- Phase 3 operating model and fail-closed governance: `03-vision/02-strategy/phase3-symbiosis-blueprint.md`
- Sprint execution flow and delivery rhythm: `04-governance/02-protocols/sprint-protocol.md`

## 2. Role Mapping (DAP-Aligned)

| Delegated Autonomy Role | DAP/Actor Mapping | Governance Meaning |
| --- | --- | --- |
| Prime | `@Prime` | Treasury + Board + Final Authority |
| Executive | `@Board` + `@GM` | Budget owner set, strategic direction, governance enforcement |
| Squad Lead | `@Keeper` + `@Architect` | Operational control, team management, spending authority |
| Worker | `@Builder` + `@Worker` | Task execution and delivery |

## 3. Separation of Duties Invariant

Mandatory invariant for all governed decisions:

`approver != budget_owner != executor`

Enforcement rules:
1. Any request that maps two or more of {Approver, Budget Owner, Executor} to one identity is invalid and must fail-closed.
2. System validation runs at submission and before final decision write.
3. Violations auto-escalate to Prime as governance breach.

## 4. Proposal Classification (Concrete Thresholds)

| Proposal Type | Classification Rule | Routing Rule |
| --- | --- | --- |
| Standard Proposal | `ECU budget <= 50` AND `Risk Level = Low` | Auto-approved by Executive |
| Elevated Proposal | `ECU budget 51-200` OR `Risk Level = Medium` | Executive + Squad Lead review |
| Strategic Proposal | `ECU budget > 200` OR `Risk Level = High` | Prime approval required |
| Emergency Proposal | `Risk Level = Critical` (any ECU) | Prime immediate review, bypass normal flow |

Tie-break precedence:
1. Emergency (Critical risk) overrides all other classes.
2. Strategic overrides Elevated and Standard.
3. Elevated overrides Standard.

## 5. Delegation Limits (No Escalation Ceiling)

| Role | Max ECU Authority Without Escalation | Notes |
| --- | --- | --- |
| Prime | Unlimited | Final authority; emergency god mode |
| Executive | 200 | Above 200 ECU requires Prime approval |
| Squad Lead | 50 | Can authorize operational spend up to Standard ceiling |
| Worker | 0 | No standalone budget approval authority |

## 6. RACI Matrix (Core Activities)

Legend: R = Responsible, A = Accountable, C = Consulted, I = Informed.

| Activity | Prime | Executive | Squad Lead | Worker |
| --- | --- | --- | --- | --- |
| Strategic OKR Setting | A | R | C | I |
| Sprint Planning | I | A | R | C |
| Task Assignment | I | C | A | R |
| Standard Proposal Approval (`<=50`, Low) | I | A/R (auto-approve) | C | I |
| Elevated Proposal Approval (`51-200` or Medium) | I | A/R | R/C | I |
| Strategic Proposal Approval (`>200` or High) | A | R | C | I |
| Emergency Proposal Approval (Critical) | A/R | C | I | I |
| ECU Budget Allocation (Treasury) | A | R | C | I |
| ECU Spending Execution | I | C | A | R |
| Performance Review | I | A | R | I |
| Emergency Escalation | A | R/C | C | I |

## 7. Approval Workflows (Submission to Notification)

Universal pipeline:
`Submission -> Classification -> Routing -> Review -> Decision -> Notification`

### 7.1 Standard Proposal Workflow
1. Submission by Worker or Squad Lead with ECU and risk declaration.
2. Classification engine validates `ECU <= 50` and `Risk = Low`.
3. Routing to Executive auto-approval lane.
4. Review is policy check only (schema/invariant checks).
5. Decision auto-approved by Executive authority.
6. Notification to requester, Squad Lead, and audit log.

Timeout: 24h. If unresolved at 24h, auto-escalate to Elevated path and notify Executive + Prime.

### 7.2 Elevated Proposal Workflow
1. Submission with business rationale and mitigation notes.
2. Classification marks Elevated when `ECU 51-200` or `Risk = Medium`.
3. Routing to dual review: Executive + Squad Lead.
4. Review requires both opinions logged; unresolved conflicts escalate.
5. Decision by Executive (accountable) with Squad Lead co-sign evidence.
6. Notification to requester, affected squad, and audit log.

Timeout: 48h. If unresolved at 48h, auto-escalate to Strategic path (Prime review).

### 7.3 Strategic Proposal Workflow
1. Submission with strategic impact, dependency map, and rollback plan.
2. Classification marks Strategic when `ECU > 200` or `Risk = High`.
3. Routing to Prime decision queue; Executive provides recommendation.
4. Review includes constitutional fit and FinOps impact.
5. Decision by Prime (approve/reject/revise).
6. Notification to all accountable roles and governance bulletin.

Timeout: 72h. If unresolved at 72h, trigger emergency arbitration session led by Prime.

### 7.4 Emergency Proposal Workflow
1. Submission or detection of `Risk = Critical` event.
2. Classification immediately marks Emergency regardless of ECU.
3. Routing bypasses normal queues to Prime immediate review.
4. Review is condensed to safety, continuity, and blast-radius checks.
5. Decision by Prime with temporary override powers when required.
6. Notification immediate to Executive, Squad Lead, incident log, and bulletin.

Timeout: no waiting window. Immediate action required; post-decision retrospective required within 24h.

## 8. Invariant Validation Table (Proof of Separation)

| Decision Type | Approver | Budget Owner | Executor | Check Result |
| --- | --- | --- | --- | --- |
| Standard Proposal (`<=50`, Low) | Executive | Squad Lead | Worker | Pass (`Executive != Squad Lead != Worker`) |
| Elevated Proposal (`51-200` or Medium) | Executive-Approver-A | Executive-BudgetOwner-B | Worker/Squad Lead delegate | Pass (`A != B` and validator rejects overlap) |
| Strategic Proposal (`>200` or High) | Prime | Executive | Squad Lead/Worker | Pass (`Prime != Executive != Squad Lead/Worker`) |
| Emergency Proposal (Critical) | Prime | Executive | Squad Lead/Worker | Pass (`Prime != Executive != Squad Lead/Worker`) |
| ECU Budget Allocation | Prime | Executive | Squad Lead | Pass (`Prime != Executive != Squad Lead`) |
| ECU Spending Execution | Squad Lead | Executive | Worker | Pass (`Squad Lead != Executive != Worker`) |

Hard validation controls:
- If `approver == budget_owner`, reject request with code `SoD-001`.
- If `budget_owner == executor`, reject request with code `SoD-002`.
- If `approver == executor`, reject request with code `SoD-003`.

## 9. Escalation Paths and Triggers

| Trigger | Escalation Path | SLA |
| --- | --- | --- |
| Standard timeout (`>24h`) | Executive lane -> Elevated review lane | Immediate on timeout |
| Elevated timeout (`>48h`) | Executive/Squad Lead -> Prime strategic lane | Immediate on timeout |
| Strategic timeout (`>72h`) | Prime queue -> emergency arbitration | Immediate on timeout |
| Disagreement deadlock | Current approver set -> next authority level (DAP rule) | <= 4h from deadlock detection |
| Cross-layer conflict | Route to highest common authority per DAP | <= 8h |
| Critical risk/emergency | Direct Prime god mode | Immediate |

## 10. Audit Trail Requirements

Each decision must log at minimum:
1. `decision_id`, `proposal_type`, `timestamp`, `requestor`, `intent_id`.
2. `ecu_amount`, `risk_level`, `classification_result`, `routing_path`.
3. `approver`, `budget_owner`, `executor`, and SoD validation result.
4. Review evidence links (FinOps impact, constitutional checks, mitigations).
5. Decision outcome (`approved/rejected/revise`), rationale, and rollback requirement.
6. Notification receipts and escalation events.

Storage and retention:
- Primary log sink: governance bulletin + event log chain.
- Retention baseline: 90 days hot + archive persistence per governance retention policy.

## 11. Compatibility Notes (Extension, Not Duplication)

1. DAP remains source of truth for role authority levels and decision chain.
2. This protocol adds RACI, ECU thresholds, and SoD enforcement details for delegated autonomy operations.
3. In case of conflict, stricter control applies (`fail_closed_on_missing_evidence` and SoD invariant first).

## 12. Version History

| Version | Date | Author | Change |
| --- | --- | --- | --- |
| v0.1 | 2026-02-21 | @Worker-Antigravity | Initial draft: delegated autonomy RACI, proposal classes, SoD invariant, escalation and audit requirements |

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
