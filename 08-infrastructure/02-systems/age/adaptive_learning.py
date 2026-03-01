"""
Adaptive Learning System for AGE

This module implements learning algorithms that enable AGE to automatically
optimize policies based on historical performance data.

Learning Capabilities:
- Frequency tuning based on violation rates
- Depth optimization based on performance
- Threshold adjustment based on false positives
- Resource optimization based on usage patterns
- Prediction of future violations
"""

import logging
import sqlite3
from datetime import datetime, timedelta
from typing import Any

logger = logging.getLogger(__name__)


class LearningHistory:
    """Tracks learning history and outcomes."""

    def __init__(self, db_path: str):
        self.db_path = db_path
        self._ensure_table()

    def _ensure_table(self) -> None:
        """Ensure learning history table exists."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS learning_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                policy_name TEXT NOT NULL,
                learning_type TEXT NOT NULL,
                parameter TEXT NOT NULL,
                old_value TEXT,
                new_value TEXT,
                reason TEXT,
                outcome_score REAL,
                metadata TEXT
            )
        """)

        conn.commit()
        conn.close()

    def record_learning(self, policy_name: str, learning_type: str,
                       parameter: str, old_value: Any, new_value: Any,
                       reason: str, outcome_score: float | None = None) -> None:
        """Record a learning event."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO learning_history
            (timestamp, policy_name, learning_type, parameter, old_value,
             new_value, reason, outcome_score)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            datetime.now().isoformat(),
            policy_name,
            learning_type,
            parameter,
            str(old_value),
            str(new_value),
            reason,
            outcome_score
        ))

        conn.commit()
        conn.close()

    def get_history(self, policy_name: str | None = None,
                   learning_type: str | None = None,
                   limit: int = 100) -> list[dict]:
        """Get learning history."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        query = "SELECT * FROM learning_history WHERE 1=1"
        params = []

        if policy_name:
            query += " AND policy_name = ?"
            params.append(policy_name)

        if learning_type:
            query += " AND learning_type = ?"
            params.append(learning_type)

        query += " ORDER BY timestamp DESC LIMIT ?"
        params.append(limit)

        cursor.execute(query, params)

        columns = [desc[0] for desc in cursor.description]
        results = [dict(zip(columns, row, strict=False)) for row in cursor.fetchall()]

        conn.close()
        return results


class FrequencyTuner:
    """Tunes scan frequency based on violation rates."""

    def __init__(self, min_interval: float = 0.5, max_interval: float = 10.0):
        self.min_interval = min_interval  # Minimum interval multiplier
        self.max_interval = max_interval  # Maximum interval multiplier

    def tune(self, current_interval: float, violation_rate: float,
            execution_count: int) -> tuple[float, str]:
        """
        Tune scan frequency based on violation rate.

        Args:
            current_interval: Current scan interval
            violation_rate: Current violation rate (0-1)
            execution_count: Number of executions in period

        Returns:
            (new_interval, reason)
        """
        # Very low violation rate: reduce frequency significantly
        if violation_rate < 0.01 and execution_count > 20:
            adjustment = 1.5
            reason = f"Very low violation rate ({violation_rate:.1%}), reducing frequency by 50%"

        # Low violation rate: reduce frequency moderately
        elif violation_rate < 0.05 and execution_count > 10:
            adjustment = 1.2
            reason = f"Low violation rate ({violation_rate:.1%}), reducing frequency by 20%"

        # High violation rate: increase frequency significantly
        elif violation_rate > 0.20:
            adjustment = 0.7
            reason = f"High violation rate ({violation_rate:.1%}), increasing frequency by 30%"

        # Moderate violation rate: increase frequency slightly
        elif violation_rate > 0.10:
            adjustment = 0.85
            reason = f"Moderate violation rate ({violation_rate:.1%}), increasing frequency by 15%"

        # Optimal range: no change
        else:
            adjustment = 1.0
            reason = f"Violation rate ({violation_rate:.1%}) in optimal range, no change"

        new_interval = current_interval * adjustment

        # Apply bounds
        new_interval = max(current_interval * self.min_interval,
                          min(current_interval * self.max_interval, new_interval))

        return new_interval, reason


