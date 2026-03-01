"""
Health Capability for AGE
Migrated from HealthSubscriber.

This capability monitors system health including:
- CPU load monitoring
- Entropy Radar (RFC-029) for high-IO noise detection
"""

import json
import logging
import os
import sqlite3
from datetime import datetime
from pathlib import Path

from ..capability import Capability
from ..models import CapabilityMetadata, ExecutionContext, ExecutionResult

logger = logging.getLogger(__name__)


class HealthCapability(Capability):
    """
    System health monitoring capability.

    Monitors:
    - CPU load and resource usage
    - Entropy Radar: High-IO noise directories (RFC-029)
    """

    def __init__(self, root_dir: Path):
        self.root_dir = root_dir
        self.pulse_count = 0
        self.last_check_time: datetime | None = None

        logger.info("🚑 HealthCapability initialized")

    def execute(self, context: ExecutionContext) -> ExecutionResult:
        """
        Execute health check.

        Context parameters:
        - check_type: 'load' or 'entropy' or 'full'
        - entropy_threshold: Threshold for entropy detection (default: 0.3)
        """
        try:
            check_type = context.parameters.get('check_type', 'full')
            self.pulse_count += 1
            self.last_check_time = datetime.now()

            logger.info(f"🚑 Starting health check (type: {check_type})")

            results = {}
            warnings = []

            # CPU Load Check
            if check_type in ('load', 'full'):
                load_result = self._check_load()
                results['load'] = load_result
                if load_result.get('warning'):
                    warnings.append(load_result['warning'])

            # Entropy Radar Check
            if check_type in ('entropy', 'full'):
                entropy_result = self._scan_for_entropy(
                    threshold=context.parameters.get('entropy_threshold', 0.3)
                )
                results['entropy'] = entropy_result
                if entropy_result.get('hotspots'):
                    warnings.extend(entropy_result['hotspots'])

            # Determine success
            success = len(warnings) == 0

            if warnings:
                logger.warning(f"🚑 Health check found {len(warnings)} issues")
            else:
                logger.info("🚑 ✅ System health nominal")

            return ExecutionResult(
                success=success,
                data={
                    'check_type': check_type,
                    'results': results,
                    'warnings': warnings,
                    'check_time': self.last_check_time.isoformat()
                },
                metrics={
                    'warning_count': len(warnings),
                    'pulse_count': self.pulse_count,
                    'load_percent': results.get('load', {}).get('load_percent', 0)
                }
            )

        except Exception as e:
            logger.error(f"🚑 Health check failed: {e}")
            return ExecutionResult(
                success=False,
                error=str(e)
            )

    def _check_load(self) -> dict:
        """
        Check CPU load using os.getloadavg().

        Returns:
            Dict with load_percent, status, and optional warning
        """
        try:
            # Use os.getloadavg to get load (1min, 5min, 15min)
            if hasattr(os, "getloadavg"):
                load1, load5, load15 = os.getloadavg()
                cpu_count = os.cpu_count() or 1
                load_percent = (load1 / cpu_count) * 100
            else:
                # Fallback for systems without getloadavg (e.g., Windows)
                load1, load5, load15 = 0.0, 0.0, 0.0
                load_percent = 0.0

            result = {
                'load_percent': load_percent,
                'load_1min': load1,
                'load_5min': load5,
                'load_15min': load15,
                'cpu_count': cpu_count,
                'status': 'nominal'
            }

            # Check thresholds
            if load_percent > 90:
                result['status'] = 'critical'
                result['warning'] = {
                    'level': 'CRITICAL',
                    'message': f'High CPU load detected: {load_percent:.1f}%',
                    'cpu': load_percent
                }
                logger.warning(f"⚠️ [Health] High CPU load detected: {load_percent:.1f}%")
            elif load_percent > 70:
                result['status'] = 'warning'
                result['warning'] = {
                    'level': 'WARNING',
                    'message': f'Elevated CPU load: {load_percent:.1f}%',
                    'cpu': load_percent
                }
                logger.info(f"⚠️ [Health] Elevated CPU load: {load_percent:.1f}%")
            else:
                logger.debug(f"🚑 [Health] System nominal. Load: {load_percent:.1f}%")

            return result

        except Exception as e:
            logger.error(f"🚑 Load check failed: {e}")
            return {
                'load_percent': 0,
                'status': 'error',
                'error': str(e)
            }

    def _scan_for_entropy(self, threshold: float = 0.3) -> dict:
        """
        RFC-029: Entropy Radar - Identifies high-IO noise directories.

        Args:
            threshold: IO ratio threshold for hotspot detection (default: 0.3)

        Returns:
            Dict with hotspots, total_io, and statistics
        """
        logger.debug("📡 [Health] Entropy Radar scanning for noise...")

        audit_db = self.root_dir / "l0_audit.db"
        if not audit_db.exists():
            logger.debug("📡 [Health] No audit database found, skipping entropy scan")
            return {
                'hotspots': [],
                'total_io': 0,
                'status': 'skipped',
                'reason': 'No audit database'
            }

        try:
            conn = sqlite3.connect(str(audit_db))
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            # Count activities per directory in last hour
            query = """
                SELECT action, payload FROM activity_logs
                WHERE timestamp > datetime('now', '-1 hour')
            """
            cursor.execute(query)
            rows = cursor.fetchall()
            conn.close()

            if not rows:
                logger.debug("📡 [Health] No recent activity in audit log")
                return {
                    'hotspots': [],
                    'total_io': 0,
                    'status': 'clean'
                }

            dir_stats = {}
            total_io = len(rows)

            for row in rows:
                try:
                    payload = json.loads(row['payload'])
                    target = payload.get('target', '')
                    if not target:
                        continue

                    # Extract parent directory
                    directory = str(Path(target).parent)
                    dir_stats[directory] = dir_stats.get(directory, 0) + 1
                except Exception:
                    continue

            # Detect Hotspots (> threshold of total IO)
            hotspots = []
            for directory, count in dir_stats.items():
                ratio = count / total_io
                if ratio > threshold and count > 20:  # Significant noise
                    hotspot = {
                        'directory': directory,
                        'io_ratio': ratio,
                        'io_count': count,
                        'level': 'HIGH' if ratio > 0.5 else 'MEDIUM',
                        'message': f"High entropy detected in '{directory}' ({ratio:.1%})"
                    }
                    hotspots.append(hotspot)
                    logger.info(f"💡 [Health] Noise detected in '{directory}' ({ratio:.1%})")

            return {
                'hotspots': hotspots,
                'total_io': total_io,
                'directories_scanned': len(dir_stats),
                'status': 'hotspots_found' if hotspots else 'clean',
                'threshold': threshold
            }

        except Exception as e:
            logger.error(f"⚠️ [Health] Entropy Radar failed: {e}")
            return {
                'hotspots': [],
                'total_io': 0,
                'status': 'error',
                'error': str(e)
            }

    def validate(self, config: dict) -> bool:
        """Validate capability configuration."""
        required = ['root_dir']
        return all(k in config for k in required)

    def get_metadata(self) -> CapabilityMetadata:
        """Get capability metadata."""
        return CapabilityMetadata(
            name='health_checker',
            version='2.0.0',
            description='System health monitoring including CPU load and Entropy Radar (RFC-029)',
            dependencies=[],
            author='@Prime (migrated from HealthSubscriber)'
        )

    def on_load(self) -> None:
        """Called when capability is loaded."""
        logger.info("🚑 HealthCapability loaded")

    def on_unload(self) -> None:
        """Called when capability is unloaded."""
        logger.info("🚑 HealthCapability unloaded")

    def health_check(self) -> bool:
        """Check capability health."""
        # Check if we can access system load
        return hasattr(os, "getloadavg") or os.name == 'nt'
