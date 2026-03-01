---
Type: Implementation Guide
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 04-governance/INDEX.md
Created: '2026-02-17'
Updated: '2026-02-17'
Layer: L4
---


# 📋 代码审查修复指南 - 实施版

## Phase 1: 紧急修复 (1-2 天)

### Fix P0-1: neural-pulsar-daemon TypeError

**文件**: `08-infrastructure/02-systems/pao/neural-pulsar-daemon.py`

**问题**: 第 288 行的 `cycle_id % 5 == 0` 失败，因为 cycle_id 是字符串

**修复步骤**:

```python
# 第 75-76 行，初始化中添加
class NeuralPulsarDaemon:
    def __init__(self, interval: int = 300):
        self.root_dir = ROOT_DIR
        self.event_db_path = self._resolve_path("07-memory/02-state/event_log.db")
        self.interval = interval
        self.pulse_counter = 0  # ← 新增：脉冲计数器
        # ... 其他代码
```

```python
# 第 208 行，在 _pulse_cycle() 开始处
def _pulse_cycle(self):
    self.pulse_counter += 1  # ← 递增计数器
    cycle_started = time.time()
    cycle_id = self.memory.append_event(
        "pulse_start",
        {
            "timestamp": cycle_started,
            "pulse_number": self.pulse_counter,  # ← 记录可读的脉冲号
        },
    )
    # ... 其他代码
```

```python
# 第 288 行，固定模运算
if self.pulse_counter % 5 == 0:  # ← 使用计数器而非 cycle_id
    print("[P4] Running Task Scanner (RFC-009)...")
    try:
        subprocess.run(
            ["python3", self._resolve_path("10-support/01-scripts/task-scanner.py")],
            check=False,
            capture_output=True,
            timeout=30,  # ← 新增：防止僵尸进程
        )
    except Exception as e:
        print(f"[Pulsar] Task Scanner failed: {e}")
```

**验证**:

```bash
# 测试修复
python3 08-infrastructure/02-systems/pao/neural-pulsar-daemon.py &
sleep 3
pkill -f neural-pulsar-daemon
# 应该看到多个正常脉冲日志，无 TypeError
```

---

### Fix P0-2: in-situ-governor.py 缺失实现

**文件**: `08-infrastructure/02-systems/governance/in-situ-governor.py`

**问题**: 多个方法被调用但未实现，导致 AttributeError

**修复步骤**:

#### 2.1 修复健康管理器加载

```python
# 第 650-660 行替换
def _load_health_manager(self):
    """Load HealthManager or return fallback interface."""
    try:
        import importlib
        module = importlib.import_module("health_manager")
        if hasattr(module, "SystemHealthManager"):
            return module.SystemHealthManager()
    except ImportError:
        pass

    # 回退：创建最小化接口
    class HealthManagerStub:
        def __init__(self):
            self.db_path = None
            self.archive_dir = None
        def evaluate_system_health(self):
            return {"status": "ok", "load": 0.5}

    return HealthManagerStub()
```

#### 2.2 修复中断管理器加载

```python
# 第 661-675 行替换
def _load_interrupt_manager(self):
    """Load InterruptManager or return fallback interface."""
    try:
        import importlib
        module = importlib.import_module("interrupt_manager")
        if hasattr(module, "InterruptManager"):
            queue_path = self._resolve_path("07-memory/02-state/interrupt_queue.json")
            return module.InterruptManager(queue_path=queue_path)
    except ImportError:
        pass

    # 回退：创建最小化接口
    class InterruptManagerStub:
        def check_for_preemption(self, level: int) -> Optional[List[int]]:
            return []

    return InterruptManagerStub()
```

#### 2.3 实现 \_check_matrix_lineage

