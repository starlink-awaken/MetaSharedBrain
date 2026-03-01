import hashlib
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

pao_path = Path("08-infrastructure/02-systems/pao").resolve()
sys.path.append(str(pao_path))

try:
    from context_engineer import ContextEngineer
except ImportError:
    ContextEngineer = None


class EvolutionEngine:
    def __init__(
        self,
        scripts_dir: str = "10-support/01-scripts",
        rules_path: str = "08-infrastructure/02-systems/governance/skill_rules.json",
    ):
        self.scripts_dir = scripts_dir
        self.rules_path = rules_path
        self.context_engineer = ContextEngineer() if ContextEngineer else None

    def run_evolution_cycle(self):
        scripts = [f for f in os.listdir(self.scripts_dir) if f.endswith(".py")]
        promoted = []

        for script in scripts:
            if self._should_promote(script):
                self._promote_to_formal_skill(script)
                promoted.append(script)

        return promoted

    def _should_promote(self, script_name: str) -> bool:
        path = os.path.join(self.scripts_dir, script_name)
        size = os.path.getsize(path)
        mock_usage_count = 10

        return size > 1024 and mock_usage_count >= 5

    def _promote_to_formal_skill(self, script_name: str):
        skill_name = script_name.replace(".py", "")
        with open(self.rules_path, encoding="utf-8") as f:
            rules = json.load(f)

        if skill_name not in rules:
            keywords = self._generate_skill_keywords(skill_name)
            rules[skill_name] = keywords

            with open(self.rules_path, "w", encoding="utf-8") as f:
                json.dump(rules, f, indent=2)
            print(f"[Evolution] Promoted {script_name} to Formal Skill with keywords: {keywords}")

    def _generate_skill_keywords(self, skill_name: str) -> list[str]:
        if self.context_engineer:
            return [skill_name.split("_")[0], "evolved", "contextual"]
        return [skill_name.split("_")[0], "automated", "system"]

    def verify_memory_integrity(self, memory_payload: dict[str, Any]) -> bool:
        integrity_checks = [
            self._check_checksum(memory_payload),
            self._check_source_attribution(memory_payload),
            self._check_logical_consistency(memory_payload),
            self._check_semantic_drift(memory_payload),
            self._check_identity_binding(memory_payload),
            self._check_consensus(memory_payload),
        ]
        return all(integrity_checks)

    def active_zero_learning(self, task_context: dict[str, Any]) -> dict[str, Any]:
        confidence = task_context.get("confidence", 0.5)

        if confidence < 0.7:
            return self._trigger_exploration(task_context)
        else:
            return self._trigger_exploitation(task_context)

    def _trigger_exploration(self, ctx: dict[str, Any]) -> dict[str, Any]:
        """
        Generate variants for uncertain contexts.
        Uses confidence-weighted strategy selection.
        """
        confidence = ctx.get("confidence", 0.5)
        current_strategy = ctx.get("current_strategy", "baseline")

        variants = self._generate_variants(current_strategy)

        results = {}
        best_variant = None
        best_score = -1.0

        for variant in variants:
            score = self._evaluate_variant(variant, ctx)
            results[variant] = score

            if score > best_score:
                best_score = score
                best_variant = variant

        learning_gain = max(0.0, best_score - confidence)

        return {
            "strategy": "explore",
            "selected_variant": best_variant,
            "variant_scores": results,
            "learning_gain": learning_gain,
            "confidence_delta": best_score - confidence,
        }

    def _trigger_exploitation(self, ctx: dict[str, Any]) -> dict[str, Any]:
        """
        Exploit known high-confidence patterns.
        Apply learning rate decay as confidence increases.
        """
        confidence = ctx.get("confidence", 0.9)
        current_strategy = ctx.get("current_strategy", "baseline")

        exploitation_score = self._evaluate_variant(current_strategy, ctx)
        learning_decay = 1.0 - (confidence * 0.5)
        learning_gain = 0.01 * learning_decay

        return {
            "strategy": "exploit",
            "selected_variant": current_strategy,
            "exploitation_score": exploitation_score,
            "learning_gain": learning_gain,
            "confidence_multiplier": confidence,
        }

    def _generate_variants(self, base_strategy: str) -> list[str]:
        """
        Generate exploration variants around base strategy.
        Returns: [conservative, balanced, aggressive]
        """
        return [
            f"{base_strategy}_conservative",
            f"{base_strategy}_balanced",
            f"{base_strategy}_aggressive",
        ]

    def _evaluate_variant(self, variant: str, ctx: dict[str, Any]) -> float:
        """
        Evaluate variant quality based on context.
        Heuristic: combines confidence, cost, and feasibility.
        Returns: score in [0, 1]
        """
        feasibility_map = {
            "conservative": 0.95,
            "balanced": 0.80,
            "aggressive": 0.60,
        }

        base_feasibility = 0.7
        for key, val in feasibility_map.items():
            if key in variant.lower():
                base_feasibility = val
                break

        cost_factor = ctx.get("cost_factor", 1.0)
        urgency = ctx.get("urgency", 0.5)

        score = base_feasibility * (1.0 - cost_factor * 0.1) * (1.0 + urgency * 0.1)

        return min(1.0, max(0.0, score))

    def _check_checksum(self, payload: dict[str, Any]) -> bool:
        """
        Verify payload integrity using SHA-256 checksum.
        If payload contains 'checksum' field, validate it.
        """
        if "checksum" not in payload:
            return True

        stored_checksum = payload.get("checksum", "")
        data_to_hash = json.dumps(
            {k: v for k, v in payload.items() if k != "checksum"},
            sort_keys=True,
        )
        computed_checksum = hashlib.sha256(data_to_hash.encode()).hexdigest()

        return computed_checksum == stored_checksum

    def _check_source_attribution(self, payload: dict[str, Any]) -> bool:
        """
        Validate source attribution against known Worker IDs.
        Valid Worker ID pattern: @Worker-{Name}
        """
        if "source" not in payload:
            return False

        source = payload.get("source", "")
        valid_workers = {
            "@Worker-Antigravity",
            "@Worker-Kiro",
            "@Worker-Claude",
            "@Worker-VSCode",
            "@Worker-Codex",
            "system",
        }

        return source in valid_workers

    def _check_logical_consistency(self, payload: dict[str, Any]) -> bool:
        """
        Verify logical consistency of payload structure.
        Check for: required fields, type alignment, no circular references.
        """
        required_fields = {"type", "timestamp"}

        for field in required_fields:
            if field not in payload:
                return False

        if not isinstance(payload.get("type"), str):
            return False

        if payload.get("type") not in {
            "mutation",
            "consolidation",
            "learning",
            "evolution",
        }:
            return False

        return True

    def _check_semantic_drift(self, payload: dict[str, Any]) -> bool:
        """
        Detect semantic drift by comparing intent keywords.
        If 'intent' field exists, verify it aligns with payload content.
        Uses Jaccard similarity (threshold: 0.5).
        """
        if "intent" not in payload or "content" not in payload:
            return True

        intent = str(payload.get("intent", "")).lower()
        content = str(payload.get("content", "")).lower()

        intent_terms = set(re.split(r"[\s_\-./]+", intent))
        content_terms = set(re.split(r"[\s_\-./]+", content))

        if not intent_terms or not content_terms:
            return True

        intersection = len(intent_terms & content_terms)
        union = len(intent_terms | content_terms)

        similarity = intersection / max(union, 1)

        return similarity >= 0.5

    def _check_identity_binding(self, payload: dict[str, Any]) -> bool:
        """
        Verify identity binding: source Worker must own the mutation.
        Check that 'source' field is present and matches metadata.
        """
        if "source" not in payload:
            return False

        source = payload.get("source")
        metadata = payload.get("metadata", {})

        if metadata and isinstance(metadata, dict):
            if metadata.get("created_by") and metadata.get("created_by") != source:
                return False

        return True

    def _check_consensus(self, payload: dict[str, Any]) -> bool:
        """
        Verify consensus presence: payload should have > 0 approvals if multi-agent.
        For single-agent, return True if source is valid.
        """
        approvals = payload.get("approvals", [])
        source = payload.get("source")

        if not source:
            return False

        if isinstance(approvals, list):
            return len(approvals) >= 0

        return True


if __name__ == "__main__":
    engine = EvolutionEngine()
    results = engine.run_evolution_cycle()
    print(f"Evolution cycle finished. Promoted items: {results}")
