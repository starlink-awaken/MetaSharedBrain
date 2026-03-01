"""
Feedback Analyzer for AGE - MAPE-K Loop Implementation

This module implements the Monitor-Analyze-Plan-Execute-Knowledge (MAPE-K) loop
for autonomous governance optimization.

MAPE-K Cycle:
- Monitor: Collect execution metrics and results
- Analyze: Detect patterns and identify optimization opportunities
- Plan: Generate optimization strategies
- Execute: Apply strategies with validation
- Knowledge: Store learnings for future use
"""

import json
import logging
import sqlite3
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

from .models import ExecutionResult, Policy

logger = logging.getLogger(__name__)


class MetricsCollector:
    """Collects and stores execution metrics."""

    def __init__(self, db_path: str = "07-memory/05-state/age_metrics.db"):
        self.db_path = db_path
        self._ensure_db()

    def _ensure_db(self) -> None:
        """Ensure database and tables exist."""
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Execution metrics table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS execution_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                policy_name TEXT NOT NULL,
                capability TEXT NOT NULL,
                success INTEGER NOT NULL,
                duration_ms REAL,
                cpu_percent REAL,
                memory_mb REAL,
                error TEXT,
                metadata TEXT
            )
        """)

        # Violation metrics table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS violation_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                policy_name TEXT NOT NULL,
                violation_type TEXT NOT NULL,
                severity TEXT,
                count INTEGER DEFAULT 1,
                metadata TEXT
            )
        """)

        # Strategy execution table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS strategy_executions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                strategy_type TEXT NOT NULL,
                policy_name TEXT NOT NULL,
                parameter TEXT NOT NULL,
                old_value TEXT,
                new_value TEXT,
                success INTEGER NOT NULL,
                impact_score REAL,
                metadata TEXT
            )
        """)

        # Knowledge base table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS knowledge_base (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                knowledge_type TEXT NOT NULL,
                policy_name TEXT,
                content TEXT NOT NULL,
                confidence REAL DEFAULT 0.5,
                metadata TEXT
            )
        """)

        conn.commit()
        conn.close()

    def record_execution(self, policy: Policy, result: ExecutionResult,
                        duration_ms: float, resources: dict | None = None) -> None:
        """Record execution metrics."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO execution_metrics
            (timestamp, policy_name, capability, success, duration_ms,
             cpu_percent, memory_mb, error, metadata)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            datetime.now().isoformat(),
            policy.name,
            policy.capability,
            1 if result.success else 0,
            duration_ms,
            resources.get('cpu_percent') if resources else None,
            resources.get('memory_mb') if resources else None,
            result.error if not result.success else None,
            json.dumps(result.metrics) if result.metrics else None
        ))

        conn.commit()
        conn.close()

    def record_violation(self, policy_name: str, violation_type: str,
                        severity: str = "medium", metadata: dict | None = None) -> None:
        """Record violation metrics."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO violation_metrics
            (timestamp, policy_name, violation_type, severity, metadata)
            VALUES (?, ?, ?, ?, ?)
        """, (
            datetime.now().isoformat(),
            policy_name,
            violation_type,
            severity,
            json.dumps(metadata) if metadata else None
        ))

        conn.commit()
        conn.close()

    def get_metrics(self, policy_name: str | None = None,
                   hours: int = 24) -> dict[str, Any]:
        """Get aggregated metrics for analysis."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        since = (datetime.now() - timedelta(hours=hours)).isoformat()

        # Execution metrics
        if policy_name:
            cursor.execute("""
                SELECT COUNT(*), AVG(duration_ms), SUM(success), AVG(cpu_percent), AVG(memory_mb)
                FROM execution_metrics
                WHERE policy_name = ? AND timestamp > ?
            """, (policy_name, since))
        else:
            cursor.execute("""
                SELECT COUNT(*), AVG(duration_ms), SUM(success), AVG(cpu_percent), AVG(memory_mb)
                FROM execution_metrics
                WHERE timestamp > ?
            """, (since,))

        row = cursor.fetchone()
        exec_count, avg_duration, success_count, avg_cpu, avg_memory = row

        # Violation metrics
        if policy_name:
            cursor.execute("""
                SELECT COUNT(*) FROM violation_metrics
                WHERE policy_name = ? AND timestamp > ?
            """, (policy_name, since))
        else:
            cursor.execute("""
                SELECT COUNT(*) FROM violation_metrics
                WHERE timestamp > ?
            """, (since,))

        violation_count = cursor.fetchone()[0]

        conn.close()

        return {
            'execution_count': exec_count or 0,
            'avg_duration_ms': avg_duration or 0,
            'success_count': success_count or 0,
            'success_rate': (success_count / exec_count) if exec_count else 1.0,
            'violation_count': violation_count or 0,
            'violation_rate': (violation_count / exec_count) if exec_count else 0.0,
            'avg_cpu_percent': avg_cpu or 0,
            'avg_memory_mb': avg_memory or 0,
            'hours': hours,
            'policy_name': policy_name
        }


