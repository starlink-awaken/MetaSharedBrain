"""RewardBridge — RFC-018-A: Economy ↔ SkillRL Reward Wiring.

Subscribes to NectarLedger reward events over the EventBusBridge and
converts EU-denominated rewards into RL training signals for the
SkillDistiller.  Keeps economy and SkillRL strictly decoupled — neither
system needs to know about the other.

Reward signal normalisation
---------------------------
EU reward → RL coherence_gain mapping:

    coherence_gain = min(1.0, eu_reward / EU_REWARD_SCALE)

where EU_REWARD_SCALE = 2.0 (one full base_multiplier cycle ≈ max gain 1.0).
Negative / zero rewards are mapped to a failed execution (success=False,
coherence_gain=0.0).

Usage
-----
    from event_bus.bus.bridge import EventBusBridge
    from skillforge.distiller import SkillDistiller

    bus      = EventBusBridge()
    distiller = SkillDistiller()
    bridge   = RewardBridge(bus, distiller)

    # Explicit wiring — caller knows which skill earned the reward:
    bridge.record_skill_reward(
        agent_id="@Worker-Alpha",
        skill_id="summarise_v2",
        eu_earned=1.4,
        success=True,
    )

    # Passive wiring — bridge picks up events emitted by NectarLedger:
    # Any mint_reward(bus=bus, ...) call where payload includes "skill_id"
    # is automatically forwarded to the SkillDistiller.
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from event_bus.bus.bridge import EventBusBridge, HiveEvent
    from skillforge.distiller import SkillDistiller

logger = logging.getLogger(__name__)

# ── constants ─────────────────────────────────────────────────────────────────

# 2.0 EU ≈ one full base_multiplier reward cycle → maps to coherence_gain 1.0
EU_REWARD_SCALE: float = 2.0

# Intent strings we listen for from the economy bus
_INTENT_REWARD_MINTED = "reward_minted"
_INTENT_TASK_FINALIZED = "task_finalized"

# Receiver name this bridge registers under on the bus
_BRIDGE_RECEIVER = "reward_bridge"


# ── helpers ───────────────────────────────────────────────────────────────────

def _eu_to_coherence_gain(eu_reward: float) -> float:
    """Normalise an EU reward into a [0, 1] coherence_gain for the SkillDistiller."""
    return round(min(1.0, max(0.0, eu_reward / EU_REWARD_SCALE)), 4)


def _extract_skill_id(payload: dict[str, Any], trace_id: str = "") -> str | None:
    """Best-effort extraction of a skill identifier from an event payload.

    Checks, in order:
    1. ``payload["skill_id"]``     — explicit wiring (preferred)
    2. ``payload["trace_id"]``     — caller used trace_id as skill handle
    3. *trace_id* argument         — from the outer envelope
    Returns *None* if none of the above resolve to a non-empty string.
    """
    for key in ("skill_id", "trace_id"):
        value = payload.get(key, "")
        if value and value not in ("unknown", ""):
            return str(value)
    if trace_id and trace_id not in ("unknown", ""):
        return trace_id
    return None


# ── RewardBridge ──────────────────────────────────────────────────────────────

class RewardBridge:
    """Wires NectarLedger reward events to SkillDistiller RL updates.

    Parameters
    ----------
    bus:
        An ``EventBusBridge`` (or legacy ``EventBus``) instance.
    distiller:
        A ``SkillDistiller`` instance whose ``log_execution`` method accepts
        ``(skill_id, success, coherence_gain)``.
    """

    def __init__(self, bus: EventBusBridge, distiller: SkillDistiller) -> None:
        self._bus = bus
        self._distiller = distiller
        self._forwarded: int = 0  # simple telemetry counter

        # Subscribe to both economy reward events
        bus.subscribe(_BRIDGE_RECEIVER, self._on_event)
        logger.info("[RewardBridge] Subscribed to economy events on bus.")

    # ── public API ────────────────────────────────────────────────────────────

    def record_skill_reward(
        self,
        agent_id: str,
        skill_id: str,
        eu_earned: float,
        success: bool = True,
    ) -> None:
        """Directly record a skill reward, bypassing the event bus.

        Use this when the caller has explicit knowledge of which skill earned
        the EU reward.  Internally this is the same normalisation path as the
        event-driven path; it exists for synchronous call-sites.

        Parameters
        ----------
        agent_id:
            The agent that earned the reward (for logging purposes).
        skill_id:
            The skill identifier as stored in SkillDistiller stats.
        eu_earned:
            The raw EU amount minted/refunded.
        success:
            Whether the underlying task completed successfully.
        """
        gain = _eu_to_coherence_gain(eu_earned) if success else 0.0
        self._distiller.log_execution(skill_id, success=success, coherence_gain=gain)
        self._forwarded += 1
        logger.debug(
            "[RewardBridge] Recorded: agent=%s skill=%s eu=%.4f success=%s gain=%.4f",
            agent_id, skill_id, eu_earned, success, gain,
        )

    @property
    def forwarded_count(self) -> int:
        """Total RL updates forwarded to the SkillDistiller this session."""
        return self._forwarded

    # ── private: event handler ────────────────────────────────────────────────

    def _on_event(self, event: HiveEvent) -> None:
        """Dispatch incoming bus events to the appropriate handler."""
        intent = getattr(event, "intent", "")
        if intent == _INTENT_REWARD_MINTED:
            self._handle_reward_minted(event)
        elif intent == _INTENT_TASK_FINALIZED:
            self._handle_task_finalized(event)

    def _handle_reward_minted(self, event: HiveEvent) -> None:
        """Handle ``reward_minted`` events emitted by NectarLedger.mint_reward."""
        payload = getattr(event, "payload", {})
        agent_id = payload.get("agent_id", event.sender)
        eu_reward = float(payload.get("reward", 0.0))

        skill_id = _extract_skill_id(payload, trace_id=getattr(event, "trace_id", ""))
        if not skill_id:
            logger.debug(
                "[RewardBridge] reward_minted from %s has no skill_id — skipping RL update.",
                agent_id,
            )
            return

        success = eu_reward > 0.0
        gain = _eu_to_coherence_gain(eu_reward) if success else 0.0
        self._distiller.log_execution(skill_id, success=success, coherence_gain=gain)
        self._forwarded += 1
        logger.info(
            "[RewardBridge] reward_minted → RL update: agent=%s skill=%s eu=%.4f gain=%.4f",
            agent_id, skill_id, eu_reward, gain,
        )

    def _handle_task_finalized(self, event: HiveEvent) -> None:
        """Handle ``task_finalized`` events from EconomySubscriber pipeline."""
        payload = getattr(event, "payload", {})
        agent_id = payload.get("agent_id", event.sender)
        utility = float(payload.get("utility", 0.0))

        skill_id = _extract_skill_id(payload, trace_id=payload.get("task_id", ""))
        if not skill_id:
            logger.debug(
                "[RewardBridge] task_finalized from %s has no skill_id — skipping RL update.",
                agent_id,
            )
            return

        # Utility directly maps to success/failure and coherence gain
        success = utility > 0.0
        gain = round(min(1.0, max(0.0, utility)), 4)
        self._distiller.log_execution(skill_id, success=success, coherence_gain=gain)
        self._forwarded += 1
        logger.info(
            "[RewardBridge] task_finalized → RL update: agent=%s skill=%s utility=%.4f gain=%.4f",
            agent_id, skill_id, utility, gain,
        )
