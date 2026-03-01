"""
Welfare Capability for AGE
Migrated from WelfareSubscriber.

This capability manages metabolic welfare grants:
- Periodic EU (Energy Unit) distribution
- Metabolic maintenance support
"""

import logging
from datetime import datetime

from ..capability import Capability
from ..models import CapabilityMetadata, ExecutionContext, ExecutionResult

logger = logging.getLogger(__name__)


class WelfareCapability(Capability):
    """
    Metabolic welfare management capability.

    Distributes periodic EU grants for system maintenance.
    """

    def __init__(self, memory=None):
        self.memory = memory
        self.pulse_count = 0
        self.total_granted = 0.0
        self.grant_history = []

        logger.info("🍯 WelfareCapability initialized")

    def execute(self, context: ExecutionContext) -> ExecutionResult:
        """
        Execute welfare grant distribution.

        Context parameters:
        - grant_amount: Amount of EU to grant (default: 2.0)
        - reason: Reason for grant (default: "Metabolic maintenance grant")
        - recipient: Recipient identifier (default: "current_session")
        """
        try:
            self.pulse_count += 1
            grant_amount = context.parameters.get('grant_amount', 2.0)
            reason = context.parameters.get('reason', 'Metabolic maintenance grant')
            recipient = context.parameters.get('recipient', 'current_session')

            logger.info(f"🍯 Distributing welfare grant (pulse: {self.pulse_count})")

            # Grant welfare
            grant_result = self._grant_welfare(grant_amount, reason, recipient)

            # Update totals
            if grant_result['success']:
                self.total_granted += grant_amount
                self.grant_history.append({
                    'amount': grant_amount,
                    'reason': reason,
                    'recipient': recipient,
                    'timestamp': datetime.now().isoformat(),
                    'pulse_count': self.pulse_count
                })

            logger.info(f"✅ [Welfare] {grant_amount} EU granted to {recipient}")

            return ExecutionResult(
                success=grant_result['success'],
                data={
                    'grant_amount': grant_amount,
                    'reason': reason,
                    'recipient': recipient,
                    'pulse_count': self.pulse_count,
                    'total_granted': self.total_granted,
                    'grant_count': len(self.grant_history)
                },
                metrics={
                    'grant_amount': grant_amount,
                    'total_granted': self.total_granted,
                    'grant_count': len(self.grant_history),
                    'pulse_count': self.pulse_count
                }
            )

        except Exception as e:
            logger.error(f"🍯 Welfare grant failed: {e}")
            return ExecutionResult(
                success=False,
                error=str(e)
            )

    def _grant_welfare(self, amount: float, reason: str, recipient: str) -> dict:
        """
        Grant welfare EU to recipient.

        Args:
            amount: Amount of EU to grant
            reason: Reason for grant
            recipient: Recipient identifier

        Returns:
            Dict with grant result
        """
        try:
            # In a real implementation, this would update the EconomyLedger
            # For now, we simulate by logging the grant

            grant_record = {
                'amount': amount,
                'reason': reason,
                'recipient': recipient,
                'timestamp': datetime.now().isoformat()
            }

            # If memory is available, store the grant
            if self.memory and hasattr(self.memory, 'execute_write'):
                try:
                    self.memory.execute_write(
                        "INSERT INTO welfare_grants (recipient, amount, reason, timestamp) VALUES (?, ?, ?, ?)",
                        (recipient, amount, reason, datetime.now().isoformat())
                    )
                except Exception as e:
                    logger.debug(f"Could not store grant in memory: {e}")

            logger.debug(f"🍯 Grant record: {grant_record}")

            return {
                'success': True,
                'grant': grant_record
            }

        except Exception as e:
            logger.error(f"🍯 Failed to grant welfare: {e}")
            return {
                'success': False,
                'error': str(e)
            }

    def get_grant_history(self, limit: int = 10) -> list:
        """
        Get recent grant history.

        Args:
            limit: Maximum number of grants to return

        Returns:
            List of recent grants
        """
        return self.grant_history[-limit:]

    def get_statistics(self) -> dict:
        """
        Get welfare statistics.

        Returns:
            Dict with welfare statistics
        """
        return {
            'total_granted': self.total_granted,
            'grant_count': len(self.grant_history),
            'pulse_count': self.pulse_count,
            'average_grant': self.total_granted / len(self.grant_history) if self.grant_history else 0.0
        }

    def validate(self, config: dict) -> bool:
        """Validate capability configuration."""
        # Welfare capability has no required config
        return True

    def get_metadata(self) -> CapabilityMetadata:
        """Get capability metadata."""
        return CapabilityMetadata(
            name='welfare_manager',
            version='2.0.0',
            description='Metabolic welfare management including periodic EU grants',
            dependencies=[],
            author='@Prime (migrated from WelfareSubscriber)'
        )

    def on_load(self) -> None:
        """Called when capability is loaded."""
        logger.info("🍯 WelfareCapability loaded")

    def on_unload(self) -> None:
        """Called when capability is unloaded."""
        logger.info("🍯 WelfareCapability unloaded")

    def health_check(self) -> bool:
        """Check capability health."""
        return True
