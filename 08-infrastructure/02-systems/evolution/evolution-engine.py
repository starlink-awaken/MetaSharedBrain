import hashlib
import json
import re
import uuid
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT_DIR = Path(__file__).parent.parent.parent.parent.resolve()


class EvolutionEngine:
    """
    Analyzes feedback from 07-memory/06-feedback/ to identify patterns
    and hypothesize new Skills as DRAFT registrations.

    Epoch 3 capability: self-growing skill ecosystem.
    """

    def __init__(self):
        self.feedback_dir = ROOT_DIR / "07-memory/06-feedback"
        self.skills_dir = ROOT_DIR / "08-infrastructure/02-systems/skillforge/registry/community"
        self.capability_matrix = (
            ROOT_DIR / "08-infrastructure/02-systems/skillforge/capability-matrix.json"
        )
        self.pattern_threshold = 2  # Minimum occurrences to trigger hypothesis

    def run_cycle(self):
        """Main evolution cycle: extract patterns → hypothesize skills → register."""
        print("🧬 [EvolutionEngine] Starting evolution cycle (Epoch 3)...")

        # Phase 1: Extract patterns from feedback
        patterns = self._extract_patterns()

        if not patterns:
            print("  ℹ️  No significant patterns detected in feedback.")
            print("✅ [EvolutionEngine] Evolution cycle complete.")
            return

        print(f"  📊 Detected {len(patterns)} pattern(s) with frequency ≥ {self.pattern_threshold}")

        # Phase 2: Hypothesize new skills for recurring patterns
        new_skills = []
        for pattern_name, frequency, evidence in patterns:
            skill = self._hypothesize_skill(pattern_name, frequency, evidence)
            if skill:
                new_skills.append(skill)

        # Phase 3: Register skills in DRAFT status
        if new_skills:
            self._register_skills(new_skills)

        print(
            f"✅ [EvolutionEngine] Evolution cycle complete. {len(new_skills)} new skill(s) registered in DRAFT."
        )

    def _extract_patterns(self) -> list[tuple]:
        """
        Scan 07-memory/06-feedback/ for DELIVERY reports.
        Extract lessons_learned and suggestions.
        Return: List[(pattern_name, frequency, evidence_list)]
        """
        if not self.feedback_dir.exists():
            return []

        pattern_counter = Counter()
        pattern_evidence = {}

        # Scan for DELIVERY reports
        for report_file in self.feedback_dir.glob("*.json"):
            try:
                with open(report_file, encoding="utf-8") as f:
                    report = json.load(f)

                # Look for DELIVERY status and extract suggestions
                if (
                    report.get("status") == "DELIVERY"
                    or "delivery" in report.get("type", "").lower()
                ):
                    # Extract lessons learned
                    for lesson in report.get("lessons_learned", []):
                        pattern_name = self._normalize_pattern(lesson)
                        if pattern_name:
                            pattern_counter[pattern_name] += 1
                            if pattern_name not in pattern_evidence:
                                pattern_evidence[pattern_name] = []
                            pattern_evidence[pattern_name].append(
                                {"source": report_file.name, "evidence": lesson}
                            )

                    # Extract suggestions (which often indicate needed skills)
                    for suggestion in report.get("suggestions", []):
                        pattern_name = self._normalize_pattern(suggestion)
                        if pattern_name:
                            pattern_counter[pattern_name] += 1
                            if pattern_name not in pattern_evidence:
                                pattern_evidence[pattern_name] = []
                            pattern_evidence[pattern_name].append(
                                {"source": report_file.name, "evidence": suggestion}
                            )
            except (OSError, json.JSONDecodeError) as e:
                print(f"  ⚠️  Error reading {report_file.name}: {e}")
                continue

        # Filter patterns that meet threshold
        significant_patterns = [
            (pattern_name, count, pattern_evidence.get(pattern_name, []))
            for pattern_name, count in pattern_counter.items()
            if count >= self.pattern_threshold
        ]

        return sorted(significant_patterns, key=lambda x: x[1], reverse=True)

    def _normalize_pattern(self, text: str) -> str | None:
        """
        Convert free-form text to a normalized pattern name.
        Examples:
        - "Need better code review" → "code-review"
        - "Missing documentation sync" → "documentation-sync"
        - "AutoFix for common issues" → "auto-fix"
        """
        if not text or len(text) < 5:
            return None

        pattern = text.lower()
        pattern = re.sub(r"[^\w\s-]", "", pattern)

        stopwords = {
            "need",
            "better",
            "missing",
            "would",
            "should",
            "implement",
            "build",
            "create",
            "improve",
            "fix",
            "scale",
            "as",
            "for",
            "to",
            "in",
            "on",
            "is",
            "the",
            "a",
            "and",
            "or",
            "be",
            "have",
            "this",
            "that",
            "skill",
            "capability",
            "prs",
            "cycle",
            "all",
            "hook",
            "teams",
            "across",
            "systems",
            "knowledge",
            "base",
            "feedback",
            "development",
            "accelerate",
            "many",
            "prevents",
            "integrate",
            "add",
        }

        filtered_words = []
        for word in pattern.split():
            if word not in stopwords and len(word) > 2:
                filtered_words.append(word)

        pattern = "-".join(filtered_words)

        return pattern if pattern and len(pattern) > 2 else None

    def _hypothesize_skill(
        self, pattern_name: str, frequency: int, evidence: list[dict]
    ) -> dict | None:
        """
        Hypothesis a new Skill based on recurring pattern.
        Returns Skill metadata ready for registration, or None if not viable.
        """
        print(f"  → Hypothesizing Skill: {pattern_name} (frequency: {frequency})")

        skill_id = hashlib.sha256(f"skill-{pattern_name}".encode()).hexdigest()[:8]

        skill = {
            "metadata": {
                "id": skill_id,
                "name": self._humanize_name(pattern_name),
                "version": "0.1.0-draft",
                "namespace": self._infer_namespace(pattern_name),
                "author": "@EvolutionEngine",
                "organization": "SharedBrain",
                "created_at": datetime.now(timezone.utc).isoformat(),
                "updated_at": datetime.now(timezone.utc).isoformat(),
            },
            "description": self._infer_description(pattern_name, frequency, evidence),
            "keywords": [pattern_name.replace("-", "_")],
            "spec": {
                "runtime": "Python",
                "version": "3.9+",
                "dependencies": [],
                "entrypoint": f"handle_{pattern_name.replace('-', '_')}",
                "provides_capability": {
                    "id": str(uuid.uuid4()),
                    "name": pattern_name,
                    "version": "0.1.0-draft",
                },
            },
            "metrics": {
                "frequency_in_feedback": frequency,
                "evidence_count": len(evidence),
            },
            "marketplace": {
                "registry": "community",
                "visibility": "unlisted",
                "featured": False,
                "status": "DRAFT",  # CRITICAL: Never bypass DRAFT for auto-generated skills
            },
            "security": {
                "sandbox_level": "STRICT",
                "code_review": {
                    "status": "PENDING",
                    "reviewer": None,
                    "review_date": None,
                },
            },
            "evidence": evidence[:3],  # Include top 3 evidence items
        }

        return skill

    def _humanize_name(self, pattern_name: str) -> str:
        """Convert kebab-case to Title Case."""
        return " ".join(word.capitalize() for word in pattern_name.split("-"))

    def _infer_namespace(self, pattern_name: str) -> str:
        """Infer skill namespace based on pattern keywords."""
        keywords = {
            "review": "qa/code-review",
            "document": "documentation/sync",
            "test": "qa/testing",
            "auto": "automation/core",
            "lint": "qa/lint",
            "format": "code/formatting",
            "deploy": "devops/deployment",
            "monitor": "devops/monitoring",
        }

        for keyword, namespace in keywords.items():
            if keyword in pattern_name:
                return namespace

        return "utilities/experimental"

    def _infer_description(self, pattern_name: str, frequency: int, evidence: list[dict]) -> str:
        """Generate description from pattern and evidence."""
        examples = "\n".join([f"- {e['evidence']}" for e in evidence[:2]])

        return f"""Auto-generated hypothesis by EvolutionEngine (Epoch 3).

Detected {frequency} occurrences of this pattern in system feedback:

{examples}

**Status:** DRAFT - Requires design review and implementation.
**Next Steps:**
1. Validate pattern relevance with system Board
2. Design Skill interface and implementation
3. Integrate with existing capabilities
4. Move to REVIEW status when ready
"""

    def _register_skills(self, skills: list[dict]):
        """Register hypothesized skills in community registry with DRAFT status."""
        self.skills_dir.mkdir(parents=True, exist_ok=True)

        for skill in skills:
            skill_name = skill["metadata"]["id"]
            skill_file = self.skills_dir / f"{skill_name}.json"

            # Don't overwrite existing skills
            if skill_file.exists():
                print(f"  ⚠️  Skill {skill_name} already exists. Skipping.")
                continue

            try:
                with open(skill_file, "w", encoding="utf-8") as f:
                    json.dump(skill, f, indent=2, ensure_ascii=False)
                print(f"  ✅ Registered DRAFT skill: {skill['metadata']['name']} → {skill_file}")
            except OSError as e:
                print(f"  ❌ Failed to register skill {skill_name}: {e}")
                continue

            # Update capability matrix
            self._update_capability_matrix(skill)

    def _update_capability_matrix(self, skill: dict):
        """Add new skill hypothesis to capability-matrix.json."""
        if not self.capability_matrix.exists():
            capability_data = {}
        else:
            try:
                with open(self.capability_matrix, encoding="utf-8") as f:
                    capability_data = json.load(f)
            except (OSError, json.JSONDecodeError):
                capability_data = {}

        skill_key = skill["metadata"]["name"].lower().replace(" ", "-")
        capability_data[skill_key] = {
            "name": skill["metadata"]["name"],
            "status": "DRAFT",
            "author": "@EvolutionEngine",
            "description": skill["description"].split("\n")[0],
            "hypothesis_id": skill["metadata"]["id"],
            "frequency": skill["metrics"]["frequency_in_feedback"],
        }

        try:
            with open(self.capability_matrix, "w", encoding="utf-8") as f:
                json.dump(capability_data, f, indent=2, ensure_ascii=False)
        except OSError as e:
            print(f"  ⚠️  Failed to update capability matrix: {e}")

    def update_gene_parameters(self, memory, agent_id: str, gene_id: str):
        """
        Implements Synaptic Plasticity (RFC-014).
        Adjusts GENE logic parameters based on recent transaction utility and feedback.
        """
        print(f"🧬 [SKILLRL] Analyzing synaptic plasticity for {agent_id} -> {gene_id}")

        # 1. Fetch recent transactions for this agent
        history = memory.get_transaction_history(agent_id, limit=5)
        if not history:
            return

        # 2. Extract utility and performance metrics
        # (Assuming utility score is part of the transaction record or linked via economy logs)
        # For MVP, we use delta as a proxy for success
        success_signals = [h['delta'] for h in history if h['delta'] > 0]
        efficiency = len(success_signals) / len(history)

        # 3. Calculate adjustment
        # If efficiency is high, we can increase 'max_iterations' or 'recursion_depth'
        # If efficiency is low, we decrease them to save EU
        adjustment = 1 if efficiency > 0.8 else -1 if efficiency < 0.4 else 0

        if adjustment != 0:
            print(f"  → Adjusting gene {gene_id} plasticity: {adjustment:+d}")
            # Update fragment content (parameter part) in DB
            # This is a symbolic implementation - in production, we'd update a specific metadata field
            memory.execute_write(
                "UPDATE gene_fragments SET priority = priority + ? WHERE gene_id = ?",
                (adjustment, gene_id)
            )

            # Re-sign fragments if content changed (not needed for priority update)


if __name__ == "__main__":
    engine = EvolutionEngine()
    engine.run_cycle()
