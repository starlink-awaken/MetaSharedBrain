"""
Terminology Capability for AGE
Migrated from TerminologyPulseSubscriber.

This capability performs terminology consistency checks on documentation.
"""

import importlib.util
import logging
import sys
from datetime import datetime, timedelta
from pathlib import Path

from ..capability import Capability
from ..models import CapabilityMetadata, ExecutionContext, ExecutionResult

logger = logging.getLogger(__name__)

# Directory containing this file — used as a base for relative path searches
_SYSTEMS = Path(__file__).parent.parent.parent


class TerminologyCapability(Capability):
    """
    Terminology consistency checking capability.

    Performs multi-level scans:
    - Level 1: Recent 1h modified files
    - Level 2: Recent 6h modified files
    - Level 3: Full scan of all documentation
    """

    def __init__(self, root_dir: Path):
        self.root_dir = root_dir
        self.terminology_checker_path = self._find_checker(root_dir)
        self.last_violations = []
        self.last_scan_time: datetime | None = None

        if self.terminology_checker_path is None:
            logger.warning(
                "📚 terminology_checker.py not found in any search path; "
                "terminology checks will be skipped"
            )
        else:
            logger.info(
                "📚 TerminologyCapability initialized (checker: %s)",
                self.terminology_checker_path,
            )

    @classmethod
    def _find_checker(cls, root_dir: Path) -> "Path | None":
        """
        Search for terminology_checker.py in multiple candidate locations.

        Candidates (in priority order):
        1. ``_SYSTEMS/`` — same tree as the capability package itself
        2. ``_SYSTEMS/../../../10-support/01-scripts/`` — three levels up then into support
        3. ``root_dir / 10-support / 01-scripts /`` — explicit root-relative path

        Returns the first existing path, or ``None`` if none are found.
        """
        candidates = [
            _SYSTEMS / "terminology_checker.py",
            (_SYSTEMS / ".." / ".." / ".." / "10-support" / "01-scripts" / "terminology_checker.py").resolve(),
            root_dir / "10-support" / "01-scripts" / "terminology_checker.py",
        ]
        for candidate in candidates:
            if candidate.exists():
                return candidate
        return None

    def execute(self, context: ExecutionContext) -> ExecutionResult:
        """
        Execute terminology check.

        Context parameters:
        - level: Scan level (1, 2, or 3)
        - targets: Optional list of specific files to check
        """
        # Graceful fallback when the checker script is unavailable
        if self.terminology_checker_path is None:
            logger.warning(
                "📚 Skipping terminology check: terminology_checker.py not found"
            )
            return ExecutionResult(
                success=True,
                data={
                    'status': 'SKIPPED',
                    'message': (
                        "terminology_checker.py was not found in any of the expected "
                        "locations; install it under 10-support/01-scripts/ to enable checks"
                    ),
                    'violations': [],
                },
                metrics={'violation_count': 0, 'files_scanned': 0},
            )

        try:
            # Get scan level from context
            level = context.parameters.get('level', 1)
            targets = context.parameters.get('targets', None)

            logger.info(f"📚 Starting terminology check (level {level})")
            self.last_scan_time = datetime.now()

            # Determine scan scope
            if targets is None:
                recent_hours = {1: 1, 2: 6, 3: None}.get(level, 1)
                if recent_hours:
                    targets = self._recent_md_files(recent_hours)
                    if not targets:
                        logger.debug(f"📚 No .md files modified in last {recent_hours}h")
                        return ExecutionResult(
                            success=True,
                            data={'violations': [], 'skipped': True},
                            metrics={'violation_count': 0, 'files_scanned': 0}
                        )

            # Run check
            violations = self._run_check(targets)
            self.last_violations = violations

            # Prepare result
            success = len(violations) == 0

            if violations:
                logger.warning(f"📚 Found {len(violations)} terminology violations")
                self._save_report(violations, f"L{level}")
            else:
                logger.info("📚 ✅ No violations found")

            return ExecutionResult(
                success=success,
                data={
                    'violations': violations,
                    'level': level,
                    'scan_time': self.last_scan_time.isoformat()
                },
                metrics={
                    'violation_count': len(violations),
                    'files_scanned': len(targets) if targets else 0,
                    'terms_affected': len({v['term'] for v in violations})
                }
            )

        except Exception as e:
            logger.error(f"📚 Terminology check failed: {e}")
            return ExecutionResult(
                success=False,
                error=str(e)
            )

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
        if self.terminology_checker_path is None or not self.terminology_checker_path.exists():
            logger.warning(
                "📚 terminology_checker.py not found at %s",
                self.terminology_checker_path,
            )
            return []

        try:
            # Load the terminology checker module
            spec = importlib.util.spec_from_file_location(
                "terminology_checker", str(self.terminology_checker_path)
            )
            if spec is None or spec.loader is None:
                return []

            mod = importlib.util.module_from_spec(spec)
            sys.modules["terminology_checker"] = mod
            spec.loader.exec_module(mod)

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

        except Exception as exc:
            logger.error(f"📚 terminology_checker API failed: {exc}")
            return []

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
                "Source: AGE TerminologyCapability",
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
                f"_Generated by AGE TerminologyCapability at {datetime.now().isoformat()}_"
            ])

            report_file.write_text("\n".join(report_lines), encoding="utf-8")
            logger.info(f"📚 Report saved to {report_file}")

        except Exception as exc:
            logger.error(f"📚 Failed to save terminology report: {exc}")

    def validate(self, config: dict) -> bool:
        """Validate capability configuration."""
        required = ['root_dir']
        return all(k in config for k in required)

    def get_metadata(self) -> CapabilityMetadata:
        """Get capability metadata."""
        return CapabilityMetadata(
            name='terminology_checker',
            version='2.0.0',
            description='Terminology consistency checking for documentation',
            dependencies=[],
            author='@Prime (migrated from TerminologyPulseSubscriber)'
        )

    def on_load(self) -> None:
        """Called when capability is loaded."""
        logger.info("📚 TerminologyCapability loaded")

    def on_unload(self) -> None:
        """Called when capability is unloaded."""
        logger.info("📚 TerminologyCapability unloaded")

    def health_check(self) -> bool:
        """Check capability health."""
        # Check if terminology checker script exists
        return self._find_checker(self.root_dir) is not None
