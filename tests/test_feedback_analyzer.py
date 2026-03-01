"""
Test Feedback Analyzer (MAPE-K Loop)
"""

import os
import tempfile

import pytest
from age.feedback_analyzer import (
    FeedbackAnalyzer,
    MetricsCollector,
    PatternDetector,
    StrategyGenerator,
)
from age.models import (
    Constraints,
    ExecutionResult,
    Layer,
    Policy,
    Trigger,
    TriggerType,
)


@pytest.fixture
def temp_db():
    """Create temporary database for testing"""
    fd, path = tempfile.mkstemp(suffix='.db')
    os.close(fd)
    yield path
    if os.path.exists(path):
        os.unlink(path)


@pytest.fixture
def metrics_collector(temp_db):
    """Create MetricsCollector instance"""
    return MetricsCollector(temp_db)


@pytest.fixture
def pattern_detector():
    """Create PatternDetector instance"""
    return PatternDetector()


@pytest.fixture
def strategy_generator():
    """Create StrategyGenerator instance"""
    return StrategyGenerator()


@pytest.fixture
def feedback_analyzer(temp_db):
    """Create FeedbackAnalyzer instance"""
    return FeedbackAnalyzer(temp_db)


@pytest.fixture
def test_policy():
    """Create test policy"""
    return Policy(
        name='test-policy',
        description='Test policy',
        layer=Layer.L2,
        capability='test_capability',
        triggers=[Trigger(type=TriggerType.MANUAL)],
        constraints=Constraints()
    )


def test_metrics_collector_initialization(metrics_collector):
    """Test MetricsCollector initialization"""
    assert metrics_collector.db_path
    assert os.path.exists(metrics_collector.db_path)


def test_metrics_collector_record_execution(metrics_collector, test_policy):
    """Test recording execution metrics"""
    result = ExecutionResult(
        success=True,
        data={'test': 'data'},
        metrics={'duration': 100}
    )

    metrics_collector.record_execution(
        test_policy, result, 150.5,
        resources={'cpu_percent': 5.0, 'memory_mb': 50.0}
    )

    # Verify recorded
    metrics = metrics_collector.get_metrics('test-policy', hours=1)
    assert metrics['execution_count'] == 1
    assert metrics['success_count'] == 1


def test_metrics_collector_record_violation(metrics_collector):
    """Test recording violation metrics"""
    metrics_collector.record_violation(
        'test-policy',
        'terminology_violation',
        severity='high',
        metadata={'file': 'test.md'}
    )

    metrics = metrics_collector.get_metrics('test-policy', hours=1)
    assert metrics['violation_count'] == 1


def test_metrics_collector_get_metrics_empty(metrics_collector):
    """Test getting metrics when empty"""
    metrics = metrics_collector.get_metrics('nonexistent', hours=24)

    assert metrics['execution_count'] == 0
    assert metrics['success_rate'] == 1.0
    assert metrics['violation_rate'] == 0.0


def test_metrics_collector_get_metrics_aggregated(metrics_collector, test_policy):
    """Test aggregated metrics calculation"""
    # Record multiple executions
    for i in range(5):
        result = ExecutionResult(success=(i % 2 == 0))
        metrics_collector.record_execution(
            test_policy, result, 100.0 + i * 10,
            resources={'cpu_percent': 5.0, 'memory_mb': 50.0}
        )

    # Record violations
    for _i in range(2):
        metrics_collector.record_violation('test-policy', 'test_violation')

    metrics = metrics_collector.get_metrics('test-policy', hours=1)

    assert metrics['execution_count'] == 5
    assert metrics['success_count'] == 3  # 0, 2, 4 succeeded
    assert metrics['success_rate'] == 0.6
    assert metrics['violation_count'] == 2
    assert metrics['violation_rate'] == 0.4


def test_pattern_detector_low_violation_rate(pattern_detector):
    """Test detecting low violation rate pattern"""
    metrics = {
        'violation_rate': 0.005,
        'avg_duration_ms': 1000,
        'avg_cpu_percent': 5,
        'avg_memory_mb': 50,
        'execution_count': 50,
        'success_rate': 0.98
    }

    patterns = pattern_detector.detect_patterns(metrics)

    assert patterns['low_violation_rate'] is True
    assert patterns['high_violation_rate'] is False


