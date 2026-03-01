---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 07-memory/INDEX.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L4
Constraint: REQUIRED
Shard: Coding
Tags:
- code
---

Distilled from delivery--open-code-m7-4--agent--integration--design-20260214.md on 2026-02-16 13:09:22.788955

---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 07-memory/INDEX.md
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: L3
Constraint: REQUIRED
Bash: "`check_permission.sh <agent> <operation> <resource>` \u2192 exit code 0/1"
Python: "`check_permission(agent_name, operation, resource_path, activity) \u2192\
  \ (allow, violation_message)`"
Type: Knowledge
---
## 0. 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---

## 约束层级 ...

(See archive for full details)