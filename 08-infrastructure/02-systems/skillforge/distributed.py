"""
Distributed SkillForge: MEMRL → Sovereign Relay bridge.
Enables cross-node experience distillation by streaming SkillDistiller
updates to connected Sovereign Relay peers.

Architecture:
  SkillDistiller (local MEMRL) → DistributedSkillForge → SovereignRelay (WebSocket)
                                                        → Remote nodes receive skill updates

RFC: RFC-019 Phase 7 (Sovereignty Protocol Hardening)

Wiring:
  - SkillDistiller holds the local MEMRL state (UCB1/ε-greedy bandit stats).
  - DistributedSkillForge wraps both a distiller and a SovereignRelay instance.
  - broadcast_skill_update() serialises a skill's stats into a RelayMessage of
    type "SKILL_UPDATE" and fans it out to every authenticated relay client via
    their individual WebSocket connections.
  - pull_remote_experiences() is the receive-side stub: once RFC-019 Phase 8
    implements the WebSocket subscribe pattern, it will consume inbound
    SKILL_UPDATE frames from remote peers and merge them into the local
    distiller's stats.
  - get_distillation_summary() exposes a lightweight read of the local
    distiller state so orchestrators can health-check the bridge without
    touching the relay directly.
"""

import json
import logging
from datetime import datetime, timezone
from typing import Any

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Lazy imports — only resolve when a real relay / distiller is injected.
# Keeping them here avoids hard circular-import issues and lets unit tests
# inject mocks freely.
# ---------------------------------------------------------------------------
try:
    from .relay import RelayMessage, SovereignRelay  # type: ignore[attr-defined]
except ImportError:  # running tests or standalone
    import os as _os
    from sys import path as _sys_path
    _sys_path.insert(
        0,
        _os.path.join(_os.path.dirname(__file__), "..", "sovereign"),
    )
    from relay import RelayMessage, SovereignRelay  # type: ignore[no-redef]

try:
    from .distiller import SkillDistiller  # type: ignore[attr-defined]
except ImportError:
    from distiller import SkillDistiller  # type: ignore[no-redef]