class DepthOptimizer:
    """Optimizes scan depth based on performance."""

    DEPTHS = ['shallow', 'medium', 'deep']

    def optimize(self, current_depth: str, avg_duration_ms: float,
                violation_rate: float, target_duration_ms: float = 3000) -> tuple[str, str]:
        """
        Optimize scan depth based on performance.

        Args:
            current_depth: Current scan depth
            avg_duration_ms: Average execution duration
            violation_rate: Current violation rate
            target_duration_ms: Target duration threshold

        Returns:
            (new_depth, reason)
        """
        current_idx = self.DEPTHS.index(current_depth) if current_depth in self.DEPTHS else 1

        # Too slow and low violations: reduce depth
        if avg_duration_ms > target_duration_ms and violation_rate < 0.05:
            new_idx = max(0, current_idx - 1)
            reason = f"Slow execution ({avg_duration_ms:.0f}ms) with low violations, reducing depth"

        # Fast but high violations: increase depth
        elif avg_duration_ms < target_duration_ms * 0.5 and violation_rate > 0.15:
            new_idx = min(len(self.DEPTHS) - 1, current_idx + 1)
            reason = f"Fast execution ({avg_duration_ms:.0f}ms) but high violations, increasing depth"

        # Balanced: no change
        else:
            new_idx = current_idx
            reason = f"Performance balanced (duration={avg_duration_ms:.0f}ms, violations={violation_rate:.1%})"

        new_depth = self.DEPTHS[new_idx]
        return new_depth, reason


class ThresholdAdjuster:
    """Adjusts alert thresholds based on false positives."""

    def adjust(self, current_threshold: float, false_positive_rate: float,
              true_positive_count: int) -> tuple[float, str]:
        """
        Adjust threshold based on false positive rate.

        Args:
            current_threshold: Current threshold value
            false_positive_rate: Rate of false positives (0-1)
            true_positive_count: Number of true positives

        Returns:
            (new_threshold, reason)
        """
        # High false positive rate: increase threshold (more lenient)
        if false_positive_rate > 0.30:
            adjustment = 1.2
            reason = f"High false positive rate ({false_positive_rate:.1%}), increasing threshold"

        # Moderate false positive rate: slight increase
        elif false_positive_rate > 0.15:
            adjustment = 1.1
            reason = f"Moderate false positive rate ({false_positive_rate:.1%}), slightly increasing threshold"

        # Low false positive rate but few true positives: decrease threshold (more strict)
        elif false_positive_rate < 0.05 and true_positive_count < 5:
            adjustment = 0.9
            reason = f"Low false positives ({false_positive_rate:.1%}) but few detections, decreasing threshold"

        # Optimal: no change
        else:
            adjustment = 1.0
            reason = f"False positive rate ({false_positive_rate:.1%}) in acceptable range"

        new_threshold = current_threshold * adjustment
        return new_threshold, reason


