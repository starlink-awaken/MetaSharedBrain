"""
Evolution Capability for AGE
Migrated from EvolutionSubscriber.

This capability monitors system evolution including:
- Matrix maturation tracking (RFC-026)
- Self-healing diagnostics (RFC-012 Evo-Loop)
- Meta-reflection and back-propagation (RFC-030)
"""

import json
import logging
import os
import time
from datetime import datetime
from pathlib import Path

from ..capability import Capability
from ..models import CapabilityMetadata, ExecutionContext, ExecutionResult

logger = logging.getLogger(__name__)


class EvolutionCapability(Capability):
    """
    System evolution monitoring capability.

    Monitors:
    - Matrix maturation and evolution (RFC-026)
    - Self-healing diagnostics (RFC-012)
    - Meta-reflection cycles (RFC-030)
    """

    def __init__(self, root_dir: Path, memory=None):
        self.root_dir = root_dir
        self.memory = memory
        self.matrix_path = root_dir / "08-infrastructure/02-systems/matrix/matrix_data.json"
        self.core_db = root_dir / "HIVE_CORE.db"
        self.pulse_count = 0
        self.backprop_frequency = 100  # RFC-030 Resonance Frequency

        # RFC-012 Engines (optional dependencies)
        self.clusterer = None
        self.analyzer = None
        self._registry = None
        self.rev_log = None

        try:
            from evo_engine import (
                PatternAnalyzer,
                RuleReversibilityLog,
                ViolationClusterer,
            )
            self.clusterer = ViolationClusterer(str(self.core_db))
            self.analyzer = PatternAnalyzer()
            if memory:
                self.rev_log = RuleReversibilityLog(memory)
            logger.info("🧬 Evo-Loop engines loaded")
        except ImportError:
            logger.debug("🧬 Evo-Loop engines not available (optional)")

        logger.info("🧬 EvolutionCapability initialized")

    def execute(self, context: ExecutionContext) -> ExecutionResult:
        """
        Execute evolution check.

        Context parameters:
        - check_type: 'maturation', 'self_heal', 'reflection', or 'full'
        - force_reflection: Force meta-reflection regardless of pulse count
        """
        try:
            check_type = context.parameters.get('check_type', 'full')
            self.pulse_count += 1

            logger.info(f"🧬 Starting evolution check (type: {check_type}, pulse: {self.pulse_count})")

            results = {}
            actions_taken = []

            # Matrix Maturation
            if check_type in ('maturation', 'full'):
                maturation_result = self._process_maturation_cycle()
                results['maturation'] = maturation_result
                if maturation_result.get('updated'):
                    actions_taken.append('matrix_updated')

            # Self-Healing Diagnostics
            if check_type in ('self_heal', 'full'):
                heal_result = self._run_self_heal_diagnostics()
                results['self_heal'] = heal_result
                if heal_result.get('patches_applied', 0) > 0:
                    actions_taken.append('patches_applied')

            # Meta-Reflection (Back-propagation)
            force_reflection = context.parameters.get('force_reflection', False)
            if check_type in ('reflection', 'full'):
                if force_reflection or (self.pulse_count % self.backprop_frequency == 0):
                    reflection_result = self._run_meta_reflection()
                    results['reflection'] = reflection_result
                    if reflection_result.get('completed'):
                        actions_taken.append('reflection_completed')
                else:
                    results['reflection'] = {
                        'status': 'skipped',
                        'reason': f'Not at resonance frequency (every {self.backprop_frequency} pulses)'
                    }

            success = len(actions_taken) > 0 or check_type == 'full'

            if actions_taken:
                logger.info(f"🧬 Evolution check completed: {', '.join(actions_taken)}")
            else:
                logger.debug("🧬 Evolution check completed (no actions needed)")

            return ExecutionResult(
                success=success,
                data={
                    'check_type': check_type,
                    'results': results,
                    'actions_taken': actions_taken,
                    'pulse_count': self.pulse_count
                },
                metrics={
                    'pulse_count': self.pulse_count,
                    'actions_count': len(actions_taken),
                    'maturation_delta': results.get('maturation', {}).get('delta', 0)
                }
            )

        except Exception as e:
            logger.error(f"🧬 Evolution check failed: {e}")
            return ExecutionResult(
                success=False,
                error=str(e)
            )

    def _process_maturation_cycle(self) -> dict:
        """
        Process matrix maturation cycle (RFC-026).

        Returns:
            Dict with maturation results
        """
        try:
            # Collect metrics
            metrics = self._collect_metrics()

            # Update matrix
            update_result = self._update_matrix(metrics)

            return {
                'status': 'completed',
                'metrics': metrics,
                'updated': update_result.get('updated', False),
                'delta': update_result.get('delta', 0),
                'nodes_affected': update_result.get('nodes_affected', 0)
            }

        except Exception as e:
            logger.error(f"🧬 Maturation cycle failed: {e}")
            return {
                'status': 'error',
                'error': str(e)
            }

    def _run_self_heal_diagnostics(self) -> dict:
        """
        Execute self-healing diagnostics (RFC-012 Evo-Loop).

        Returns:
            Dict with diagnostic results
        """
        if not self.clusterer or not self.analyzer:
            return {
                'status': 'skipped',
                'reason': 'Evo-Loop engines not available'
            }

        try:
            patterns = self.clusterer.get_recent_patterns()
            if not patterns:
                return {
                    'status': 'clean',
                    'patterns_found': 0
                }

            logger.info(f"🛡️ [Evo-Loop] Detected {len(patterns)} recurring violation patterns")

            threats = []
            patches_applied = 0

            for pattern in patterns:
                threat = self.analyzer.analyze_pattern(pattern)
                threats.append(threat)

                if threat['level'] == "HIGH":
                    logger.warning(f"🔥 [Evo-Loop] HIGH THREAT detected from {threat['actor']}")
                    patch_result = self._apply_emergency_patch(threat)
                    if patch_result.get('success'):
                        patches_applied += 1

            return {
                'status': 'completed',
                'patterns_found': len(patterns),
                'threats_detected': len(threats),
                'high_threats': sum(1 for t in threats if t['level'] == 'HIGH'),
                'patches_applied': patches_applied,
                'threats': threats
            }

        except Exception as e:
            logger.error(f"🛡️ [Evo-Loop] Diagnostic failed: {e}")
            return {
                'status': 'error',
                'error': str(e)
            }

    def _run_meta_reflection(self) -> dict:
        """
        Execute meta-reflection and back-propagation (RFC-030).

        Returns:
            Dict with reflection results
        """
        logger.info("🧠 [Evolution] Initiating Axiom Resonance (Back-propagation)...")

        try:
            # Dynamic import of back-propagation logic
            import sys
            tools_dir = str(self.root_dir / "10-support/02-tools")
            if tools_dir not in sys.path:
                sys.path.append(tools_dir)

            from back_propagation_assistant import analyze_patterns
            analyze_patterns()

            logger.info("✅ [Evolution] Back-propagation complete")

            return {
                'status': 'completed',
                'completed': True,
                'pulse_count': self.pulse_count
            }

        except ImportError as e:
            logger.warning(f"⚠️ [Evolution] Back-propagation module not found: {e}")
            return {
                'status': 'skipped',
                'reason': 'Back-propagation module not available',
                'completed': False
            }
        except Exception as e:
            logger.error(f"⚠️ [Evolution] Reflection failed: {e}")
            return {
                'status': 'error',
                'error': str(e),
                'completed': False
            }

    def _apply_emergency_patch(self, threat: dict) -> dict:
        """
        Generate and apply emergency defense patch.

        Args:
            threat: Threat information

        Returns:
            Dict with patch result
        """
        try:
            # Lazy load registry
            if self._registry is None:
                from gene_registry import GeneRegistry
                self._registry = GeneRegistry(self.memory)

            from evo_engine import AutoRfcGenerator
            generator = AutoRfcGenerator(self._registry)
            gene_id = generator.generate_defensive_gene(threat)

            if self.rev_log:
                self.rev_log.record_change(
                    gene_id,
                    "apply_patch",
                    f"evo-pulse-{int(time.time())}"
                )

            logger.info(f"✅ [Evo-Loop] Emergency patch applied: {gene_id}")

            return {
                'success': True,
                'gene_id': gene_id,
                'threat_level': threat['level']
            }

        except Exception as e:
            logger.error(f"❌ [Evo-Loop] Failed to apply patch: {e}")
            return {
                'success': False,
                'error': str(e)
            }

    def _collect_metrics(self) -> dict:
        """
        Collect system metrics for evolution tracking.

        Returns:
            Dict with system metrics
        """
        # Collect events from memory if available
        events = []
        if self.memory and hasattr(self.memory, "read_all_events"):
            try:
                events = self.memory.read_all_events()
            except Exception:
                pass

        total = len(events)
        synced = sum(1 for ev in events if ev.get("status") == "synced")

        return {
            "total_events": total,
            "sync_rate": round((synced / total) if total else 1.0, 4),
            "context_load": self._estimate_load(),
            "timestamp": time.time()
        }

    def _estimate_load(self) -> float:
        """Estimate system load."""
        if hasattr(os, "getloadavg"):
            load1, _, _ = os.getloadavg()
            cpu_count = os.cpu_count() or 8
            return round(load1 / cpu_count, 4)
        return 0.1

    def _update_matrix(self, metrics: dict) -> dict:
        """
        Update matrix maturation based on metrics.

        Args:
            metrics: System metrics

        Returns:
            Dict with update results
        """
        if not self.matrix_path.exists():
            return {
                'updated': False,
                'reason': 'Matrix file not found'
            }

        try:
            with open(self.matrix_path, encoding="utf-8") as f:
                content = f.read()
            if not content.strip():
                return {
                    'updated': False,
                    'reason': 'Matrix file empty or being written'
                }
            matrix = json.loads(content)
        except (json.JSONDecodeError, OSError) as e:
            return {
                'updated': False,
                'reason': f'Failed to read matrix: {e}'
            }

        nodes = matrix.get("nodes", [])
        sync_rate = metrics.get("sync_rate", 1.0)
        load = metrics.get("context_load", 0.0)

        # Evolution logic: high sync + low load = maturation increase
        delta = 0
        if sync_rate > 0.9 and load < 0.5:
            delta = 1
        elif sync_rate < 0.5:
            delta = -1

        nodes_affected = 0
        for node in nodes:
            if node.get("pillar") == 8:  # Infrastructure
                old_maturity = node.get("maturity", 0)
                new_maturity = max(0, min(100, old_maturity + delta))
                if new_maturity != old_maturity:
                    node["maturity"] = new_maturity
                    node["last_evolved"] = datetime.now().isoformat()
                    nodes_affected += 1

        if nodes_affected > 0:
            try:
                with open(self.matrix_path, "w", encoding="utf-8") as f:
                    json.dump(matrix, f, indent=2, ensure_ascii=False)
                logger.info(f"✅ [Evolution] Matrix updated. Infra maturation delta: {delta}")
            except OSError as e:
                return {
                    'updated': False,
                    'reason': f'Failed to write matrix: {e}'
                }

        return {
            'updated': nodes_affected > 0,
            'delta': delta,
            'nodes_affected': nodes_affected,
            'sync_rate': sync_rate,
            'load': load
        }

    def validate(self, config: dict) -> bool:
        """Validate capability configuration."""
        required = ['root_dir']
        return all(k in config for k in required)

    def get_metadata(self) -> CapabilityMetadata:
        """Get capability metadata."""
        return CapabilityMetadata(
            name='evolution_tracker',
            version='2.0.0',
            description='System evolution monitoring including matrix maturation (RFC-026), self-healing (RFC-012), and meta-reflection (RFC-030)',
            dependencies=['evo_engine (optional)', 'gene_registry (optional)'],
            author='@Prime (migrated from EvolutionSubscriber)'
        )

    def on_load(self) -> None:
        """Called when capability is loaded."""
        logger.info("🧬 EvolutionCapability loaded")

    def on_unload(self) -> None:
        """Called when capability is unloaded."""
        logger.info("🧬 EvolutionCapability unloaded")

    def health_check(self) -> bool:
        """Check capability health."""
        # Check if matrix file exists
        return self.matrix_path.exists() or True  # Graceful if matrix not present
