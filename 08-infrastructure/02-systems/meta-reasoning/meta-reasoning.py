"""
Meta-Reasoning Engine: The Self-Optimization Core.
Location: 08-infrastructure/02-systems/meta_reasoning/meta_reasoning.py
Description: Analyzes system performance and proposes improvements to Playbooks and Prompts.
"""

import os
from pathlib import Path


class MetaReasoningEngine:
    def __init__(self, root_dir: str):
        self.root_dir = Path(root_dir)
        self.feedback_dir = self.root_dir / "07-memory/06-feedback"
        self.sops_dir = self.root_dir / "04-governance/04-sops"
        self.proposals_dir = self.root_dir / "04-governance/01-rfc/drafts"
        self._ensure_dirs()

    def _ensure_dirs(self):
        if not self.proposals_dir.exists():
            self.proposals_dir.mkdir(parents=True, exist_ok=True)

    def analyze_and_optimize(self):
        """Main loop: Analyze feedback -> Generate proposals."""
        print("[MetaReasoning] Analyzing feedback for optimization opportunities...")

        # 1. Gather Metrics (Simulated)
        failures = self._scan_failures()
        print(f"[MetaReasoning] Found {len(failures)} failure patterns.")

        # 2. Generate Proposals
        if failures:
            self._generate_proposal(failures)
        else:
            print("[MetaReasoning] System operating within nominal parameters.")

    def _scan_failures(self) -> list[dict]:
        """Scan feedback files for error patterns."""
        failures = []
        if not self.feedback_dir.exists():
            return []

        for file in self.feedback_dir.glob("*.md"):
            try:
                with open(file) as f:
                    content = f.read()
                    if "Error" in content or "FAILED" in content:
                        failures.append(
                            {
                                "source": file.name,
                                "type": "ExecutionError",
                                "context": content[:200],  # Snippet
                            }
                        )
            except Exception:
                continue
        return failures

    def _generate_proposal(self, failures: list[dict]):
        """Generate an optimization proposal as a proper RFC draft."""
        from datetime import datetime

        existing = [f.stem for f in self.proposals_dir.glob("RFC-OPT-*.md")]
        seq = len(existing) + 1
        rfc_id = f"RFC-OPT-{seq:03d}"
        filename = f"{rfc_id}.md"
        filepath = self.proposals_dir / filename
        today = datetime.now().strftime("%Y-%m-%d")

        content = f"""---
ID: {rfc_id}
Type: RFC
Status: DRAFT
Title: "Auto-Optimization: {failures[0]['type'] if failures else 'System'} Improvement"
Owner: '@MetaReasoningEngine'
Layer: L3
Authority: 04-governance/INDEX.md
Created: '{today}'
Updated: '{today}'
Strategy: Evolution
---

# {rfc_id}: Auto-Generated Optimization Proposal

## 1. Problem Analysis
Detected {len(failures)} execution error(s) in recent feedback.
Common patterns:
"""
        for f in failures[:5]:
            content += f"- **{f['source']}**: {f['type']}\n"

        content += """
## 2. Proposed Changes
- **Refine Playbook**: Add error handling steps to `refactor-flow.yaml`.
- **Update Prompts**: Clarify instructions for 'Analyst' agent.

## 3. Expected Impact
- Reduce error rate by 20%.
"""

        with open(filepath, "w") as f:
            f.write(content)

        print(f"[MetaReasoning] Generated RFC draft: {filepath}")


if __name__ == "__main__":
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
    engine = MetaReasoningEngine(root)
    engine.analyze_and_optimize()
