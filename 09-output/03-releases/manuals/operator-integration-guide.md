---
Type: Knowledge
Status: ACTIVE
Version: 1.0
Owner: '@Prime'
Created: 2026-02-18
Layer: L4
Authority: 09-output/INDEX.md
---


## 0. 形式化摘要 ≝

```
Document(operator-integration-guide) ⊢ Integrated
```

# SharedBrain Operator Integration Guide: OpenCode & Claude Code

---
Version: 1.0
Context: Epoch Alpha
Role: External Operator (@Prime's Hands)
---

## 1. The Paradigm Shift

In **Epoch Alpha**, SharedBrain is a running organism. When you use **OpenCode** or **Claude Code**, you are not just editing text files; you are performing **microsurgery** or **telepathy** on a living system.

### The Golden Rule
> **"Respect the Governor, Feed the Pulsar."**
> Any change you make externally (via OpenCode/Claude) is eventually detected by the internal `InSituGovernor`. To avoid rejection or "tissue damage," follow the protocols below.

---

## 2. Workflow Patterns

### Pattern A: The "Divine Intervention" (Direct Editing)
*Best for: Refactoring, fixing bugs, large-scale architectural changes.*

Since OpenCode/Claude Code runs *outside* the internal `ReActLoop`, your edits are technically **INT0 (God Mode)** actions.

**Protocol:**
1.  **Check the Matrix**: Before creating files, check where they belong.
    ```bash
    python3 08-infrastructure/02-systems/matrix/cli.py list-all | grep "TargetPillar"
    ```
2.  **Edit & Save**: Write your code.
3.  **Manual Sync**: Because you bypassed the internal event log, you must manually trigger a sync to let the organism know.
    ```bash
    # Force the Pulsar to scan for external changes
    python3 08-infrastructure/02-systems/pao/neural_pulsar_daemon.py --scan-only
    ```

### Pattern B: The "Cortex Command" (Task Delegation)
*Best for: Research, analysis, generating content, routine tasks.*

Instead of doing it yourself, tell SharedBrain to do it.

**Protocol:**
1.  **Issue Command**:
    ```bash
    python3 10-support/01-scripts/synapse.py ask "Analyze the new security logs and summarize findings"
    ```
2.  **Wait for Pulse**: The `NeuralPulsar` (running in background) will pick this up in the next 5-min cycle.
3.  **View Result**: Check `09-output/` for the generated report.

---

## 3. Best Practices for OpenCode/Claude Code

### 3.1 File Creation
*   **ALWAYS** check `.layermap.yaml` in the target directory.
*   **ALWAYS** add the standard frontmatter to Markdown files:
    ```yaml
    ---
    Type: RFC/Protocol/Knowledge
    Status: DRAFT
    Owner: @Prime
    Layer: L[X]
    ---
    ```

### 3.2 Coding Standards
*   If you write a new Python script in `10-support/01-scripts/`, make it **stateless**.
*   If it becomes useful, the **Evolution Engine** will automatically promote it to a Formal Skill. You don't need to register it manually.

### 3.3 Handling Conflicts
If you see `GovernanceViolation` logs or the system reverts your changes:
1.  You likely violated **Rule-R** (Resource) or **Rule-T** (Time).
2.  **Fix**: Add an `INT0` override flag to your metadata or use the `interrupt_queue.json` to pause the Governor temporarily.

---

## 4. Quick Reference: The Operator's Toolkit

| Goal | Command (Run in OpenCode/Claude) |
| :--- | :--- |
| **Start System** | `python3 08-infrastructure/02-systems/pao/neural_pulsar_daemon.py &` |
| **Check Health** | `./brain status` |
| **Issue Command** | `./brain ask "..."` |
| **Force Sync** | `python3 10-support/01-scripts/consistency_audit.py` |
| **Emergency Stop** | `echo '{"level": 0, "action": "HALT"}' > 07-memory/02-state/interrupt_queue.json` |

---

**Remember**: You are the Architect. SharedBrain is the Builder. You design; it lives.