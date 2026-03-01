---
Type: Governance
Status: ACTIVE
Version: 1.0
Owner: '@Prime'
Created: 2026-02-19
Layer: L2
Constraint: REQUIRED
Authority: 04-governance/INDEX.md
---

# 📖 Operator Manual — How to Execute Governance Tasks

## 0. Formal Summary

```
OperatorManual : SOP
内涵  ≝ {RFC Review, Documentation, Announcements, Feedback}
外延  ≝ {task | task ∈ Governance ∧ task.actor ∈ {Board, Admin}}
规则  ≝
    (OM1) operates(Task) ↔ documented(Task, this-manual)
    (OM2) maintains(System) ↔ follows(Manual-procedures)
    (OM3) transparency(Governance) ↔ logs(All-decisions)
前置  ⊣ {SOUL.md § 2.1, § 4.2}
状态  🟢 EPOCH ALPHA
```

---

## 1. RFC 审议流程 (RFC Review Process)

### 1.1 RFC Lifecycle Overview

```
DRAFT (Created by AGENT)
  ↓ [AGENT submits for review]
REVIEW (BOARD examines)
  ↓ [BOARD provides feedback]
FEEDBACK (AGENT updates)
  ↓ [Iterate or approve]
APPROVED (BOARD votes Yes)
  ↓ [Implementation begins]
ACTIVE (In-progress implementation)
  ↓ [Verify completion]
COMPLETED (Merged, verified)
  ↓ [Archive]
ARCHIVED (Historical reference)
```

### 1.2 RFC Review Procedure (For BOARD Members)

#### Step 1: Receive Notification

```bash
# System notifies you of new RFC
# Check notification: ./brain audit-log --filter RFC

# List all pending RFCs
./brain 提问 "有哪些 RFC 等待审议？"
```

#### Step 2: Understand RFC Content

```bash
# Read RFC file
cat 06-context/30-areas/rfc/review/RFC-20260219-001.md

# Key sections to review:
# 1. Title & Summary (1 paragraph max)
# 2. Problem Statement (Why is this needed?)
# 3. Proposed Solution (What's the solution?)
# 4. Impact Analysis (Who's affected? How?)
# 5. Resource Estimate (Time, effort, cost)
# 6. Success Criteria (How to verify completion?)
```

#### Step 3: Evaluate Criteria

Review against **Governance Validation Framework**:

```
☐ Constitutional Alignment
  • Does this RFC align with SOUL.md axioms?
  • Does it maintain entropy reduction?
  • Any conflicts with existing constraints?

☐ Feasibility
  • Can this be completed in estimated time?
  • Are required resources available?
  • Any blockers?

☐ Impact Assessment
  • Who benefits?
  • Who's inconvenienced?
  • Reversible?

☐ Implementation Plan
  • Is timeline realistic?
  • Are success criteria measurable?
  • Is rollback plan defined?

☐ Documentation Quality
  • Is RFC clearly written?
  • All required sections present?
  • Properly linked to other RFCs?
```

#### Step 4: Provide Feedback

```bash
# Add inline comments to RFC
./brain comment-on-rfc --rfc-id RFC-20260219-001 \
  --line 23 --comment "This approach might have side effect X. Consider Y."

# Or provide summary feedback
./brain review-rfc --rfc-id RFC-20260219-001 \
  --decision "REQUEST_CHANGES" \
  --summary "Good proposal, but needs to address concern about scalability"

# Or approve
./brain review-rfc --rfc-id RFC-20260219-001 \
  --decision "APPROVE" \
  --summary "Excellent RFC, minimal risk, clear implementation path"
```

#### Step 5: Vote

```bash
# When RFC is ready for final approval, vote
./brain vote-on-rfc --rfc-id RFC-20260219-001 --decision APPROVE

# Voting options:
# - APPROVE: Yes, implement this
# - REQUEST_CHANGES: Need modifications first
# - REJECT: This is not the right approach
# - ABSTAIN: No strong opinion
```

