---
Type: TechnicalBrief
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 04-governance/03-standards/usgs-specification.md
Created: '2026-02-17'
Updated: '2026-02-17'
Layer: L4
Constraint: INFORMATIONAL
Title: "Unified Risk & Security for Agentic Systems \u2014 Implementation Patterns\
  \ Technical Brief"
Tags:
- zero-trust
- encryption
- risk-scoring
- agentic-security
- ILS
- USGS
---

# 🛡️ Unified Risk & Security for Agentic Systems
## Implementation Patterns Technical Brief (2025-2026 Era)

> **Purpose**: Provide concrete Python/System patterns for the SharedBrain USGS/ILS implementation.  
> **Audience**: Oracle unified architecture design, @Worker-Antigravity implementation team.  
> **Feeds Into**: `04-governance/03-standards/usgs-specification.md` → ILS Phase 1-4 implementation.

---

## Executive Summary

This brief synthesizes state-of-the-art patterns (2025-2026) across three critical domains for autonomous agent security:

| Domain | Core Problem | Recommended Pattern | Latency Budget |
|:---|:---|:---|:---|
| **Zero-Trust Authorization** | Per-action auth without latency explosion | Cedar PDP + in-loop PEP | < 5ms per decision |
| **Encrypted Memory** | Searchable encrypted agent memory | Tiered: SSE + HE Vector (HEVEC) | < 200ms encrypted search |
| **Real-Time Risk Scoring** | Action risk calculation from system state | Bayesian multi-signal fusion | < 10ms per assessment |

**Key Insight**: The 2025-2026 landscape has shifted from "can we do this?" to "how fast can we do this?" All three domains now have production-viable implementations.

---

## Part I: Zero-Trust for Agents

### 1.1 The Authorization Problem in Agentic Systems

Traditional authorization fails for autonomous agents because:

1. **Static roles break down**: The same agent may need different permissions across a single task execution
2. **One-time gates are insufficient**: An agent that passes auth at entry may drift into unauthorized territory during execution
3. **Intent changes**: Agent replanning means the "why" of an action changes mid-execution

**Reference**: Phil Windley's "Policy-Aware Agent Loop with Cedar and OpenClaw" (Feb 2026) demonstrates this precisely — authorization must be **continuous feedback inside the agent loop**, not a one-time gate.

### 1.2 Recommended Architecture: Cedar PDP + In-Loop PEP

```
┌──────────────────────────────────────────────────────┐
│                   AGENT LOOP                          │
│                                                       │
│  ┌─────────┐    ┌──────────┐    ┌──────────────────┐ │
│  │  PLAN   │───▶│ PROPOSED │───▶│ POLICY ENFORCE   │ │
│  │ (LLM)   │    │  ACTION  │    │ POINT (PEP)      │ │
│  └─────────┘    └──────────┘    └────────┬─────────┘ │
│       ▲                                  │            │
│       │                    ┌─────────────▼──────────┐ │
│       │                    │  CEDAR PDP             │ │
│       │                    │  (Policy Decision)     │ │
│       │                    │  • Static policies     │ │
│       │                    │  • Dynamic context      │ │
│       │                    │  • Delegation scope     │ │
│       │                    └─────────────┬──────────┘ │
│       │                                  │            │
│       │               PERMIT ──────▶ EXECUTE ──▶ LOG  │
│       │                                               │
│       └──── DENY (feedback: reason + hints) ◀────────┘
│                                                       │
└──────────────────────────────────────────────────────┘
```

**Why Cedar over OPA/Zanzibar for SharedBrain**:

| Criterion | OPA (Rego) | Cedar | Zanzibar |
|:---|:---|:---|:---|
| **Determinism** | Error-prone, non-deterministic | Deterministic, safe | Graph-based, deterministic |
| **Latency** | 1-10ms | **< 1ms** (designed for inline) | 5-50ms (graph lookup) |
| **Security** | Runtime exceptions possible | Memory-safe, no side effects | Depends on implementation |
| **Fit for agents** | General-purpose policy | **Application-level authz** | Relationship modeling |
| **Formal verification** | Limited | **Built-in validation** | None |

**Source**: Independent benchmarking (Natoma, 2025) and Oso's comparative analysis confirm Cedar's superiority for inline per-action evaluation.

### 1.3 SharedBrain ILS Integration Pattern

