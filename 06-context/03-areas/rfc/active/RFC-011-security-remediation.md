---
Type: RFC
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Created: '2026-02-27'
Updated: '2026-02-27'
Layer: L2
Maturity: 100
Authority: 04-governance/INDEX.md
---

# RFC-011: Security Baseline Remediation

## 1. Meta
- **RFC ID**: RFC-011
- **Title**: Security Baseline Remediation — Credential Exposure & Crypto Hardening
- **Author**: Copilot / Architecture Audit
- **Status**: Implemented
- **Target Layer**: L4 (Infrastructure)
- **Target Realm**: System

## 2. Context & Motivation

A comprehensive red-team audit (2026-02-27) identified three P0 security vulnerabilities in
the SharedBrain codebase that required immediate remediation before any further development.

- **Current State**: `.env` committed to public GitHub (7 live API keys exposed); `encryption.py`
  used bare SHA-256 without salt (commented as PBKDF2); `key_manager.py` silently fell back to a
  hardcoded development key; `sovereign/zk_poa.py` (v1) had a hardcoded `default_entropy_seed`
  fallback for `SHAREDBRAIN_S4_SECRET`.
- **Problem**: All four issues constitute either credential leakage or cryptographic weakness that
  undermines the Sovereignty layer.
- **Proposed Solution**: Fix all four issues atomically; remove the vulnerable v1 ZK-PoA implementation;
  update callers to use v2 exclusively.

## 3. Architecture & Design

### Changes Made

| File | Change |
|------|--------|
| `.gitignore` | Added `.env`, `.env.local`, `.env.*.local` — prevents future accidental commits |
| `.env` | Removed from git tracking (`git rm --cached .env`) |
| `08-infrastructure/03-core/Security/encryption.py:98` | Replaced `hashlib.sha256(password).hexdigest()` with `hashlib.pbkdf2_hmac("sha256", ..., salt=os.urandom(32), iterations=600_000)` |
| `08-infrastructure/02-systems/sovereign/key_manager.py:50-58` | Changed silent `UserWarning` + hardcoded fallback to `raise SovereignKeyMissingError(...)` |
| `08-infrastructure/02-systems/sovereign/zk_poa.py` | **DELETED** — v1 had `os.environ.get("SHAREDBRAIN_S4_SECRET", "default_entropy_seed")` |
| `10-support/03-bridge/sharedbrain-interface.py:144-155` | Removed v1 fallback chain; if v2 unavailable, `self.poa = None` |
| `10-support/03-bridge/brain_core_mixin.py:98-109` | Same v1 fallback removal |

### Security Impact

- **Sovereignty Integrity**: ✅ v1 eliminated; v2 (ECDSA P-256) is the only ZK-PoA path
- **Key Derivation**: ✅ PBKDF2-HMAC-SHA256 with 32-byte random salt, 600,000 iterations
- **Credential Handling**: ✅ Missing key raises exception instead of silent fallback

## 4. Implementation Plan

- [x] Remove `.env` from git tracking and add to `.gitignore`
- [x] Fix `encryption.py` key derivation (PBKDF2 + salt)
- [x] Fix `key_manager.py` silent fallback → raise
- [x] Delete `sovereign/zk_poa.py` (vulnerable v1)
- [x] Remove v1 fallback in `sharedbrain-interface.py` and `brain_core_mixin.py`

## 5. Verification & Metrics

- **Acceptance Criteria**:
  - `grep -r "default_entropy_seed\|dev_fallback_key" --include="*.py"` → zero results
  - `git ls-files .env` → no output
  - `python3 -m pytest tests/ -x` passes (excluding LLM integration tests)
- **Metrics Impact**: Sovereignty Integrity +1 level; eliminates P0 security risk

## 6. Rollback Strategy

- **Trigger Condition**: `SovereignKeyMissingError` raised on startup due to missing env var
- **Rollback Steps**: Set `SHAREDBRAIN_SOVEREIGN_KEY` env var (min 32 chars) — not reverting the fix

## 7. Action Required by Operator

⚠️ **The following requires human action and cannot be automated:**

1. **Rotate all 7 leaked API keys** (they were in public git history):
   - `SHAREDBRAIN_SECRET`
   - `SHAREDBRAIN_SOVEREIGN_KEY`
   - `LONGCAT_API_KEY`
   - `OPENCODE_API_KEY`
   - `NVIDIA_API_KEY`
   - `SILICONFLOW_API_KEY`
   - `SHAREDBRAIN_S4_SECRET`

2. **Scrub git history** (optional but recommended):
   ```bash
   pip install git-filter-repo
   git filter-repo --path .env --invert-paths
   git push origin --force --all
   ```
   ⚠️ Force-push rewrites history — coordinate with any collaborators first.

---
*Meta-Mechanism: 06-context/30-areas/rfc/sealed/pack--egmp-meta-mechanisms--20260216**
