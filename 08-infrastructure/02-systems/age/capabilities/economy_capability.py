"""
Economy Capability for AGE
Migrated from EconomySubscriber.

This capability manages economic metabolism:
- Task finalization and royalty distribution (RFC-015)
- Hygiene suggestion logging (RFC-029)
- Economic audit events
"""

import json
import logging
import time

from ..capability import Capability
from ..models import CapabilityMetadata, ExecutionContext, ExecutionResult

logger = logging.getLogger(__name__)


class EconomyCapability(Capability):
    """
    Economic metabolism management capability.

    Handles:
    - Task finalization and royalty distribution
    - Hygiene suggestion logging
    - Economic audit events
    """

    def __init__(self, ledger=None, memory=None):
        self.ledger = ledger
        self.memory = memory
        self.tasks_processed = 0
        self.hygiene_suggestions_logged = 0
        self.total_royalties_distributed = 0.0

        logger.info("🪙 EconomyCapability initialized")

    def execute(self, context: ExecutionContext) -> ExecutionResult:
        """
        Execute economy management task.

        Context parameters:
        - task_type: 'finalize_task' or 'log_hygiene'
        - task_id: Task identifier (for finalize_task)
        - utility: Task utility value (for finalize_task)
        - authors: List of authors (for finalize_task)
        - hygiene_data: Hygiene suggestion data (for log_hygiene)
        """
        try:
            task_type = context.parameters.get('task_type', 'finalize_task')

            logger.info(f"🪙 Processing economy task (type: {task_type})")

            results = {}

            if task_type == 'finalize_task':
                finalize_result = self._process_task_finalization(context.parameters)
                results['finalization'] = finalize_result
                if finalize_result.get('success'):
                    self.tasks_processed += 1

            elif task_type == 'log_hygiene':
                hygiene_result = self._log_hygiene_suggestion(context.parameters)
                results['hygiene'] = hygiene_result
                if hygiene_result.get('success'):
                    self.hygiene_suggestions_logged += 1

            else:
                return ExecutionResult(
                    success=False,
                    error=f"Unknown task_type: {task_type}"
                )

            success = all(r.get('success', False) for r in results.values())

            if success:
                logger.info(f"🪙 Economy task completed: {task_type}")
            else:
                logger.warning(f"🪙 Economy task had issues: {task_type}")

            return ExecutionResult(
                success=success,
                data={
                    'task_type': task_type,
                    'results': results,
                    'tasks_processed': self.tasks_processed,
                    'hygiene_logged': self.hygiene_suggestions_logged,
                    'total_royalties': self.total_royalties_distributed
                },
                metrics={
                    'tasks_processed': self.tasks_processed,
                    'hygiene_logged': self.hygiene_suggestions_logged,
                    'total_royalties': self.total_royalties_distributed
                }
            )

        except Exception as e:
            logger.error(f"🪙 Economy task failed: {e}")
            return ExecutionResult(
                success=False,
                error=str(e)
            )

    def _process_task_finalization(self, params: dict) -> dict:
        """
        Process task finalization and royalty distribution (RFC-015).

        Args:
            params: Task parameters

        Returns:
            Dict with finalization result
        """
        try:
            task_id = params.get('task_id')
            utility = params.get('utility', 0.0)
            authors = params.get('authors', [])

            if not task_id:
                return {
                    'success': False,
                    'error': 'task_id required'
                }

            logger.info(f"🪙 Processing task finalization for {task_id}")

            # Calculate royalty distribution
            # Base reward: utility * 2.0
            # Royalty: 5% of base reward
            total_minted_base = utility * 2.0
            royalty_amount = total_minted_base * 0.05

            royalties_distributed = []

            if authors and self.ledger:
                try:
                    # Distribute royalty to authors
                    self.ledger.distribute_royalty(task_id, total_minted_base, authors)
                    royalties_distributed = authors
                    self.total_royalties_distributed += royalty_amount
                    logger.info(f"🪙 Distributed {royalty_amount} EU royalty to {len(authors)} authors")
                except Exception as e:
                    logger.warning(f"🪙 Could not distribute royalty via ledger: {e}")

            return {
                'success': True,
                'task_id': task_id,
                'utility': utility,
                'base_reward': total_minted_base,
                'royalty_amount': royalty_amount,
                'authors_count': len(authors),
                'royalties_distributed': royalties_distributed
            }

        except Exception as e:
            logger.error(f"🪙 Task finalization failed: {e}")
            return {
                'success': False,
                'error': str(e)
            }

    def _log_hygiene_suggestion(self, params: dict) -> dict:
        """
        Log hygiene suggestion (RFC-029).

        Args:
            params: Hygiene suggestion parameters

        Returns:
            Dict with logging result
        """
        try:
            hygiene_data = params.get('hygiene_data', {})
            directory = hygiene_data.get('directory', 'unknown')

            logger.info(f"🧹 [Economy] Logging hygiene suggestion for {directory}")

            # Store in memory if available
            if self.memory and hasattr(self.memory, 'execute_write'):
                try:
                    self.memory.execute_write(
                        "INSERT INTO economy_logs (agent_id, action, amount, trace_id, payload) VALUES (?, ?, ?, ?, ?)",
                        (
                            "system",
                            "HYGIENE_SUGGESTION",
                            0.0,
                            f"hygiene-{int(time.time())}",
                            json.dumps(hygiene_data)
                        )
                    )
                    logger.debug("🧹 Hygiene suggestion stored in memory")
                except Exception as e:
                    logger.debug(f"🧹 Could not store in memory: {e}")

            return {
                'success': True,
                'directory': directory,
                'hygiene_data': hygiene_data
            }

        except Exception as e:
            logger.error(f"🧹 Hygiene logging failed: {e}")
            return {
                'success': False,
                'error': str(e)
            }

    def get_statistics(self) -> dict:
        """
        Get economy statistics.

        Returns:
            Dict with economy statistics
        """
        return {
            'tasks_processed': self.tasks_processed,
            'hygiene_suggestions_logged': self.hygiene_suggestions_logged,
            'total_royalties_distributed': self.total_royalties_distributed,
            'average_royalty': (
                self.total_royalties_distributed / self.tasks_processed
                if self.tasks_processed > 0 else 0.0
            )
        }

    def validate(self, config: dict) -> bool:
        """Validate capability configuration."""
        # Economy capability has no required config
        return True

    def get_metadata(self) -> CapabilityMetadata:
        """Get capability metadata."""
        return CapabilityMetadata(
            name='economy_manager',
            version='2.0.0',
            description='Economic metabolism management including task finalization (RFC-015) and hygiene logging (RFC-029)',
            dependencies=['EconomyLedger (optional)'],
            author='@Prime (migrated from EconomySubscriber)'
        )

    def on_load(self) -> None:
        """Called when capability is loaded."""
        logger.info("🪙 EconomyCapability loaded")

    def on_unload(self) -> None:
        """Called when capability is unloaded."""
        logger.info("🪙 EconomyCapability unloaded")

    def health_check(self) -> bool:
        """Check capability health."""
        return True
