"""governor_stubs.py — Fallback health/interrupt managers for InSituGovernor.

These classes are used when system_loader is not importable.  They perform
real I/O checks (DB size, WAL scan, psutil) rather than being no-ops.
"""
import json
import logging
import os
import sqlite3
from pathlib import Path


class _StubHealthManager:
    """Production-quality fallback health manager (P3-A).

    Used when system_loader imports fail.  Does real I/O checks so that
    the governor operates correctly even without the full system stack.
    """

    _WAL_WARN_BYTES = 10 * 1024 * 1024  # 10 MB stale-WAL threshold

    def __init__(self):
        self.db_path = None
        self.archive_dir = None
        # Optional: set by loading code to enable WAL glob checks.
        self.root_dir: str | None = None

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _infer_root(self) -> "Path | None":
        """Derive project root from db_path when root_dir is not set."""
        if self.root_dir:
            return Path(self.root_dir)
        if not self.db_path:
            return None
        candidate = Path(self.db_path).resolve().parent
        for _ in range(6):
            if (candidate / "07-memory").exists():
                return candidate
            parent = candidate.parent
            if parent == candidate:
                break
            candidate = parent
        return None

    def _check_db_size(self, db_path: str) -> tuple[float, dict]:
        """Return (ratio 0–1, check_dict) for DB file size."""
        try:
            db_size = os.path.getsize(db_path)
            ratio = min(1.0, db_size / (100 * 1024 * 1024))
            return ratio, {"ok": ratio < 0.70, "size_bytes": db_size, "ratio": round(ratio, 3)}
        except OSError as exc:
            return 0.5, {"ok": False, "error": str(exc)}

    def _check_pending_ratio(self, db_path: str) -> tuple[float, dict]:
        """Return (ratio 0–1, check_dict) for pending/frozen events."""
        try:
            with sqlite3.connect(db_path) as conn:
                total = int(conn.execute("SELECT COUNT(*) FROM events").fetchone()[0] or 0)
                if total == 0:
                    return 0.0, {"ok": True, "pending": 0, "total": 0, "ratio": 0.0}
                pending = int(
                    conn.execute(
                        "SELECT COUNT(*) FROM events WHERE status IN ('pending','frozen')"
                    ).fetchone()[0]
                    or 0
                )
                ratio = pending / total
                return ratio, {
                    "ok": ratio < 0.50,
                    "pending": pending,
                    "total": total,
                    "ratio": round(ratio, 3),
                }
        except sqlite3.Error as exc:
            return 0.0, {"ok": True, "error": str(exc)}

    def _check_stale_wal(self) -> tuple[float, dict]:
        """Scan 07-memory/04-sqlite/*.db-wal for files > 10 MB.

        Returns (pressure 0–1, check_dict).
        """
        root = self._infer_root()
        if root is None:
            return 0.0, {"ok": True, "skipped": True, "reason": "root_dir unknown"}
        wal_dir = root / "07-memory" / "04-sqlite"
        if not wal_dir.exists():
            return 0.0, {"ok": True, "skipped": True, "reason": "dir not found"}
        large_wals: list[dict] = []
        total_bytes = 0
        try:
            for wal_file in wal_dir.glob("*.db-wal"):
                try:
                    sz = wal_file.stat().st_size
                    total_bytes += sz
                    if sz > self._WAL_WARN_BYTES:
                        large_wals.append({"file": wal_file.name, "size_bytes": sz})
                except OSError:
                    pass
        except Exception as exc:
            return 0.0, {"ok": True, "error": str(exc)}
        pressure = min(1.0, total_bytes / (50 * 1024 * 1024))  # saturates at 50 MB
        return pressure, {
            "ok": len(large_wals) == 0,
            "large_wals": large_wals,
            "total_bytes": total_bytes,
            "pressure": round(pressure, 3),
        }

    def _check_system_resources(self) -> tuple[float, dict]:
        """Check CPU + memory pressure via psutil (graceful fallback)."""
        try:
            import psutil  # type: ignore[import]

            cpu_pct = psutil.cpu_percent(interval=0.1)
            mem = psutil.virtual_memory()
            mem_pct = mem.percent
            # Normalise: pressure is max of (cpu/100, mem_used/100)
            pressure = max(cpu_pct / 100.0, mem_pct / 100.0)
            return pressure, {
                "ok": pressure < 0.85,
                "cpu_pct": cpu_pct,
                "mem_pct": mem_pct,
                "pressure": round(pressure, 3),
            }
        except ImportError:
            return 0.0, {"ok": True, "skipped": True, "reason": "psutil not installed"}
        except Exception as exc:
            return 0.0, {"ok": True, "error": str(exc)}

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def evaluate_system_health(self) -> dict:
        """Production-quality health check.

        Returns a structured dict::

            {
                "status": "healthy"|"warning"|"degraded"|"critical",
                "load": 0.0–1.0,
                "checks": {
                    "db_size": {...},
                    "pending_ratio": {...},
                    "stale_wal": {...},
                    "system_resources": {...},
                },
                "fallback": True,
            }
        """
        db_path = self.db_path

        if not db_path or not os.path.exists(db_path):
            return {
                "status": "unknown",
                "load": 0.5,
                "checks": {},
                "fallback": True,
            }

        try:
            size_ratio, db_check = self._check_db_size(db_path)
            pending_ratio, pending_check = self._check_pending_ratio(db_path)
            wal_pressure, wal_check = self._check_stale_wal()
            sys_pressure, sys_check = self._check_system_resources()

            # Weighted composite load
            load = min(
                1.0,
                size_ratio * 0.35
                + pending_ratio * 0.30
                + wal_pressure * 0.20
                + sys_pressure * 0.15,
            )

            # Status ladder
            if load >= 0.95:
                status = "critical"
            elif load >= 0.85:
                status = "degraded"
            elif load >= 0.65:
                status = "warning"
            else:
                status = "healthy"

            # Any individual WARNING-level signal overrides "healthy"
            if status == "healthy" and wal_check.get("large_wals"):
                status = "warning"

            return {
                "status": status,
                "load": round(load, 3),
                "checks": {
                    "db_size": db_check,
                    "pending_ratio": pending_check,
                    "stale_wal": wal_check,
                    "system_resources": sys_check,
                },
                "fallback": True,
            }
        except Exception as exc:
            return {"status": "error", "load": 0.5, "checks": {}, "fallback": True, "error": str(exc)}

    def get_degradation_level(self, load: float) -> int:
        if load > 0.95:
            return 3
        elif load > 0.85:
            return 2
        elif load > 0.65:
            return 1
        return 0

    def handle_emergency(self) -> None:
        logging.warning("[HealthManager Stub] Emergency handling (stub)")

