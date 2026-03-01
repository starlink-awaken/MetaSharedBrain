"""
governance_services_mixin.py — Runtime and backup services mixin for InSituGovernor.

Extracted from in_situ_governor.py to keep the main module under 800 lines.
Contains: interrupt/circuit-breaker runtime, context load estimation,
          health/interrupt manager loaders, path resolution, and backup utilities.
"""
from __future__ import annotations

import hashlib
import importlib
import json
import logging
import os
import shutil
import sqlite3
import sys
from datetime import datetime
from pathlib import Path
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    pass

DEFAULT_SPRINT_CAP_MILLI_ECU = 100000


class _FallbackHealthManager:
    """Minimal stub used when system_loader and health_manager are unavailable."""
    def __init__(self):
        self.db_path = None
        self.archive_dir = None

    def evaluate_system_health(self):
        return {"status": "unknown", "load": 0.5, "fallback": True}

    def get_degradation_level(self, load: float):
        return 0

    def handle_emergency(self):
        pass


class _FallbackInterruptManager:
    """Minimal stub used when system_loader and interrupt_manager are unavailable."""
    def __init__(self, queue_path=None):
        self.queue_path = queue_path

    def check_for_preemption(self, level: int):
        return None


class GovernanceServicesMixin:
    """Mixin providing runtime, loader, and backup methods for InSituGovernor.

    Assumes the host class has:
      self.root_dir, self.interrupt_queue_path, self.event_db_path,
      self.health_manager, self._event_log_manager
    and has ActionIntent available at import time.
    """

    def _pending_interrupt_levels(self) -> list[int]:
        queue_path = self.interrupt_queue_path
        if not os.path.exists(queue_path):
            return []
        try:
            with open(queue_path, encoding="utf-8") as f:
                queue = json.load(f)
            levels: list[int] = []
            for item in queue:
                if item.get("status") != "pending":
                    continue
                level = item.get("level")
                if isinstance(level, int):
                    levels.append(level)
            return levels
        except Exception:
            return []

    def _compute_spend_ratio(self, sprint_id: str) -> float:
        try:
            if self._event_log_manager is None:
                try:
                    from memory.event_log import EventLogManager
                except ImportError:
                    memory_path = Path(__file__).resolve().parent.parent / "memory"
                    if str(memory_path) not in sys.path:
                        sys.path.insert(0, str(memory_path))
                    from event_log import EventLogManager  # noqa: PLC0415

                self._event_log_manager = EventLogManager(db_path=self.event_db_path)

            total_spend = int(self._event_log_manager.get_total_spend(sprint_id))
        except Exception:
            return 0.0

        sprint_cap_raw = os.environ.get(
            "SHAREDBRAIN_SPRINT_CAP_MILLI_ECU", str(DEFAULT_SPRINT_CAP_MILLI_ECU)
        )
        try:
            sprint_cap = int(sprint_cap_raw)
        except (TypeError, ValueError):
            sprint_cap = DEFAULT_SPRINT_CAP_MILLI_ECU

        if sprint_cap == 0:
            return 1.0
        return total_spend / float(sprint_cap)

    def _inject_circuit_breaker_int1(self) -> None:
        queue_path = Path(self.interrupt_queue_path)
        queue_path.parent.mkdir(parents=True, exist_ok=True)

        queue: list[dict[str, Any]] = []
        if queue_path.exists():
            try:
                with open(queue_path, encoding="utf-8") as f:
                    loaded = json.load(f)
                if isinstance(loaded, list):
                    queue = loaded
            except Exception:
                queue = []

        exists = any(
            item.get("level") == 1 and item.get("source") == "CircuitBreaker"
            for item in queue
            if isinstance(item, dict)
        )
        if exists:
            return

        queue.append({
            "level": 1,
            "source": "CircuitBreaker",
            "reason": "TotalSpend/SprintCap >= 0.90",
            "timestamp": datetime.now().isoformat(),
            "status": "pending",
        })
        with open(queue_path, "w", encoding="utf-8") as f:
            json.dump(queue, f, ensure_ascii=False, indent=2)

    def _estimate_context_load(self) -> float:
        if not self.health_manager:
            return 0.0

        db_path = getattr(self.health_manager, "db_path", self.event_db_path)
        size_ratio = 0.0
        pending_ratio = 0.0

        if os.path.exists(db_path):
            try:
                size_ratio = min(1.0, os.path.getsize(db_path) / (100 * 1024 * 1024))
            except OSError:
                size_ratio = 0.0
            try:
                with sqlite3.connect(db_path) as conn:
                    cursor = conn.execute("SELECT COUNT(*) FROM events")
                    total = int(cursor.fetchone()[0] or 0)
                    if total > 0:
                        cursor = conn.execute(
                            "SELECT COUNT(*) FROM events WHERE status IN ('pending', 'frozen')"
                        )
                        pending = int(cursor.fetchone()[0] or 0)
                        pending_ratio = pending / total
            except sqlite3.Error:
                pending_ratio = 0.0

        return min(1.0, size_ratio * 0.55 + pending_ratio * 0.45)

    def _load_health_manager(self):
        try:
            try:
                from system_loader import ModuleLoaders
                manager = ModuleLoaders.load_health_manager()
                if isinstance(manager, type):
                    manager = manager()
            except ImportError:
                try:
                    module = importlib.import_module("health_manager")
                except ImportError:
                    module = importlib.import_module("health-manager")
                manager = module.SystemHealthManager()

            manager.db_path = self.event_db_path
            manager.archive_dir = self._resolve_path("07-memory/12-archive")
            os.makedirs(manager.archive_dir, exist_ok=True)
            return manager
        except Exception as e:
            logging.warning(f"[Governor] Health manager load failed: {e}, using fallback")
            manager = _FallbackHealthManager()
            manager.db_path = self.event_db_path
            manager.archive_dir = self._resolve_path("07-memory/12-archive")
            return manager

    def _load_interrupt_manager(self):
        try:
            from system_loader import ModuleLoaders
            manager = ModuleLoaders.load_interrupt_manager()
            if isinstance(manager, type):
                queue_path = self._resolve_path("07-memory/02-state/interrupt_queue.json")
                return manager(queue_path=queue_path)
            return manager
        except Exception as e:
            logging.warning(f"[Governor] Interrupt manager load failed: {e}, using fallback")
            queue_path = self._resolve_path("07-memory/02-state/interrupt_queue.json")
            return _FallbackInterruptManager(queue_path=queue_path)

    def _resolve_path(self, path_value: str) -> str:
        path = Path(path_value)
        if path.is_absolute():
            return str(path)
        return str((self.root_dir / path).resolve())

    # ── Backup utilities ──────────────────────────────────────────────────────

    def _create_backup(self, intent: Any) -> str | None:
        """Create versioned backup of target before irreversible action."""
        try:
            backup_dir = Path("07-memory/02-state/backups")
            backup_dir.mkdir(parents=True, exist_ok=True)
            target_path = Path(intent.target_path)

            if not target_path.exists():
                print(f"[Governor] Target does not exist yet: {intent.target_path}")
                return self._create_backup_manifest(intent, backup_dir, None)

            if target_path.is_file():
                return self._backup_file(intent, target_path, backup_dir)
            elif target_path.is_dir():
                return self._backup_directory(intent, target_path, backup_dir)
            return None
        except Exception as e:
            print(f"[Governor] Backup creation failed: {e}")
            return None

    def _backup_file(self, intent: Any, target_path: Path, backup_dir: Path) -> str | None:
        """Backup a single file with versioning."""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_id = f"backup_{timestamp}_{hashlib.md5(str(target_path).encode()).hexdigest()[:8]}"
            backup_item_dir = backup_dir / backup_id
            backup_item_dir.mkdir(parents=True, exist_ok=True)
            shutil.copy2(target_path, backup_item_dir / target_path.name)
            return self._create_backup_manifest(intent, backup_dir, backup_id)
        except Exception as e:
            print(f"[Governor] File backup failed: {e}")
            return None

    def _backup_directory(self, intent: Any, target_path: Path, backup_dir: Path) -> str | None:
        """Backup an entire directory with versioning."""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_id = f"backup_{timestamp}_{hashlib.md5(str(target_path).encode()).hexdigest()[:8]}"
            backup_item_dir = backup_dir / backup_id
            backup_item_dir.mkdir(parents=True, exist_ok=True)
            shutil.copytree(target_path, backup_item_dir / target_path.name, dirs_exist_ok=True)
            return self._create_backup_manifest(intent, backup_dir, backup_id)
        except Exception as e:
            print(f"[Governor] Directory backup failed: {e}")
            return None

    def _create_backup_manifest(
        self, intent: Any, backup_dir: Path, backup_id: str | None
    ) -> str | None:
        """Create manifest entry for backup with metadata."""
        try:
            manifest_path = backup_dir / "manifest.json"
            manifest: dict = {}
            if manifest_path.exists():
                with open(manifest_path) as f:
                    manifest = json.load(f)

            if not backup_id:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                backup_id = f"backup_{timestamp}_nofile"

            manifest[backup_id] = {
                "id": backup_id,
                "timestamp": datetime.now().isoformat(),
                "actor": intent.actor,
                "action": intent.operation,
                "target_path": intent.target_path,
                "intent_id": intent.id,
                "priority": intent.priority,
                "checksum": self._compute_target_checksum(intent.target_path),
            }
            with open(manifest_path, "w") as f:
                json.dump(manifest, f, indent=2)
            return backup_id
        except Exception as e:
            print(f"[Governor] Manifest creation failed: {e}")
            return None

    def _compute_target_checksum(self, target_path: str) -> str:
        """Compute SHA-256 checksum of target for integrity verification."""
        try:
            path = Path(target_path)
            if not path.exists():
                return "none"
            if path.is_file():
                sha256 = hashlib.sha256()
                with open(path, "rb") as f:
                    for chunk in iter(lambda: f.read(4096), b""):
                        sha256.update(chunk)
                return sha256.hexdigest()
            return "directory"
        except Exception:
            return "error"
