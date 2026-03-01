---
Type: Knowledge
Status: DRAFT
Version: '1.0'
Owner: '@Worker'
Authority: 08-infrastructure/02-systems/age/INDEX.md
Created: '2026-02-28'
Layer: L4
---

# AGEaaS — AGE as a Service

## Overview

AGEaaS turns the **AGE (Autonomous Governance Engine)** into a
multi-tenant, HTTP-accessible governance service.  Instead of embedding
AGE directly in a single application, teams can deploy one AGEaaS instance
and have many clients (tenants) consume its policy-enforcement capabilities
over a standard REST API.

---

## Architecture

```
┌─────────────┐   HTTP/JSON    ┌──────────────────────────────────────────┐
│  Client A   │ ─────────────► │              AGEaaService                │
│  Client B   │ ─────────────► │  ┌────────────┐   ┌────────────────────┐ │
│  Client C   │ ─────────────► │  │ TenantSession│  │ TenantSession B   │ │
└─────────────┘                │  │ (Engine A) │   │ (Engine B)        │ │
                               │  └────────────┘   └────────────────────┘ │
                               └──────────────────────────────────────────┘
```

Each tenant receives a **fully isolated** `AGEEngine` instance.
Policies, capabilities, execution history, and governor state are
**never shared** between tenants.

### Key components

| Component | Role |
|---|---|
| `AGEaaService` | Service entry point; manages tenant lifecycle and quota |
| `TenantSession` | Dataclass holding the per-tenant engine, config, and counters |
| `AGEEngine` | Existing single-tenant governance engine (one per session) |

---

## API Contract

The `AGEaaService` Python class maps directly to the following logical HTTP
endpoints.  Wire these up with FastAPI, Flask, or any WSGI/ASGI framework.

### Session management

| Method | Path | Description |
|---|---|---|
| `POST` | `/sessions` | Create a new tenant session |
| `GET` | `/sessions` | List all active sessions |
| `GET` | `/sessions/{tenant_id}` | Get a single session |
| `DELETE` | `/sessions/{tenant_id}` | Destroy a session |

#### `POST /sessions` — create session

**Request body**

```json
{
  "tenant_id": "acme-corp",
  "config": {
    "root_dir": "/data/acme",
    "quota_limit": 500
  }
}
```

**Response 201**

```json
{
  "tenant_id": "acme-corp",
  "created_at": "2025-01-01T00:00:00Z",
  "status": "active",
  "quota_limit": 500
}
```

**Error 409** — tenant already exists  
**Error 503** — service at capacity

---

### Policy execution

| Method | Path | Description |
|---|---|---|
| `POST` | `/sessions/{tenant_id}/run` | Run a policy |

#### `POST /sessions/{tenant_id}/run`

**Request body**

```json
{ "policy_name": "audit-governance" }
```

**Response 200 — accepted**

```json
{
  "status": "ok",
  "execution_id": "exec-abc123",
  "tenant_id": "acme-corp",
  "policy_name": "audit-governance",
  "policies_run": 7
}
```

**Response 200 — rejected** (governor blocked the policy)

```json
{
  "status": "rejected",
  "reason": "Policy 'audit-governance' was rejected by the governor.",
  "tenant_id": "acme-corp",
  "policies_run": 7
}
```

**Response 200 — quota exceeded**

```json
{
  "status": "error",
  "reason": "Quota exceeded (500/500 runs)."
}
```

---

### Usage statistics

| Method | Path | Description |
|---|---|---|
| `GET` | `/sessions/{tenant_id}/stats` | Get usage stats |

**Response 200**

```json
{
  "tenant_id": "acme-corp",
  "policies_run": 42,
  "violations_found": 3,
  "session_uptime": 3600.5,
  "quota_used": 0.084,
  "quota_limit": 500,
  "status": "active"
}
```

---

## Configuration reference

| Key | Type | Default | Description |
|---|---|---|---|
| `root_dir` | `str` | `"."` | Workspace root passed to `AGEEngine` |
| `quota_limit` | `int` | `1000` | Max policy runs per session |

---

## Multi-tenancy guarantees

1. **Isolation** — Each tenant's `AGEEngine` is a separate Python object with
   its own policy set, capability registry, scheduler thread, and execution
   history.
2. **Quota enforcement** — `run_policy()` returns an error dict when
   `policies_run >= quota_limit`; no execution is attempted.
3. **Capacity ceiling** — `AGEaaService(max_tenants=N)` prevents more than `N`
   concurrent active sessions.
4. **Clean teardown** — `destroy_session()` calls `engine.stop()` before
   removing the session, ensuring scheduler threads are joined.

---

## Example (Python)

```python
from pathlib import Path
from age.ageaas import AGEaaService

svc = AGEaaService(max_tenants=5)

# Onboard a tenant
session = svc.create_session("acme", {"root_dir": "/data/acme", "quota_limit": 100})

# Run a policy
result = svc.run_policy("acme", "audit-governance")
print(result)  # {"status": "ok", "execution_id": "...", ...}

# Check usage
stats = svc.get_usage_stats("acme")
print(f"Used {stats['quota_used']:.0%} of quota")

# Teardown
svc.destroy_session("acme")
```