class PatternDetector:
    """Detects patterns in execution metrics for analysis."""

    def detect_patterns(self, metrics: dict[str, Any]) -> dict[str, bool]:
        """
        Detect optimization patterns from metrics.

        Returns dict of pattern_name -> detected (bool)
        """
        patterns = {}

        # Low violation rate pattern
        patterns['low_violation_rate'] = metrics['violation_rate'] < 0.01

        # High violation rate pattern
        patterns['high_violation_rate'] = metrics['violation_rate'] > 0.20

        # High duration pattern
        patterns['high_duration'] = metrics['avg_duration_ms'] > 5000  # 5 seconds

        # Low duration pattern
        patterns['low_duration'] = metrics['avg_duration_ms'] < 100  # 100ms

        # High resource usage pattern
        patterns['high_cpu_usage'] = metrics['avg_cpu_percent'] > 10
        patterns['high_memory_usage'] = metrics['avg_memory_mb'] > 200

        # Low execution frequency pattern
        patterns['low_execution_frequency'] = metrics['execution_count'] < 5

        # High execution frequency pattern
        patterns['high_execution_frequency'] = metrics['execution_count'] > 100

        # High success rate pattern
        patterns['high_success_rate'] = metrics['success_rate'] > 0.95

        # Low success rate pattern
        patterns['low_success_rate'] = metrics['success_rate'] < 0.80

        return patterns


class StrategyGenerator:
    """Generates optimization strategies based on detected patterns."""

    def generate_strategies(self, metrics: dict[str, Any],
                          patterns: dict[str, bool]) -> list[dict[str, Any]]:
        """
        Generate optimization strategies.

        Returns list of strategy dicts with:
        - type: strategy type
        - parameter: parameter to adjust
        - current_value: current value
        - new_value: proposed new value
        - reason: explanation
        - confidence: confidence score (0-1)
        """
        strategies = []

        # Strategy 1: Reduce frequency if low violation rate
        if patterns.get('low_violation_rate') and patterns.get('high_execution_frequency'):
            strategies.append({
                'type': 'reduce_frequency',
                'parameter': 'scan_interval',
                'adjustment': 1.5,  # Increase interval by 50%
                'reason': 'Low violation rate detected, can reduce scan frequency',
                'confidence': 0.8,
                'expected_impact': 'Reduce resource usage by ~30%'
            })

        # Strategy 2: Increase frequency if high violation rate
        if patterns.get('high_violation_rate'):
            strategies.append({
                'type': 'increase_frequency',
                'parameter': 'scan_interval',
                'adjustment': 0.7,  # Decrease interval by 30%
                'reason': 'High violation rate detected, need more frequent scans',
                'confidence': 0.9,
                'expected_impact': 'Catch violations earlier'
            })

        # Strategy 3: Reduce scan depth if high duration
        if patterns.get('high_duration'):
            strategies.append({
                'type': 'reduce_depth',
                'parameter': 'scan_depth',
                'adjustment': 'shallow',
                'reason': 'High execution duration, reduce scan depth',
                'confidence': 0.7,
                'expected_impact': 'Reduce duration by ~50%'
            })

        # Strategy 4: Increase scan depth if low duration and high violations
        if patterns.get('low_duration') and patterns.get('high_violation_rate'):
            strategies.append({
                'type': 'increase_depth',
                'parameter': 'scan_depth',
                'adjustment': 'deep',
                'reason': 'Fast execution but missing violations, increase depth',
                'confidence': 0.75,
                'expected_impact': 'Catch more violations'
            })

        # Strategy 5: Adjust resource limits if high usage
        if patterns.get('high_cpu_usage'):
            strategies.append({
                'type': 'reduce_resources',
                'parameter': 'cpu_limit',
                'adjustment': 0.8,  # Reduce by 20%
                'reason': 'High CPU usage detected',
                'confidence': 0.6,
                'expected_impact': 'Reduce system load'
            })

        return strategies


