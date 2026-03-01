"""
AGEaaS — AGE as a Service
Multi-tenant REST service design that enables multiple clients to access
the AGE governance engine via isolated HTTP sessions.

This module provides the ``AGEaaService`` class (service layer) and the
``TenantSession`` dataclass.  The FastAPI/HTTP layer that wraps these
classes is intentionally left out of this file to keep it stdlib-only and
testable without web-framework dependencies.

Architecture overview
---------------------
::

    Client A ──┐
    Client B ──┼──► AGEaaService ──► TenantSession A ──► AGEEngine (isolated)
    Client C ──┘                 └──► TenantSession B ──► AGEEngine (isolated)

Each tenant gets its own ``AGEEngine`` instance initialised with the
tenant-supplied configuration.  Policies, capabilities, and execution
history are fully isolated between tenants.

Usage quota
-----------
Each session tracks ``policies_run``, ``violations_found``, and
``session_uptime``.  A ``quota_limit`` (default 1000 policy runs) can be
set per tenant.  ``run_policy()`` rejects execution when the quota is
exceeded, returning an error dict.
"""

from __future__ import annotations

import logging
import threading
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from .age_engine import AGEEngine

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Default configuration
# ---------------------------------------------------------------------------

DEFAULT_QUOTA_LIMIT = 1_000   # max policy runs per session
DEFAULT_ROOT_DIR = Path(".")  # fallback root dir for isolated engines


# ---------------------------------------------------------------------------
# TenantSession
# ---------------------------------------------------------------------------


@dataclass
class TenantSession:
    """Isolated AGE session belonging to a single tenant.

    Parameters
    ----------
    tenant_id:
        Unique identifier supplied by the caller.
    created_at:
        Session creation timestamp (UTC).
    engine:
        The ``AGEEngine`` instance dedicated to this tenant.
        ``None`` before the engine has been initialised or after the session
        is destroyed.
    config:
        Tenant-supplied configuration dict (e.g. ``root_dir``, ``quota``).
    status:
        Lifecycle status: ``"active"``, ``"idle"``, ``"destroyed"``.
    policies_run:
        Cumulative count of policy executions in this session.
    violations_found:
        Cumulative count of governor rejections / violations detected.
    quota_limit:
        Maximum number of policy runs allowed.
    """

    tenant_id: str
    created_at: datetime = field(
        default_factory=lambda: datetime.now(tz=timezone.utc)
    )
    engine: AGEEngine | None = field(default=None, repr=False)
    config: dict[str, Any] = field(default_factory=dict)
    status: str = "active"
    policies_run: int = 0
    violations_found: int = 0
    quota_limit: int = DEFAULT_QUOTA_LIMIT

    # ------------------------------------------------------------------
    # Computed helpers
    # ------------------------------------------------------------------

    @property
    def session_uptime(self) -> float:
        """Return session age in seconds."""
        return (datetime.now(tz=timezone.utc) - self.created_at).total_seconds()

    @property
    def quota_used(self) -> float:
        """Return quota utilisation as a fraction (0.0–1.0)."""
        if self.quota_limit <= 0:
            return 1.0
        return min(1.0, self.policies_run / self.quota_limit)

    @property
    def quota_exceeded(self) -> bool:
        """Return True when the tenant has exhausted their quota."""
        return self.policies_run >= self.quota_limit


# ---------------------------------------------------------------------------
# AGEaaService
# ---------------------------------------------------------------------------