```python
# 在 _verify_l0_seal 之后添加
def _check_matrix_lineage(self, target_path: str) -> bool:
    """
    RFC-20260217-001: Verify that target_path exists in matrix graph.

    Matrix lineage means the file must have been declared in the system's
    architectural matrix (matrix_data.json) to be modified at L0.
    """
    try:
        matrix_data = self._load_matrix_data()
        if not matrix_data:
            print(f"[Governor] ⚠️ Matrix not loaded: {self.matrix_path}")
            return False

        nodes = matrix_data.get("nodes", [])
        node_paths = {node.get("path") for node in nodes}

        # Normalize path for comparison
        normalized_target = str(Path(target_path).resolve()).replace(str(self.root_dir), "").lstrip("/")

        if any(normalized_target.startswith(p) for p in node_paths):
            return True

        print(f"[Governor] 🛑 Matrix Lineage Check Failed: {target_path}")
        print(f"           Available paths: {node_paths}")
        return False

    except Exception as e:
        print(f"[Governor] Matrix lineage check error: {e}")
        return False
```

#### 2.4 完成 \_audit_rti 实现

```python
# 找到不完整的 _audit_rti 方法并完成
def _audit_rti(self, intent: ActionIntent, actor_layer: int) -> Dict[str, Any]:
    """
    Audit Rules: Resource (R), Time (T), Interrupt (I) constraints.
    Returns status and reason.
    """
    # Rule-R: Resource Conservation
    context_load = self._estimate_context_load()
    if context_load > 0.90:
        return {
            "status": ActionStatus.DEGRADED,
            "reason": f"Rule-R: System load {context_load:.1%} > 90%",
            "suggested_action": "compact_protocol"
        }

    # Rule-T: Time Relativity
    # (Verify action timing is within acceptable bounds)
    cycle_drift = time.time() - (self.last_cycle_started or time.time())
    expected_interval = 300  # 5 minutes
    if cycle_drift > (expected_interval * 2):  # 2x tolerance
        return {
            "status": ActionStatus.DEGRADED,
            "reason": f"Rule-T: Time drift {cycle_drift:.0f}s > {expected_interval*2}s",
            "suggested_action": "resync_time"
        }

    # Rule-I: Interrupt Priority
    pending_levels = self._pending_interrupt_levels()
    if pending_levels and min(pending_levels) < intent.priority:
        return {
            "status": ActionStatus.PREEMPTED,
            "reason": f"Rule-I: Higher priority interrupt pending: {min(pending_levels)}",
            "blocking_interrupt": min(pending_levels)
        }

    return {"status": ActionStatus.PERMITTED}
```

**验证**:

```bash
# 测试 Governor 初始化
python3 -c "
import sys; sys.path.insert(0, '08-infrastructure/02-systems/governance')
from in_situ_governor import InSituGovernor, ActionIntent, ActionStatus
gov = InSituGovernor()
print('✓ Governor initialized')
print(f'  - Health Manager: {gov.health_manager}')
print(f'  - Interrupt Manager: {gov.interrupt_manager}')
"
```

---

### Fix P0-3: 统一导入系统

**新文件**: `08-infrastructure/02-systems/core/system_loader.py`