def test_pattern_detector_high_violation_rate(pattern_detector):
    """Test detecting high violation rate pattern"""
    metrics = {
        'violation_rate': 0.25,
        'avg_duration_ms': 1000,
        'avg_cpu_percent': 5,
        'avg_memory_mb': 50,
        'execution_count': 50,
        'success_rate': 0.75
    }

    patterns = pattern_detector.detect_patterns(metrics)

    assert patterns['high_violation_rate'] is True
    assert patterns['low_violation_rate'] is False


def test_pattern_detector_high_duration(pattern_detector):
    """Test detecting high duration pattern"""
    metrics = {
        'violation_rate': 0.1,
        'avg_duration_ms': 6000,  # 6 seconds
        'avg_cpu_percent': 5,
        'avg_memory_mb': 50,
        'execution_count': 50,
        'success_rate': 0.95
    }

    patterns = pattern_detector.detect_patterns(metrics)

    assert patterns['high_duration'] is True
    assert patterns['low_duration'] is False


def test_pattern_detector_high_resource_usage(pattern_detector):
    """Test detecting high resource usage patterns"""
    metrics = {
        'violation_rate': 0.1,
        'avg_duration_ms': 1000,
        'avg_cpu_percent': 15,  # High CPU
        'avg_memory_mb': 250,   # High memory
        'execution_count': 50,
        'success_rate': 0.95
    }

    patterns = pattern_detector.detect_patterns(metrics)

    assert patterns['high_cpu_usage'] is True
    assert patterns['high_memory_usage'] is True


def test_strategy_generator_reduce_frequency(strategy_generator):
    """Test generating reduce frequency strategy"""
    metrics = {'violation_rate': 0.005, 'execution_count': 150}
    patterns = {'low_violation_rate': True, 'high_execution_frequency': True}

    strategies = strategy_generator.generate_strategies(metrics, patterns)

    assert len(strategies) > 0
    reduce_freq = [s for s in strategies if s['type'] == 'reduce_frequency']
    assert len(reduce_freq) == 1
    assert reduce_freq[0]['adjustment'] == 1.5


def test_strategy_generator_increase_frequency(strategy_generator):
    """Test generating increase frequency strategy"""
    metrics = {'violation_rate': 0.25}
    patterns = {'high_violation_rate': True}

    strategies = strategy_generator.generate_strategies(metrics, patterns)

    assert len(strategies) > 0
    increase_freq = [s for s in strategies if s['type'] == 'increase_frequency']
    assert len(increase_freq) == 1
    assert increase_freq[0]['adjustment'] == 0.7


def test_strategy_generator_reduce_depth(strategy_generator):
    """Test generating reduce depth strategy"""
    metrics = {'avg_duration_ms': 6000}
    patterns = {'high_duration': True}

    strategies = strategy_generator.generate_strategies(metrics, patterns)

    assert len(strategies) > 0
    reduce_depth = [s for s in strategies if s['type'] == 'reduce_depth']
    assert len(reduce_depth) == 1
    assert reduce_depth[0]['adjustment'] == 'shallow'


def test_strategy_generator_multiple_strategies(strategy_generator):
    """Test generating multiple strategies"""
    metrics = {
        'violation_rate': 0.25,
        'avg_duration_ms': 6000,
        'avg_cpu_percent': 15
    }
    patterns = {
        'high_violation_rate': True,
        'high_duration': True,
        'high_cpu_usage': True
    }

    strategies = strategy_generator.generate_strategies(metrics, patterns)

    assert len(strategies) >= 3
    types = [s['type'] for s in strategies]
    assert 'increase_frequency' in types
    assert 'reduce_depth' in types
    assert 'reduce_resources' in types


