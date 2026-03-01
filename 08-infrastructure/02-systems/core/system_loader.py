"""
🔧 统一模块加载器 - 带有 Fallback 策略

中心化系统模块加载，防止代码库中脆弱的导入链。
替代了在多个地方重复的三层 try-except 模式。

示例:
    >>> BrainClass = SystemLoader.load(
    ...     candidates=["neural_pulsar", "neural-pulsar"],
    ...     symbol="NeuralPulsarDaemon",
    ...     fallback=MockPulsar
    ... )

Features:
    - 自动尝试多个模块名候选项
    - 支持 fallback 实现
    - 缓存已加载模块
    - 处理 underscore 和 kebab-case 和的模块命名
"""

from __future__ import annotations

import importlib
import logging
import os
import sys
from pathlib import Path
from types import ModuleType
from typing import Any


# 🎯 Path Resolution Strategy: Find SharedBrain Root
def _resolve_system_root() -> Path:
    """Find the SharedBrain root directory robustly."""
    current = Path(__file__).resolve()
    # Ensure we go high enough to reach the real workspace root
    # Search for the directory that contains both '00-origin' and '08-infrastructure'
    for parent in current.parents:
        if (parent / "00-origin").exists() and (parent / "08-infrastructure").exists():
            return parent
    return current.parents[3]


SYSTEM_ROOT = _resolve_system_root()


# 🎯 Auto-Pathing: Ensure core system directories are in sys.path
_CORE_PATHS = [
    SYSTEM_ROOT,
    SYSTEM_ROOT / "04-governance" / "02-standards",
    SYSTEM_ROOT / "08-infrastructure" / "02-systems",
    SYSTEM_ROOT / "08-infrastructure" / "02-systems" / "core",
    SYSTEM_ROOT / "08-infrastructure" / "02-systems" / "governance",
    SYSTEM_ROOT / "08-infrastructure" / "02-systems" / "pao",
    SYSTEM_ROOT / "08-infrastructure" / "02-systems" / "memory",
    SYSTEM_ROOT / "08-infrastructure" / "02-systems" / "matrix",
    SYSTEM_ROOT / "08-infrastructure" / "04-operators" / "os-proxy",
]

# 🎯 Force absolute imports for critical operators
os_proxy_path = str(SYSTEM_ROOT / "08-infrastructure" / "04-operators" / "os-proxy")
if os_proxy_path not in sys.path:
    sys.path.insert(0, os_proxy_path)

for p in _CORE_PATHS:
    if p.exists():
        path_str = str(p)
        if path_str not in sys.path:
            sys.path.insert(0, path_str)

from exceptions import ModuleLoadError  # noqa: E402

logger = logging.getLogger(__name__)


class SystemLoaderError(Exception):
    """系统加载器异常。

    当必需的模块无法加载且未提供 fallback 时抛出。
    """

    pass