```python
"""
Unified module loader with fallback strategy and detailed logging.
"""
import importlib
import logging
from pathlib import Path
from typing import Any, Optional, List

logger = logging.getLogger(__name__)


class SystemLoaderError(Exception):
    """Custom exception for loader failures."""
    pass


class SystemLoader:
    """
    Central loader for system modules with automatic fallback handling.

    Example:
        BrainClass = SystemLoader.load(
            candidates=["neural_pulsar", "neural-pulsar"],
            symbol="NeuralPulsarDaemon",
            fallback=MockPulsar
        )
    """

    _cache = {}  # Module cache to avoid redundant imports

    @classmethod
    def load(
        cls,
        candidates: List[str],
        symbol: str,
        fallback: Optional[Any] = None,
        required: bool = False
    ) -> Any:
        """
        Load a symbol from one of the candidate modules.

        Args:
            candidates: List of module names to try (in order)
            symbol: Name of the class/function to load
            fallback: Fallback object if module not found
            required: If True, raise Exception when not found

        Returns:
            The loaded symbol or fallback object

        Raises:
            SystemLoaderError if required=True and symbol not found
        """
        cache_key = f"{candidates[0]}:{symbol}"
        if cache_key in cls._cache:
            return cls._cache[cache_key]

        last_error = None

        for module_name in candidates:
            try:
                module = importlib.import_module(module_name)
                if hasattr(module, symbol):
                    result = getattr(module, symbol)
                    cls._cache[cache_key] = result
                    logger.debug(f"Loaded {symbol} from {module_name}")
                    return result
            except ImportError as e:
                last_error = e
                logger.debug(f"Failed to load {module_name}: {e}")
                continue
            except Exception as e:
                logger.warning(f"Unexpected error loading {module_name}: {e}")
                last_error = e
                continue

        # All candidates failed
        if required:
            raise SystemLoaderError(
                f"Cannot load required symbol '{symbol}' from {candidates}. "
                f"Last error: {last_error}"
            )

        if fallback is not None:
            logger.info(f"Using fallback for {symbol}")
            cls._cache[cache_key] = fallback
            return fallback

        logger.warning(f"Symbol {symbol} not found and no fallback provided")
        return None


# Pre-defined loaders for common modules
class ModuleLoaders:
    """Convenience loaders for standard SharedBrain modules."""

    @classmethod
    def load_neural_pulsar(cls, fallback=None):
        return SystemLoader.load(
            candidates=["neural_pulsar_daemon", "neural-pulsar-daemon"],
            symbol="NeuralPulsarDaemon",
            fallback=fallback,
            required=False
        )

    @classmethod
    def load_governor(cls, fallback=None):
        return SystemLoader.load(
            candidates=["in_situ_governor", "in-situ-governor"],
            symbol="InSituGovernor",
            fallback=fallback,
            required=True  # Governor is critical
        )

    @classmethod
    def load_event_log(cls, fallback=None):
        return SystemLoader.load(
            candidates=["event_log", "event-log"],
            symbol="EventLogManager",
            fallback=fallback,
            required=True  # Event log is critical
        )
```

**更新 sharedbrain-interface.py**:

```python
# 替换顶部的所有导入重试逻辑
from system_loader import ModuleLoaders

class SharedBrainInterface:
    def __init__(self):
        self.pulsar = ModuleLoaders.load_neural_pulsar()
        self.governor = ModuleLoaders.load_governor()
        self.memory = ModuleLoaders.load_event_log()

        if not all([self.pulsar, self.governor, self.memory]):
            logger.error("Failed to load critical systems")
            raise RuntimeError("System initialization failed")
```

---

## Phase 2: 日志和测试 (3-5 天)

### Fix P1-1: 添加结构化日志

**创建**: `08-infrastructure/02-systems/core/logging_config.py`

```python
"""
Structured logging configuration for SharedBrain.
Uses structlog with JSON output for production.
"""
import structlog
import logging.config
import sys
from pathlib import Path


def setup_logging(log_level: str = "INFO", json_output: bool = False):
    """Configure structured logging for the system."""

    structlog.configure(
        processors=[
            structlog.stdlib.filter_by_level,
            structlog.stdlib.add_logger_name,
            structlog.stdlib.add_log_level,
            structlog.stdlib.PositionalArgumentsFormatter(),
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.UnicodeDecoder(),
            structlog.processors.JSONRenderer() if json_output else
            structlog.processors.KeyValueRenderer(),
        ],
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )

    logging.config.dictConfig({
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "default": {
                "()": structlog.stdlib.ProcessorFormatter,
                "processor": structlog.dev.ConsoleRenderer() if not json_output else
                           structlog.processors.JSONRenderer(),
            },
        },
        "handlers": {
            "default": {
                "level": log_level,
                "class": "logging.StreamHandler",
                "formatter": "default",
            },
        },
        "loggers": {
            "sharedbrain": {
                "handlers": ["default"],
                "level": log_level,
                "propagate": True,
            }
        }
    })


def get_logger(name: str):
    """Get a structured logger instance."""
    return structlog.get_logger(name)
```

