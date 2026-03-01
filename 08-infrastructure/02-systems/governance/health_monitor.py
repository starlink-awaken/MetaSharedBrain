"""
GovernanceHealthMonitor — P3-A companion module.

Aggregates governance sub-system health into a single score and persists a
snapshot to 07-memory/04-sqlite/governance_health.db.

Usage::

    from governance.health_monitor import GovernanceHealthMonitor

    monitor = GovernanceHealthMonitor(root_dir="/path/to/SharedBrain")
    result  = monitor.run_full_check()
    score   = monitor.health_score()
"""

from __future__ import annotations

import json
import logging
import sqlite3
import time
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Schema
# ---------------------------------------------------------------------------

_CREATE_HEALTH_TABLE = """
CREATE TABLE IF NOT EXISTS governance_health (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    checked_at  REAL    NOT NULL,
    score       REAL    NOT NULL,
    status      TEXT    NOT NULL,
    details     TEXT    NOT NULL   -- JSON blob
)
"""

_INSERT_HEALTH_ROW = """
INSERT INTO governance_health (checked_at, score, status, details)
VALUES (?, ?, ?, ?)
"""

# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------

_10_MB = 10 * 1_024 * 1_024


def _count_policies(root: Path) -> int:
    """Count YAML rule files under 04-governance/02-standards/rules/."""
    rules_dir = root / "04-governance" / "02-standards" / "rules"
    if not rules_dir.exists():
        return 0
    return sum(1 for f in rules_dir.rglob("*.yaml"))


def _event_log_size(root: Path) -> int:
    """Return size of the primary event log DB in bytes (0 if missing)."""
    # Prefer HIVE_CORE.db at root; fall back to legacy path
    candidates = [
        root / "HIVE_CORE.db",
        root / "07-memory" / "02-state" / "event_log.db",
    ]
    for p in candidates:
        if p.exists():
            try:
                return p.stat().st_size
            except OSError:
                pass
    return 0


def _stale_wal_bytes(root: Path) -> int:
    """Sum of .db-wal file sizes under 07-memory/04-sqlite/."""
    wal_dir = root / "07-memory" / "04-sqlite"
    if not wal_dir.exists():
        return 0
    total = 0
    for wal in wal_dir.glob("*.db-wal"):
        try:
            total += wal.stat().st_size
        except OSError:
            pass
    return total


def _governor_load(root: Path) -> float:
    """Read the last known governor load from its health DB if available."""
    health_db = root / "07-memory" / "04-sqlite" / "governance_health.db"
    if not health_db.exists():
        return 0.0
    try:
        with sqlite3.connect(str(health_db)) as conn:
            row = conn.execute(
                "SELECT score FROM governance_health ORDER BY checked_at DESC LIMIT 1"
            ).fetchone()
            return float(row[0]) if row else 0.0
    except sqlite3.Error:
        return 0.0


def _memory_pressure() -> float:
    """Return 0–1 memory pressure via psutil (0.0 if unavailable)."""
    try:
        import psutil  # type: ignore[import]

        return psutil.virtual_memory().percent / 100.0
    except Exception:  # ImportError or platform error
        return 0.0


# ---------------------------------------------------------------------------
# Monitor
# ---------------------------------------------------------------------------


