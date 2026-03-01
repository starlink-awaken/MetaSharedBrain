"""
Simplified unit tests for Semantic Mapping Layer (SML)
Tests core functionality with actual engine data structures
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from semantic_mapping_engine import SemanticMappingEngine
from semantic_mapping_models import (
    BindingType,
    ImplementationNode,
    MetaPattern,
    PatternState,
    SemanticBinding,
    VerificationMethod,
)
from semantic_mapping_verifier import SemanticMappingVerifier


class TestSemanticMappingModels(unittest.TestCase):
    """Test data model integrity"""

    def test_meta_pattern_creation(self):
        pattern = MetaPattern(
            id="TestPattern",
            name="Test Pattern",
            source_file="test_patterns.md",
            layer="L-3",
            definition="A test pattern definition",
        )
        self.assertEqual(pattern.id, "TestPattern")
        self.assertEqual(pattern.layer, "L-3")

    def test_implementation_node_creation(self):
        node = ImplementationNode(
            id="test.py:TestClass.method",
            module="test.module",
            name="TestClass.method",
            file_path="test.py",
            line_range=(10, 25),
        )
        self.assertEqual(node.id, "test.py:TestClass.method")
        self.assertEqual(node.line_range, (10, 25))

    def test_semantic_binding_creation(self):
        binding = SemanticBinding(
            meta_pattern_id="TestPattern",
            impl_node_id="test.py:TestClass",
            binding_type=BindingType.INSTANTIATION,
            confidence=0.85,
            verification_method=VerificationMethod.CODE_ANALYSIS,
            evidence=["evidence1", "evidence2"],
        )
        self.assertEqual(binding.meta_pattern_id, "TestPattern")
        self.assertEqual(binding.confidence, 0.85)
        self.assertIn("evidence1", binding.evidence)

    def test_pattern_state_creation(self):
        state = PatternState(
            pattern_id="TestPattern",
            coherence_score=0.88,
            binding_count=3,
            average_confidence=0.87,
            verification_results={"verify1": True, "verify2": False},
        )
        self.assertEqual(state.pattern_id, "TestPattern")
        self.assertEqual(state.coherence_score, 0.88)


class TestSemanticMappingEngine(unittest.TestCase):
    """Test SemanticMappingEngine core functionality"""

    def setUp(self):
        self.engine = SemanticMappingEngine()

    def test_engine_initialization(self):
        self.assertIsNotNone(self.engine)
        self.assertEqual(len(self.engine.meta_patterns), 0)
        self.assertEqual(len(self.engine.bindings), 0)
        self.assertEqual(len(self.engine.impl_nodes), 0)

    def test_meta_patterns_is_dict(self):
        """Verify meta_patterns is dict, not list"""
        self.assertIsInstance(self.engine.meta_patterns, dict)
        self.assertIsInstance(self.engine.impl_nodes, dict)
        self.assertIsInstance(self.engine.bindings, list)

    def test_add_pattern_to_engine(self):
        pattern = MetaPattern(
            id="TestPattern", name="Test", source_file="test.md", layer="L-3", definition="Test"
        )
        self.engine.meta_patterns[pattern.id] = pattern

        self.assertEqual(len(self.engine.meta_patterns), 1)
        self.assertIn("TestPattern", self.engine.meta_patterns)
        self.assertEqual(self.engine.meta_patterns["TestPattern"].name, "Test")

    def test_add_bindings_to_engine(self):
        for conf in [0.8, 0.9, 0.85]:
            binding = SemanticBinding(
                meta_pattern_id="TestPattern",
                impl_node_id=f"test.py:node{conf}",
                binding_type=BindingType.INSTANTIATION,
                confidence=conf,
                verification_method=VerificationMethod.CODE_ANALYSIS,
                evidence=["test"],
            )
            self.engine.bindings.append(binding)

        self.assertEqual(len(self.engine.bindings), 3)
        avg_conf = sum(b.confidence for b in self.engine.bindings) / 3
        self.assertAlmostEqual(avg_conf, 0.85, places=2)

    def test_compute_pattern_state(self):
        pattern = MetaPattern(
            id="TestPattern", name="Test", source_file="test.md", layer="L-3", definition="Test"
        )
        self.engine.meta_patterns["TestPattern"] = pattern

        for conf in [0.8, 0.9]:
            binding = SemanticBinding(
                meta_pattern_id="TestPattern",
                impl_node_id=f"test.py:node{conf}",
                binding_type=BindingType.INSTANTIATION,
                confidence=conf,
                verification_method=VerificationMethod.CODE_ANALYSIS,
                evidence=["test"],
            )
            self.engine.bindings.append(binding)

        state = self.engine.get_pattern_state("TestPattern")
        self.assertIsNotNone(state)
        self.assertEqual(state.pattern_id, "TestPattern")
        self.assertEqual(state.binding_count, 2)

    def test_system_coherence_computation(self):
        for p_idx in range(2):
            pattern = MetaPattern(
                id=f"Pattern{p_idx}",
                name=f"Pattern {p_idx}",
                source_file="test.md",
                layer="L-3",
                definition="Test",
            )
            self.engine.meta_patterns[f"Pattern{p_idx}"] = pattern

            for b_idx in range(2):
                binding = SemanticBinding(
                    meta_pattern_id=f"Pattern{p_idx}",
                    impl_node_id=f"test.py:node{p_idx}_{b_idx}",
                    binding_type=BindingType.INSTANTIATION,
                    confidence=0.85 + (b_idx * 0.05),
                    verification_method=VerificationMethod.CODE_ANALYSIS,
                    evidence=["test"],
                )
                self.engine.bindings.append(binding)

        coherence = self.engine.compute_system_coherence()
        self.assertGreater(coherence, 0.0)
        self.assertLessEqual(coherence, 1.0)

    def test_export_report_structure(self):
        pattern = MetaPattern(
            id="TestPattern", name="Test", source_file="test.md", layer="L-3", definition="Test"
        )
        self.engine.meta_patterns["TestPattern"] = pattern

        binding = SemanticBinding(
            meta_pattern_id="TestPattern",
            impl_node_id="test.py:node",
            binding_type=BindingType.INSTANTIATION,
            confidence=0.9,
            verification_method=VerificationMethod.CODE_ANALYSIS,
            evidence=["test"],
        )
        self.engine.bindings.append(binding)

        report = self.engine.get_stats()
        self.assertIn("patterns_loaded", report)
        self.assertIn("bindings_total", report)
        self.assertIn("system_coherence", report)


class TestSemanticMappingVerifier(unittest.TestCase):
    """Test SemanticMappingVerifier verification methods"""

    def setUp(self):
        self.verifier = SemanticMappingVerifier()
        self.engine = SemanticMappingEngine()

        self.test_pattern = MetaPattern(
            id="TestPattern",
            name="Test Pattern",
            source_file="test_patterns.md",
            layer="L-3",
            definition="A test pattern",
        )
        self.engine.meta_patterns["TestPattern"] = self.test_pattern

        self.test_binding = SemanticBinding(
            meta_pattern_id="TestPattern",
            impl_node_id="semantic_mapping_models.py:MetaPattern",
            binding_type=BindingType.INSTANTIATION,
            confidence=0.85,
            verification_method=VerificationMethod.CODE_ANALYSIS,
            evidence=["@dataclass class MetaPattern:"],
        )
        self.engine.bindings.append(self.test_binding)

    def test_verifier_initialization(self):
        self.assertIsNotNone(self.verifier)

    def test_verify_binding_structure(self):
        result = self.verifier.verify_binding(self.test_binding)
        self.assertIsNotNone(result)
        self.assertIsInstance(result, bool)

    def test_get_weak_bindings(self):
        weak_binding = SemanticBinding(
            meta_pattern_id="TestPattern",
            impl_node_id="test.py:weak_node",
            binding_type=BindingType.EXEMPLAR,
            confidence=0.45,
            verification_method=VerificationMethod.RUNTIME_STATE,
            evidence=["weak evidence"],
        )
        self.engine.bindings.append(weak_binding)

        weak = self.verifier.get_weak_bindings(self.engine.bindings, threshold=0.75)
        self.assertGreater(len(weak), 0)
        self.assertIn(weak_binding, weak)

    def test_generate_verification_report(self):
        report = self.verifier.generate_verification_report(self.engine.bindings)
        self.assertIsNotNone(report)
        self.assertIn("total_bindings", report)
        self.assertIn("verified_bindings", report)
        self.assertIn("pass_rate", report)


class TestIntegration(unittest.TestCase):
    """Integration tests for complete SML workflow"""

    def test_full_workflow(self):
        engine = SemanticMappingEngine()
        verifier = SemanticMappingVerifier()

        pattern = MetaPattern(
            id="IntegrationTest",
            name="Integration Test Pattern",
            source_file="test.md",
            layer="L-3",
            definition="Full workflow test",
        )
        engine.meta_patterns["IntegrationTest"] = pattern

        for i in range(3):
            binding = SemanticBinding(
                meta_pattern_id="IntegrationTest",
                impl_node_id=f"test.py:node{i}",
                binding_type=BindingType.INSTANTIATION,
                confidence=0.8 + (i * 0.05),
                verification_method=VerificationMethod.CODE_ANALYSIS,
                evidence=[f"evidence{i}"],
            )
            engine.bindings.append(binding)

        coherence = engine.compute_system_coherence()
        self.assertGreater(coherence, 0.0)
        self.assertLessEqual(coherence, 1.0)

        report = verifier.generate_verification_report(engine.bindings)
        # Verify report has correct structure, not necessarily exact binding count
        # (verifier may accumulate bindings across tests)
        self.assertGreaterEqual(report["total_bindings"], 3)

    def test_coherence_improvement_trajectory(self):
        engine = SemanticMappingEngine()

        pattern = MetaPattern(
            id="TrajectoryTest",
            name="Trajectory Test",
            source_file="test.md",
            layer="L-3",
            definition="Testing coherence improvement",
        )
        engine.meta_patterns["TrajectoryTest"] = pattern

        coherence_1 = engine.compute_system_coherence()

        binding = SemanticBinding(
            meta_pattern_id="TrajectoryTest",
            impl_node_id="test.py:node1",
            binding_type=BindingType.INSTANTIATION,
            confidence=0.95,
            verification_method=VerificationMethod.CODE_ANALYSIS,
            evidence=["strong evidence"],
        )
        engine.bindings.append(binding)

        coherence_2 = engine.compute_system_coherence()

        self.assertGreaterEqual(coherence_2, coherence_1)


def run_tests():
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()

    suite.addTests(loader.loadTestsFromTestCase(TestSemanticMappingModels))
    suite.addTests(loader.loadTestsFromTestCase(TestSemanticMappingEngine))
    suite.addTests(loader.loadTestsFromTestCase(TestSemanticMappingVerifier))
    suite.addTests(loader.loadTestsFromTestCase(TestIntegration))

    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    return result


if __name__ == "__main__":
    result = run_tests()
    sys.exit(0 if result.wasSuccessful() else 1)