#### Step 6: Archive Decision

```bash
# System automatically logs vote
# Check vote log
./brain 提问 "RFC-001 的投票结果是什么？"

# If APPROVED, implementation starts
# If REQUEST_CHANGES, proposer updates and re-submits
# If REJECTED, RFC closed (can be revived with new proposal)
```

### 1.3 RFC Creation (For AGENT)

```bash
# 1. Create RFC file from template
./brain create-rfc --title "Implement feature X"

# 2. Edit the file
# 06-context/30-areas/rfc/draft/RFC-20260219-001.md
# (Fill in all required sections)

# 3. Self-check against framework
./brain check-rfc --rfc-id RFC-20260219-001

# 4. Submit for review
./brain submit-rfc --rfc-id RFC-20260219-001

# 5. Monitor review process
./brain 提问 "RFC-001 的审议进度是什么？"

# 6. Address feedback
# (Update RFC based on comments)

# 7. Re-submit if changes made
./brain resubmit-rfc --rfc-id RFC-20260219-001 \
  --change-summary "Addressed scalability concerns; added fallback mechanism"
```

---

## 2. 文档创建与维护 (Documentation Creation & Maintenance)

### 2.1 Documentation Standards

All documentation must follow:

```
Style:
  • Clear, concise language
  • Active voice preferred
  • Examples provided
  • Links to related docs

Structure:
  • YAML frontmatter (metadata)
  • Formal summary (optional but recommended)
  • Table of contents (for long docs)
  • Numbered sections (for procedures)
  • Appendix A/B/C (for supplementary info)

Approval:
  • New documentation requires RFC or ADMIN approval
  • Updates to core docs (SOUL.md, AGENTS.md) require RFC
  • Minor updates (typos, examples) can be direct ADMIN

Maintenance:
  • Review cycle: every 90 days
  • Mark outdated docs with [DEPRECATED] banner
  • Archive old versions to 99-backup/
```

### 2.2 Creating New Documentation

```bash
# 1. Determine pillar and layer
# Consult AGENTS.md pillar map

# 2. Use documentation template
./brain create-doc --template governance --title "Your Title"

# 3. Edit the file
vim 04-governance/03-standards/your-document.md

# 4. Add YAML frontmatter
---
Type: Governance
Status: ACTIVE
Version: 1.0
Owner: '@Prime'
Created: 2026-02-19
---

# 5. Link from parent documents
# Update AGENTS.md or other index files

# 6. Add to navigation (if applicable)
# Update README.md or pillar index

# 7. Get approval (if governance doc)
./brain submit-doc-for-approval --doc-path "04-governance/..."

# 8. Publish
./brain publish-doc --doc-path "04-governance/..." --effective-date 2026-02-19
```

### 2.3 Maintaining Existing Documentation

```bash
# 1. Identify what needs updating
./brain audit-docs --check-links --check-references

# 2. Update the file
vim 04-governance/03-standards/document.md

# 3. For major changes, require approval
./brain submit-doc-update --doc-path "..." --change-description "..."

# 4. For minor updates (typos), just commit
git add 04-governance/03-standards/document.md
git commit -m "docs: fix typo in governance standards"

# 5. Archive old versions (if necessary)
cp 04-governance/03-standards/old-doc.md 99-backup/old-doc-v1.0.md
```

### 2.4 Documentation Review Checklist

When reviewing new documentation:

```
☐ Content Quality
  • Is it accurate and complete?
  • Does it have examples?
  • Are all claims verifiable?

☐ Organization
  • Is structure logical?
  • Can readers find what they need?
  • Are links working?

☐ Style
  • Language clear and concise?
  • Consistent with other docs?
  • Proper formatting?

☐ Metadata
  • YAML frontmatter complete?
  • Type/Status/Owner/Version correct?
  • Created date appropriate?

☐ Navigation
  • Linked from relevant index?
  • Appears in AGENTS.md?
  • Related docs linked?
```