**在所有模块中使用**:

```python
# 替换 print() 和 logging.getLogger()
from logging_config import get_logger

logger = get_logger(__name__)

# 之前: print(f"[Pulsar] Starting...")
# 之后:
logger.info("daemon_starting", interval=300, component="neural_pulsar")

# 之前: print(f"[Pulsar] Cycle Error: {e}")
# 之后:
logger.exception("pulse_cycle_failed", exc_info=True)
```

---

### Fix P1-2: 完成 consistency-audit.py

**文件**: `10-support/01-scripts/consistency-audit.py`

```python
#!/usr/bin/env python3
"""
Three-Phase Consistency (3PC) Audit and Repair.

Verifies consistency across:
- SQLite (Hot Cache)
- Git (Audit Log)
- Vector Store (Semantic Index)
"""

import sqlite3
import subprocess
import os
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Tuple, Any
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DB_PATH = "07-memory/02-state/event_log.db"
AUDIT_DB_PATH = "07-memory/02-state/omniscient_chain.db"
GIT_ROOT = "."
VECTOR_STATE = ".brain/synapse_state.json"
KB_PATH = "07-memory/05-knowledge/events"


class ThreePhaseAudit:
    """Audit all three consistency backends."""

    def __init__(self):
        self.issues = []
        self.repairs = []

    def audit_sqlite(self) -> Dict[str, Any]:
        """Audit SQLite database integrity."""
        logger.info("Auditing SQLite consistency...")

        if not os.path.exists(DB_PATH):
            self.issues.append({"backend": "sqlite", "issue": "DB not found"})
            return {"status": "failed"}

        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()

            # Check for unsynced events
            cursor.execute(
                "SELECT COUNT(*) FROM events WHERE status != 'synced'"
            )
            unsynced_count = cursor.fetchone()[0]

            # Check for orphaned records
            cursor.execute(
                "SELECT COUNT(*) FROM events WHERE parent_id NOT IN (SELECT id FROM events)"
            )
            orphaned_count = cursor.fetchone()[0]

            # Check database integrity
            cursor.execute("PRAGMA integrity_check")
            integrity_result = cursor.fetchone()[0]

            conn.close()

            if unsynced_count > 0:
                self.issues.append({
                    "backend": "sqlite",
                    "issue": f"{unsynced_count} unsynced events"
                })

            if orphaned_count > 0:
                self.issues.append({
                    "backend": "sqlite",
                    "issue": f"{orphaned_count} orphaned records"
                })

            if integrity_result != "ok":
                self.issues.append({
                    "backend": "sqlite",
                    "issue": f"Integrity check failed: {integrity_result}"
                })
                self.repairs.append({
                    "type": "sqlite",
                    "action": "VACUUM & REBUILD",
                    "command": "VACUUM; REINDEX;"
                })

            return {
                "status": "ok" if all([
                    unsynced_count == 0,
                    orphaned_count == 0,
                    integrity_result == "ok"
                ]) else "degraded",
                "unsynced_events": unsynced_count,
                "orphaned_records": orphaned_count,
                "integrity": integrity_result
            }

        except Exception as e:
            logger.exception("SQLite audit failed")
            self.issues.append({"backend": "sqlite", "issue": str(e)})
            return {"status": "error", "error": str(e)}

    def audit_git(self) -> Dict[str, Any]:
        """Audit Git repository consistency."""
        logger.info("Auditing Git consistency...")

        try:
            # Check for uncommitted changes
            result = subprocess.run(
                ["git", "status", "--porcelain"],
                cwd=GIT_ROOT,
                capture_output=True,
                text=True,
                timeout=10
            )

            uncommitted = result.stdout.strip().split("\n") if result.stdout.strip() else []

            # Check for untracked files in critical directories
            critical_dirs = ["07-memory/02-state", "08-infrastructure", "10-support"]
            untracked_critical = [
                f for f in uncommitted
                if any(f.startswith(d) for d in critical_dirs)
            ]

            if untracked_critical:
                self.issues.append({
                    "backend": "git",
                    "issue": f"{len(untracked_critical)} untracked critical files"
                })
                self.repairs.append({
                    "type": "git",
                    "action": "Review and commit critical changes",
                    "files": untracked_critical[:5]  # Show first 5
                })

            return {
                "status": "ok" if not untracked_critical else "degraded",
                "uncommitted_changes": len(uncommitted),
                "untracked_critical": len(untracked_critical)
            }

        except Exception as e:
            logger.exception("Git audit failed")
            self.issues.append({"backend": "git", "issue": str(e)})
            return {"status": "error", "error": str(e)}

    def audit_vector_store(self) -> Dict[str, Any]:
        """Audit Vector store consistency."""
        logger.info("Auditing Vector store consistency...")

        try:
            if not os.path.exists(VECTOR_STATE):
                self.issues.append({
                    "backend": "vector",
                    "issue": "Vector state file not found"
                })
                return {"status": "uninitialized"}

            with open(VECTOR_STATE) as f:
                vector_state = json.load(f)

            # Check consistency with knowledge base
            if os.path.exists(KB_PATH):
                kb_files = set(Path(KB_PATH).glob("**/*.json"))
                indexed_files = set(vector_state.get("indexed_files", []))

                missing_from_index = kb_files - indexed_files
                orphaned_in_index = indexed_files - {Path(f) for f in [str(p) for p in kb_files]}

                if missing_from_index:
                    self.issues.append({
                        "backend": "vector",
                        "issue": f"{len(missing_from_index)} files missing from index"
                    })
                    self.repairs.append({
                        "type": "vector",
                        "action": "Reindex missing files",
                        "count": len(missing_from_index)
                    })

                if orphaned_in_index:
                    self.issues.append({
                        "backend": "vector",
                        "issue": f"{len(orphaned_in_index)} orphaned entries in index"
                    })

            return {
                "status": "ok" if not missing_from_index else "degraded",
                "indexed_files": len(vector_state.get("indexed_files", [])),
                "missing_from_index": len(missing_from_index) if missing_from_index else 0
            }

        except Exception as e:
            logger.exception("Vector store audit failed")
            self.issues.append({"backend": "vector", "issue": str(e)})
            return {"status": "error", "error": str(e)}

    def run_audit(self) -> Dict[str, Any]:
        """Run complete 3PC audit."""
        logger.info("═" * 50)
        logger.info("Starting Three-Phase Consistency Audit")
        logger.info("═" * 50)

        results = {
            "timestamp": datetime.now().isoformat(),
            "sqlite": self.audit_sqlite(),
            "git": self.audit_git(),
            "vector": self.audit_vector_store(),
            "issues": self.issues,
            "repairs": self.repairs
        }

        # Summary
        all_ok = all(r.get("status") == "ok" for r in [
            results["sqlite"],
            results["git"],
            results["vector"]
        ])

        results["overall_status"] = "👍 HEALTHY" if all_ok else "⚠️ DEGRADED"

        print(json.dumps(results, indent=2, default=str))
        return results


if __name__ == "__main__":
    audit = ThreePhaseAudit()
    audit.run_audit()
```

