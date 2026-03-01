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
Implementation-Note: "sovereign/zk_poa_v2.py (535 lines) + Schnorr ZKP tests"
---

# RFC-003: ZK-PoA Handshake Protocol (Mock)

## 1. Meta
- **RFC ID**: RFC-003
- **Title**: Zero-Knowledge Proof of Alignment (ZK-PoA) Handshake Protocol (Mock Implementation)
- **Author**: Sisyphus
- **Status**: Draft
- **Target Layer**: L4 (Infrastructure)
- **Target Realm**: System Realm

## 2. Context & Motivation
- **Current State**: The Sovereign Handshake protocol (Appendix E) relies on historical reputation to establish trust between different Beehives.
- **Problem**: This creates a "cold start" problem. A newly instantiated Hive cannot communicate with established Hives because it lacks a reputation history.
- **Proposed Solution**: Implement a Zero-Knowledge Proof of Alignment (ZK-PoA) handshake. Instead of sharing history, a Hive mathematically proves that its local environment strictly enforces the L0 constraints (Prime Axiom) without revealing its identity or internal state. For Phase 1 (MVP), we will implement a *mock* version of this protocol to establish the interface and flow.

## 3. Architecture & Design
- **Mechanism Design**:
  - **Prover**: The initiating Hive generates a cryptographic proof that its `02-heaven/` directory matches the canonical hash, and that its `Sovereign Bridge` is active and unmodified.
  - **Verifier**: The receiving Hive verifies the proof without needing to know the Prover's identity or history.
  - **Mock Implementation**: For MVP, the "proof" will be a signed JWT containing a hash of the local `02-heaven/` directory, signed by a pre-shared development key.
- **Data Flow**:
  1. Hive A initiates connection to Hive B.
  2. Hive A generates a mock ZK-PoA token (JWT).
  3. Hive A sends `HANDSHAKE_INIT` with the token.
  4. Hive B verifies the token signature and the L0 hash.
  5. Hive B responds with `HANDSHAKE_ACK` and its own token.
  6. Secure channel established.
- **Security / Sovereignty Impact**: Solves the cold start problem for cross-hive communication while maintaining strict privacy and alignment guarantees.

## 4. Implementation Plan
- [ ] Step 1: Define the `ZKPoAMock` class in `08-infrastructure/02-systems/hive/`.
- [ ] Step 2: Implement `generate_proof()` which hashes the `02-heaven/` directory and signs it.
- [ ] Step 3: Implement `verify_proof()` which checks the signature and the hash against the known canonical state.
- [ ] Step 4: Integrate `ZKPoAMock` into the `Sovereign Bridge` handshake sequence.

## 5. Verification & Metrics
- **Acceptance Criteria**: 
  - Two local instances of SharedBrain can successfully complete a handshake using the mock ZK-PoA token.
  - A handshake fails if the `02-heaven/` directory of the Prover has been modified.
- **Metrics Impact**: 
  - **Sovereignty Integrity**: Positive (ensures only aligned Hives can communicate).

## 6. Rollback Strategy
- **Trigger Condition**: The mock implementation introduces significant latency or fails to verify correctly in standard environments.
- **Rollback Steps**: Revert the handshake protocol to use a simple shared secret (API key) for MVP.

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