class _StubHealthManager:
    """Production-quality fallback health manager (P3-A).

    Used when the real SystemHealthManager cannot be loaded.
    Performs genuine I/O checks so the governor works correctly even
    without the full system stack.
    """

    _WAL_WARN_BYTES = 10 * 1024 * 1024  # 10 MB stale-WAL threshold

    def __init__(self) -> None:
        self.db_path: str | None = None
        self.archive_dir: str | None = None
        # Optional: set by loading code to enable WAL glob checks.
        self.root_dir: str | None = None

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _infer_root(self) -> Path | None:
        """Derive project root from db_path when root_dir is not set."""
        from pathlib import Path as _Path

        if self.root_dir:
            return _Path(self.root_dir)
        if not self.db_path:
            return None
        candidate = _Path(self.db_path).resolve().parent
        for _ in range(6):
            if (candidate / "07-memory").exists():
                return candidate
            parent = candidate.parent
            if parent == candidate:
                break
            candidate = parent
        return None

    def _check_db_size(self, db_path: str) -> tuple[float, dict]:
        try:
            db_size = os.path.getsize(db_path)
            ratio = min(1.0, db_size / (100 * 1024 * 1024))
            return ratio, {"ok": ratio < 0.70, "size_bytes": db_size, "ratio": round(ratio, 3)}
        except OSError as exc:
            return 0.5, {"ok": False, "error": str(exc)}

    def _check_pending_ratio(self, db_path: str) -> tuple[float, dict]:
        import sqlite3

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
        except Exception as exc:
            return 0.0, {"ok": True, "error": str(exc)}

    def _check_stale_wal(self) -> tuple[float, dict]:
        """Scan 07-memory/04-sqlite/*.db-wal for files > 10 MB."""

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
        pressure = min(1.0, total_bytes / (50 * 1024 * 1024))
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

    def evaluate_system_health(self) -> dict[str, Any]:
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

            load = min(
                1.0,
                size_ratio * 0.35
                + pending_ratio * 0.30
                + wal_pressure * 0.20
                + sys_pressure * 0.15,
            )

            if load >= 0.95:
                status = "critical"
            elif load >= 0.85:
                status = "degraded"
            elif load >= 0.65:
                status = "warning"
            else:
                status = "healthy"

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
        """Compute degradation level from a load 0–1 value."""
        if load > 0.95:
            return 3
        elif load > 0.85:
            return 2
        elif load > 0.65:
            return 1
        return 0

    def handle_emergency(self) -> None:
        """Handle emergency (stub implementation)."""
        logger.warning("[HealthManager Stub] Emergency handling (stub)")


class _StubInterruptManager:
    """Production-quality fallback interrupt manager (P3-A).

    Reads from a JSON queue file **and** honours the
    ``SHAREDBRAIN_PREEMPT_LEVEL`` environment variable so that tests and
    operators can force-preempt at a given level without modifying disk state.
    """

    def __init__(self, queue_path: str | None = None) -> None:
        self.queue_path = queue_path

    def check_for_preemption(self, level: int) -> dict[str, Any] | None:
        """Check for a pending interrupt that outranks *level*.

        Priority rules (lower number = higher priority):
        1. ``SHAREDBRAIN_PREEMPT_LEVEL`` env var forces a synthetic interrupt
           at that level, regardless of the queue file.
        2. Queue file entries with ``status == "pending"`` and
           ``entry["level"] < level``.
        """
        import json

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
                logger.warning(
                    "[InterruptManager Stub] Invalid SHAREDBRAIN_PREEMPT_LEVEL=%r", env_level_str
                )

        # -- 2. Queue-file check -------------------------------------------
        if not self.queue_path or not os.path.exists(self.queue_path):
            return None

        try:
            with open(self.queue_path, encoding="utf-8") as f:
                queue: list[dict[str, Any]] = json.load(f)

            pending = [i for i in queue if i.get("status") == "pending"]
            if not pending:
                return None

            highest: dict[str, Any] = min(pending, key=lambda x: x.get("level", 3))
            if highest.get("level", 3) < level:
                return highest
            return None
        except Exception:
            return None


class _NoopConsensus:
    """ConsensusEngine Fallback 实现 - RFC-010."""

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        pass

    def initiate_vote(self, *args: Any, **kwargs: Any) -> None:
        logger.warning("[Consensus Stub] initiate_vote skipped")

    def get_status(self, *args: Any, **kwargs: Any) -> str:
        return "STUB"


