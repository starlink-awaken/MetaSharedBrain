"""Test Adaptive Learning System"""
import os
import tempfile

import pytest
from age.adaptive_learning import (
    AdaptiveLearningSystem,
    DepthOptimizer,
    FrequencyTuner,
    ResourceOptimizer,
    ThresholdAdjuster,
)


@pytest.fixture
def temp_db():
    fd, path = tempfile.mkstemp(suffix='.db')
    os.close(fd)
    yield path
    if os.path.exists(path):
        os.unlink(path)

def test_frequency_tuner_reduce():
    tuner = FrequencyTuner()
    new_interval, reason = tuner.tune(10.0, 0.005, 25)
    assert new_interval == 15.0
    assert "reducing frequency" in reason.lower()

def test_frequency_tuner_increase():
    tuner = FrequencyTuner()
    new_interval, reason = tuner.tune(10.0, 0.25, 25)
    assert new_interval == 7.0
    assert "increasing frequency" in reason.lower()

def test_depth_optimizer_reduce():
    optimizer = DepthOptimizer()
    new_depth, reason = optimizer.optimize('deep', 5000, 0.02)
    assert new_depth == 'medium'

def test_depth_optimizer_increase():
    optimizer = DepthOptimizer()
    new_depth, reason = optimizer.optimize('shallow', 1000, 0.20)
    assert new_depth == 'medium'

def test_threshold_adjuster_increase():
    adjuster = ThresholdAdjuster()
    new_threshold, reason = adjuster.adjust(10.0, 0.35, 10)
    assert new_threshold > 10.0

def test_resource_optimizer_cpu():
    optimizer = ResourceOptimizer()
    new_limit, reason = optimizer.optimize_cpu(10.0, 2.0, 3.0)
    assert new_limit < 10.0

def test_adaptive_learning_system(temp_db):
    system = AdaptiveLearningSystem(temp_db)
    metrics = {'violation_rate': 0.005, 'execution_count': 50, 'avg_duration_ms': 1000}
    config = {'scan_interval': 10.0, 'scan_depth': 'medium'}
    recommendations = system.learn_from_metrics('test-policy', metrics, config)
    assert 'optimizations' in recommendations

if __name__ == '__main__':
    pytest.main([__file__, '-v'])