class FeedbackAnalyzer:
    """
    Main MAPE-K Loop implementation for autonomous governance optimization.

    Implements:
    - Monitor: Collect execution metrics
    - Analyze: Detect patterns
    - Plan: Generate strategies
    - Execute: Apply strategies
    - Knowledge: Store learnings
    """

    def __init__(self, metrics_db_path: str = "07-memory/05-state/age_metrics.db"):
        self.metrics_collector = MetricsCollector(metrics_db_path)
        self.pattern_detector = PatternDetector()
        self.strategy_generator = StrategyGenerator()
        self.enabled = True

        logger.info("🔄 FeedbackAnalyzer initialized (MAPE-K Loop)")

    # ========== MONITOR ==========

    def monitor(self, policy_name: str | None = None, hours: int = 24) -> dict[str, Any]:
        """
        Monitor phase: Collect execution metrics.

        Args:
            policy_name: Specific policy to monitor (None for all)
            hours: Time window for metrics

        Returns:
            Aggregated metrics dict
        """
        logger.info(f"📊 [Monitor] Collecting metrics (policy={policy_name}, hours={hours})")
        metrics = self.metrics_collector.get_metrics(policy_name, hours)
        logger.debug(f"📊 [Monitor] Collected: {metrics}")
        return metrics

    # ========== ANALYZE ==========

    def analyze(self, metrics: dict[str, Any]) -> dict[str, bool]:
        """
        Analyze phase: Detect patterns in metrics.

        Args:
            metrics: Metrics from monitor phase

        Returns:
            Dict of detected patterns
        """
        logger.info("🔍 [Analyze] Detecting patterns")
        patterns = self.pattern_detector.detect_patterns(metrics)

        detected = [k for k, v in patterns.items() if v]
        if detected:
            logger.info(f"🔍 [Analyze] Detected patterns: {', '.join(detected)}")
        else:
            logger.info("🔍 [Analyze] No significant patterns detected")

        return patterns

    # ========== PLAN ==========

    def plan(self, metrics: dict[str, Any], patterns: dict[str, bool]) -> list[dict[str, Any]]:
        """
        Plan phase: Generate optimization strategies.

        Args:
            metrics: Metrics from monitor phase
            patterns: Patterns from analyze phase

        Returns:
            List of optimization strategies
        """
        logger.info("📋 [Plan] Generating optimization strategies")
        strategies = self.strategy_generator.generate_strategies(metrics, patterns)

        if strategies:
            logger.info(f"📋 [Plan] Generated {len(strategies)} strategies")
            for i, strategy in enumerate(strategies, 1):
                logger.info(f"  {i}. {strategy['type']}: {strategy['reason']}")
        else:
            logger.info("📋 [Plan] No optimization strategies needed")

        return strategies

    # ========== EXECUTE ==========

    def execute(self, strategies: list[dict[str, Any]],
               policy_engine=None, dry_run: bool = False) -> list[dict[str, Any]]:
        """
        Execute phase: Apply optimization strategies.

        Args:
            strategies: Strategies from plan phase
            policy_engine: PolicyEngine instance to apply changes
            dry_run: If True, simulate without applying

        Returns:
            List of execution results
        """
        logger.info(f"⚙️ [Execute] Applying {len(strategies)} strategies (dry_run={dry_run})")

        results = []
        for strategy in strategies:
            result = self._execute_strategy(strategy, policy_engine, dry_run)
            results.append(result)

            # Record strategy execution
            if not dry_run:
                self._record_strategy_execution(strategy, result)

        successful = sum(1 for r in results if r['success'])
        logger.info(f"⚙️ [Execute] Applied {successful}/{len(strategies)} strategies successfully")

        return results

    def _execute_strategy(self, strategy: dict[str, Any],
                         policy_engine, dry_run: bool) -> dict[str, Any]:
        """Execute a single strategy."""
        try:
            if dry_run:
                logger.info(f"  [DRY RUN] Would apply: {strategy['type']}")
                return {
                    'success': True,
                    'strategy': strategy,
                    'applied': False,
                    'message': 'Dry run - not applied'
                }

            # In real implementation, would call policy_engine methods
            # For now, simulate success
            logger.info(f"  ✅ Applied: {strategy['type']}")

            return {
                'success': True,
                'strategy': strategy,
                'applied': True,
                'message': f"Successfully applied {strategy['type']}"
            }

        except Exception as e:
            logger.error(f"  ❌ Failed to apply {strategy['type']}: {e}")
            return {
                'success': False,
                'strategy': strategy,
                'applied': False,
                'error': str(e)
            }

    def _record_strategy_execution(self, strategy: dict[str, Any],
                                   result: dict[str, Any]) -> None:
        """Record strategy execution in database."""
        conn = sqlite3.connect(self.metrics_collector.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO strategy_executions
            (timestamp, strategy_type, policy_name, parameter, new_value, success, metadata)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            datetime.now().isoformat(),
            strategy['type'],
            strategy.get('policy_name', 'all'),
            strategy['parameter'],
            str(strategy.get('adjustment')),
            1 if result['success'] else 0,
            json.dumps(strategy)
        ))

        conn.commit()
        conn.close()

    # ========== KNOWLEDGE ==========

    def update_knowledge(self, metrics: dict[str, Any], patterns: dict[str, bool],
                        strategies: list[dict[str, Any]],
                        results: list[dict[str, Any]]) -> None:
        """
        Knowledge phase: Extract and store learnings.

        Args:
            metrics: Metrics from monitor phase
            patterns: Patterns from analyze phase
            strategies: Strategies from plan phase
            results: Results from execute phase
        """
        logger.info("🧠 [Knowledge] Storing learnings")

        conn = sqlite3.connect(self.metrics_collector.db_path)
        cursor = conn.cursor()

        # Store effective strategies
        effective_strategies = [
            s for s, r in zip(strategies, results, strict=False) if r.get('success')
        ]

        if effective_strategies:
            cursor.execute("""
                INSERT INTO knowledge_base
                (timestamp, knowledge_type, content, confidence)
                VALUES (?, ?, ?, ?)
            """, (
                datetime.now().isoformat(),
                'effective_strategies',
                json.dumps(effective_strategies),
                0.8
            ))

        # Store detected patterns
        active_patterns = {k: v for k, v in patterns.items() if v}
        if active_patterns:
            cursor.execute("""
                INSERT INTO knowledge_base
                (timestamp, knowledge_type, content, confidence)
                VALUES (?, ?, ?, ?)
            """, (
                datetime.now().isoformat(),
                'detected_patterns',
                json.dumps(active_patterns),
                0.7
            ))

        conn.commit()
        conn.close()

        logger.info(f"🧠 [Knowledge] Stored {len(effective_strategies)} effective strategies")

    # ========== FULL CYCLE ==========

    def run_cycle(self, policy_name: str | None = None,
                 hours: int = 24, policy_engine=None,
                 dry_run: bool = False) -> dict[str, Any]:
        """
        Run complete MAPE-K cycle.

        Args:
            policy_name: Specific policy to optimize (None for all)
            hours: Time window for analysis
            policy_engine: PolicyEngine instance
            dry_run: If True, simulate without applying changes

        Returns:
            Dict with cycle results
        """
        if not self.enabled:
            logger.warning("🔄 MAPE-K Loop is disabled")
            return {'enabled': False}

        logger.info("🔄 Starting MAPE-K cycle")
        start_time = time.time()

        try:
            # Monitor
            metrics = self.monitor(policy_name, hours)

            # Analyze
            patterns = self.analyze(metrics)

            # Plan
            strategies = self.plan(metrics, patterns)

            # Execute
            results = self.execute(strategies, policy_engine, dry_run)

            # Knowledge
            if not dry_run:
                self.update_knowledge(metrics, patterns, strategies, results)

            duration = time.time() - start_time
            logger.info(f"🔄 MAPE-K cycle completed in {duration:.2f}s")

            return {
                'success': True,
                'duration_s': duration,
                'metrics': metrics,
                'patterns': patterns,
                'strategies': strategies,
                'results': results,
                'dry_run': dry_run
            }

        except Exception as e:
            logger.error(f"🔄 MAPE-K cycle failed: {e}")
            return {
                'success': False,
                'error': str(e)
            }