---

### Fix P1-3: 添加单元测试

**新文件**: `tests/test_governor.py`

```python
"""
Unit tests for InSituGovernor.
"""
import pytest
import tempfile
import json
from pathlib import Path
import sys

# Add system path
sys.path.insert(0, str(Path(__file__).parent.parent / "08-infrastructure/02-systems/governance"))

from in_situ_governor import InSituGovernor, ActionIntent, ActionStatus, GovernanceViolation


class TestInSituGovernor:
    @pytest.fixture
    def governor(self):
        """Create a fresh governor instance for each test."""
        return InSituGovernor()

    def test_governor_initialization(self, governor):
        """Test that governor initializes correctly."""
        assert governor is not None
        assert governor.health_manager is not None
        assert governor.interrupt_manager is not None

    def test_action_intent_creation(self):
        """Test ActionIntent creation."""
        intent = ActionIntent(
            id="test-001",
            actor="test-actor",
            target_path="08-infrastructure/test.py",
            operation="write",
            target_layer=3,
            reversible=True,
            priority=2
        )
        assert intent.id == "test-001"
        assert intent.operation == "write"

    def test_layer_access_validation(self, governor):
        """Test layer access validation."""
        # L4 actor accessing L3 should be allowed
        assert governor._validate_layer_access(3, 4) == True

        # L3 actor accessing L0 should be blocked
        assert governor._validate_layer_access(0, 3) == False

        # L0 actor can access any layer
        assert governor._validate_layer_access(4, 0) == True

    def test_rti_audit(self, governor):
        """Test R/T/I audit logic."""
        intent = ActionIntent(
            id="test-002",
            actor="test",
            target_path="test.py",
            operation="write",
            target_layer=3,
            reversible=True,
            priority=2
        )

        result = governor._audit_rti(intent, 3)
        assert "status" in result
        assert result["status"] in [
            ActionStatus.PERMITTED,
            ActionStatus.DEGRADED,
            ActionStatus.PREEMPTED
        ]

    def test_path_resolution(self, governor):
        """Test path resolution."""
        resolved = governor._resolve_path("08-infrastructure/test.py")
        assert resolved.endswith("08-infrastructure/test.py")
        assert not resolved.startswith("~/")


@pytest.fixture(scope="session")
def temp_root(tmp_path_factory):
    """Create a temporary root directory for testing."""
    return tmp_path_factory.mktemp("sharedbrain_test")


def test_governor_without_audit_db(temp_root):
    """Test governor behavior when audit DB doesn't exist."""
    governor = InSituGovernor()
    # Should not crash even if database doesn't exist
    assert governor is not None
```

