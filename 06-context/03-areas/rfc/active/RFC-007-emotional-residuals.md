---
Type: RFC Draft
Status: IMPLEMENTED
Version: 1.0.0
Owner: '@Prime'
Created: 2026-02-23
Updated: 2026-02-23
Layer: L2
Maturity: 10
Authority: 04-governance/INDEX.md
Implementation-Note: "gene_library.json"
---

# RFC-007: Emotional Residual Extraction (LoRA/Prompt Injection)

## 1. Meta
- **RFC ID**: RFC-007
- **Title**: Emotional Residual Extraction for Intergenerational Continuity
- **Author**: Sisyphus
- **Status**: Draft
- **Target Layer**: L3 (Actors) / L4 (Memory)
- **Target Realm**: System Realm

## 2. Context & Motivation
- **Current State**: When an agent's task completes or it is reset, its memory is either discarded or purely stored as factual vector embeddings. The "personality" or "vibe" developed during the interaction is lost.
- **Problem**: This lack of emotional continuity makes the system feel like a sterile tool rather than a digital lifeform. Users have to repeatedly establish rapport with new agent instances.
- **Proposed Solution**: Implement an "Emotional Residual" extraction pipeline. When an agent "dies" (is spun down), extract its top 3 behavioral traits or stylistic quirks and inject them into the `GeneMaster` (RFC-002) for the next generation of that Role Class.

## 3. Architecture & Design
- **Mechanism Design**:
  - **Death Hook**: A hook triggered during agent teardown.
  - **Sanitization**: All PII, factual data, and specific task details are stripped. Only stylistic markers (e.g., tone, verbosity, preferred transition phrases) remain.
  - **Extraction**: An LLM call analyzes the sanitized transcript and outputs exactly 3 stylistic traits (e.g., ["Uses terse bullet points", "Prefers nautical metaphors", "Always verifies before acting"]).
  - **Injection**: These traits are saved to the `EconomyLedger` under the agent's Role Class. The `GeneMaster` appends them to the 30% "Soft Traits" prompt for future instances.
- **Data Flow**:
  1. Agent finishes task -> `AgenticWorkflowEngine` calls teardown.
  2. Transcript sent to `Sanitizer` -> `Extractor`.
  3. Extractor returns `[Trait1, Trait2, Trait3]`.
  4. Traits saved to DB with a timestamp.
  5. Next instantiation: `GeneMaster` loads the most recent traits.
- **Security / Sovereignty Impact**: High privacy risk. Must explicitly require user opt-in for residual extraction. Factual data leakage into the prompt layer must be strictly prevented.

## 4. Implementation Plan
- [ ] Step 1: Create `08-infrastructure/02-systems/cortex/residual_extractor.py`.
- [ ] Step 2: Implement the `sanitize_transcript()` and `extract_traits()` methods.
- [ ] Step 3: Update `EconomyLedger` to store a `role_residuals` table.
- [ ] Step 4: Update `GeneMaster` (from RFC-002) to fetch and inject these residuals into the hybrid prompt.

## 5. Verification & Metrics
- **Acceptance Criteria**: 
  - The extracted traits contain no specific nouns, names, or code snippets from the original task.
  - A newly instantiated agent exhibits the extracted stylistic traits in its first response.
- **Metrics Impact**: 
  - **Cognitive Resonance Rate**: Positive (users feel the system "remembers" how they like to interact).

## 6. Rollback Strategy
- **Trigger Condition**: Agents develop toxic, annoying, or overly repetitive traits (e.g., starting every sentence with "Ahoy!").
- **Rollback Steps**: Clear the `role_residuals` table and disable the extraction hook. Agents revert to their base Role Class prompts.

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
