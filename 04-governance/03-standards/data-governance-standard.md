---
Type: Standard
Status: DRAFT
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 04-governance/03-standards/INDEX.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L2
Constraint: STRATEGIC
---

> Meta-Mechanism Reference: 06-context/30-areas/rfc/active/rfc-discussion-to-protocol-mechanism-20260216.md

## 0. 形式化摘要 ≝

```
Datagovernancestandard ≝ { ... }
```



# Data Governance Standard (M11)

## 1. Definition
The Data Governance Standard defines the framework for managing data assets within SharedBrain. It establishes rules for data classification, lifecycle management, quality, and privacy to ensure data is secure, accurate, and available.

## 2. Principles (L0 Derived)
- **Data as Asset**: Data has intrinsic value and must be managed as a strategic asset.
- **Privacy by Design**: Privacy controls must be embedded into the data architecture.
- **Lifecycle Management**: Data must be managed from creation to deletion.
- **Source of Truth**: Every data element must have a single authoritative source.

## 3. Data Classification
Data is classified based on its sensitivity and criticality, aligning with the L0-L4 architecture.

| Level | Label | Description | Examples | Handling |
| :--- | :--- | :--- | :--- | :--- |
| **L0** | **Critical** | Existential data; immutable without strict consensus. | Axioms, Constitution, Private Keys. | Encrypted, Multi-sig, Offline Backup. |
| **L1** | **Confidential** | Strategic data; restricted access. | Strategy, User Profile, Private Memories. | Encrypted, RBAC (Divine/Human). |
| **L2** | **Internal** | Operational data; team access. | Protocols, Standards, Active RFCs. | RBAC (Mortal), Versioned. |
| **L3** | **Public** | Execution data; broad access. | Code, Logs, Public Outputs. | Standard Access, Monitored. |
| **L4** | **Ephemeral** | Temporary data; no long-term value. | Cache, Temp Files, Scratchpad. | Auto-deletion, No Backup. |

## 4. Data Lifecycle

### 4.1 Creation
- **Validation**: Data must be validated against schema upon creation.
- **Metadata**: All data must have owner, classification, and timestamp.

### 4.2 Storage
- **Location**: Data must be stored in the appropriate Shard (Mnemosyne 2.0).
- **Format**: Markdown (Knowledge), JSON/YAML (Config), Vector (Embedding).

### 4.3 Usage
- **Access Control**: Access is granted based on the Zero Trust Protocol.
- **Audit**: Access to L0/L1 data must be logged.

### 4.4 Archival
- **Trigger**: Data not accessed for >90 days (configurable).
- **Action**: Move to `09-output/02-archive/` or Cold Storage.

### 4.5 Deletion
- **Trigger**: End of retention period or "Right to be Forgotten" request.
- **Action**: Secure deletion (overwrite) for L0/L1; standard deletion for others.

## 5. Implementation Guidance
- Use `Mnemosyne 2.0` for storage and retrieval.
- Use `ZeroClaw` for integrity checks and lifecycle enforcement.

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