class _StubInterruptManager:
    """Production-quality fallback interrupt manager (P3-A).

    Reads from a JSON queue file **and** honours the
    ``SHAREDBRAIN_PREEMPT_LEVEL`` environment variable so that tests and
    operators can force-preempt at a given level without modifying disk state.
    """

    def __init__(self, queue_path=None):
        self.queue_path = queue_path

    def check_for_preemption(self, level: int) -> dict | None:
        """Check for a pending interrupt that outranks *level*.

        Priority rules (lower number = higher priority):
        1. ``SHAREDBRAIN_PREEMPT_LEVEL`` env var forces a synthetic interrupt
           at that level, regardless of the queue file.
        2. Queue file entries with ``status == "pending"`` and
           ``entry["level"] < level``.
        """
        # -- 1. Env-var override (testing / operator escape hatch) ----------
        env_level_str = os.environ.get("SHAREDBRAIN_PREEMPT_LEVEL", "").strip()
        if env_level_str:
            try:
                env_level = int(env_level_str)
                if env_level < level:
                    return {
                        "id": "env-override",
                        "level": env_level,
                        "status": "pending",
                        "reason": f"SHAREDBRAIN_PREEMPT_LEVEL={env_level}",
                        "source": "env",
                    }
            except ValueError:
                logging.warning(
                    "[InterruptManager Stub] Invalid SHAREDBRAIN_PREEMPT_LEVEL=%r", env_level_str
                )

        # -- 2. Queue-file check -------------------------------------------
        if not self.queue_path or not os.path.exists(self.queue_path):
            return None

        try:
            with open(self.queue_path, encoding="utf-8") as fh:
                queue_data = json.load(fh)

            pending = [i for i in queue_data if i.get("status") == "pending"]
            if not pending:
                return None

            # Find highest priority pending interrupt
            highest = min(pending, key=lambda x: x.get("level", 3))
            if highest.get("level", 3) < level:
                return highest
            return None
        except Exception:
            return None