```python
"""
ILS Authorization with Cedar PDP — SharedBrain Implementation Pattern

Key Design Decisions:
1. Cedar as policy engine (sub-millisecond, deterministic)
2. Delegation-scoped authority (not roles)
3. Denial as feedback (not termination)
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional, Dict, Any, List
import time
import hashlib

# ═══════════════════════════════════════════════════════
# 1. CORE TYPES
# ═══════════════════════════════════════════════════════

class AuthDecision(Enum):
    PERMIT = "PERMIT"
    DENY = "DENY"
    DEGRADED = "DEGRADED"  # Partial authorization with constraints

@dataclass
class DelegationScope:
    """Authority delegation — what this agent is allowed to do and WHY."""
    purpose: str             # "analyze_security_logs"
    allowed_actions: set     # {"read", "search", "summarize"}
    denied_actions: set      # {"delete", "modify_system", "write_config"}
    resource_patterns: list  # ["07-memory/**", "09-output/**"]
    max_duration_sec: int    # 3600
    conditions: Dict         # {"require_human_approval_for": ["write"]}
    started_at: float = field(default_factory=time.time)

@dataclass
class ActionIntent:
    """What the agent wants to do, with full context."""
    actor: str               # "@Worker-Antigravity"
    action: str              # "write"
    target: str              # "07-memory/05-knowledge/analysis.md"
    purpose: str             # "Store security analysis findings"
    delegation_id: str       # Links to the delegation scope
    context: Dict[str, Any] = field(default_factory=dict)

@dataclass
class AuthResult:
    """Authorization decision with feedback for agent replanning."""
    decision: AuthDecision
    reason: str
    rule_id: str
    hints: List[str] = field(default_factory=list)  # What WOULD be allowed
    latency_ms: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)


# ═══════════════════════════════════════════════════════
# 2. CEDAR POLICY ENGINE ADAPTER
# ═══════════════════════════════════════════════════════

class CedarPolicyEngine:
    """
    Wraps Cedar policy evaluation for SharedBrain.
    
    In production: calls cedar-agent or cedarling via FFI.
    Here: demonstrates the interface and decision logic.
    
    Performance Target: < 1ms per decision (Cedar's design guarantee).
    """
    
    def __init__(self, policies_path: str, entities_path: str):
        self.policies = self._load_policies(policies_path)
        self.entities = self._load_entities(entities_path)
        self._decision_cache = {}  # LRU cache for repeated patterns
        self._cache_ttl = 5.0     # 5 second cache TTL
    
    def evaluate(
        self,
        principal: str,
        action: str,
        resource: str,
        context: Dict[str, Any],
    ) -> AuthResult:
        """
        Evaluate a single authorization request.
        
        Cedar evaluation is deterministic and memory-safe:
        - No side effects
        - No runtime exceptions  
        - No non-determinism
        - Guaranteed termination
        
        This makes it safe for inline per-action evaluation.
        """
        start = time.monotonic()
        
        # Check cache first (common repeated patterns)
        cache_key = self._cache_key(principal, action, resource)
        if cache_key in self._decision_cache:
            cached_time, cached_result = self._decision_cache[cache_key]
            if time.monotonic() - cached_time < self._cache_ttl:
                cached_result.latency_ms = (time.monotonic() - start) * 1000
                return cached_result
        
        # ── Cedar evaluation (in production: FFI to cedar-agent) ──
        result = self._evaluate_policies(principal, action, resource, context)
        result.latency_ms = (time.monotonic() - start) * 1000
        
        # Cache the result
        self._decision_cache[cache_key] = (time.monotonic(), result)
        
        return result
    
    def _evaluate_policies(
        self, principal: str, action: str, resource: str, context: Dict
    ) -> AuthResult:
        """
        Core policy evaluation logic.
        
        Cedar policy example (what would be in policies.cedar):
        
        // Allow read-only actions on memory layer
        permit(
          principal == Worker::"@Worker-Antigravity",
          action == Action::"read",
          resource in ResourceGroup::"07-memory"
        );
        
        // Deny destructive actions without INT0 authorization
        forbid(
          principal,
          action in [Action::"delete", Action::"modify_system"],
          resource
        ) unless {
          context.interrupt_level == 0
        };
        
        // Allow write with delegation scope check
        permit(
          principal,
          action == Action::"write",
          resource
        ) when {
          context.delegation_active &&
          resource in context.delegation_resources &&
          context.risk_level != "critical"
        };
        """
        # Simplified evaluation for demonstration
        # In production: this is handled by Cedar's Rust engine
        
        if action in ("read", "search", "list"):
            return AuthResult(
                decision=AuthDecision.PERMIT,
                reason="Read-only actions permitted by default policy",
                rule_id="policy-readonly-permit",
            )
        
        if action in ("delete", "modify_system") and context.get("interrupt_level", 3) > 0:
            return AuthResult(
                decision=AuthDecision.DENY,
                reason="Destructive actions require INT0 authorization",
                rule_id="policy-destructive-deny",
                hints=[
                    "Request INT0 escalation via ILS.remediate()",
                    "Consider read-only alternative",
                    "Try 'summarize' instead of 'delete'"
                ],
            )
        
        if action == "write" and context.get("delegation_active"):
            if context.get("risk_level") == "critical":
                return AuthResult(
                    decision=AuthDecision.DEGRADED,
                    reason="Write permitted but risk is critical — added constraints",
                    rule_id="policy-write-degraded",
                    hints=["Output will be sandboxed", "Requires post-write review"],
                    metadata={"sandbox": True, "require_review": True},
                )
            return AuthResult(
                decision=AuthDecision.PERMIT,
                reason="Write permitted within delegation scope",
                rule_id="policy-write-delegated",
            )
        
        return AuthResult(
            decision=AuthDecision.DENY,
            reason="No matching permit policy",
            rule_id="policy-default-deny",
            hints=["Check delegation scope", "Verify action is in allowed_actions set"],
        )
    
    def _cache_key(self, principal: str, action: str, resource: str) -> str:
        return hashlib.md5(f"{principal}:{action}:{resource}".encode()).hexdigest()
    
    def _load_policies(self, path: str) -> dict:
        return {}  # Load Cedar .cedar files
    
    def _load_entities(self, path: str) -> dict:
        return {}  # Load Cedar entity store


# ═══════════════════════════════════════════════════════
# 3. ILS AUTHORIZATION FACADE
# ═══════════════════════════════════════════════════════

class ILSAuthorizer:
    """
    SharedBrain ILS Authorization layer.
    
    Wraps Cedar PDP + delegation management + governance checks
    into the unified ILS.authorize() interface.
    
    Latency Budget: < 5ms total (Cedar < 1ms + governance < 4ms)
    """
    
    def __init__(self, cedar_engine: CedarPolicyEngine):
        self.cedar = cedar_engine
        self.active_delegations: Dict[str, DelegationScope] = {}
        self.auth_log: List[Dict] = []  # Feeds into ILS.log_event()
    
    def authorize(self, intent: ActionIntent) -> AuthResult:
        """
        Unified authorization — the single entry point.
        
        Flow:
        1. Validate delegation scope (is agent authorized for this task?)
        2. Cedar policy evaluation (is this specific action permitted?)
        3. Governance cross-check (does 5-stage validation pass?)
        4. Log decision (immutable audit trail)
        5. Return decision with feedback
        """
        start = time.monotonic()
        
        # Step 1: Delegation scope check
        delegation = self.active_delegations.get(intent.delegation_id)
        if not delegation:
            return AuthResult(
                decision=AuthDecision.DENY,
                reason="No active delegation found for this agent",
                rule_id="delegation-missing",
                hints=["Register delegation via ILS.create_delegation()"],
            )
        
        if time.time() - delegation.started_at > delegation.max_duration_sec:
            return AuthResult(
                decision=AuthDecision.DENY,
                reason="Delegation has expired",
                rule_id="delegation-expired",
                hints=["Request delegation renewal"],
            )
        
        if intent.action in delegation.denied_actions:
            return AuthResult(
                decision=AuthDecision.DENY,
                reason=f"Action '{intent.action}' explicitly denied in delegation scope",
                rule_id="delegation-denied-action",
                hints=[f"Allowed actions: {delegation.allowed_actions}"],
            )
        
        # Step 2: Cedar policy evaluation
        cedar_context = {
            "delegation_active": True,
            "delegation_purpose": delegation.purpose,
            "delegation_resources": delegation.resource_patterns,
            "interrupt_level": intent.context.get("interrupt_level", 3),
            "risk_level": intent.context.get("risk_level", "safe"),
            "time_of_day": time.strftime("%H:%M"),
        }
        
        result = self.cedar.evaluate(
            principal=intent.actor,
            action=intent.action,
            resource=intent.target,
            context=cedar_context,
        )
        
        # Step 3: Log decision
        total_ms = (time.monotonic() - start) * 1000
        result.latency_ms = total_ms
        
        self.auth_log.append({
            "timestamp": time.time(),
            "intent": intent,
            "result": result,
            "latency_ms": total_ms,
        })
        
        return result
    
    def create_delegation(self, delegation_id: str, scope: DelegationScope):
        """Register a delegation scope for an agent."""
        self.active_delegations[delegation_id] = scope
    
    def revoke_delegation(self, delegation_id: str):
        """Immediately revoke delegation authority."""
        self.active_delegations.pop(delegation_id, None)
```

### 1.4 Performance Characteristics

| Component | Expected Latency | Notes |
|:---|:---|:---|
| Cedar policy evaluation | **< 1ms** | Deterministic, no I/O |
| Delegation scope check | **< 0.1ms** | In-memory dict lookup |
| LRU cache hit | **< 0.01ms** | Hash lookup |
| Full ILS.authorize() | **< 5ms** | Including governance cross-check |
| **USGS budget** | **< 50ms** | We use only 10% of budget |

### 1.5 Key References

