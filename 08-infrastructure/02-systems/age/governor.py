"""
AGE Policy Governor
Real safety-boundary enforcement for policy execution.

Design
------
* REJECT  — policy's trigger pattern references a SEALED directory
             (``01-philosophy/`` or ``02-heaven/``).  These layers are
             immutable; no policy may mutate them.
* SOFT_MODE — policy is classified as Layer.L0 (Heaven / immutable rules).
              The policy is demoted to observation-only: it is logged but
              never scheduled for execution.
* ALLOW   — all other policies pass through unchanged.

All decisions are returned as :class:`~age.models.GovernorDecision` and
are audit-logged via the standard Python ``logging`` facility.

Injection
---------
``PolicyGovernor`` is designed to be injected so tests can supply custom
instances with different ``sealed_paths`` / ``soft_mode_layers``::

    gov = PolicyGovernor(sealed_paths=("custom-sealed/",))
    engine = AGEEngine(root_dir=..., governor=gov)
"""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import TYPE_CHECKING

from .models import GovernorAction, GovernorDecision, Layer, Policy

if TYPE_CHECKING:
    pass

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Defaults
# ---------------------------------------------------------------------------

#: Directory prefixes that are permanently sealed — no policy may target them.
SEALED_PATHS: tuple[str, ...] = (
    "01-philosophy/",
    "02-heaven/",
)

#: Policy layers that are downgraded to observation-only (SOFT_MODE).
SOFT_MODE_LAYERS: frozenset[Layer] = frozenset({Layer.L0})


# ---------------------------------------------------------------------------
# PolicyGovernor
# ---------------------------------------------------------------------------


class PolicyGovernor:
    """Safety-boundary enforcer for AGE policies.

    Parameters
    ----------
    sealed_paths:
        Tuple of path prefixes that are sealed.  Any policy whose trigger
        event pattern contains one of these prefixes is REJECTED.
    soft_mode_layers:
        Set of :class:`~age.models.Layer` values whose policies are
        demoted to observation-only (SOFT_MODE) rather than executed.
    """

    def __init__(
        self,
        sealed_paths: tuple[str, ...] = SEALED_PATHS,
        soft_mode_layers: frozenset[Layer] = SOFT_MODE_LAYERS,
    ) -> None:
        self.sealed_paths = sealed_paths
        self.soft_mode_layers = soft_mode_layers

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def evaluate(self, policy: Policy) -> GovernorDecision:
        """Evaluate *policy* and return a governance decision.

        The decision is also emitted to the Python ``logging`` subsystem
        so that it is included in any audit trail attached to the root
        logger.

        Parameters
        ----------
        policy:
            The :class:`~age.models.Policy` to evaluate.

        Returns
        -------
        GovernorDecision
            An immutable record describing the outcome.
        """
        # 1. Hard REJECT — trigger pattern targets a sealed path
        offending_path = self._find_sealed_path_violation(policy)
        if offending_path:
            decision = GovernorDecision(
                policy_id=policy.name,
                action=GovernorAction.REJECT,
                reason=f"Policy trigger references sealed path: {offending_path!r}",
                timestamp=datetime.now(tz=timezone.utc),
                metadata={"sealed_path": offending_path},
            )
            logger.warning(
                "Governor REJECT — policy=%r reason=%s",
                policy.name,
                decision.reason,
            )
            return decision

        # 2. SOFT_MODE — policy layer is restricted to observation-only
        if policy.layer in self.soft_mode_layers:
            decision = GovernorDecision(
                policy_id=policy.name,
                action=GovernorAction.SOFT_MODE,
                reason=(
                    f"Policy layer {policy.layer.value!r} is restricted to "
                    "observation-only (SOFT_MODE)"
                ),
                timestamp=datetime.now(tz=timezone.utc),
                metadata={"layer": policy.layer.value},
            )
            logger.info(
                "Governor SOFT_MODE — policy=%r reason=%s",
                policy.name,
                decision.reason,
            )
            return decision

        # 3. ALLOW — all safety checks passed
        decision = GovernorDecision(
            policy_id=policy.name,
            action=GovernorAction.ALLOW,
            reason="Policy passed all governor safety checks",
            timestamp=datetime.now(tz=timezone.utc),
        )
        logger.debug("Governor ALLOW — policy=%r", policy.name)
        return decision

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _find_sealed_path_violation(self, policy: Policy) -> str | None:
        """Return the first sealed path found in any trigger pattern, or ``None``."""
        for trigger in policy.triggers:
            pattern = trigger.pattern or ""
            for sealed in self.sealed_paths:
                if sealed in pattern:
                    return sealed
        return None