class ResourceOptimizer:
    """Optimizes resource limits based on usage patterns."""

    def optimize_cpu(self, current_limit: float, avg_usage: float,
                    peak_usage: float) -> tuple[float, str]:
        """
        Optimize CPU limit.

        Args:
            current_limit: Current CPU limit (%)
            avg_usage: Average CPU usage (%)
            peak_usage: Peak CPU usage (%)

        Returns:
            (new_limit, reason)
        """
        utilization = avg_usage / current_limit if current_limit > 0 else 0

        # Low utilization: reduce limit
        if utilization < 0.3 and current_limit > 2:
            new_limit = max(2, current_limit * 0.8)
            reason = f"Low CPU utilization ({utilization:.1%}), reducing limit"

        # High utilization: increase limit
        elif utilization > 0.8 or peak_usage > current_limit * 0.95:
            new_limit = min(20, current_limit * 1.2)
            reason = f"High CPU utilization ({utilization:.1%}), increasing limit"

        # Optimal: no change
        else:
            new_limit = current_limit
            reason = f"CPU utilization ({utilization:.1%}) in optimal range"

        return new_limit, reason

    def optimize_memory(self, current_limit: float, avg_usage: float,
                       peak_usage: float) -> tuple[float, str]:
        """
        Optimize memory limit.

        Args:
            current_limit: Current memory limit (MB)
            avg_usage: Average memory usage (MB)
            peak_usage: Peak memory usage (MB)

        Returns:
            (new_limit, reason)
        """
        utilization = avg_usage / current_limit if current_limit > 0 else 0

        # Low utilization: reduce limit
        if utilization < 0.4 and current_limit > 50:
            new_limit = max(50, current_limit * 0.85)
            reason = f"Low memory utilization ({utilization:.1%}), reducing limit"

        # High utilization: increase limit
        elif utilization > 0.85 or peak_usage > current_limit * 0.95:
            new_limit = min(500, current_limit * 1.3)
            reason = f"High memory utilization ({utilization:.1%}), increasing limit"

        # Optimal: no change
        else:
            new_limit = current_limit
            reason = f"Memory utilization ({utilization:.1%}) in optimal range"

        return new_limit, reason