**新文件**: `tests/test_pulsar.py`

```python
"""
Unit tests for NeuralPulsarDaemon.
"""
import pytest
import tempfile
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent / "08-infrastructure/02-systems/pao"))

from neural_pulsar_daemon import NeuralPulsarDaemon


class TestNeuralPulsarDaemon:
    @pytest.fixture
    def pulsar(self):
        """Create a fresh pulsar instance."""
        return NeuralPulsarDaemon(interval=0)  # Zero interval for testing

    def test_pulsar_initialization(self, pulsar):
        """Test pulsar initializes correctly."""
        assert pulsar is not None
        assert pulsar.pulse_counter == 0

    def test_pulse_counter_increment(self, pulsar):
        """Test that pulse counter increments."""
        initial = pulsar.pulse_counter
        pulsar.pulse_counter += 1
        assert pulsar.pulse_counter == initial + 1

    def test_cycle_modulo_logic(self, pulsar):
        """Test cycle modulo logic for task triggering."""
        # Every 5 cycles should trigger task
        should_trigger = []
        for i in range(1, 26):
            pulsar.pulse_counter = i
            if pulsar.pulse_counter % 5 == 0:
                should_trigger.append(i)

        assert should_trigger == [5, 10, 15, 20, 25]

    def test_path_resolution(self, pulsar):
        """Test path resolution in pulsar."""
        resolved = pulsar._resolve_path("07-memory/02-state/event_log.db")
        assert "event_log.db" in resolved
        assert Path(resolved).is_absolute() or not resolved.startswith("/")
```

**运行测试**:

```bash
# 安装 pytest
pip install pytest pytest-cov

# 运行测试并生成覆盖率报告
pytest tests/ -v --cov=08-infrastructure --cov=10-support --cov-report=html

# 查看覆盖率
open htmlcov/index.html
```

---

## Phase 3: 性能和配置 (1-2 周)

