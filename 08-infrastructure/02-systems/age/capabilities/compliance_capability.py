"""
Compliance Capability for AGE

This capability verifies compliance across all governance pillars including:
- Running governance_check.py and parsing its results
- RFC coverage per pillar
- Presence of INDEX.md in each pillar directory
"""

import json
import logging
import subprocess
import sys
from pathlib import Path

from ..capability import Capability
from ..models import CapabilityMetadata, ExecutionContext, ExecutionResult

logger = logging.getLogger(__name__)

# Pillar directory prefixes used across the SharedBrain layout
_PILLAR_PREFIXES = (
    "00-origin",
    "01-philosophy",
    "02-heaven",
    "03-vision",
    "04-governance",
    "05-actors",
    "06-context",
    "07-memory",
    "08-infrastructure",
    "09-output",
    "10-support",
)


class ComplianceCapability(Capability):
    """
    Compliance verification capability.

    Verifies:
    - Governance check script results (frontmatter / naming conventions)
    - RFC coverage per pillar
    - Presence of INDEX.md in pillar directories
    """

    def __init__(self, root_dir: Path) -> None:
        self.root_dir = root_dir
        logger.info("📋 ComplianceCapability initialized")

    # ------------------------------------------------------------------
    # Capability interface
    # ------------------------------------------------------------------

    def execute(self, context: ExecutionContext) -> ExecutionResult:
        """
        Run compliance verification.

        Context parameters:
        - check_type: 'governance' | 'rfc_coverage' | 'index_files' | 'full'
        - root_dir: override root directory path (optional)
        """
        try:
            check_type = context.parameters.get("check_type", "full")
            root_dir = Path(context.parameters.get("root_dir", str(self.root_dir)))

            logger.info(f"📋 Starting compliance check (type: {check_type})")

            report: dict = {}

            if check_type in ("governance", "full"):
                report["governance"] = self._run_governance_check(root_dir)

            if check_type in ("rfc_coverage", "full"):
                report["rfc_coverage"] = self._check_rfc_coverage(root_dir)

            if check_type in ("index_files", "full"):
                missing_index = self._verify_index_files(root_dir)
                report["missing_index_files"] = missing_index

            # Determine overall success
            gov_ok = report.get("governance", {}).get("passed", True)
            rfc_gaps = len(
                report.get("rfc_coverage", {}).get("pillars_with_zero_rfcs", [])
            )
            missing_idx = len(report.get("missing_index_files", []))

            success = gov_ok and rfc_gaps == 0 and missing_idx == 0

            if not success:
                logger.warning(
                    f"📋 Compliance issues found: "
                    f"governance={'FAIL' if not gov_ok else 'ok'}, "
                    f"rfc_gaps={rfc_gaps}, missing_index={missing_idx}"
                )
            else:
                logger.info("📋 ✅ Compliance check passed")

            return ExecutionResult(
                success=success,
                data={
                    "check_type": check_type,
                    "compliance_report": report,
                },
                metrics={
                    "rfc_gap_count": rfc_gaps,
                    "missing_index_count": missing_idx,
                },
            )

        except Exception as exc:
            logger.error(f"📋 Compliance check failed: {exc}")
            return ExecutionResult(success=False, error=str(exc))

    def validate(self, config: dict) -> bool:
        """Validate configuration — requires 'root_dir'."""
        return "root_dir" in config

    def get_metadata(self) -> CapabilityMetadata:
        return CapabilityMetadata(
            name="compliance_verifier",
            version="1.0.0",
            description=(
                "Compliance verification: governance checks, RFC coverage audit, "
                "and INDEX.md presence across all pillars"
            ),
            dependencies=["governance_check.py (optional)"],
            author="@Prime",
        )

    def on_load(self) -> None:
        logger.info("📋 ComplianceCapability loaded")

    def on_unload(self) -> None:
        logger.info("📋 ComplianceCapability unloaded")

    def health_check(self) -> bool:
        """Healthy if root_dir exists."""
        return self.root_dir.exists()

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _run_governance_check(self, root_dir: Path) -> dict:
        """
        Invoke governance_check.py (if present) via subprocess and parse output.

        The script is searched at:
          <root_dir>/10-support/02-tools/governance_check.py

        Returns:
            Dict with keys: passed, violations (list), raw_output (str)
        """
        script = root_dir / "10-support" / "02-tools" / "governance_check.py"

        if not script.exists():
            logger.debug("📋 governance_check.py not found — skipping")
            return {
                "passed": True,
                "violations": [],
                "status": "skipped",
                "reason": "governance_check.py not found",
            }

        try:
            proc = subprocess.run(
                [sys.executable, str(script), "--json"],
                capture_output=True,
                text=True,
                timeout=60,
                cwd=str(root_dir),
            )

            raw = proc.stdout.strip()
            violations: list = []

            # Try to parse JSON output from the script
            try:
                parsed = json.loads(raw)
                violations = parsed.get("violations", [])
            except (json.JSONDecodeError, AttributeError):
                # Fall back: treat any stderr or non-zero exit as failure
                if proc.returncode != 0:
                    violations = [
                        {
                            "message": proc.stderr.strip() or raw or "Non-zero exit",
                        }
                    ]

            passed = proc.returncode == 0 and len(violations) == 0

            if not passed:
                logger.warning(
                    f"📋 governance_check.py reported {len(violations)} violation(s)"
                )

            return {
                "passed": passed,
                "violations": violations,
                "returncode": proc.returncode,
                "raw_output": raw[:2000],  # truncate for safety
            }

        except subprocess.TimeoutExpired:
            logger.error("📋 governance_check.py timed out")
            return {
                "passed": False,
                "violations": [{"message": "Governance check timed out"}],
                "status": "timeout",
            }
        except Exception as exc:
            logger.error(f"📋 governance_check.py invocation failed: {exc}")
            return {
                "passed": False,
                "violations": [{"message": str(exc)}],
                "status": "error",
            }

    def _check_rfc_coverage(self, root_dir: Path) -> dict:
        """
        Count RFCs per pillar and identify pillars with zero RFCs.

        An RFC is any .md file whose name matches RFC-NNN (case-insensitive).

        Returns:
            Dict with keys: rfc_counts (dict pillar→count),
                            pillars_with_zero_rfcs (list),
                            total_rfcs (int)
        """
        rfc_counts: dict[str, int] = dict.fromkeys(_PILLAR_PREFIXES, 0)
        total = 0

        for path in root_dir.rglob("*.md"):
            if not path.is_file():
                continue
            name = path.name.upper()
            if not (name.startswith("RFC-") and name[4:7].isdigit()):
                continue

            # Attribute RFC to the pillar it lives under
            try:
                rel_parts = path.relative_to(root_dir).parts
            except ValueError:
                continue

            if rel_parts:
                pillar = rel_parts[0]
                if pillar in rfc_counts:
                    rfc_counts[pillar] += 1
                    total += 1
                else:
                    # Unknown pillar — still count globally
                    total += 1

        # Only flag pillars that actually exist on disk
        existing_pillars = {
            p for p in _PILLAR_PREFIXES if (root_dir / p).is_dir()
        }
        zero_rfc_pillars = [
            p for p in existing_pillars if rfc_counts.get(p, 0) == 0
        ]

        if zero_rfc_pillars:
            logger.warning(
                f"📋 Pillars with zero RFCs: {zero_rfc_pillars}"
            )

        return {
            "rfc_counts": rfc_counts,
            "pillars_with_zero_rfcs": zero_rfc_pillars,
            "total_rfcs": total,
        }

    def _verify_index_files(self, root_dir: Path) -> list[str]:
        """
        Find pillar-level directories that exist but lack an INDEX.md.

        Returns:
            List of relative directory paths missing INDEX.md
        """
        missing: list[str] = []

        for prefix in _PILLAR_PREFIXES:
            pillar_dir = root_dir / prefix
            if not pillar_dir.is_dir():
                continue
            if not (pillar_dir / "INDEX.md").exists():
                missing.append(prefix)
                logger.warning(f"📋 INDEX.md missing in pillar: {prefix}")

        return missing
