"""
🛡️ GovernancePulseSubscriber (Ring 6) — 脉冲驱动治理扫描订阅者
实现 RFC-035 Phase 2: 每 N 个脉冲对最近修改的文件执行轻量级治理扫描。
默认 scan_interval=2（每 2 个脉冲 ≈ 10 分钟扫一次，间隔可配置）。
"""

import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)


class GovernancePulseSubscriber:
    """
    订阅 system_pulse 事件，周期性地对最近修改的 .md 文件执行
    轻量级治理合规扫描（governance_check.py --recent）。

    扫描策略（3 级，由脉冲频率驱动）：
      - Level 1 (每 scan_interval 脉冲)：扫描最近 1h 修改的文件
      - Level 2 (每 scan_interval*6 脉冲)：扫描最近 6h 修改的文件
      - Level 3 (每 scan_interval*24 脉冲)：全量扫描（同 make check）
    """

    def __init__(
        self,
        event_bus: Any,
        root_dir: Path,
        scan_interval: int = 2,
    ):
        self.bus = event_bus
        self.root_dir = root_dir
        self.scan_interval = scan_interval
        self.pulse_count = 0
        self.last_errors: list[str] = []

        self._governance_check_path = (
            root_dir / "10-support" / "01-scripts" / "governance_check.py"
        )

        self.bus.subscribe("governance_pulse", self.on_pulse)
        logger.info("🛡️ GovernancePulseSubscriber registered (interval=%d)", scan_interval)

    # ------------------------------------------------------------------
    # Pulse handler
    # ------------------------------------------------------------------

    def on_pulse(self, event: Any):
        if getattr(event, "intent", None) != "system_pulse":
            return

        self.pulse_count += 1

        if self.pulse_count % (self.scan_interval * 24) == 0:
            self._scan(level=3)
        elif self.pulse_count % (self.scan_interval * 6) == 0:
            self._scan(level=2)
        elif self.pulse_count % self.scan_interval == 0:
            self._scan(level=1)

    # ------------------------------------------------------------------
    # Scan logic
    # ------------------------------------------------------------------

    def _scan(self, level: int):
        """Run governance scan at the given level."""
        recent_hours = {1: 1, 2: 6, 3: None}.get(level, 1)
        label = f"L{level}" + ("" if recent_hours is None else f" (last {recent_hours}h)")

        logger.info("🛡️ [GovPulse] Starting scan %s …", label)

        # Collect recently modified .md files for L1/L2; None means all files
        targets = self._recent_md_files(recent_hours) if recent_hours else None

        if targets is not None and not targets:
            logger.debug("🛡️ No .md files modified in last %dh — skipping scan", recent_hours)
            return

        errors = self._run_check(targets)
        self.last_errors = errors

        if errors:
            count = len(errors)
            logger.warning(
                "🛡️ [GovPulse] Scan %s found %d compliance error(s):\n%s",
                label,
                count,
                "\n".join(f"  • {e}" for e in errors[:10]),
            )
            self._emit_violation_event(errors, label)
        else:
            logger.info("🛡️ [GovPulse] Scan %s — ✅ 0 errors", label)

    def _recent_md_files(self, hours: int) -> list[str]:
        """Return repo-relative paths of .md files modified within the last N hours."""
        cutoff = datetime.now() - timedelta(hours=hours)
        results = []
        for md in self.root_dir.rglob("*.md"):
            # Skip auto-generated dirs and nested repos
            parts = md.parts
            if any(p in parts for p in (".git", "07-memory", "node_modules", "__pycache__")):
                continue
            try:
                mtime = datetime.fromtimestamp(md.stat().st_mtime)
                if mtime >= cutoff:
                    results.append(str(md.relative_to(self.root_dir)))
            except OSError:
                pass
        return results

    def _run_check(self, targets: list[str] | None) -> list[str]:
        """Invoke governance_check.py via Python API and return list of error lines."""
        if not self._governance_check_path.exists():
            logger.warning("🛡️ governance_check.py not found at %s", self._governance_check_path)
            return []
        try:
            import importlib.util

            spec = importlib.util.spec_from_file_location(
                "governance_check", str(self._governance_check_path)
            )
            if spec is None or spec.loader is None:
                return []
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)  # type: ignore[attr-defined]

            if targets:
                # Per-file scan: call check_frontmatter on each target
                errors = []
                for rel_path in targets:
                    abs_path = self.root_dir / rel_path
                    if abs_path.exists():
                        violations = mod.check_frontmatter(abs_path, rel_path)
                        errors.extend(
                            f"ERROR: {rel_path} — {v.message}" for v in violations
                            if getattr(v, "severity", "error") == "error"
                        )
                return errors
            else:
                # Full scan
                result = mod.run_check()
                return [
                    f"ERROR: {v.rel_path} — {v.message}"
                    for v in getattr(result, "violations", [])
                    if getattr(v, "severity", "error") == "error"
                ]
        except Exception as exc:  # noqa: BLE001
            logger.error("🛡️ governance_check API failed: %s", exc)
            return []

    def _emit_violation_event(self, errors: list[str], label: str):
        """Publish a governance.violation event to the bus for downstream consumers."""
        try:
            payload = {
                "source": "GovernancePulseSubscriber",
                "scan_label": label,
                "error_count": len(errors),
                "errors": errors[:20],  # cap payload size
                "timestamp": datetime.now().isoformat(),
            }
            self.bus.publish("governance.violation", payload)
        except Exception as exc:  # noqa: BLE001
            logger.debug("🛡️ Could not publish governance.violation event: %s", exc)