def test_feedback_analyzer_monitor(feedback_analyzer, test_policy, metrics_collector):
    """Test monitor phase"""
    # Record some data
    result = ExecutionResult(success=True)
    metrics_collector.record_execution(test_policy, result, 100.0)

    # Monitor
    metrics = feedback_analyzer.monitor('test-policy', hours=1)

    assert metrics['execution_count'] == 1
    assert 'success_rate' in metrics
    assert 'violation_rate' in metrics


def test_feedback_analyzer_analyze(feedback_analyzer):
    """Test analyze phase"""
    metrics = {
        'violation_rate': 0.005,
        'avg_duration_ms': 1000,
        'avg_cpu_percent': 5,
        'avg_memory_mb': 50,
        'execution_count': 150,
        'success_rate': 0.98
    }

    patterns = feedback_analyzer.analyze(metrics)

    assert isinstance(patterns, dict)
    assert 'low_violation_rate' in patterns
    assert patterns['low_violation_rate'] is True


def test_feedback_analyzer_plan(feedback_analyzer):
    """Test plan phase"""
    metrics = {'violation_rate': 0.005, 'execution_count': 150}
    patterns = {'low_violation_rate': True, 'high_execution_frequency': True}

    strategies = feedback_analyzer.plan(metrics, patterns)

    assert isinstance(strategies, list)
    assert len(strategies) > 0
    assert all('type' in s for s in strategies)


def test_feedback_analyzer_execute_dry_run(feedback_analyzer):
    """Test execute phase in dry run mode"""
    strategies = [
        {
            'type': 'reduce_frequency',
            'parameter': 'scan_interval',
            'adjustment': 1.5,
            'reason': 'Test',
            'confidence': 0.8
        }
    ]

    results = feedback_analyzer.execute(strategies, dry_run=True)

    assert len(results) == 1
    assert results[0]['success'] is True
    assert results[0]['applied'] is False


def test_feedback_analyzer_execute_apply(feedback_analyzer):
    """Test execute phase with application"""
    strategies = [
        {
            'type': 'reduce_frequency',
            'parameter': 'scan_interval',
            'adjustment': 1.5,
            'reason': 'Test',
            'confidence': 0.8
        }
    ]

    results = feedback_analyzer.execute(strategies, dry_run=False)

    assert len(results) == 1
    assert results[0]['success'] is True


def test_feedback_analyzer_update_knowledge(feedback_analyzer):
    """Test knowledge phase"""
    metrics = {'execution_count': 100}
    patterns = {'low_violation_rate': True}
    strategies = [{'type': 'reduce_frequency', 'parameter': 'scan_interval'}]
    results = [{'success': True}]

    # Should not raise exception
    feedback_analyzer.update_knowledge(metrics, patterns, strategies, results)


def test_feedback_analyzer_run_cycle_dry_run(feedback_analyzer, test_policy, metrics_collector):
    """Test full MAPE-K cycle in dry run"""
    # Setup some data
    result = ExecutionResult(success=True)
    metrics_collector.record_execution(test_policy, result, 100.0)

    # Run cycle
    cycle_result = feedback_analyzer.run_cycle('test-policy', hours=1, dry_run=True)

    assert cycle_result['success'] is True
    assert 'metrics' in cycle_result
    assert 'patterns' in cycle_result
    assert 'strategies' in cycle_result
    assert 'results' in cycle_result
    assert cycle_result['dry_run'] is True


def test_feedback_analyzer_run_cycle_full(feedback_analyzer, test_policy, metrics_collector):
    """Test full MAPE-K cycle with application"""
    # Setup data with patterns
    for _i in range(10):
        result = ExecutionResult(success=True)
        metrics_collector.record_execution(test_policy, result, 100.0)

    # Run cycle
    cycle_result = feedback_analyzer.run_cycle('test-policy', hours=1, dry_run=False)

    assert cycle_result['success'] is True
    assert cycle_result['dry_run'] is False


def test_feedback_analyzer_disabled(feedback_analyzer):
    """Test MAPE-K cycle when disabled"""
    feedback_analyzer.enabled = False

    cycle_result = feedback_analyzer.run_cycle()

    assert cycle_result['enabled'] is False


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