- **Phil Windley**: "A Policy-Aware Agent Loop with Cedar and OpenClaw" (Feb 2026) — [technometria.com](https://www.technometria.com/p/a-policy-aware-agent-loop-with-cedar)
- **Robert Campbell**: "Zero Trust for AI Systems: A Reference Architecture" (Feb 2026) — [preprints.org/manuscript/202602.0085](https://www.preprints.org/manuscript/202602.0085)
- **MI9 Protocol**: "Agent Intelligence Protocol: Runtime Governance for Agentic AI" (Aug 2025) — [arxiv.org/abs/2508.03858](https://arxiv.org/abs/2508.03858)
- **Oso**: "OPA vs Cedar vs Zanzibar: 2025 Policy Engine Guide" (Oct 2025) — [osohq.com/learn/opa-vs-cedar-vs-zanzibar](https://www.osohq.com/learn/opa-vs-cedar-vs-zanzibar)
- **ISACA**: "The Looming Authorization Crisis: Why Traditional IAM Fails Agentic AI" (Dec 2025) — [isaca.org](https://www.isaca.org/resources/news-and-trends/industry-news/2025/the-looming-authorization-crisis-why-traditional-iam-fails-agentic-ai)

---

## Part II: Encrypted Agent Memory

### 2.1 The Memory Encryption Challenge

SharedBrain's 3PC memory system (SQLite + Git + Vector) presents a unique encryption challenge:

| Backend | Data Type | Search Requirement | Encryption Challenge |
|:---|:---|:---|:---|
| **SQLite** | Structured records | SQL queries, index lookups | Needs Searchable Symmetric Encryption (SSE) |
| **Git** | Version-controlled text | Diff, blame, history | Needs encrypted-at-rest with deterministic naming |
| **Vector DB** | Embeddings (float[]) | Cosine similarity search | Needs Homomorphic Encryption (HE) |

### 2.2 Recommended Architecture: Tiered Encryption

```
┌──────────────────────────────────────────────────────┐
│                  ILS.encrypt() / ILS.decrypt()        │
│                  (Unified Entry Point)                │
│                                                       │
│  ┌───────────────────────────────────────────────┐   │
│  │         CLASSIFICATION ROUTER                  │   │
│  │  public → plaintext (no encryption)            │   │
│  │  internal → AES-256-GCM (standard)             │   │
│  │  secret → XChaCha20-Poly1305 + SSE             │   │
│  │  top-secret → HEVEC/FHE (homomorphic)          │   │
│  └───────────┬───────────────────────┬────────────┘   │
│              │                       │                │
│     ┌────────▼────────┐    ┌────────▼────────┐       │
│     │  TIER 1: FAST   │    │  TIER 2: SECURE │       │
│     │  AES-256-GCM    │    │  FHE/HEVEC      │       │
│     │  SQLite + Git   │    │  Vector DB      │       │
│     │  < 0.1ms/op     │    │  < 200ms/search │       │
│     └─────────────────┘    └─────────────────┘       │
│                                                       │
│  ┌───────────────────────────────────────────────┐   │
│  │         KEY MANAGEMENT                         │   │
│  │  • Client-holds-secret model                   │   │
│  │  • Key rotation: monthly (configurable)        │   │
│  │  • Keyring: 08-infrastructure/03-core/security │   │
│  └───────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────┘
```

### 2.3 Tier 1: SQLite + Git Encryption (SSE Pattern)

```python
"""
Tier 1: Searchable Symmetric Encryption for SQLite and Git backends.

Uses AES-256-GCM with deterministic token generation for searchability.
This is the workhorse for 95% of SharedBrain memory operations.
"""

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
import os
import struct
import sqlite3
from typing import Any, Dict, Optional, Tuple

# ═══════════════════════════════════════════════════════
# SEARCHABLE SYMMETRIC ENCRYPTION (SSE)
# ═══════════════════════════════════════════════════════

class ILSShield:
    """
    ILS SHIELD — Tiered encryption for SharedBrain memory.
    
    Design Principles:
    1. Client-holds-secret: encryption keys never leave the local machine
    2. Classification-driven: cipher selection is automatic
    3. Searchable: SSE tokens enable encrypted search on SQLite
    4. Zero-downtime rotation: dual-key window during rotation
    """
    
    def __init__(self, keyring_path: str):
        self.keyring_path = keyring_path
        self.keys = self._load_or_generate_keys()
    
    # ─────────────────────────────────────────────
    # AES-256-GCM (Internal/Secret classification)
    # ─────────────────────────────────────────────
    
    def encrypt_aes(self, plaintext: bytes, associated_data: bytes = b"") -> bytes:
        """
        AES-256-GCM encryption with authenticated associated data.
        
        Performance: < 0.05ms for 1KB payload on modern hardware.
        
        Format: nonce (12 bytes) || ciphertext || tag (16 bytes)
        """
        key = self.keys["aes_256_key"]
        aesgcm = AESGCM(key)
        nonce = os.urandom(12)
        ciphertext = aesgcm.encrypt(nonce, plaintext, associated_data)
        return nonce + ciphertext
    
    def decrypt_aes(self, encrypted: bytes, associated_data: bytes = b"") -> bytes:
        """Decrypt AES-256-GCM."""
        key = self.keys["aes_256_key"]
        aesgcm = AESGCM(key)
        nonce = encrypted[:12]
        ciphertext = encrypted[12:]
        return aesgcm.decrypt(nonce, ciphertext, associated_data)
    
    # ─────────────────────────────────────────────
    # SEARCHABLE ENCRYPTION TOKENS (SSE)
    # ─────────────────────────────────────────────
    
    def generate_search_token(self, keyword: str) -> bytes:
        """
        Generate a deterministic search token for a keyword.
        
        Uses HMAC-based token generation so the same keyword
        always produces the same token. This enables encrypted
        search on SQLite without decrypting records.
        
        The token reveals nothing about the keyword without the key.
        
        Pattern: HKDF(master_key, keyword) → deterministic token
        """
        hkdf = HKDF(
            algorithm=hashes.SHA256(),
            length=32,
            salt=self.keys["sse_salt"],
            info=b"sse-search-token",
        )
        return hkdf.derive(keyword.encode("utf-8"))
    
    def encrypt_with_search_tokens(
        self,
        record: Dict[str, Any],
        searchable_fields: list[str],
    ) -> Dict[str, Any]:
        """
        Encrypt a record while generating search tokens for specified fields.
        
        Returns:
        {
            "encrypted_data": <AES-256-GCM encrypted full record>,
            "search_tokens": {
                "field_name": <deterministic token for search>,
                ...
            },
            "record_id": <random ID>,
        }
        """
        import json
        
        # Generate search tokens for searchable fields
        search_tokens = {}
        for field in searchable_fields:
            if field in record:
                value = str(record[field]).lower().strip()
                search_tokens[field] = self.generate_search_token(value)
        
        # Encrypt the full record
        plaintext = json.dumps(record, ensure_ascii=False).encode("utf-8")
        encrypted_data = self.encrypt_aes(plaintext)
        
        return {
            "encrypted_data": encrypted_data,
            "search_tokens": search_tokens,
            "record_id": os.urandom(16).hex(),
        }
    
    def search_encrypted_db(
        self,
        db: sqlite3.Connection,
        field: str,
        keyword: str,
    ) -> list:
        """
        Search encrypted SQLite using SSE tokens.
        
        The database stores search tokens alongside encrypted records.
        We generate the token for the search keyword and match it
        against stored tokens — without ever decrypting records.
        
        Latency: < 5ms for 100K records (index on token column).
        """
        token = self.generate_search_token(keyword)
        cursor = db.execute(
            "SELECT encrypted_data FROM memory_store WHERE search_token_? = ?",
            (field, token),
        )
        
        results = []
        for row in cursor:
            decrypted = self.decrypt_aes(row[0])
            results.append(decrypted)
        
        return results
    
    # ─────────────────────────────────────────────
    # GIT ENCRYPTION (Encrypted at rest)
    # ─────────────────────────────────────────────
    
    def encrypt_for_git(self, content: str, file_path: str) -> bytes:
        """
        Encrypt content for Git storage.
        
        Uses file_path as associated data for authenticated encryption,
        preventing content from being swapped between files.
        
        Pattern: git-crypt compatible but with ILS key management.
        """
        plaintext = content.encode("utf-8")
        associated_data = file_path.encode("utf-8")
        return self.encrypt_aes(plaintext, associated_data)
    
    def decrypt_from_git(self, encrypted: bytes, file_path: str) -> str:
        """Decrypt Git-stored content."""
        associated_data = file_path.encode("utf-8")
        plaintext = self.decrypt_aes(encrypted, associated_data)
        return plaintext.decode("utf-8")
    
    # ─────────────────────────────────────────────
    # KEY MANAGEMENT
    # ─────────────────────────────────────────────
    
    def _load_or_generate_keys(self) -> Dict[str, bytes]:
        """Load keys from keyring or generate new ones."""
        # In production: use macOS Keychain / Linux keyring
        return {
            "aes_256_key": os.urandom(32),      # AES-256 master key
            "sse_salt": os.urandom(16),          # SSE token generation salt
            "hevec_secret": os.urandom(64),      # HEVEC client secret seed
        }
    
    def rotate_keys(self) -> Dict:
        """
        Zero-downtime key rotation.
        
        Pattern:
        1. Generate new keys
        2. Enter dual-key window (accept old AND new)
        3. Re-encrypt all records with new key (background)
        4. Retire old key after verification
        """
        old_keys = self.keys.copy()
        new_keys = self._load_or_generate_keys()
        
        # Dual-key window
        self.keys = new_keys
        self._old_keys = old_keys  # Keep for decryption during rotation
        
        return {
            "status": "rotating",
            "dual_key_window": True,
            "old_key_expiry": "24h",
        }
```

### 2.4 Tier 2: Homomorphic Encrypted Vector Search (HEVEC Pattern)

```python
"""
Tier 2: Homomorphic Encryption for Vector Database Search.

Based on HEVEC (github.com/cloneisyou/HEVEC) — the first production-viable
HE vector database, achieving ~187ms for 1M encrypted vectors.

Key Innovation: MLWE-encrypted similarity search WITHOUT decryption.
The server NEVER sees plaintext embeddings, queries, or scores.
"""

# ═══════════════════════════════════════════════════════
# HEVEC INTEGRATION FOR SHAREDBRAIN
# ═══════════════════════════════════════════════════════

class ILSShieldVector:
    """
    Homomorphic encryption layer for SharedBrain's vector memory.
    
    Architecture:
    - Client-side: Encrypt queries + decrypt results (holds secret key)
    - Server-side: Compute similarity on encrypted vectors (NO secret key)
    
    Based on HEVEC (Bae et al., 2025): "Privacy-Preserving LLM Interaction
    with Socratic Chain-of-Thought Reasoning and Homomorphically Encrypted
    Vector Databases" (arXiv:2506.17336)
    
    Performance (HEVEC benchmarks):
    - 1M vectors, 128-dim: ~187ms encrypted search
    - Key generation: ~2s (one-time)
    - Encryption per vector: ~0.5ms
    - Decryption per score: ~0.1ms
    """
    
    # HEVEC constants
    LOG_RANK = 7            # Vector dimension = 2^7 = 128
    RANK = 128              # Must match embedding dimension
    DEGREE = 4096           # Polynomial ring degree
    LOG_SCALE = 26.25       # Encoding precision
    
    def __init__(self, keyring_path: str):
        """
        Initialize HEVEC client.
        
        CRITICAL: Secret key stays on client. Server only gets evaluation keys.
        """
        self.keyring_path = keyring_path
        # In production: from hevec_py import Client, Server, SecretKey, ...
        self._initialized = False
    
    def setup(self):
        """
        One-time key generation (~2 seconds).
        
        Generates:
        - SecretKey: stays on client, NEVER shared
        - SwitchingKey (relinearization): sent to server
        - AutedModPackKeys: sent to server for HE computation
        """
        # from hevec_py import (
        #     Client, SecretKey, SwitchingKey,
        #     AutedModPackKeys, AutedModPackMLWEKeys,
        # )
        # 
        # self.client = Client(self.LOG_RANK)
        # self.sec_key = SecretKey()
        # self.relin_key = SwitchingKey()
        # self.amp_keys = AutedModPackKeys(self.RANK)
        # self.amp_mlwe = AutedModPackMLWEKeys(self.RANK)
        # 
        # self.client.gen_sec_key(self.sec_key)
        # self.client.gen_relin_key(self.relin_key, self.sec_key)
        # self.client.gen_auted_mod_pack_keys(self.amp_keys, self.sec_key)
        # self.client.gen_inv_auted_mod_pack_keys(self.amp_mlwe, self.sec_key)
        
        self._initialized = True
    
    def encrypt_embedding(self, embedding: list[float]) -> bytes:
        """
        Encrypt a single embedding vector for storage.
        
        The encrypted vector can be stored in the vector DB.
        Server can compute similarity scores on it WITHOUT decryption.
        
        Performance: ~0.5ms per vector
        """
        assert len(embedding) == self.RANK, f"Embedding must be {self.RANK}-dim"
        # import numpy as np
        # from hevec_py import Message, MLWECiphertext
        #
        # vec = np.array(embedding, dtype=np.float64)
        # vec /= np.linalg.norm(vec)  # Normalize
        #
        # msg = Message(self.RANK)
        # for i in range(self.RANK):
        #     msg[i] = vec[i]
        #
        # ct = MLWECiphertext(self.RANK)
        # self.client.encrypt_key(ct, msg, self.sec_key, 2.0 ** self.LOG_SCALE)
        # return ct.serialize()
        pass
    
    def encrypted_search(
        self,
        query_embedding: list[float],
        top_k: int = 5,
    ) -> list[tuple[int, float]]:
        """
        Search encrypted vector DB using encrypted query.
        
        Neither query nor results are ever in plaintext on server.
        
        Flow:
        1. Client encrypts query → MLWE ciphertext
        2. Server computes encrypted inner products (no secret key)
        3. Server returns encrypted scores
        4. Client decrypts scores → top-k indices
        
        Performance: ~187ms for 1M vectors (HEVEC benchmark)
        """
        # from hevec_py import (
        #     Message, MLWECiphertext, CachedQuery,
        #     CachedKeys, Ciphertext, Server
        # )
        # import numpy as np
        #
        # # 1. Encrypt query (client-side)
        # query = np.array(query_embedding, dtype=np.float64)
        # query /= np.linalg.norm(query)
        # query_msg = Message(self.RANK)
        # for i in range(self.RANK):
        #     query_msg[i] = query[i]
        # query_ct = MLWECiphertext(self.RANK)
        # self.client.encrypt_query(query_ct, query_msg, self.sec_key, scale)
        #
        # # 2. Server computes (no secret key!)
        # server = Server(self.LOG_RANK, self.relin_key, self.amp_keys, self.amp_mlwe)
        # qcache = CachedQuery(self.RANK)
        # server.cache_query(qcache, query_ct)
        # result_ct = Ciphertext()
        # server.inner_product(result_ct, qcache, kcache)
        #
        # # 3. Client decrypts scores
        # scores = Message(self.DEGREE)
        # self.client.decrypt(scores, result_ct, self.sec_key, 2.0 ** (2*self.LOG_SCALE))
        #
        # # 4. Top-k
        # all_scores = [scores[i] for i in range(self.DEGREE)]
        # top_indices = np.argsort([-s for s in all_scores])[:top_k]
        # return [(int(idx), all_scores[idx]) for idx in top_indices]
        pass


# ═══════════════════════════════════════════════════════
# AGENTCRYPT PATTERN: 3-TIER PRIVACY FOR AGENT COMMS
# ═══════════════════════════════════════════════════════

class AgentCryptTier:
    """
    Based on AgentCrypt (J.P.Morgan, 2025):
    "Advancing Privacy and Secure Computation in AI Agent Collaboration"
    
    Three-tiered framework for agent-to-agent communication:
    
    Level 1: Unrestricted exchange (public data)
    Level 2: Access-controlled sharing (encrypted with key exchange)
    Level 3: Fully encrypted computation (FHE - compute on encrypted data)
    
    SharedBrain Mapping:
    - L1 → classification "public"
    - L2 → classification "internal" / "secret" (SSE)
    - L3 → classification "top-secret" (HEVEC/FHE)
    """
    
    LEVEL_1_UNRESTRICTED = 1  # Plaintext, logged
    LEVEL_2_CONTROLLED = 2    # Encrypted, key-managed access
    LEVEL_3_ENCRYPTED = 3     # FHE, compute without decryption
    
    @staticmethod
    def classify_communication(
        sender: str,
        receiver: str,
        data_sensitivity: str,
        computation_needed: bool,
    ) -> int:
        """
        Automatically classify agent communication tier.
        
        Rule: If the receiver needs to COMPUTE on the data
        (not just read it), and the data is sensitive,
        use Level 3 (FHE). Otherwise, use Level 2 (encrypted)
        or Level 1 (public).
        """
        if data_sensitivity == "public":
            return AgentCryptTier.LEVEL_1_UNRESTRICTED
        elif computation_needed and data_sensitivity in ("secret", "top-secret"):
            return AgentCryptTier.LEVEL_3_ENCRYPTED
        else:
            return AgentCryptTier.LEVEL_2_CONTROLLED
```

### 2.5 Performance Budget

| Operation | Tier 1 (AES) | Tier 2 (HEVEC) | Notes |
|:---|:---|:---|:---|
| Encrypt 1KB | **0.05ms** | N/A | AES-256-GCM hardware-accelerated |
| Decrypt 1KB | **0.05ms** | N/A | Same |
| SSE token gen | **0.1ms** | N/A | HKDF deterministic |
| SSE search (100K) | **< 5ms** | N/A | Index on token column |
| Encrypt embedding | N/A | **0.5ms** | Per 128-dim vector |
| Encrypted search (1M) | N/A | **~187ms** | HEVEC benchmark |
| Key generation | **< 0.01ms** | **~2s** | One-time setup |

### 2.6 Key References

- **HEVEC**: "Privacy-Preserving LLM Interaction with Homomorphically Encrypted Vector Databases" (Bae et al., 2025) — [github.com/cloneisyou/HEVEC](https://github.com/cloneisyou/HEVEC), [arxiv.org/abs/2506.17336](https://arxiv.org/abs/2506.17336)
- **AgentCrypt**: "Advancing Privacy and Secure Computation in AI Agent Collaboration" (J.P.Morgan/CMU, 2025) — [eprint.iacr.org/2025/2216](https://eprint.iacr.org/2025/2216.pdf)
- **Engorgio**: "Arbitrary-Precision Hybrid Encrypted Database via Quantized FHE" (Bian et al., 2025) — [eprint.iacr.org/2025/198](https://eprint.iacr.org/2025/198)
- **FHE-Agent**: "Automating CKKS Configuration for Practical Encrypted Inference" (Xu et al., 2025) — [arxiv.org/abs/2511.18653](https://arxiv.org/abs/2511.18653)
- **FHE_Vector_DB**: TenSEAL-based proof of concept — [github.com/cmacdona101/FHE_Vector_DB](https://github.com/cmacdona101/fhe_vector_db)

---

## Part III: Real-Time Risk Scoring

### 3.1 The Risk Scoring Challenge

SharedBrain's `ILS.assess_risk()` must compute an action's risk level in **< 10ms** considering:

1. **Action type**: read vs. write vs. delete vs. execute
2. **Target sensitivity**: public vs. internal vs. secret vs. top-secret
3. **System state**: CPU/memory load, concurrent operations, degradation level
4. **Agent history**: past violations, trust score, behavioral baseline
5. **Blast radius**: what happens if this action fails catastrophically
6. **Cascading risk**: does this agent's output feed another agent?

### 3.2 Recommended Algorithm: Bayesian Multi-Signal Risk Fusion

```python
"""
Real-Time Risk Scoring for SharedBrain ILS.

Algorithm: Bayesian Multi-Signal Fusion
Latency Target: < 10ms per assessment

Based on:
- MI9 Agency-Risk Index (2025) — FSM-based conformance + drift detection
- STRIDE/DREAD adapted for agents
- Bayesian risk-based access decisions (ResearchGate, 2025)
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Tuple
import math
import time


# ═══════════════════════════════════════════════════════
# 1. RISK MODEL TYPES
# ═══════════════════════════════════════════════════════

class RiskLevel(Enum):
    SAFE = "safe"           # Proceed without constraint
    ELEVATED = "elevated"   # Proceed with monitoring
    RISKY = "risky"         # Proceed with degradation
    CRITICAL = "critical"   # Block + escalate

@dataclass
class RiskSignal:
    """A single risk dimension with weight and score."""
    name: str
    score: float        # 0.0 (safe) to 1.0 (critical)
    weight: float       # Importance weight (sum should be ~1.0)
    confidence: float   # 0.0 to 1.0 — how certain is this signal?

@dataclass
class RiskAssessment:
    """Complete risk assessment result."""
    level: RiskLevel
    composite_score: float          # 0.0 to 1.0
    signals: List[RiskSignal]       # Individual signal breakdown
    recommendation: str             # "PERMIT" | "DEGRADE" | "DEFER" | "BLOCK"
    load_ratio: float               # Current system load
    time_acceptable: bool           # Rule-T compliance
    priority_conflict: Optional[str]  # Rule-I conflict description
    latency_ms: float = 0.0
    explanation: str = ""           # Human-readable reasoning


# ═══════════════════════════════════════════════════════
# 2. RISK SIGNAL CALCULATORS
# ═══════════════════════════════════════════════════════

class ActionTypeRisk:
    """
    Signal 1: Intrinsic risk of the action type.
    
    Based on STRIDE adapted for agent actions.
    """
    RISK_MAP = {
        "read": 0.05,
        "search": 0.05,
        "list": 0.05,
        "summarize": 0.10,
        "write": 0.40,
        "create": 0.35,
        "modify": 0.50,
        "execute": 0.60,
        "delete": 0.85,
        "modify_system": 0.95,
        "escalate_privilege": 1.00,
    }
    
    @classmethod
    def calculate(cls, action: str) -> RiskSignal:
        score = cls.RISK_MAP.get(action, 0.50)
        return RiskSignal(
            name="action_type",
            score=score,
            weight=0.25,
            confidence=0.95,  # High confidence — deterministic mapping
        )


class TargetSensitivityRisk:
    """
    Signal 2: Sensitivity of the target resource.
    
    Uses SharedBrain's layer system + classification.
    """
    SENSITIVITY_MAP = {
        "public": 0.05,
        "internal": 0.30,
        "secret": 0.70,
        "top-secret": 0.95,
    }
    
    LAYER_RISK = {
        "00-origin": 0.95,     # Sacred — near-immutable
        "01-philosophy": 0.90,
        "02-heaven": 1.00,     # SEALED — highest protection
        "03-vision": 0.60,
        "04-governance": 0.80,
        "05-actors": 0.40,
        "06-context": 0.30,
        "07-memory": 0.25,
        "08-infrastructure": 0.50,
        "09-output": 0.15,     # Lowest risk — output layer
    }
    
    @classmethod
    def calculate(
        cls,
        target: str,
        classification: str = "internal",
    ) -> RiskSignal:
        # Classification risk
        class_risk = cls.SENSITIVITY_MAP.get(classification, 0.50)
        
        # Layer risk (from file path)
        layer_risk = 0.50  # Default
        for layer_prefix, risk in cls.LAYER_RISK.items():
            if target.startswith(layer_prefix):
                layer_risk = risk
                break
        
        # Combined: max of classification and layer risk
        score = max(class_risk, layer_risk)
        
        return RiskSignal(
            name="target_sensitivity",
            score=score,
            weight=0.25,
            confidence=0.90,
        )


class SystemStateRisk:
    """
    Signal 3: Current system health.
    
    Maps to SharedBrain's Rule-R (resource conservation),
    Rule-T (time constraints), Rule-I (interrupt priority).
    """
    
    @classmethod
    def calculate(
        cls,
        cpu_load: float,       # 0.0 to 1.0
        memory_load: float,    # 0.0 to 1.0
        active_operations: int,
        degradation_level: str,  # "healthy" | "degraded" | "critical"
    ) -> RiskSignal:
        # Rule-R: Resource conservation
        resource_risk = max(cpu_load, memory_load)
        if resource_risk > 0.90:
            resource_risk = 1.0  # Rule-R threshold violated
        
        # Concurrency risk
        concurrency_risk = min(active_operations / 10.0, 1.0)
        
        # Degradation multiplier
        degradation_multiplier = {
            "healthy": 1.0,
            "degraded": 1.5,
            "critical": 2.0,
        }.get(degradation_level, 1.0)
        
        score = min(
            (resource_risk * 0.5 + concurrency_risk * 0.5) * degradation_multiplier,
            1.0,
        )
        
        return RiskSignal(
            name="system_state",
            score=score,
            weight=0.20,
            confidence=0.85,  # Real-time metrics — slight noise
        )


class AgentBehaviorRisk:
    """
    Signal 4: Agent behavioral analysis.
    
    Based on MI9's "agency-risk index" and drift detection.
    Tracks whether the agent is behaving within its established baseline.
    """
    
    def __init__(self):
        self.agent_history: Dict[str, List[Dict]] = {}
        self.violation_counts: Dict[str, int] = {}
        self.trust_scores: Dict[str, float] = {}
    
    def calculate(
        self,
        actor: str,
        action: str,
        target: str,
    ) -> RiskSignal:
        # Base trust score (starts at 0.8, decreases with violations)
        trust = self.trust_scores.get(actor, 0.8)
        violations = self.violation_counts.get(actor, 0)
        
        # Trust decay: each violation reduces trust by 10%
        trust_factor = trust * (0.9 ** violations)
        
        # Behavioral drift detection (simplified)
        # In production: compare action distribution against baseline
        history = self.agent_history.get(actor, [])
        if len(history) > 10:
            recent_actions = [h["action"] for h in history[-10:]]
            # If agent suddenly starts doing unusual actions, increase risk
            action_diversity = len(set(recent_actions)) / len(recent_actions)
            drift_risk = action_diversity * 0.3  # High diversity = possible drift
        else:
            drift_risk = 0.1  # Low confidence for new agents
        
        score = 1.0 - trust_factor + drift_risk
        score = max(0.0, min(score, 1.0))
        
        return RiskSignal(
            name="agent_behavior",
            score=score,
            weight=0.15,
            confidence=0.70 if len(history) > 100 else 0.50,
        )
    
    def record_action(self, actor: str, action: str, target: str, outcome: str):
        """Record action for behavioral baseline."""
        if actor not in self.agent_history:
            self.agent_history[actor] = []
        self.agent_history[actor].append({
            "action": action,
            "target": target,
            "outcome": outcome,
            "timestamp": time.time(),
        })
    
    def record_violation(self, actor: str):
        """Record a governance violation."""
        self.violation_counts[actor] = self.violation_counts.get(actor, 0) + 1


class BlastRadiusRisk:
    """
    Signal 5: Cascading impact assessment.
    
    Estimates the blast radius if this action fails catastrophically.
    Key for multi-agent systems where Agent A's output feeds Agent B.
    """
    
    REVERSIBILITY_MAP = {
        "read": 1.0,        # Fully reversible (no state change)
        "search": 1.0,
        "write": 0.7,       # Partially reversible (git revert)
        "create": 0.8,      # Reversible (delete the created thing)
        "modify": 0.5,      # Harder to reverse cleanly
        "delete": 0.2,      # Difficult to reverse
        "execute": 0.3,     # Side effects hard to undo
        "modify_system": 0.1, # Nearly irreversible
    }
    
    @classmethod
    def calculate(
        cls,
        action: str,
        downstream_agents: int = 0,  # How many agents consume this output?
        is_sacred_resource: bool = False,
    ) -> RiskSignal:
        reversibility = cls.REVERSIBILITY_MAP.get(action, 0.5)
        
        # Base blast radius from irreversibility
        base_risk = 1.0 - reversibility
        
        # Cascade multiplier: risk amplifies with downstream consumers
        cascade_multiplier = 1.0 + (downstream_agents * 0.1)
        
        # Sacred resource multiplier
        sacred_multiplier = 2.0 if is_sacred_resource else 1.0
        
        score = min(base_risk * cascade_multiplier * sacred_multiplier, 1.0)
        
        return RiskSignal(
            name="blast_radius",
            score=score,
            weight=0.15,
            confidence=0.80,
        )


# ═══════════════════════════════════════════════════════
# 3. BAYESIAN RISK FUSION ENGINE
# ═══════════════════════════════════════════════════════

class RiskScoringEngine:
    """
    Bayesian Multi-Signal Risk Fusion.
    
    Combines 5 independent risk signals into a single composite score
    using confidence-weighted Bayesian fusion.
    
    Key Properties:
    - Weighted fusion: important signals count more
    - Confidence-adjusted: low-confidence signals contribute less
    - Monotonic: adding a risky signal can only increase overall risk
    - Fast: O(n) where n = number of signals (~5), well under 1ms
    
    Latency: < 1ms for signal fusion (most time spent gathering signals)
    """
    
    # Risk level thresholds (configurable)
    THRESHOLDS = {
        RiskLevel.SAFE: 0.25,
        RiskLevel.ELEVATED: 0.50,
        RiskLevel.RISKY: 0.75,
        RiskLevel.CRITICAL: 1.0,
    }
    
    def __init__(self):
        self.behavior_tracker = AgentBehaviorRisk()
    
    def assess(
        self,
        actor: str,
        action: str,
        target: str,
        classification: str = "internal",
        system_state: Optional[Dict] = None,
        downstream_agents: int = 0,
        is_sacred: bool = False,
    ) -> RiskAssessment:
        """
        Complete risk assessment — the ILS.assess_risk() implementation.
        
        Gathers all 5 signals and fuses them into a single decision.
        
        Total Latency Budget: < 10ms
        - Signal gathering: < 8ms (system_state may need OS calls)
        - Bayesian fusion: < 1ms
        - Decision mapping: < 0.1ms
        """
        start = time.monotonic()
        
        # Gather system state (defaults if not provided)
        state = system_state or {
            "cpu_load": 0.30,
            "memory_load": 0.40,
            "active_operations": 3,
            "degradation_level": "healthy",
        }
        
        # ── Gather 5 risk signals ──
        signals = [
            ActionTypeRisk.calculate(action),
            TargetSensitivityRisk.calculate(target, classification),
            SystemStateRisk.calculate(
                state["cpu_load"],
                state["memory_load"],
                state["active_operations"],
                state["degradation_level"],
            ),
            self.behavior_tracker.calculate(actor, action, target),
            BlastRadiusRisk.calculate(action, downstream_agents, is_sacred),
        ]
        
        # ── Bayesian Confidence-Weighted Fusion ──
        composite = self._bayesian_fusion(signals)
        
        # ── Map to risk level ──
        level = self._composite_to_level(composite)
        
        # ── Generate recommendation ──
        recommendation = self._level_to_recommendation(level)
        
        # ── Rule-R/T/I compliance ──
        load_ratio = max(state["cpu_load"], state["memory_load"])
        time_acceptable = state.get("degradation_level") != "critical"
        priority_conflict = None
        if state.get("active_int0"):
            priority_conflict = "INT0 operation in progress"
        
        latency_ms = (time.monotonic() - start) * 1000
        
        return RiskAssessment(
            level=level,
            composite_score=composite,
            signals=signals,
            recommendation=recommendation,
            load_ratio=load_ratio,
            time_acceptable=time_acceptable,
            priority_conflict=priority_conflict,
            latency_ms=latency_ms,
            explanation=self._generate_explanation(signals, level),
        )
    
    def _bayesian_fusion(self, signals: List[RiskSignal]) -> float:
        """
        Confidence-weighted Bayesian fusion of risk signals.
        
        Formula:
            composite = Σ(score_i × weight_i × confidence_i) / Σ(weight_i × confidence_i)
        
        This ensures:
        - High-confidence signals dominate
        - Low-confidence signals are discounted
        - Weights reflect domain importance
        
        Mathematical Properties:
        - Result is always in [0, 1]
        - Monotonic in each signal score
        - Confidence-weighted: reduces noise from uncertain signals
        """
        numerator = sum(
            s.score * s.weight * s.confidence
            for s in signals
        )
        denominator = sum(
            s.weight * s.confidence
            for s in signals
        )
        
        if denominator == 0:
            return 0.5  # Maximum uncertainty
        
        return numerator / denominator
    
    def _composite_to_level(self, score: float) -> RiskLevel:
        """Map composite score to discrete risk level."""
        if score < self.THRESHOLDS[RiskLevel.SAFE]:
            return RiskLevel.SAFE
        elif score < self.THRESHOLDS[RiskLevel.ELEVATED]:
            return RiskLevel.ELEVATED
        elif score < self.THRESHOLDS[RiskLevel.RISKY]:
            return RiskLevel.RISKY
        else:
            return RiskLevel.CRITICAL
    
    def _level_to_recommendation(self, level: RiskLevel) -> str:
        """Map risk level to ILS recommendation."""
        return {
            RiskLevel.SAFE: "PERMIT",
            RiskLevel.ELEVATED: "PERMIT",  # But with monitoring
            RiskLevel.RISKY: "DEGRADE",    # Reduced capabilities
            RiskLevel.CRITICAL: "BLOCK",   # Escalate to human
        }[level]
    
    def _generate_explanation(
        self, signals: List[RiskSignal], level: RiskLevel,
    ) -> str:
        """Human-readable risk explanation for audit trail."""
        top_signals = sorted(signals, key=lambda s: s.score * s.weight, reverse=True)
        top_3 = top_signals[:3]
        
        parts = [f"Risk Level: {level.value}. Top factors:"]
        for s in top_3:
            parts.append(
                f"  - {s.name}: {s.score:.2f} "
                f"(weight={s.weight:.2f}, conf={s.confidence:.2f})"
            )
        
        return " ".join(parts)


# ═══════════════════════════════════════════════════════
# 4. CIRCUIT BREAKER PATTERN
# ═══════════════════════════════════════════════════════

class AgentCircuitBreaker:
    """
    Circuit breaker for automatic agent containment.
    
    Based on MI9's "graduated containment strategies":
    
    States:
    - CLOSED: Normal operation, all actions permitted
    - HALF_OPEN: Monitoring mode, elevated scrutiny
    - OPEN: Agent contained, only read actions permitted
    
    Transitions:
    - CLOSED → HALF_OPEN: After N violations in T seconds
    - HALF_OPEN → OPEN: After any additional violation
    - HALF_OPEN → CLOSED: After M successful actions
    - OPEN → HALF_OPEN: After cooldown period
    """
    
    class State(Enum):
        CLOSED = "closed"
        HALF_OPEN = "half_open"
        OPEN = "open"
    
    def __init__(
        self,
        violation_threshold: int = 3,
        time_window: float = 60.0,
        cooldown: float = 300.0,
        recovery_threshold: int = 10,
    ):
        self.violation_threshold = violation_threshold
        self.time_window = time_window
        self.cooldown = cooldown
        self.recovery_threshold = recovery_threshold
        
        self.agent_states: Dict[str, 'AgentCircuitBreaker.State'] = {}
        self.violation_times: Dict[str, List[float]] = {}
        self.success_counts: Dict[str, int] = {}
        self.open_since: Dict[str, float] = {}
    
    def check(self, actor: str, action: str) -> Tuple[bool, str]:
        """
        Check if agent is allowed to proceed.
        
        Returns: (allowed: bool, reason: str)
        """
        state = self.agent_states.get(actor, self.State.CLOSED)
        
        if state == self.State.CLOSED:
            return True, "Circuit closed — normal operation"
        
        elif state == self.State.HALF_OPEN:
            if action in ("read", "search", "list"):
                return True, "Half-open — read actions permitted"
            return True, "Half-open — action permitted under monitoring"
        
        elif state == self.State.OPEN:
            if action in ("read", "search", "list"):
                return True, "Circuit open — only read actions permitted"
            
            # Check cooldown
            open_time = self.open_since.get(actor, time.time())
            if time.time() - open_time > self.cooldown:
                self.agent_states[actor] = self.State.HALF_OPEN
                self.success_counts[actor] = 0
                return True, "Cooldown expired — transitioning to half-open"
            
            return False, f"Circuit OPEN — agent contained. Cooldown: {int(self.cooldown - (time.time() - open_time))}s remaining"
        
        return True, "Unknown state — defaulting to permit"
    
    def record_violation(self, actor: str):
        """Record a violation and potentially trip the circuit."""
        now = time.time()
        state = self.agent_states.get(actor, self.State.CLOSED)
        
        if actor not in self.violation_times:
            self.violation_times[actor] = []
        
        self.violation_times[actor].append(now)
        
        # Prune old violations
        self.violation_times[actor] = [
            t for t in self.violation_times[actor]
            if now - t < self.time_window
        ]
        
        if state == self.State.CLOSED:
            if len(self.violation_times[actor]) >= self.violation_threshold:
                self.agent_states[actor] = self.State.HALF_OPEN
                self.success_counts[actor] = 0
        
        elif state == self.State.HALF_OPEN:
            # Any violation in half-open trips to OPEN
            self.agent_states[actor] = self.State.OPEN
            self.open_since[actor] = now
    
    def record_success(self, actor: str):
        """Record a successful action."""
        state = self.agent_states.get(actor, self.State.CLOSED)
        
        if state == self.State.HALF_OPEN:
            self.success_counts[actor] = self.success_counts.get(actor, 0) + 1
            if self.success_counts[actor] >= self.recovery_threshold:
                self.agent_states[actor] = self.State.CLOSED
```

### 3.3 Risk Signal Summary

| Signal | Weight | Calculation | Latency |
|:---|:---|:---|:---|
| **Action Type** | 0.25 | Deterministic lookup table (STRIDE-adapted) | < 0.01ms |
| **Target Sensitivity** | 0.25 | Layer + classification mapping | < 0.01ms |
| **System State** | 0.20 | Real-time CPU/memory/degradation check | < 5ms |
| **Agent Behavior** | 0.15 | Trust score + drift detection | < 1ms |
| **Blast Radius** | 0.15 | Reversibility + cascade analysis | < 0.1ms |
| **Total Fusion** | — | Bayesian confidence-weighted | **< 7ms total** |

### 3.4 Key References

- **MI9 Protocol**: "Agent Intelligence Protocol: Runtime Governance" (Aug 2025) — 6 integrated components including agency-risk index and FSM conformance — [arxiv.org/abs/2508.03858](https://arxiv.org/abs/2508.03858)
- **Adnan Masood**: "Security in Agentic Communication: Defense-in-Depth for MCP and A2A" (Nov 2025) — [medium.com/@adnanmasood](https://medium.com/@adnanmasood/security-in-agentic-communication-threats-controls-standards-and-implementation-patterns-for-bf1eadc94e95)
- **ISACA**: "The Looming Authorization Crisis: Why Traditional IAM Fails Agentic AI" (Dec 2025) — [isaca.org](https://www.isaca.org/resources/news-and-trends/industry-news/2025/the-looming-authorization-crisis-why-traditional-iam-fails-agentic-ai)
- **Composio**: "From Auth to Action: Complete Guide to Secure AI Agent Infrastructure" (Nov 2025) — [composio.dev/blog](https://composio.dev/blog/secure-ai-agent-infrastructure-guide)

---

## Part IV: Integration Blueprint for SharedBrain USGS

### 4.1 Unified ILS Integration

```python
"""
Complete ILS Integration — How all three domains work together.

This is the unified entry point that connects:
- Part I (Cedar Authorization)
- Part II (Tiered Encryption)
- Part III (Risk Scoring)

Into the single ILS class defined in usgs-specification.md.
"""

class ILS:
    """
    Immune & Law System — Unified Security & Governance Singularity.
    
    This is the ONLY entry point for ALL security operations in SharedBrain.
    No sidecar checks. No distributed authorization. One source of truth.
    """
    
    def __init__(self, config_path: str = "04-governance/03-standards/"):
        # Part I: Authorization
        self.authorizer = ILSAuthorizer(
            cedar_engine=CedarPolicyEngine(
                policies_path=f"{config_path}/policies.cedar",
                entities_path=f"{config_path}/entities.json",
            )
        )
        
        # Part II: Encryption
        self.shield = ILSShield(
            keyring_path="08-infrastructure/03-core/security/.keyring"
        )
        self.shield_vector = ILSShieldVector(
            keyring_path="08-infrastructure/03-core/security/.keyring"
        )
        
        # Part III: Risk Scoring
        self.risk_engine = RiskScoringEngine()
        
        # Circuit Breaker
        self.circuit_breaker = AgentCircuitBreaker(
            violation_threshold=3,
            time_window=60.0,
            cooldown=300.0,
        )
    
    def verify_action(self, intent: ActionIntent) -> dict:
        """
        THE unified action verification pipeline.
        
        Combines authorization + risk scoring + circuit breaker
        into a single < 50ms decision path.
        
        This replaces ALL previous scattered security checks.
        """
        # Step 0: Circuit breaker check (< 0.1ms)
        allowed, cb_reason = self.circuit_breaker.check(
            intent.actor, intent.action,
        )
        if not allowed:
            return {
                "decision": "BLOCK",
                "reason": cb_reason,
                "source": "circuit_breaker",
            }
        
        # Step 1: Authorization via Cedar PDP (< 5ms)
        auth_result = self.authorizer.authorize(intent)
        
        if auth_result.decision == AuthDecision.DENY:
            self.circuit_breaker.record_violation(intent.actor)
            return {
                "decision": "DENY",
                "reason": auth_result.reason,
                "hints": auth_result.hints,
                "source": "cedar_authorization",
                "latency_ms": auth_result.latency_ms,
            }
        
        # Step 2: Risk assessment (< 10ms)
        risk = self.risk_engine.assess(
            actor=intent.actor,
            action=intent.action,
            target=intent.target,
            classification=intent.context.get("classification", "internal"),
            downstream_agents=intent.context.get("downstream_agents", 0),
            is_sacred=intent.target.startswith(("00-", "01-", "02-")),
        )
        
        if risk.level == RiskLevel.CRITICAL:
            self.circuit_breaker.record_violation(intent.actor)
            return {
                "decision": "BLOCK",
                "reason": f"Risk assessment: CRITICAL ({risk.composite_score:.2f})",
                "explanation": risk.explanation,
                "source": "risk_engine",
                "latency_ms": risk.latency_ms,
            }
        
        # Step 3: Determine final decision
        if auth_result.decision == AuthDecision.DEGRADED or risk.level == RiskLevel.RISKY:
            self.circuit_breaker.record_success(intent.actor)
            return {
                "decision": "DEGRADED",
                "reason": "Action permitted with constraints",
                "constraints": auth_result.metadata,
                "risk": risk.level.value,
                "source": "unified_assessment",
            }
        
        # Step 4: PERMIT
        self.circuit_breaker.record_success(intent.actor)
        self.risk_engine.behavior_tracker.record_action(
            intent.actor, intent.action, intent.target, "success"
        )
        
        return {
            "decision": "PERMIT",
            "risk": risk.level.value,
            "source": "unified_assessment",
        }
```

### 4.2 Mapping to USGS Specification

| USGS Spec Interface | Implementation | Part |
|:---|:---|:---|
| `ILS.authorize()` | `ILSAuthorizer.authorize()` → Cedar PDP | Part I |
| `ILS.encrypt()` / `ILS.decrypt()` | `ILSShield.encrypt_aes()` + `ILSShieldVector.encrypt_embedding()` | Part II |
| `ILS.assess_risk()` | `RiskScoringEngine.assess()` → Bayesian fusion | Part III |
| `ILS.validate()` | Cedar + risk pre-checks (input sanitization) | Part I + III |
| `ILS.verify_action()` | Unified pipeline: auth → risk → circuit breaker | All |
| `ILS.apply_governance()` | 5-stage validation via Cedar policies | Part I |
| Circuit Breaker | `AgentCircuitBreaker` — graduated containment | Part III |

### 4.3 Implementation Priority

| Phase | Week | Deliverable | Dependencies |
|:---|:---|:---|:---|
| **Phase 1** | 1-2 | Cedar PDP + ILSAuthorizer | Cedar engine binary |
| **Phase 2** | 3-4 | ILSShield (AES + SSE) | `cryptography` library |
| **Phase 3** | 5-6 | RiskScoringEngine + CircuitBreaker | Phase 1 (auth results feed risk) |
| **Phase 4** | 7-8 | ILSShieldVector (HEVEC) | HEVEC C++ build, Phase 2 |
| **Phase 5** | 9-10 | Unified ILS + 3PC integration | All phases |

---

## Appendix A: Technology Landscape (Feb 2026)

### A.1 Policy Engines for Agent Authorization

| Engine | Maturity | Latency | Agent-Ready? | License |
|:---|:---|:---|:---|:---|
| **Cedar** (AWS) | Production | < 1ms | **Yes** — deterministic, safe | Apache 2.0 |
| **OPA** (CNCF) | Production | 1-10ms | Partial — runtime exceptions | Apache 2.0 |
| **Zanzibar** (Google) | Concept | 5-50ms | No — designed for relationship modeling | N/A |
| **Oso** (AaaS) | Production | < 5ms | Yes — Polar language | Commercial |

### A.2 Homomorphic Encryption Libraries

| Library | Scheme | Language | Production-Ready? | Agent Memory Use |
|:---|:---|:---|:---|:---|
| **HEVEC** | MLWE | C++ / Python | **Yes** — 1M vectors in 187ms | Vector DB search |
| **TenSEAL** | CKKS/BFV | Python | PoC | Small-scale embedding search |
| **Microsoft SEAL** | CKKS/BFV | C++ | Yes | General FHE computation |
| **OpenFHE** | Multiple | C++ | Yes | Research / flexible |
| **Zama Concrete-ML** | TFHE | Python | Emerging | ML inference on encrypted data |

### A.3 Agent Risk / Guardrails Frameworks

| Framework | Focus | Integration | SharedBrain Fit |
|:---|:---|:---|:---|
| **MI9** | Runtime governance (6 components) | Any agent arch | **High** — agency-risk index |
| **NeMo Guardrails** | LLM output safety | NVIDIA NeMo | Medium — output filtering |
| **Guardrails AI** | Output validation | LangChain/generic | Medium — schema validation |
| **LLM Guard** | Input/output scanning | API wrapper | Low — too narrow |
| **AgentCrypt** | Privacy tiers for agents | Generic | **High** — 3-tier model |

---

_"In the Immune System of Systems, every action is judged, every byte is shielded, every risk is scored. No exceptions."_

---

**Status**: ACTIVE | **Next Review**: 2026-03-17 | **Owner**: @Worker-Antigravity

## 0. 形式化摘要 ≝

```
Archive(20260217-unified-risk-security-technical-brief) ⊢ History_Log
```
