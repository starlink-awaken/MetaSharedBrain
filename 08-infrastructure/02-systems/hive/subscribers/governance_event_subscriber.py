"""
🛡️ GovernanceEventSubscriber — RFC-035 Phase 3 事件驱动治理扫描订阅者
监听 rfc.created / rule.updated / file.committed 事件，
在文件变更时立即触发增量合规扫描，无需等待脉冲周期。
"""

import logging
import subprocess
import sys
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

# Events that trigger an immediate governance scan
GOVERNANCE_EVENTS = frozenset({
    "rfc.created",
    "rfc.updated",
    "rule.updated",
    "file.committed",
    "governance.check_requested",
})


class GovernanceEventSubscriber:
    """
    订阅治理相关事件，在文件变更时立即运行 governance_check.py --file <path>
    或增量扫描受影响的文件集合。

    事件 payload 预期字段（均可选）:
      - path (str | list[str]): 受影响文件路径，支持单路径或路径列表
      - full_scan (bool): 若为 True，执行全量扫描（默认: False）
    """

    def __init__(self, event_bus: Any, root_dir: Path):
        self.bus = event_bus
        self.root_dir = root_dir
        self.last_results: list[dict] = []

        self._governance_script = (
            root_dir / "10-support" / "01-scripts" / "governance_check.py"
        )

        for event_type in GOVERNANCE_EVENTS:
            self.bus.subscribe(event_type, self._on_governance_event)

        logger.info(
            "🛡️ GovernanceEventSubscriber registered for events: %s",
            sorted(GOVERNANCE_EVENTS),
        )

    # ------------------------------------------------------------------
    # Event handler
    # ------------------------------------------------------------------

    def _on_governance_event(self, event: Any) -> None:
        intent = getattr(event, "intent", None) or getattr(event, "type", None)
        payload = getattr(event, "payload", {}) or {}

        if isinstance(payload, dict):
            paths = payload.get("path")
            full_scan = payload.get("full_scan", False)
        else:
            paths = None
            full_scan = False

        logger.info("🛡️ GovernanceEventSubscriber triggered by event: %s", intent)

        if full_scan or not paths:
            self._run_full_scan(intent)
        else:
            if isinstance(paths, str):
                paths = [paths]
            self._run_incremental_scan(paths, intent)

    # ------------------------------------------------------------------
    # Scan runners
    # ------------------------------------------------------------------

    def _run_full_scan(self, trigger_event: str | None) -> None:
        """Run a full governance check (equivalent to `make check`)"""
        if not self._governance_script.exists():
            logger.warning("governance_check.py not found at %s", self._governance_script)
            return

        try:
            result = subprocess.run(
                [sys.executable, str(self._governance_script)],
                capture_output=True,
                text=True,
                cwd=str(self.root_dir),
                timeout=120,
            )
            self._record_result(trigger_event, "full", None, result)
        except subprocess.TimeoutExpired:
            logger.error("🛡️ Full governance scan timed out")
        except Exception as exc:
            logger.error("🛡️ Full governance scan error: %s", exc)

    def _run_incremental_scan(self, paths: list[str], trigger_event: str | None) -> None:
        """Scan only the specified files"""
        if not self._governance_script.exists():
            logger.warning("governance_check.py not found at %s", self._governance_script)
            return

        # Filter to .md files that actually exist
        md_paths = [
            p for p in paths
            if p.endswith(".md") and (self.root_dir / p).exists()
        ]
        if not md_paths:
            logger.debug("🛡️ No .md files to scan in event payload")
            return

        try:
            result = subprocess.run(
                [sys.executable, str(self._governance_script), "--files", *md_paths],
                capture_output=True,
                text=True,
                cwd=str(self.root_dir),
                timeout=60,
            )
            self._record_result(trigger_event, "incremental", md_paths, result)
        except subprocess.TimeoutExpired:
            logger.error("🛡️ Incremental governance scan timed out for %s", md_paths)
        except Exception as exc:
            logger.error("🛡️ Incremental governance scan error: %s", exc)

    # ------------------------------------------------------------------
    # Result handling
    # ------------------------------------------------------------------

    def _record_result(
        self,
        trigger_event: str | None,
        scan_type: str,
        paths: list[str] | None,
        proc: subprocess.CompletedProcess,
    ) -> None:
        errors = self._count_errors(proc.stdout + proc.stderr)
        entry = {
            "trigger": trigger_event,
            "scan_type": scan_type,
            "paths": paths,
            "returncode": proc.returncode,
            "errors": errors,
        }
        self.last_results.append(entry)
        # Keep only last 50 results
        if len(self.last_results) > 50:
            self.last_results = self.last_results[-50:]

        if errors:
            logger.warning(
                "🛡️ Governance scan (%s) found %d error(s) — trigger: %s",
                scan_type, errors, trigger_event,
            )
            # Emit a governance.violation event for downstream subscribers
            self._emit_violation_event(errors, scan_type, paths)
        else:
            logger.info(
                "🛡️ Governance scan (%s) clean — trigger: %s", scan_type, trigger_event
            )

    def _count_errors(self, output: str) -> int:
        for line in output.splitlines():
            if "Errors:" in line:
                try:
                    return int(line.split("Errors:")[-1].strip().split()[0])
                except (ValueError, IndexError):
                    pass
        return 0

    def _emit_violation_event(
        self, count: int, scan_type: str, paths: list[str] | None
    ) -> None:
        try:
            self.bus.publish(
                "governance.violation",
                payload={"count": count, "scan_type": scan_type, "paths": paths},
            )
        except Exception as exc:
            logger.debug("Could not publish governance.violation event: %s", exc)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    @property
    def subscribed_events(self) -> frozenset:
        return GOVERNANCE_EVENTS