class DistributedSkillForge:
    """MEMRL → Sovereign Relay bridge for cross-node experience distillation.

    This class acts as the glue layer between the local SkillDistiller (which
    maintains per-skill bandit statistics) and the SovereignRelay (which
    maintains authenticated WebSocket connections to remote Sovereign nodes).

    Typical lifecycle
    -----------------
    1. Instantiate with an existing ``SovereignRelay`` and ``SkillDistiller``.
    2. Call ``broadcast_skill_update(skill_id, stats)`` whenever the distiller
       records a new execution to propagate the update to all connected peers.
    3. Periodically call ``pull_remote_experiences()`` to ingest updates from
       remote nodes (currently a stub — see TODO inside the method).
    4. Use ``get_distillation_summary()`` for lightweight health-checks /
       monitoring dashboards.

    Parameters
    ----------
    relay:
        An active (or inactive) :class:`SovereignRelay` instance.  When
        ``None`` the bridge operates in local-only mode: broadcasts are
        no-ops and ``get_distillation_summary`` reports
        ``relay_connected: False``.
    distiller:
        A :class:`SkillDistiller` instance.  When ``None`` a default
        distiller is created pointing at the community registry.
    """

    def __init__(
        self,
        relay: "SovereignRelay | None" = None,
        distiller: "SkillDistiller | None" = None,
    ) -> None:
        self.relay: SovereignRelay | None = relay
        self.distiller: SkillDistiller = distiller or SkillDistiller()
        logger.info(
            "DistributedSkillForge initialised | relay=%s distiller=%s",
            relay is not None,
            type(self.distiller).__name__,
        )

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    async def broadcast_skill_update(self, skill_id: str, stats: dict) -> int:
        """Serialise *stats* and broadcast a SKILL_UPDATE to all relay clients.

        The message is sent individually to each authenticated WebSocket client
        currently held in ``relay.clients``.  Clients that raise during send
        are logged and skipped so that one bad connection never blocks the rest.

        Parameters
        ----------
        skill_id:
            The identifier of the skill whose statistics have changed.
        stats:
            A dict of performance metrics (e.g. ``{"success": 5, "total": 7,
            "avg_gain": 0.82, "fail": 2}``).

        Returns
        -------
        int
            Number of relay clients successfully notified.  Returns ``0`` when
            no relay is configured or no clients are connected.
        """
        if self.relay is None:
            logger.debug("No relay configured — skipping broadcast for %s", skill_id)
            return 0

        clients: dict[str, Any] = getattr(self.relay, "clients", {})
        if not clients:
            logger.debug("No relay clients connected — skipping broadcast for %s", skill_id)
            return 0

        payload = {
            "skill_id": skill_id,
            "stats": stats,
            "source_node": "local",
            "timestamp": datetime.now(tz=timezone.utc).isoformat(),
        }
        message = RelayMessage(msg_type="SKILL_UPDATE", payload=payload)
        serialised = json.dumps(message.to_dict())

        notified = 0
        for client_id, websocket in list(clients.items()):
            try:
                await websocket.send(serialised)
                notified += 1
                logger.debug("SKILL_UPDATE sent to client %s for skill %s", client_id, skill_id)
            except Exception as exc:  # noqa: BLE001
                logger.warning(
                    "Failed to send SKILL_UPDATE to client %s: %s",
                    client_id,
                    exc,
                )

        logger.info(
            "broadcast_skill_update | skill=%s clients_notified=%d/%d",
            skill_id,
            notified,
            len(clients),
        )
        return notified

    async def pull_remote_experiences(self, timeout: float = 5.0) -> list[dict]:
        """Pull SKILL_UPDATE frames from connected remote relay nodes.

        .. todo::
            RFC-019 Phase 8 — implement WebSocket subscribe pattern.

            The intended design is:
            1. For each client in ``relay.clients`` establish a *subscriber*
               coroutine that listens for inbound ``SKILL_UPDATE`` messages.
            2. Aggregate received payloads within *timeout* seconds.
            3. Merge remote stats into the local ``self.distiller.stats``
               dict using a weighted averaging strategy so that remote
               experience enriches local UCB1 / ε-greedy decisions.

            Until that work lands this method returns an empty list and is
            safe to call without side-effects.

        Parameters
        ----------
        timeout:
            Maximum seconds to wait for remote updates (reserved for future
            implementation).

        Returns
        -------
        list[dict]
            Collected remote experience dicts.  Always ``[]`` until the
            subscribe pattern is implemented.
        """
        # TODO(RFC-019-Ph8): implement WebSocket subscribe pattern — listen on
        # relay.clients for inbound SKILL_UPDATE frames, collect within
        # `timeout` seconds, merge into self.distiller.stats.
        logger.debug(
            "pull_remote_experiences called (stub) | timeout=%.1f — returning []",
            timeout,
        )
        return []

    def get_distillation_summary(self) -> dict:
        """Return a lightweight summary of the local distiller state.

        Useful for health-check endpoints and monitoring dashboards.

        Returns
        -------
        dict
            Keys:

            * ``skill_count`` (int) — number of tracked skills.
            * ``top_skill`` (str | None) — skill ID with the highest
              reliability score, or ``None`` if no skills are tracked.
            * ``relay_connected`` (bool) — ``True`` when a relay is
              configured and has at least one authenticated client.
        """
        stats: dict = getattr(self.distiller, "stats", {})
        skill_count = len(stats)

        top_skill: str | None = None
        if stats:
            def _reliability(sid: str) -> float:
                data = stats[sid]
                if not data or data.get("total", 0) == 0:
                    return 0.0
                return data["success"] / data["total"]

            top_skill = max(stats, key=_reliability)

        clients: dict = {}
        if self.relay is not None:
            clients = getattr(self.relay, "clients", {})

        return {
            "skill_count": skill_count,
            "top_skill": top_skill,
            "relay_connected": len(clients) > 0,
        }
