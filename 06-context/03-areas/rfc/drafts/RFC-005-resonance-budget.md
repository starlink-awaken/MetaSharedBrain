---
Type: RFC Draft
ID: RFC-005
Status: DONE
Strategy: Sovereignty
Pack: CORE-PRIMITIVES
Version: 1.0.0
Owner: '@Prime'
Created: 2026-02-23
Updated: '2026-02-28'
Layer: L2
Maturity: 10
Authority: 04-governance/INDEX.md
---

# RFC-005: Resonance Budget (Token Bucket)

## 1. Meta
- **RFC ID**: RFC-005
- **Title**: Resonance Budget (Token Bucket) for Cognitive Resonance Governor
- **Author**: Sisyphus
- **Status**: Draft
- **Target Layer**: L3 (Actors)
- **Target Realm**: System Realm / User Realm

## 2. Context & Motivation
- **Current State**: The Cognitive Resonance Governor (CRG) allows agents in L3 (Partner Mode) to proactively suggest actions or point out flaws.
- **Problem**: Without frequency limits, an over-eager agent can cause severe "Alert Fatigue," annoying the user and leading to the agent being muted or downgraded.
- **Proposed Solution**: Implement a "Resonance Budget" using a Token Bucket algorithm. Proactive suggestions consume tokens. Tokens regenerate slowly over time and are rewarded/penalized based on user feedback.

## 3. Architecture & Design
- **Mechanism Design**:
  - **Token Bucket**: Each agent has a `ResonanceBucket` with a maximum capacity (e.g., 10 tokens) and a refill rate (e.g., 1 token per hour).
  - **Consumption**: Initiating an unprompted L3 suggestion costs 1 token. If the bucket is empty, the agent is temporarily restricted to L1/L2 (reactive only).
  - **Feedback Multipliers**:
    - User Accepts suggestion: +2 tokens (Reward).
    - User Ignores suggestion: 0 tokens (Neutral).
    - User Rejects/Dismisses: -3 tokens (Penalty).
- **Data Flow**:
  1. Agent prepares to send an L3 proactive message.
  2. `CRG` checks `ResonanceBucket`. If empty, message is suppressed.
  3. If tokens exist, deduct 1 token and send message.
  4. Await user interaction. Update bucket based on feedback multiplier.
- **Security / Sovereignty Impact**: Protects the user's attention span (a critical resource) and forces agents to only interrupt when they have high confidence in the value of their suggestion.

## 4. Implementation Plan
- [ ] Step 1: Define the `ResonanceBucket` class in `08-infrastructure/02-systems/cortex/crg.py`.
- [ ] Step 2: Implement `consume()`, `refill()`, and `apply_feedback()` methods.
- [ ] Step 3: Integrate the bucket check into the agent's message dispatch pipeline.
- [ ] Step 4: Add UI/CLI hooks to capture user feedback (Accept/Reject) and route it back to the `CRG`.

## 5. Verification & Metrics
- **Acceptance Criteria**: 
  - An agent cannot send more proactive messages than its current token balance.
  - Consecutive rejected suggestions rapidly deplete the bucket, silencing the agent.
- **Metrics Impact**: 
  - **Cognitive Resonance Rate**: Positive (forces higher quality suggestions, increasing the accept ratio).

## 6. Rollback Strategy
- **Trigger Condition**: Agents become too silent, missing critical proactive interventions (e.g., failing to warn about a destructive command because they lacked tokens).
- **Rollback Steps**: Bypass the `ResonanceBucket` check in the `CRG` for critical severity alerts, or disable the bucket entirely.

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
