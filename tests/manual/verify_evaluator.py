import sys
from pathlib import Path
from unittest.mock import MagicMock

# Correct pathing
sys.path.append('08-infrastructure/02-systems/governance/constraints/engine')
from evaluator import RuleEvaluator


class MockEdge:
    def __init__(self, relation=None, source=None, target=None, source_layer=None):
        self.relation = relation
        self.source = source
        self.target = target
        self.source_layer = source_layer
        self.layer_flow = f"{source_layer}->unknown"

    @property
    def type(self): # Ensure test also works if logic still uses .type
        return self.relation

class MockNode:
    def __init__(self, id=None, metadata=None, node_type="document", layer="L4"):
        self.id = id
        self.metadata = metadata or {}
        self.node_type = node_type
        self.layer = layer

def test_check_derivation_missing_source():
    mock_loader = MagicMock()
    mock_loader.get_edges.return_value = []  # No derivation edges
    evaluator = RuleEvaluator(Path('/tmp'), graph_loader=mock_loader)
    rule = {'id': 'test_derivation', 'name': 'Test Derivation', 'severity': 'high'}
    violations = evaluator._check_derivation(rule, 'node1')
    assert len(violations) == 1
    assert 'missing' in violations[0].message.lower()

def test_check_bootstrap_loop():
    mock_loader = MagicMock()
    mock_nodes = [MockNode(id='A'), MockNode(id='B')]
    mock_loader.get_nodes.return_value = mock_nodes

    # A -> B, B -> A
    edges_a = [MockEdge(relation='derivation', source='A', target='B')]
    edges_b = [MockEdge(relation='derivation', source='B', target='A')]

    def get_edges(node, direction="out"):
        if node == 'A' and direction == "out":
            return edges_a
        if node == 'B' and direction == "out":
            return edges_b
        return []

    mock_loader.get_edges.side_effect = get_edges

    evaluator = RuleEvaluator(Path('/tmp'), graph_loader=mock_loader)
    rule = {'id': 'test_bootstrap', 'name': 'Test Bootstrap', 'severity': 'medium'}
    violations = evaluator._check_bootstrap(rule)
    assert len(violations) >= 1
    assert 'circular' in violations[0].message.lower()

def test_check_coverage_low():
    mock_loader = MagicMock()
    mock_nodes = [
        MockNode(id='node1', node_type='protocol'),
        MockNode(id='node2'),
        MockNode(id='node3')
    ]
    mock_loader.get_nodes.return_value = mock_nodes
    # node1 weighted as 2.0 (protocol), others 1.0. Total = 4.0

    # Only node2 has derivation input. Covered = 1.0. 1/4 = 25% < 80%
    mock_loader.get_edges.return_value = [] # Default no input

    evaluator = RuleEvaluator(Path('/tmp'), graph_loader=mock_loader)
    rule = {
        'id': 'test_coverage',
        'name': 'Test Coverage',
        'severity': 'medium',
        'weights': {'protocol': 2.0, 'default': 1.0},
        'condition': {'min_coverage': 0.8}
    }
    violations = evaluator._check_coverage(rule)
    assert len(violations) == 1
    assert 'below threshold' in violations[0].message.lower()

def test_check_exemption_missing_reason():
    mock_loader = MagicMock()
    mock_node = MockNode(id='node1', metadata={'exempted': True})  # exempted but no reason
    mock_loader.get_node.return_value = mock_node
    evaluator = RuleEvaluator(Path('/tmp'), graph_loader=mock_loader)
    rule = {'id': 'test_exemption', 'name': 'Test Exemption', 'severity': 'medium', 'condition': {}}
    violations = evaluator._check_exemption(rule, 'node1')
    assert len(violations) == 1
    assert 'missing' in violations[0].message.lower()

if __name__ == "__main__":
    # Manual run support
    try:
        test_check_derivation_missing_source()
        test_check_bootstrap_loop()
        test_check_coverage_low()
        test_check_exemption_missing_reason()
        print("All evaluator verification tests PASSED.")
    except Exception as e:
        print(f"Tests FAILED: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