---

## 3. 公告发布协议 (Announcement Protocol)

### 3.1 Types of Announcements

| Type | Audience | Authority | Example |
| :--- | :--- | :--- | :--- |
| **INFO** | Everyone | AGENT+ | Feature available, new documentation |
| **DECISION** | BOARD members | BOARD | RFC approved, governance change |
| **ALERT** | Admins | ADMIN+ | System issue, resource constraint |
| **CRITICAL** | Everyone | ADMIN+ | Security issue, system down |

### 3.2 Publishing Announcement

```bash
# 1. Prepare announcement
cat > announcement.md << EOF
# RFC-001 Approved: Implement Feature X

Feature X has been approved by the governance board.

**Timeline**: Development begins 2026-02-20
**Expected Completion**: 2026-03-15
**Lead**: @Prime

Questions? See RFC-001 in 06-context/30-areas/rfc/active/
EOF

# 2. Publish (requires ADMIN or BOARD)
./brain announce --title "RFC-001 Approved" \
  --content-file announcement.md \
  --type DECISION \
  --target-audience "everyone"

# 3. Verify publication
./brain 提问 "最新的公告有哪些？"

# 4. Log publication (automatic)
# Entry created in 07-memory/03-knowledge/announcements/
```

### 3.3 Announcement Best Practices

```
DO:
  • Announce major decisions publicly
  • Provide context (why, what, when)
  • Link to relevant RFCs/docs
  • Set expectations clearly

DON'T:
  • Make announcement before final decision
  • Announce without documentation backing
  • Use vague language ("soon", "possibly")
  • Forget to log announcement
```

---

## 4. 交付反馈协议 (Delivery Feedback Protocol)

### 4.1 Task Completion Verification

When an agent completes a task:

```bash
# 1. Receive completion notification
./brain 提问 "RFC-001 完成了吗？"

# 2. Review deliverables
ls -la 06-context/30-areas/rfc/active/RFC-20260219-001-implementation/

# 3. Verify against success criteria
# (Check RFC § Success Criteria)

# 4. Provide feedback
./brain verify-completion --task-id TSK-123 \
  --status APPROVED \
  --notes "Implementation complete, all tests passing"

# Or reject if incomplete
./brain verify-completion --task-id TSK-123 \
  --status REJECTED \
  --notes "Missing unit tests for feature X; see line 42 of implementation"
```

### 4.2 Feedback Communication

```bash
# Clear, constructive feedback includes:

GOOD:
  "The implementation is solid, but performance could be improved.
   Consider using caching for the database query (see line 42).
   After that change, ready to merge."

BAD:
  "This doesn't look right. Fix it."

BETTER:
  "The approach is mostly correct, but there's a subtle bug
   on line 42 where you're not handling the null case.
   Also, consider adding a unit test for the edge case.
   Once fixed, this is ready to merge."
```

### 4.3 Feedback Escalation

```bash
# If feedback is disputed:

AGENT: ./brain appeal-feedback --task-id TSK-123 \
  --reason "We did test the null case; see line 100"

ADMIN: ./brain resolve-appeal --task-id TSK-123 \
  --decision UPHELD \
  --explanation "Reviewed code at line 100; null case not actually tested"
```

---

## 5. 系统维护任务 (System Maintenance Tasks)

### 5.1 Weekly Maintenance Checklist

```bash
# Run every Monday morning

# 1. System Health Check
./brain check --system-health

# 2. Coherence Score
./brain 提问 "当前系统一致性指标是多少？"

# 3. Event Log Consistency
./brain check --3pc-sync

# 4. Memory Audit
./brain audit --memory-consistency

# 5. Documentation Review
./brain audit-docs --check-links --check-orphaned

# 6. RFC Status Review
./brain 提问 "有哪些 RFC 超期了？"

# 7. Resource Usage
./brain check --resource-usage

# Report findings to board
./brain report-weekly --summary-file weekly-report.md
```