class LazyCognitiveProxy:
    """认知模块延迟代理 - RFC-025.

    只有在调用具体方法时，才会通过 ServiceGuard 尝试激活本地认知引擎。
    """

    def __init__(self, candidates: list[str], symbol: str, root_dir: Path) -> None:
        self._candidates = candidates
        self._symbol = symbol
        self._root_dir = root_dir
        self._instance: Any = None

    def _ensure_active(self) -> Any:
        if self._instance is None:
            # 动态导入防止循环依赖
            try:
                from service_guard import get_service_guard
                guard = get_service_guard(self._root_dir)
                # 触发 ACEA 唤醒协议
                guard.wake_up("ollama")
            except ImportError:
                logger.warning("[LazyProxy] ServiceGuard not found, proceeding without auto-wake")

            # 执行真实加载
            # 如果 symbol 是 "module"，则返回整个模块
            if self._symbol == "__module__":
                import importlib
                for mod_name in self._candidates:
                    try:
                        self._instance = importlib.import_module(mod_name)
                        break
                    except ImportError:
                        continue
                if not self._instance:
                    raise ModuleLoadError(module_name=self._candidates[0], symbol="module")
            else:
                self._instance = SystemLoader.load(
                    candidates=self._candidates,
                    symbol=self._symbol,
                    required=True
                )
        return self._instance

    def __getattr__(self, name: str) -> Any:
        instance = self._ensure_active()
        return getattr(instance, name)

    def __call__(self, *args: Any, **kwargs: Any) -> Any:
        instance = self._ensure_active()
        return instance(*args, **kwargs)


class SystemLoader:
    """
    系统模块中心加载器，带有自动 fallback 处理。

    缓存已加载的模块以避免重复导入。

    Attributes:
        _cache: 模块缓存字典

    Example:
        >>> # 加载必需模块
        >>> Governor = SystemLoader.load(
        ...     candidates=["in_situ_governor", "in-situ-governor"],
        ...     symbol="InSituGovernor",
        ...     required=True
        ... )
        >>>
        >>> # 加载可选模块带 fallback
        >>> Processor = SystemLoader.load(
        ...     candidates=["processor"],
        ...     symbol="HybridMemoryProcessor",
        ...     fallback=StubProcessor
        ... )
    """

    _cache: dict[str, Any] = {}  # Module cache

    @classmethod
    def load(
        cls,
        candidates: list[str],
        symbol: str,
        fallback: Any = None,
        required: bool = False,
    ) -> Any:
        """
        Dynamically load a symbol from a list of candidate module names.
        """
        import importlib

        importlib.invalidate_caches()  # Ensure new paths are recognized

        cache_key = f"{','.join(candidates)}::{symbol}"
        if cache_key in cls._cache:
            return cls._cache[cache_key]

        last_error: Exception | None = None

        for module_name in candidates:
            try:
                actual_module_name = module_name
                try:
                    module = importlib.import_module(module_name)
                except ImportError:
                    # Try underscore version if original failed
                    if "-" in module_name:
                        actual_module_name = module_name.replace("-", "_")
                        module = importlib.import_module(actual_module_name)
                    else:
                        raise

                if hasattr(module, symbol):
                    result = getattr(module, symbol)
                    cls._cache[cache_key] = result
                    logger.debug(f"✓ Loaded {symbol} from {actual_module_name}")
                    return result
                else:
                    logger.debug(f"✗ Module {actual_module_name} found but symbol {symbol} missing")
                    last_error = AttributeError(
                        f"Symbol '{symbol}' not found in module '{actual_module_name}'"
                    )

            except ImportError as e:
                last_error = e
                logger.debug(f"✗ Failed to import {module_name}: {e}")
                continue
            except AttributeError as e:
                last_error = e
                logger.debug(f"✗ Symbol error in {module_name}: {e}")
                continue
            except Exception as e:
                logger.exception(f"✗ Unexpected error loading {module_name}")
                last_error = e
                continue

        # All candidates failed
        if required:
            raise ModuleLoadError(
                module_name=candidates[0], symbol=symbol, original_error=last_error
            )

        if fallback is not None:
            logger.info(f"Using fallback for {symbol}")
            cls._cache[cache_key] = fallback
            return fallback

        logger.warning(f"⚠️ Symbol {symbol} not found and no fallback provided")
        return None


