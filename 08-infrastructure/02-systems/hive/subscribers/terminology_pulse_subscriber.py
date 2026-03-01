"""
📚 TerminologyPulseSubscriber (Ring 7) — 脉冲驱动术语一致性检查订阅者
实现定期术语一致性检查，确保文档质量。
默认 scan_interval=3（每 3 个脉冲 ≈ 15 分钟扫一次，间隔可配置）。
"""

import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)


class TerminologyPulseSubscriber:
    """
    订阅 system_pulse 事件，周期性地对文档执行术语一致性检查。

    扫描策略（3 级，由脉冲频率驱动）：
      - Level 1 (每 scan_interval 脉冲)：扫描最近 1h 修改的文件
      - Level 2 (每 scan_interval*4 脉冲)：扫描最近 6h 修改的文件
      - Level 3 (每 scan_interval*12 脉冲)：全量扫描所有文档
    """

    def __init__(
        self,
        event_bus: Any,
        root_dir: Path,
        scan_interval: int = 3,
    ):
        self.bus = event_bus
        self.root_dir = root_dir
        self.scan_interval = scan_interval
        self.pulse_count = 0
        self.last_violations: list[dict] = []
        self.last_scan_time: datetime | None = None

        self._terminology_checker_path = (
            root_dir / "10-support" / "01-scripts" / "terminology_checker.py"
        )

        self.bus.subscribe("terminology_pulse", self.on_pulse)
        logger.info("📚 TerminologyPulseSubscriber registered (interval=%d)", scan_interval)

    # ------------------------------------------------------------------
    # Pulse handler
    # ------------------------------------------------------------------

    def on_pulse(self, event: Any):
        if getattr(event, "intent", None) != "system_pulse":
            return

        self.pulse_count += 1

        # Level 3: Full scan every 12 intervals (~1 hour with 5min pulse)
        if self.pulse_count % (self.scan_interval * 12) == 0:
            self._scan(level=3)
        # Level 2: Recent 6h scan every 4 intervals (~20 min)
        elif self.pulse_count % (self.scan_interval * 4) == 0:
            self._scan(level=2)
        # Level 1: Recent 1h scan every interval (~15 min)
        elif self.pulse_count % self.scan_interval == 0:
            self._scan(level=1)

    # ------------------------------------------------------------------
    # Scan logic
    # ------------------------------------------------------------------

    def _scan(self, level: int):
        """Run terminology check at the given level."""
        recent_hours = {1: 1, 2: 6, 3: None}.get(level, 1)
        label = f"L{level}" + ("" if recent_hours is None else f" (last {recent_hours}h)")

        logger.info("📚 [TermPulse] Starting scan %s …", label)
        self.last_scan_time = datetime.now()

        # Collect recently modified .md files for L1/L2; None means all files
        targets = self._recent_md_files(recent_hours) if recent_hours else None

        if targets is not None and not targets:
            logger.debug("📚 No .md files modified in last %dh — skipping scan", recent_hours)
            return

        violations = self._run_check(targets)
        self.last_violations = violations

        if violations:
            count = len(violations)
            logger.warning(
                "📚 [TermPulse] Scan %s found %d terminology violation(s)",
                label,
                count,
            )
            self._emit_violation_event(violations, label)
            self._save_report(violations, label)
        else:
            logger.info("📚 [TermPulse] Scan %s — ✅ 0 violations", label)

    def _recent_md_files(self, hours: int) -> list[str]:
        """Return repo-relative paths of .md files modified within the last N hours."""
        cutoff = datetime.now() - timedelta(hours=hours)
        results = []

        # Scan pillar directories
        pillar_dirs = [
            "00-origin", "01-philosophy", "02-heaven", "03-vision",
            "04-governance", "05-actors", "06-context", "07-memory",
            "08-infrastructure", "09-output", "10-support"
        ]

        for pillar in pillar_dirs:
            pillar_path = self.root_dir / pillar
            if not pillar_path.exists():
                continue

            for md in pillar_path.rglob("*.md"):
                # Skip excluded directories
                parts = md.parts
                if any(p in parts for p in (".git", "node_modules", "__pycache__", "07-memory/09-audit")):
                    continue
                try:
                    mtime = datetime.fromtimestamp(md.stat().st_mtime)
                    if mtime >= cutoff:
                        results.append(str(md.relative_to(self.root_dir)))
                except OSError:
                    pass

        return results

    def _run_check(self, targets: list[str] | None) -> list[dict]:
        """
        Invoke terminology_checker.py and return list of violations.

        Returns:
            List of dicts with keys: term, file, line, violation
        """
        if not self._terminology_checker_path.exists():
            logger.warning("📚 terminology_checker.py not found at %s", self._terminology_checker_path)
            return []

        try:
            import importlib.util
            import sys

            # Load the terminology checker module
            spec = importlib.util.spec_from_file_location(
                "terminology_checker", str(self._terminology_checker_path)
            )
            if spec is None or spec.loader is None:
                return []

            mod = importlib.util.module_from_spec(spec)
            sys.modules["terminology_checker"] = mod
            spec.loader.exec_module(mod)  # type: ignore[attr-defined]

            # Create checker instance
            checker = mod.TerminologyChecker(verbose=False)

            if targets:
                # Scan specific files
                for target in targets:
                    file_path = self.root_dir / target
                    if file_path.exists():
                        checker.check_file(file_path)
            else:
                # Full scan
                for pillar in ["00-origin", "01-philosophy", "02-heaven", "03-vision",
                              "04-governance", "05-actors", "06-context", "07-memory",
                              "08-infrastructure", "09-output", "10-support"]:
                    pillar_path = self.root_dir / pillar
                    if pillar_path.exists():
                        checker.check_directory(pillar_path)

            # Convert violations to structured format
            violations = []
            for term, term_violations in checker.violations.items():
                for file_path, line_num, violation_msg in term_violations:
                    violations.append({
                        "term": term,
                        "file": str(file_path),
                        "line": line_num,
                        "violation": violation_msg
                    })

            return violations

        except Exception as exc:  # noqa: BLE001
            logger.error("📚 terminology_checker API failed: %s", exc)
            return []

    def _emit_violation_event(self, violations: list[dict], label: str):
        """Publish a terminology.violation event to the bus."""
        try:
            # Group violations by term
            by_term = {}
            for v in violations:
                term = v["term"]
                if term not in by_term:
                    by_term[term] = []
                by_term[term].append(v)

            payload = {
                "source": "TerminologyPulseSubscriber",
                "scan_label": label,
                "violation_count": len(violations),
                "terms_affected": len(by_term),
                "violations_by_term": {
                    term: len(vlist) for term, vlist in by_term.items()
                },
                "sample_violations": violations[:10],  # cap payload size
                "timestamp": datetime.now().isoformat(),
            }
            self.bus.publish("terminology.violation", payload)
        except Exception as exc:  # noqa: BLE001
            logger.debug("📚 Could not publish terminology.violation event: %s", exc)

    def _save_report(self, violations: list[dict], label: str):
        """Save terminology check report to memory layer."""
        try:
            report_dir = self.root_dir / "07-memory" / "06-feedback" / "terminology-reports"
            report_dir.mkdir(parents=True, exist_ok=True)

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            report_file = report_dir / f"terminology-report-{timestamp}.md"

            # Group violations by term
            by_term = {}
            for v in violations:
                term = v["term"]
                if term not in by_term:
                    by_term[term] = []
                by_term[term].append(v)

            # Generate report
            report_lines = [
                "---",
                "Type: Report",
                "Status: ACTIVE",
                f"Created: {datetime.now().strftime('%Y-%m-%d')}",
                "Layer: L4",
                "---",
                "",
                f"# Terminology Check Report — {label}",
                "",
                f"**Scan Time**: {datetime.now().isoformat()}",
                f"**Total Violations**: {len(violations)}",
                f"**Terms Affected**: {len(by_term)}",
                "",
                "---",
                "",
                "## Violations by Term",
                ""
            ]

            for term, term_violations in sorted(by_term.items()):
                report_lines.append(f"### {term} ({len(term_violations)} violations)")
                report_lines.append("")

                # Group by file
                by_file = {}
                for v in term_violations:
                    file = v["file"]
                    if file not in by_file:
                        by_file[file] = []
                    by_file[file].append((v["line"], v["violation"]))

                for file, file_violations in sorted(by_file.items()):
                    report_lines.append(f"**{file}**:")
                    for line, violation in file_violations[:5]:  # Show first 5
                        report_lines.append(f"- Line {line}: {violation}")
                    if len(file_violations) > 5:
                        report_lines.append(f"- ... and {len(file_violations) - 5} more")
                    report_lines.append("")

            report_lines.extend([
                "---",
                "",
                "## Recommendations",
                "",
                "1. Review violations and update terminology usage",
                "2. Run `./brain terminology` for detailed analysis",
                "3. Update `terminology.md` if needed",
                "",
                "---",
                "",
                f"_Generated by TerminologyPulseSubscriber at {datetime.now().isoformat()}_"
            ])

            report_file.write_text("\n".join(report_lines), encoding="utf-8")
            logger.info("📚 [TermPulse] Report saved to %s", report_file)

        except Exception as exc:  # noqa: BLE001
            logger.error("📚 Failed to save terminology report: %s", exc)

    def get_status(self) -> dict:
        """Return current status for dashboard integration."""
        return {
            "pulse_count": self.pulse_count,
            "last_scan": self.last_scan_time.isoformat() if self.last_scan_time else None,
            "violation_count": len(self.last_violations),
            "status": "🟢 HEALTHY" if len(self.last_violations) == 0 else "⚠️ VIOLATIONS"
        }