class GovernanceHealthMonitor:
    """Aggregate governance health checker.

    Parameters
    ----------
    root_dir:
        Absolute path to the SharedBrain repository root.

    Attributes
    ----------
    _last_result:
        The dict returned by the most recent :meth:`run_full_check` call.
        ``None`` before the first call.
    """

    def __init__(self, root_dir: str | Path | None = None) -> None:
        if root_dir is None:
            # Infer from this file's location: .../08-infrastructure/02-systems/governance/
            root_dir = Path(__file__).resolve().parents[3]
        self.root_dir = Path(root_dir)
        self._last_result: dict[str, Any] | None = None

        # Ensure the target SQLite directory exists
        db_dir = self.root_dir / "07-memory" / "04-sqlite"
        db_dir.mkdir(parents=True, exist_ok=True)
        self._db_path = db_dir / "governance_health.db"
        self._ensure_schema()

    # ------------------------------------------------------------------
    # Schema management
    # ------------------------------------------------------------------

    def _ensure_schema(self) -> None:
        try:
            with sqlite3.connect(str(self._db_path)) as conn:
                conn.execute(_CREATE_HEALTH_TABLE)
                conn.commit()
        except sqlite3.Error as exc:
            logger.warning("[HealthMonitor] Schema init failed: %s", exc)

    # ------------------------------------------------------------------
    # Individual checks
    # ------------------------------------------------------------------

    def _check_governor_load(self) -> dict[str, Any]:
        load = _governor_load(self.root_dir)
        return {
            "name": "governor_load",
            "value": round(load, 3),
            "ok": load < 0.80,
            "weight": 0.30,
        }

    def _check_event_log_size(self) -> dict[str, Any]:
        size = _event_log_size(self.root_dir)
        ratio = min(1.0, size / (200 * 1_024 * 1_024))  # 200 MB ceiling
        return {
            "name": "event_log_size",
            "value": round(ratio, 3),
            "size_bytes": size,
            "ok": ratio < 0.70,
            "weight": 0.25,
        }

    def _check_active_policies(self) -> dict[str, Any]:
        count = _count_policies(self.root_dir)
        # >100 policies is a governance complexity warning
        ok = count <= 100
        return {
            "name": "active_policy_count",
            "value": count,
            "ok": ok,
            "weight": 0.15,
        }

    def _check_stale_wal(self) -> dict[str, Any]:
        total = _stale_wal_bytes(self.root_dir)
        pressure = min(1.0, total / (50 * 1_024 * 1_024))  # 50 MB ceiling
        return {
            "name": "stale_wal",
            "value": round(pressure, 3),
            "total_bytes": total,
            "ok": total < _10_MB,
            "weight": 0.20,
        }

    def _check_memory_pressure(self) -> dict[str, Any]:
        pressure = _memory_pressure()
        return {
            "name": "memory_pressure",
            "value": round(pressure, 3),
            "ok": pressure < 0.85,
            "weight": 0.10,
        }

    # ------------------------------------------------------------------
    # Aggregation
    # ------------------------------------------------------------------

    def run_full_check(self, root_dir: str | Path | None = None) -> dict[str, Any]:
        """Run all sub-checks and persist summary to governance_health.db.

        Parameters
        ----------
        root_dir:
            Override root directory for this specific check (optional).

        Returns
        -------
        dict
            ``{"score": float, "status": str, "checks": [...], "checked_at": float}``
        """
        if root_dir is not None:
            # Temporary override — rebuild monitor state
            old_root = self.root_dir
            self.root_dir = Path(root_dir)
            try:
                return self.run_full_check()
            finally:
                self.root_dir = old_root

        checks = [
            self._check_governor_load(),
            self._check_event_log_size(),
            self._check_active_policies(),
            self._check_stale_wal(),
            self._check_memory_pressure(),
        ]

        # Weighted average of normalised values (0 = healthy, 1 = saturated)
        weighted_sum = 0.0
        for c in checks:
            val = c["value"]
            # Normalise policy count (raw integer) to 0–1
            if c["name"] == "active_policy_count":
                val = min(1.0, val / 100.0)
            weighted_sum += val * c["weight"]

        score = round(1.0 - min(1.0, weighted_sum), 3)  # 1.0 = perfect health

        if score >= 0.90:
            status = "excellent"
        elif score >= 0.75:
            status = "healthy"
        elif score >= 0.55:
            status = "warning"
        elif score >= 0.30:
            status = "degraded"
        else:
            status = "critical"

        result: dict[str, Any] = {
            "score": score,
            "status": status,
            "checks": checks,
            "checked_at": time.time(),
        }
        self._last_result = result
        self._persist(result)
        return result

    def health_score(self) -> float:
        """Return aggregate health score (0.0 = failed, 1.0 = perfect).

        Runs a full check if no prior result is available.
        """
        if self._last_result is None:
            self.run_full_check()
        assert self._last_result is not None
        return self._last_result["score"]

    # ------------------------------------------------------------------
    # Persistence
    # ------------------------------------------------------------------

    def _persist(self, result: dict[str, Any]) -> None:
        """Write result snapshot to governance_health.db."""
        try:
            self._ensure_schema()
            with sqlite3.connect(str(self._db_path)) as conn:
                conn.execute(
                    _INSERT_HEALTH_ROW,
                    (
                        result["checked_at"],
                        result["score"],
                        result["status"],
                        json.dumps(result["checks"]),
                    ),
                )
                conn.commit()
        except Exception as exc:
            logger.warning("[HealthMonitor] Persist failed: %s", exc)

    def latest_from_db(self) -> dict[str, Any] | None:
        """Read the most recent row from the health DB (useful for UI)."""
        try:
            with sqlite3.connect(str(self._db_path)) as conn:
                row = conn.execute(
                    "SELECT checked_at, score, status, details "
                    "FROM governance_health ORDER BY checked_at DESC LIMIT 1"
                ).fetchone()
            if row is None:
                return None
            return {
                "checked_at": row[0],
                "score": row[1],
                "status": row[2],
                "checks": json.loads(row[3]),
            }
        except Exception as exc:
            logger.warning("[HealthMonitor] latest_from_db failed: %s", exc)
            return None
