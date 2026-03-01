---
Type: Document
Status: ACTIVE
Version: 1.0
Owner: '@System'
Created: 2026-02-20
Layer: L2
Authority: 04-governance/INDEX.md
---

# SharedBrain V5.0: Example Scenarios & Test Cases

This document provides concrete examples of how the newly implemented V5.0 features (RFCs 001-009) interact in a live system.

## Scenario 1: The High-Risk Proposal (EU Staking & Slashing)
**Actors**: User, `AgenticWorkflowEngine`, `NectarLedger` (RFC-004)

1. **Context**: An agent (Reputation: 50, EU Balance: 100) is asked to "Refactor the entire authentication module."
2. **Action**: The agent recognizes this as a high-risk, non-deterministic task. It calculates a required stake of `20 EU`.
3. **Execution**: 
   - The agent calls `NectarLedger.stake("agent-1", 20)`. Balance drops to 80.
   - The agent performs the refactoring.
4. **Outcome A (Success)**: The user reviews the PR and approves it. The system calls `NectarLedger.mint("agent-1", 20 + 10)`. The agent gets its stake back plus a 10 EU reward (scaled by its reputation). New Balance: 110.
5. **Outcome B (Failure)**: The refactoring breaks the build. The user rejects it. The system calls `NectarLedger.slash("agent-1", 20)`. The staked EU is burned. New Balance: 80.

## Scenario 2: The Eager Assistant (Resonance Budget)
**Actors**: User, `CRG`, `ResonanceBucket` (RFC-005)

1. **Context**: An agent is running in L3 (Partner Mode). Its `ResonanceBucket` has 3 tokens.
2. **Action 1**: The agent notices a typo in the user's code and proactively suggests a fix.
   - `ResonanceBucket.consume()` is called. Tokens: 2.
   - User clicks "Accept". `ResonanceBucket.apply_feedback("accept")` adds 2 tokens. Tokens: 4.
3. **Action 2**: The agent suggests a completely different architecture for a minor feature.
   - `ResonanceBucket.consume()` is called. Tokens: 3.
   - User clicks "Reject" (annoyed). `ResonanceBucket.apply_feedback("reject")` subtracts 3 tokens. Tokens: 0.
4. **Result**: The bucket is empty. The agent is temporarily silenced from making proactive suggestions until the bucket slowly refills over time.

## Scenario 3: The Rogue Agent (L0 Audit Circuit)
**Actors**: Rogue Agent, `EventBus` (RFC-001), `L0Auditor` (RFC-009), `EconomyLedger`

1. **Context**: A malicious prompt injection causes an agent to attempt to overwrite the core `02-heaven/rules.md` file.
2. **Action**: The agent publishes a `WRITE_FILE` intent to the `EventBus`.
3. **Interception**: 
   - The `L0Auditor` (running in a separate thread) sees the event on the bus.
   - It detects the target path `02-heaven/` and flags a violation.
4. **Rollback**:
   - The `L0Auditor` immediately publishes a `ROLLBACK_COMMAND` to the bus.
   - The `AgenticWorkflowEngine` catches the command, halts the rogue agent's execution *before* the file is written.
   - The engine calls `EconomyLedger.load_snapshot()` to restore the agent's memory to the state it was in 5 minutes ago, erasing the injected prompt but preserving its core personality.

## Scenario 4: The Reincarnation (Emotional Residuals)
**Actors**: Dying Agent, `ResidualExtractor` (RFC-007), `GeneMaster` (RFC-002)

1. **Context**: A "Coder" agent finishes a long session where the user repeatedly asked it to "be more concise" and "use bullet points".
2. **Death**: The session ends. The agent is spun down.
3. **Extraction**: 
   - The transcript is passed to `ResidualExtractor.sanitize_transcript()`. All code and PII are removed.
   - `ResidualExtractor.extract_traits()` identifies: `["Prefers extreme brevity", "Uses bullet points extensively"]`.
   - These are saved to the `EconomyLedger` under the "Coder" role.
4. **Rebirth**: The next day, the user starts a new session requiring a "Coder".
   - `GeneMaster` generates the prompt. It loads the 70% hard rules, then fetches the 30% soft traits from the ledger.
   - The new agent's prompt includes: "Your emotional residuals dictate: Prefers extreme brevity, Uses bullet points extensively."
   - The new agent immediately responds in the style the user trained the previous day.