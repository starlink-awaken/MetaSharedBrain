import ast
import logging
from pathlib import Path

from semantic_mapping_models import (
    BindingEvidence,
    SemanticBinding,
    VerificationMethod,
)

logger = logging.getLogger(__name__)


class SemanticMappingVerifier:
    """
    Verifies semantic bindings using multiple verification methods.

    Supports: code_analysis, runtime_state, consistency_check, exemplar_lookup,
    behavioral, formal_proof, audit_log.
    """

    def __init__(self):
        self.verification_cache = {}
        self.evidence_log = []

    def verify_binding(self, binding: SemanticBinding, root_dir: str = ".") -> bool:
        binding_key = f"{binding.meta_pattern_id}→{binding.impl_node_id}"

        if binding_key in self.verification_cache:
            return self.verification_cache[binding_key]

        result = self._verify_by_method(binding, root_dir)
        self.verification_cache[binding_key] = result

        return result

    def _verify_by_method(self, binding: SemanticBinding, root_dir: str) -> bool:
        method = binding.verification_method

        if method == VerificationMethod.CODE_ANALYSIS:
            return self._verify_code_analysis(binding, root_dir)
        elif method == VerificationMethod.RUNTIME_STATE:
            return self._verify_runtime_state(binding, root_dir)
        elif method == VerificationMethod.CONSISTENCY_CHECK:
            return self._verify_consistency_check(binding)
        elif method == VerificationMethod.EXEMPLAR_LOOKUP:
            return self._verify_exemplar_lookup(binding)
        elif method == VerificationMethod.BEHAVIORAL:
            return self._verify_behavioral(binding, root_dir)
        elif method == VerificationMethod.FORMAL_PROOF:
            return self._verify_formal_proof(binding)
        elif method == VerificationMethod.AUDIT_LOG:
            return self._verify_audit_log(binding, root_dir)
        else:
            logger.warning(f"Unknown verification method: {method}")
            return False

    def _verify_code_analysis(self, binding: SemanticBinding, root_dir: str) -> bool:
        try:
            file_path = (
                Path(root_dir) / binding.impl_node_id.split(":")[0].replace(".", "/") + ".py"
            )

            if not file_path.exists():
                logger.warning(f"Implementation file not found: {file_path}")
                return False

            with open(file_path) as f:
                content = f.read()

            tree = ast.parse(content)
            node_name = binding.impl_node_id.split(":")[-1]

            for node in ast.walk(tree):
                if hasattr(node, "name") and node.name == node_name:
                    logger.info(f"Found implementation node: {binding.impl_node_id}")
                    self.evidence_log.append(
                        BindingEvidence(
                            binding_id=f"{binding.meta_pattern_id}→{binding.impl_node_id}",
                            evidence_type="code_snippet",
                            source=str(file_path),
                            confidence_delta=0.1,
                            description=f"Found {node_name} in {file_path}",
                        )
                    )
                    return True

            logger.warning(f"Node {node_name} not found in {file_path}")
            return False

        except Exception as e:
            logger.error(f"Code analysis verification failed: {e}")
            return False

    def _verify_runtime_state(self, binding: SemanticBinding, root_dir: str) -> bool:
        try:
            file_path = (
                Path(root_dir) / binding.impl_node_id.split(":")[0].replace(".", "/") + ".py"
            )

            if not file_path.exists():
                return False

            with open(file_path) as f:
                content = f.read()

            if "@semantic-binding-layer" in content:
                logger.info(f"Found semantic binding annotations in {file_path}")
                return True

            return False

        except Exception as e:
            logger.error(f"Runtime state verification failed: {e}")
            return False

    def _verify_consistency_check(self, binding: SemanticBinding) -> bool:
        confidence_valid = 0.0 <= binding.confidence <= 1.0
        binding_type_valid = binding.binding_type is not None
        evidence_valid = len(binding.evidence) > 0

        result = confidence_valid and binding_type_valid and evidence_valid

        if not result:
            logger.warning(
                f"Consistency check failed for {binding.meta_pattern_id}: "
                f"confidence_valid={confidence_valid}, "
                f"binding_type_valid={binding_type_valid}, "
                f"evidence_valid={evidence_valid}"
            )

        return result

    def _verify_exemplar_lookup(self, binding: SemanticBinding) -> bool:
        if binding.impl_node_id.startswith("cortex.py:Cortex"):
            return True
        if binding.impl_node_id.startswith("matrix.py:Edge"):
            return True
        if binding.impl_node_id.startswith("judge.py:Judge"):
            return True

        return False

    def _verify_behavioral(self, binding: SemanticBinding, root_dir: str) -> bool:
        try:
            file_path = (
                Path(root_dir) / binding.impl_node_id.split(":")[0].replace(".", "/") + ".py"
            )

            if not file_path.exists():
                return False

            with open(file_path) as f:
                content = f.read()

            tree = ast.parse(content)

            for node in ast.walk(tree):
                if isinstance(node, ast.ClassDef):
                    if hasattr(node, "body"):
                        if len(node.body) > 0:
                            logger.info(f"Found behavioral implementation: {binding.impl_node_id}")
                            return True

            return False

        except Exception as e:
            logger.error(f"Behavioral verification failed: {e}")
            return False

    def _verify_formal_proof(self, binding: SemanticBinding) -> bool:
        if len(binding.evidence) > 2:
            logger.info(f"Sufficient evidence for formal proof: {binding.impl_node_id}")
            return True

        logger.warning(f"Insufficient evidence for formal proof: {binding.impl_node_id}")
        return False

    def _verify_audit_log(self, binding: SemanticBinding, root_dir: str) -> bool:
        try:
            git_path = Path(root_dir) / ".git"
            if git_path.exists():
                logger.info(f"Git history available for audit: {binding.impl_node_id}")
                return True
        except Exception as e:
            logger.warning(f"Could not access audit log: {e}")

        return False

    def verify_all_bindings(
        self, bindings: list[SemanticBinding], root_dir: str = "."
    ) -> dict[str, bool]:
        results = {}
        for binding in bindings:
            binding_key = f"{binding.meta_pattern_id}→{binding.impl_node_id}"
            results[binding_key] = self.verify_binding(binding, root_dir)

        return results

    def generate_verification_report(
        self, bindings: list[SemanticBinding], root_dir: str = "."
    ) -> dict:
        results = self.verify_all_bindings(bindings, root_dir)

        verified_count = sum(1 for v in results.values() if v)
        total_count = len(results)
        pass_rate = verified_count / total_count if total_count > 0 else 0.0

        return {
            "total_bindings": total_count,
            "verified_bindings": verified_count,
            "pass_rate": pass_rate,
            "verification_results": results,
            "evidence_log": [
                {
                    "binding_id": e.binding_id,
                    "evidence_type": e.evidence_type,
                    "source": e.source,
                    "confidence_delta": e.confidence_delta,
                    "description": e.description,
                }
                for e in self.evidence_log
            ],
        }

    def get_weak_bindings(
        self, bindings: list[SemanticBinding], threshold: float = 0.7
    ) -> list[SemanticBinding]:
        return [b for b in bindings if b.confidence < threshold]

    def get_unverified_bindings(
        self, bindings: list[SemanticBinding], root_dir: str = "."
    ) -> list[SemanticBinding]:
        results = self.verify_all_bindings(bindings, root_dir)
        unverified = []

        for binding in bindings:
            binding_key = f"{binding.meta_pattern_id}→{binding.impl_node_id}"
            if not results.get(binding_key, False):
                unverified.append(binding)

        return unverified