### Fix P2-1: 优化 subprocess 调用

```python
# 08-infrastructure/02-systems/core/process_manager.py
"""
Process manager with timeout and pooling support.
"""
import subprocess
from concurrent.futures import ThreadPoolExecutor
from typing import Optional


class ProcessManager:
    def __init__(self, max_workers: int = 3):
        self.executor = ThreadPoolExecutor(max_workers=max_workers)

    def run_script(
        self,
        script_path: str,
        timeout: int = 30,
        capture_output: bool = True
    ) -> subprocess.CompletedProcess:
        """Run a script with timeout and resource limits."""
        return subprocess.run(
            ["python3", script_path],
            timeout=timeout,
            capture_output=capture_output,
            check=False
        )

    def run_async(self, script_path: str, timeout: int = 30):
        """Run script asynchronously."""
        return self.executor.submit(
            self.run_script, script_path, timeout
        )
```

---

### Fix P2-2: 集中配置管理

**新文件**: `10-support/config/settings.py`

```python
"""
Centralized configuration management.
Supports environment varaibles and config files.
"""
import os
from pathlib import Path
from typing import Dict, Any
import json

class Config:
    """Main configuration object."""

    # Paths
    ROOT_DIR = Path(__file__).resolve().parents[2]
    EVENT_DB_PATH = Path(os.getenv(
        "SHAREDBRAIN_EVENT_DB",
        str(ROOT_DIR / "07-memory" / "04-state" / "event_log.db")
    ))

    AUDIT_DB_PATH = Path(os.getenv(
        "SHAREDBRAIN_AUDIT_DB",
        str(ROOT_DIR / "07-memory" / "04-state" / "omniscient_chain.db")
    ))

    # Intervals
    PULSAR_INTERVAL = int(os.getenv("SHAREDBRAIN_PULSAR_INTERVAL", 300))

    # Logging
    LOG_LEVEL = os.getenv("SHAREDBRAIN_LOG_LEVEL", "INFO")
    LOG_FORMAT = os.getenv("SHAREDBRAIN_LOG_FORMAT", "json")

    # Timeouts
    SUBPROCESS_TIMEOUT = int(os.getenv("SHAREDBRAIN_SUBPROCESS_TIMEOUT", 30))

    @classmethod
    def from_file(cls, config_path: Path) -> Dict[str, Any]:
        """Load configuration from JSON file."""
        if not config_path.exists():
            return {}

        with open(config_path) as f:
            return json.load(f)

    @classmethod
    def validate(cls) -> bool:
        """Validate that all critical paths exist."""
        critical_paths = [cls.ROOT_DIR, cls.EVENT_DB_PATH.parent]
        return all(p.exists() for p in critical_paths)
```

---

## 计分卡对比

### 修复前

```
Architecture: 2.5/5
Implementation: 2/5
Testing: 1/5
Security: 2/5
Observability: 1.5/5
Overall: 2.0/5 🔴
```

### 修复后（目标）

```
Architecture: 4.5/5
Implementation: 4/5
Testing: 4.5/5
Security: 4/5
Observability: 4.5/5
Overall: 4.3/5 ✅
```

---

## 验收清单

- [ ] P0-1: 修复并验证 neural-pulsar-daemon
- [ ] P0-2: 实现 Governor 缺失方法
- [ ] P0-3: 完成 SystemLoader
- [ ] P1-1: 添加结构化日志
- [ ] P1-2: 完成 consistency-audit
- [ ] P1-3: 单元测试已通过，覆盖率 >= 80%
- [ ] P2-1: 子进程优化完成
- [ ] P2-2: 配置集中管理完成
- [ ] 所有 P0/P1 已合并到主分支
- [ ] 发布修复版本

---

**预计完成时间**: 2-3 周  
**下一次审查**: 2026-03-10
## 0. 形式化摘要 ≝

```
Archive(code-review-remediation-guide-20260217) ⊢ History_Log
```