class AGEaaService:
    """AGE as a Service — multi-tenant governance engine access.

    Each tenant receives a fully isolated :class:`TenantSession` backed by
    its own ``AGEEngine`` instance.  The service enforces a ``max_tenants``
    ceiling to prevent resource exhaustion.

    Parameters
    ----------
    max_tenants:
        Maximum number of concurrent tenant sessions.  Default: 10.
    engine_factory:
        Optional callable ``(root_dir: Path, config: dict) → AGEEngine``.
        When provided the service uses it to create tenant engines; otherwise
        it lazily imports and instantiates ``AGEEngine`` directly.
        Pass a mock in tests to avoid filesystem access.
    """

    def __init__(
        self,
        max_tenants: int = 10,
        engine_factory: Any | None = None,
    ) -> None:
        self.max_tenants = max_tenants
        self._engine_factory = engine_factory
        self.tenants: dict[str, TenantSession] = {}
        self._lock = threading.Lock()

    # ------------------------------------------------------------------
    # Session lifecycle
    # ------------------------------------------------------------------

    def create_session(self, tenant_id: str, config: dict[str, Any]) -> TenantSession:
        """Create an isolated AGE session for *tenant_id*.

        Parameters
        ----------
        tenant_id:
            Unique identifier for the tenant.  Must not already be active.
        config:
            Tenant configuration.  Recognised keys:

            * ``root_dir`` (str | Path): workspace root for the engine.
            * ``quota_limit`` (int): override the default run quota.

        Returns
        -------
        TenantSession
            The newly created session.

        Raises
        ------
        ValueError
            If *tenant_id* already has an active session or the service is
            at capacity.
        """
        with self._lock:
            if tenant_id in self.tenants:
                raise ValueError(
                    f"Tenant {tenant_id!r} already has an active session."
                )
            active = sum(
                1 for s in self.tenants.values() if s.status != "destroyed"
            )
            if active >= self.max_tenants:
                raise ValueError(
                    f"Service is at capacity ({self.max_tenants} tenants)."
                )

            engine = self._create_engine(config)
            session = TenantSession(
                tenant_id=tenant_id,
                engine=engine,
                config=config,
                quota_limit=int(config.get("quota_limit", DEFAULT_QUOTA_LIMIT)),
            )
            self.tenants[tenant_id] = session

        logger.info("Created session for tenant %r", tenant_id)
        return session

    def get_session(self, tenant_id: str) -> TenantSession | None:
        """Return the session for *tenant_id*, or ``None`` if not found."""
        return self.tenants.get(tenant_id)

    def destroy_session(self, tenant_id: str) -> bool:
        """Tear down and remove the session for *tenant_id*.

        Returns
        -------
        bool
            ``True`` if the session existed and was destroyed, ``False``
            if no session was found.
        """
        with self._lock:
            session = self.tenants.get(tenant_id)
            if session is None:
                return False

            # Gracefully stop the engine
            engine = session.engine
            if engine is not None:
                try:
                    engine.stop()
                except Exception as exc:  # noqa: BLE001
                    logger.warning(
                        "Error stopping engine for tenant %r: %s", tenant_id, exc
                    )

            session.status = "destroyed"
            session.engine = None
            del self.tenants[tenant_id]

        logger.info("Destroyed session for tenant %r", tenant_id)
        return True

    def list_sessions(self) -> list[dict[str, Any]]:
        """Return a snapshot of all current sessions."""
        with self._lock:
            sessions = list(self.tenants.values())
        return [self._session_to_dict(s) for s in sessions]

    # ------------------------------------------------------------------
    # Policy execution
    # ------------------------------------------------------------------

    def run_policy(self, tenant_id: str, policy_name: str) -> dict[str, Any]:
        """Execute *policy_name* within the tenant's isolated engine.

        Parameters
        ----------
        tenant_id:
            Owning tenant.
        policy_name:
            Name of the policy to execute.

        Returns
        -------
        dict
            On success: ``{"status": "ok", "execution_id": "...", ...}``
            On failure: ``{"status": "error", "reason": "..."}``
        """
        session = self.tenants.get(tenant_id)
        if session is None:
            return {"status": "error", "reason": f"No session for tenant {tenant_id!r}"}

        if session.status == "destroyed":
            return {"status": "error", "reason": "Session has been destroyed."}

        if session.quota_exceeded:
            return {
                "status": "error",
                "reason": (
                    f"Quota exceeded ({session.policies_run}/{session.quota_limit} runs)."
                ),
            }

        engine = session.engine
        if engine is None:
            return {"status": "error", "reason": "Engine not initialised."}

        try:
            execution_id = engine.trigger_manual(policy_name)
            session.policies_run += 1

            if execution_id is None:
                session.violations_found += 1
                return {
                    "status": "rejected",
                    "reason": (
                        f"Policy {policy_name!r} was rejected by the governor "
                        "or does not exist."
                    ),
                    "tenant_id": tenant_id,
                    "policies_run": session.policies_run,
                }

            return {
                "status": "ok",
                "execution_id": execution_id,
                "tenant_id": tenant_id,
                "policy_name": policy_name,
                "policies_run": session.policies_run,
            }

        except Exception as exc:  # noqa: BLE001
            logger.error(
                "Error running policy %r for tenant %r: %s",
                policy_name,
                tenant_id,
                exc,
            )
            return {"status": "error", "reason": str(exc)}

    # ------------------------------------------------------------------
    # Usage statistics
    # ------------------------------------------------------------------

    def get_usage_stats(self, tenant_id: str) -> dict[str, Any]:
        """Return usage statistics for *tenant_id*.

        Returns
        -------
        dict with keys:

        * ``policies_run`` – total policy executions.
        * ``violations_found`` – governor rejections / violations.
        * ``session_uptime`` – seconds since session creation.
        * ``quota_used`` – fraction of quota consumed (0.0–1.0).
        * ``quota_limit`` – maximum allowed runs.
        * ``status`` – session lifecycle status.

        Returns ``{"error": "..."}`` when the tenant is not found.
        """
        session = self.tenants.get(tenant_id)
        if session is None:
            return {"error": f"No session for tenant {tenant_id!r}"}

        return {
            "tenant_id": tenant_id,
            "policies_run": session.policies_run,
            "violations_found": session.violations_found,
            "session_uptime": session.session_uptime,
            "quota_used": session.quota_used,
            "quota_limit": session.quota_limit,
            "status": session.status,
        }

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _create_engine(self, config: dict[str, Any]) -> AGEEngine:
        """Instantiate an AGEEngine for the given *config*."""
        if self._engine_factory is not None:
            return self._engine_factory(config)

        from .age_engine import AGEEngine  # lazy import

        root_dir = Path(config.get("root_dir", DEFAULT_ROOT_DIR))
        return AGEEngine(root_dir=root_dir)

    @staticmethod
    def _session_to_dict(session: TenantSession) -> dict[str, Any]:
        """Convert a TenantSession to a JSON-serialisable dict."""
        return {
            "tenant_id": session.tenant_id,
            "created_at": session.created_at.isoformat(),
            "status": session.status,
            "policies_run": session.policies_run,
            "violations_found": session.violations_found,
            "session_uptime": session.session_uptime,
            "quota_used": session.quota_used,
            "quota_limit": session.quota_limit,
        }