class ViolationPredictor:
    """Predicts future violations based on historical patterns."""

    def __init__(self, db_path: str):
        self.db_path = db_path

    def predict_next_violation(self, policy_name: str,
                              hours_ahead: int = 24) -> dict[str, Any]:
        """
        Predict likelihood of violations in next period.

        Args:
            policy_name: Policy to predict for
            hours_ahead: Hours to predict ahead

        Returns:
            Prediction dict with probability and confidence
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Get recent violation pattern
        cursor.execute("""
            SELECT
                COUNT(*) as total_violations,
                COUNT(DISTINCT DATE(timestamp)) as days_with_violations
            FROM violation_metrics
            WHERE policy_name = ?
            AND timestamp > datetime('now', '-7 days')
        """, (policy_name,))

        row = cursor.fetchone()
        total_violations, days_with_violations = row if row else (0, 0)

        # Get recent execution count
        cursor.execute("""
            SELECT COUNT(*) as execution_count
            FROM execution_metrics
            WHERE policy_name = ?
            AND timestamp > datetime('now', '-7 days')
        """, (policy_name,))

        execution_count = cursor.fetchone()[0] or 0

        conn.close()

        # Simple prediction based on recent rate
        if execution_count > 0:
            violation_rate = total_violations / execution_count
            # Predict violations in next period
            predicted_executions = execution_count / 7 * (hours_ahead / 24)
            predicted_violations = violation_rate * predicted_executions

            probability = min(1.0, violation_rate * 2)  # Scale up for prediction
            confidence = min(0.9, execution_count / 100)  # More data = more confidence
        else:
            predicted_violations = 0
            probability = 0.0
            confidence = 0.0

        return {
            'policy_name': policy_name,
            'hours_ahead': hours_ahead,
            'predicted_violations': int(predicted_violations),
            'probability': probability,
            'confidence': confidence,
            'based_on_executions': execution_count,
            'recent_violations': total_violations
        }


class AdaptiveLearningSystem:
    """
    Main adaptive learning system that coordinates all learning components.
    """

    def __init__(self, db_path: str = "07-memory/05-state/age_metrics.db"):
        self.db_path = db_path
        self.history = LearningHistory(db_path)
        self.frequency_tuner = FrequencyTuner()
        self.depth_optimizer = DepthOptimizer()
        self.threshold_adjuster = ThresholdAdjuster()
        self.resource_optimizer = ResourceOptimizer()
        self.violation_predictor = ViolationPredictor(db_path)

        logger.info("🧠 AdaptiveLearningSystem initialized")

    def learn_from_metrics(self, policy_name: str, metrics: dict[str, Any],
                          current_config: dict[str, Any]) -> dict[str, Any]:
        """
        Learn from metrics and generate optimization recommendations.

        Args:
            policy_name: Policy to optimize
            metrics: Current metrics
            current_config: Current policy configuration

        Returns:
            Dict with learning recommendations
        """
        logger.info(f"🧠 Learning from metrics for policy: {policy_name}")

        recommendations = {
            'policy_name': policy_name,
            'timestamp': datetime.now().isoformat(),
            'optimizations': []
        }

        # Frequency tuning
        if 'scan_interval' in current_config:
            new_interval, reason = self.frequency_tuner.tune(
                current_config['scan_interval'],
                metrics.get('violation_rate', 0),
                metrics.get('execution_count', 0)
            )

            if new_interval != current_config['scan_interval']:
                recommendations['optimizations'].append({
                    'type': 'frequency',
                    'parameter': 'scan_interval',
                    'current': current_config['scan_interval'],
                    'recommended': new_interval,
                    'reason': reason
                })

        # Depth optimization
        if 'scan_depth' in current_config:
            new_depth, reason = self.depth_optimizer.optimize(
                current_config['scan_depth'],
                metrics.get('avg_duration_ms', 0),
                metrics.get('violation_rate', 0)
            )

            if new_depth != current_config['scan_depth']:
                recommendations['optimizations'].append({
                    'type': 'depth',
                    'parameter': 'scan_depth',
                    'current': current_config['scan_depth'],
                    'recommended': new_depth,
                    'reason': reason
                })

        # Resource optimization
        if 'cpu_limit' in current_config:
            new_cpu, reason = self.resource_optimizer.optimize_cpu(
                current_config['cpu_limit'],
                metrics.get('avg_cpu_percent', 0),
                metrics.get('peak_cpu_percent', 0)
            )

            if abs(new_cpu - current_config['cpu_limit']) > 0.5:
                recommendations['optimizations'].append({
                    'type': 'resource',
                    'parameter': 'cpu_limit',
                    'current': current_config['cpu_limit'],
                    'recommended': new_cpu,
                    'reason': reason
                })

        logger.info(f"🧠 Generated {len(recommendations['optimizations'])} optimization recommendations")

        return recommendations

    def apply_learning(self, policy_name: str, optimization: dict[str, Any]) -> bool:
        """
        Apply a learning optimization.

        Args:
            policy_name: Policy to update
            optimization: Optimization to apply

        Returns:
            True if successful
        """
        try:
            logger.info(f"🧠 Applying learning: {optimization['type']} for {policy_name}")

            # Record in history
            self.history.record_learning(
                policy_name,
                optimization['type'],
                optimization['parameter'],
                optimization['current'],
                optimization['recommended'],
                optimization['reason']
            )

            # In real implementation, would update policy configuration
            logger.info(f"✅ Applied: {optimization['parameter']} = {optimization['recommended']}")

            return True

        except Exception as e:
            logger.error(f"❌ Failed to apply learning: {e}")
            return False

    def get_learning_summary(self, policy_name: str | None = None,
                           days: int = 7) -> dict[str, Any]:
        """
        Get summary of learning activities.

        Args:
            policy_name: Specific policy (None for all)
            days: Number of days to summarize

        Returns:
            Learning summary dict
        """
        history = self.history.get_history(policy_name, limit=1000)

        # Filter by days
        cutoff = datetime.now() - timedelta(days=days)
        recent = [h for h in history
                 if datetime.fromisoformat(h['timestamp']) > cutoff]

        # Aggregate by type
        by_type = {}
        for h in recent:
            learning_type = h['learning_type']
            if learning_type not in by_type:
                by_type[learning_type] = 0
            by_type[learning_type] += 1

        return {
            'policy_name': policy_name or 'all',
            'days': days,
            'total_learnings': len(recent),
            'by_type': by_type,
            'recent_learnings': recent[:10]
        }