# Pre-defined loaders for common SharedBrain modules
class ModuleLoaders:
    """Convenience loaders for standard SharedBrain modules."""

    @classmethod
    def load_pulse_engine(cls) -> Any:
        """Load HivePulseEngine (RFC-026)."""
        return SystemLoader.load(
            candidates=["pulse_engine"],
            symbol="HivePulseEngine",
            required=True
        )

    @classmethod
    def load_neural_pulsar(cls) -> Any:
        """[DEPRECATED] Use load_pulse_engine instead."""
        logger.warning("DEPRECATED: NeuralPulsarDaemon is being replaced by HivePulseEngine (RFC-026)")

        class _NoopPulsar:
            def __init__(self, *args: Any, **kwargs: Any) -> None:
                pass

            def start(self) -> None:
                logger.warning("NeuralPulsarDaemon not available, using noop")

            def stop(self) -> None:
                pass

        return SystemLoader.load(
            candidates=["neural_pulsar_daemon", "neural_pulsar", "neural-pulsar-daemon"],
            symbol="NeuralPulsarDaemon",
            fallback=_NoopPulsar,
            required=False,
        )

    @classmethod
    def load_governor(cls) -> Any:
        """Load InSituGovernor - CRITICAL, no fallback."""
        return SystemLoader.load(
            candidates=["in_situ_governor", "in_situ_governor", "in-situ-governor"],
            symbol="InSituGovernor",
            fallback=None,
            required=True,
        )

    @classmethod
    def load_event_log(cls) -> Any:
        """Load EventLogManager - CRITICAL, no fallback."""
        return SystemLoader.load(
            candidates=["event_log", "event_log", "event-log"],
            symbol="EventLogManager",
            fallback=None,
            required=True,
        )

    @classmethod
    def load_interrupt_manager(cls) -> Any:
        """Load InterruptManager with fallback."""
        return SystemLoader.load(
            candidates=["interrupt_manager", "interrupt_manager", "interrupt-manager"],
            symbol="InterruptManager",
            fallback=_StubInterruptManager,
            required=False,
        )

    @classmethod
    def load_health_manager(cls) -> Any:
        """Load SystemHealthManager with fallback."""
        return SystemLoader.load(
            candidates=["health_manager", "health_manager", "health-manager"],
            symbol="SystemHealthManager",
            fallback=_StubHealthManager,
            required=False,
        )

    @classmethod
    def load_health_radar(cls) -> Any:
        """Load SystemHealthRadar - Observability module."""
        return SystemLoader.load(
            candidates=["system_health_radar", "system-health-radar"],
            symbol="SystemHealthRadar",
            required=False,
        )

    @classmethod
    def load_consensus_engine(cls) -> Any:
        """Load ConsensusEngine with fallback."""
        return SystemLoader.load(
            candidates=["consensus_engine", "consensus-engine"],
            symbol="ConsensusEngine",
            fallback=_NoopConsensus,
            required=False,
        )

    @classmethod
    def load_synapse(cls) -> LazyCognitiveProxy:
        """加载 Synapse 感知引擎 - RFC-025 Lazy Activation."""
        return LazyCognitiveProxy(
            candidates=["synapse"],
            symbol="__module__",
            root_dir=SYSTEM_ROOT
        )

    @classmethod
    def load_economy_ledger(cls) -> Any:
        """Load NectarLedger (RFC-015)."""
        return SystemLoader.load(
            candidates=["economy", "nectar_ledger"],
            symbol="NectarLedger",
            required=True
        )

    @classmethod
    def load_proxy_trap(cls) -> tuple[Any, Any]:
        """Load and activate ProxyTrap."""
        trap_class = SystemLoader.load(
            candidates=["proxy_trap", "proxy-trap"], symbol="ProxyTrap", required=False
        )
        if trap_class:
            # We also need the controller instance if available
            module: ModuleType = importlib.import_module(trap_class.__module__)
            controller = getattr(module, "trap_controller", None)
            return trap_class, controller
        return None, None


if __name__ == "__main__":
    # Simple test
    logging.basicConfig(level=logging.DEBUG)
    print("✓ SystemLoader module loaded successfully")