### 5.2 Monthly Maintenance Tasks

```bash
# Run first Friday of each month

# 1. Archive old logs
./brain archive-logs --older-than 30days

# 2. Review capability grants
./brain audit --escalation-history

# 3. Update documentation (due)
./brain audit-docs --due-for-review

# 4. Summarize metrics
./brain generate-metrics --period 1month --output metrics.md

# 5. Plan next month priorities
./brain plan-next-cycle --current-cycle 1

# Publish summary
./brain announce --type DECISION \
  --content-file monthly-summary.md
```

### 5.3 Emergency Maintenance

```bash
# If critical issue detected

# 1. Alert immediately
./brain alert --severity CRITICAL \
  --issue "System coherence < 30%" \
  --recipients "@Admin,@Board"

# 2. Begin triage
./brain diagnose --issue-id ISSUE-001

# 3. Implement emergency fix
./brain emergency-patch --issue-id ISSUE-001

# 4. Verify fix
./brain verify --issue-id ISSUE-001

# 5. Post-mortem
./brain create-postmortem --issue-id ISSUE-001 \
  --timeline "..." \
  --root-cause "..." \
  --prevention "..."
```

---

## 6. 权限与转交 (Delegation & Handoff)

### 6.1 Assigning Responsibility

```bash
# Assign task to another agent
./brain assign-task --task-id TSK-123 --assignee "claude-code" \
  --notes "Please implement feature X; see RFC-001"

# Agent acknowledges
./brain claim-task --task-id TSK-123 --confirmation "I will complete this"
```

### 6.2 Handing Off a Task

```bash
# When transitioning responsibility

# 1. Document current state
./brain handoff-task --task-id TSK-123 \
  --current-state "50% complete, blocked on RFC approval"

# 2. Create handoff notes
cat > handoff.md << EOF
# Task Handoff: TSK-123

## Current Status
- 50% implementation complete
- Blocked on RFC-001 approval
- Current branch: feature-X

## Next Steps
1. Wait for RFC-001 approval (expected 2026-02-21)
2. Update implementation based on feedback
3. Add unit tests
4. Submit for review

## Context
See RFC-001 for full requirements.
See implementation in feature-X branch.
EOF

# 3. Transfer authority
./brain transfer-authority --task-id TSK-123 \
  --from "@Agent1" --to "@Agent2" \
  --handoff-notes-file handoff.md

# 4. Verify acknowledgment
./brain 提问 "Agent2 是否已接受 TSK-123？"
```

---

## 7. 生命周期 (Lifecycle)

- **Status**: ACTIVE as of 2026-02-19
- **Review Cycle**: Every 30 days or on major governance decision
- **Supersedes**: Previous informal governance practices
- **Authority**: SOUL.md § 2.1 (Governance), § 4.2 (Operational Protocols)

---

## Appendix A: Quick Command Reference

```bash
# RFC Management
./brain create-rfc --title "Title"
./brain submit-rfc --rfc-id RFC-001
./brain review-rfc --rfc-id RFC-001 --decision APPROVE
./brain vote-on-rfc --rfc-id RFC-001 --decision APPROVE

# Documentation
./brain create-doc --template governance --title "Title"
./brain audit-docs --check-links

# Announcements
./brain announce --title "Title" --content-file file.md

# Verification & Feedback
./brain verify-completion --task-id TSK-123 --status APPROVED
./brain appeal-feedback --task-id TSK-123 --reason "..."

# Maintenance
./brain check --system-health
./brain audit --memory-consistency
./brain report-weekly --summary-file report.md

# Handoff
./brain handoff-task --task-id TSK-123 --current-state "..."
./brain transfer-authority --task-id TSK-123 --from A --to B
```

---

**Last Updated**: 2026-02-19  
**Authority**: SOUL.md § 2.1, § 4.2  
**Constraint**: REQUIRED (For BOARD/ADMIN operations)

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
