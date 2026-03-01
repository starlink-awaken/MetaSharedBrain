---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Codex'
Authority: 06-context/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L3
---


## 0. 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。



# RFC: The Conservation of Information (L0 Axiom)

## 1. Context
The transition to Phase 2 (Autopoiesis) introduced automated agents (`Antibody`, `Cronos`) capable of modifying the file system. This creates a risk of "Auto-Immune Disease," where the system accidentally deletes or displaces critical (Sacred) information.

## 2. The Axiom
We propose adding a new **L0 Axiom** to `02-heaven/01-being/prime-axiom.md`:

> **The Law of Information Conservation (信息守恒定律)**
>
> "In the SharedBrain system, the **Semantic Value** of Information must be conserved across all physical transformations."
>
> 1.  **Persistence**: Information created in Sacred Layers (00-04) cannot be destroyed by automated processes.
> 2.  **Traceability**: Every movement of information must leave a trace (Redirect/Alias).
> 3.  **Identity**: The identity of a core concept is independent of its file path.

## 3. Implementation: The MHC Protocol (Major Histocompatibility Complex)

To enforce this axiom, we introduce the **MHC Protocol** for the Immune System.

### 3.1 The "Self" Marker
All files in Layers 00-04 must carry a protection tag in their Frontmatter:

```yaml
---
Protection: SACRED
---
```

### 3.2 Antibody Rules
The `Antibody` (and any other automated agent) must obey:

1.  **Read-Only**: If `Protection == SACRED`, the file is Read-Only for bots.
2.  **Escalation**: Any proposed change to a SACRED file requires Human (@Prime) or Board Approval.
3.  **Quarantine Exemption**: SACRED files can never be moved to Quarantine or Archive by automation.

## 4. Impact
- **Safety**: Prevents accidental "Lobotomy" of the system.
- **Trust**: Restores user confidence in the stability of the core.
- **Constraint**: Limits the speed of Autopoiesis but ensures its direction.

## 5. Adoption
Upon approval, this RFC triggers:
1.  Update to `02-heaven`.
2.  Update to `Antibody` logic (Sprint 2.2).