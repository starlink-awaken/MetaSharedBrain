"""
Security Capability for AGE

This capability performs security audits including:
- Scanning for hardcoded secrets (API keys, passwords, tokens)
- Checking file permissions for world-writable files
- Auditing L0 (01-philosophy / 02-heaven) write access patterns
"""

import logging
import re
import stat
from pathlib import Path

from ..capability import Capability
from ..models import CapabilityMetadata, ExecutionContext, ExecutionResult

logger = logging.getLogger(__name__)

# Patterns that suggest a hardcoded secret value (key = "...")
_SECRET_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("api_key", re.compile(r'(?i)api[_-]?key\s*=\s*["\'][^"\']{8,}["\']')),
    ("password", re.compile(r'(?i)password\s*=\s*["\'][^"\']{4,}["\']')),
    ("token", re.compile(r'(?i)(?<!\w)token\s*=\s*["\'][^"\']{8,}["\']')),
    ("secret", re.compile(r'(?i)secret\s*=\s*["\'][^"\']{8,}["\']')),
    ("private_key", re.compile(r'(?i)private[_-]?key\s*=\s*["\'][^"\']{8,}["\']')),
]

# Directories considered L0 (immutable governance layers)
_L0_DIRS = ("01-philosophy", "02-heaven")

# Governance scripts that are allowed to touch L0 directories
_GOVERNANCE_SCRIPT_MARKERS = ("governance", "10-support", "04-governance")


class SecurityCapability(Capability):
    """
    Security audit capability.

    Performs:
    - Regex-based scan for hardcoded secrets in source files
    - Detection of world-writable .py / .md files
    - Audit of write references to L0 directories outside governance scripts
    """

    def __init__(self, root_dir: Path) -> None:
        self.root_dir = root_dir
        logger.info("🔐 SecurityCapability initialized")

    # ------------------------------------------------------------------
    # Capability interface
    # ------------------------------------------------------------------

    def execute(self, context: ExecutionContext) -> ExecutionResult:
        """
        Run security audit.

        Context parameters:
        - scan_type: 'secrets' | 'permissions' | 'l0_access' | 'full'  (default: 'full')
        - root_dir: override root directory path (optional)
        """
        try:
            scan_type = context.parameters.get("scan_type", "full")
            root_dir = Path(context.parameters.get("root_dir", str(self.root_dir)))

            logger.info(f"🔐 Starting security audit (type: {scan_type})")

            findings: dict = {}

            if scan_type in ("secrets", "full"):
                findings["secrets"] = self._scan_for_secrets(root_dir)

            if scan_type in ("permissions", "full"):
                findings["permissions"] = self._check_file_permissions(root_dir)

            if scan_type in ("l0_access", "full"):
                findings["l0_access"] = self._audit_l0_access(root_dir)

            total_issues = sum(
                len(v) if isinstance(v, list) else 0
                for v in findings.values()
            )
            success = total_issues == 0

            if total_issues:
                logger.warning(f"🔐 Security audit found {total_issues} issue(s)")
            else:
                logger.info("🔐 ✅ Security audit clean")

            return ExecutionResult(
                success=success,
                data={
                    "scan_type": scan_type,
                    "security_findings": findings,
                    "total_issues": total_issues,
                },
                metrics={"total_issues": total_issues},
            )

        except Exception as exc:
            logger.error(f"🔐 Security audit failed: {exc}")
            return ExecutionResult(success=False, error=str(exc))

    def validate(self, config: dict) -> bool:
        """Validate configuration — requires 'root_dir'."""
        return "root_dir" in config

    def get_metadata(self) -> CapabilityMetadata:
        return CapabilityMetadata(
            name="security_auditor",
            version="1.0.0",
            description=(
                "Security audit: detects hardcoded secrets, world-writable files, "
                "and unauthorised L0 write access"
            ),
            dependencies=[],
            author="@Prime",
        )

    def on_load(self) -> None:
        logger.info("🔐 SecurityCapability loaded")

    def on_unload(self) -> None:
        logger.info("🔐 SecurityCapability unloaded")

    def health_check(self) -> bool:
        """Healthy as long as root_dir exists."""
        return self.root_dir.exists()

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _scan_for_secrets(self, root_dir: Path) -> list[dict]:
        """
        Regex-scan .py, .md, .yaml, .yml, .env, .json files for common
        secret patterns.  Test files (path contains 'test') are skipped.

        Returns:
            List of dicts with keys: file, line, pattern_name, snippet
        """
        findings: list[dict] = []
        extensions = {".py", ".md", ".yaml", ".yml", ".env", ".json", ".sh", ".txt"}

        for path in root_dir.rglob("*"):
            if not path.is_file():
                continue
            if path.suffix not in extensions:
                continue
            # Skip test files
            rel = str(path.relative_to(root_dir))
            if "test" in rel.lower():
                continue

            try:
                text = path.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue

            for lineno, line in enumerate(text.splitlines(), start=1):
                for pattern_name, pattern in _SECRET_PATTERNS:
                    if pattern.search(line):
                        findings.append(
                            {
                                "file": rel,
                                "line": lineno,
                                "pattern_name": pattern_name,
                                "snippet": line.strip()[:120],
                            }
                        )
                        logger.warning(
                            f"🔐 Potential secret [{pattern_name}] at {rel}:{lineno}"
                        )

        return findings

    def _check_file_permissions(self, root_dir: Path) -> list[dict]:
        """
        Find .py or .md files that are world-writable (mode & 0o002 != 0).

        Returns:
            List of dicts with keys: file, mode (octal string)
        """
        findings: list[dict] = []

        for path in root_dir.rglob("*"):
            if not path.is_file():
                continue
            if path.suffix not in {".py", ".md"}:
                continue

            try:
                mode = path.stat().st_mode
            except OSError:
                continue

            if mode & stat.S_IWOTH:  # world-writable
                rel = str(path.relative_to(root_dir))
                findings.append(
                    {
                        "file": rel,
                        "mode": oct(stat.S_IMODE(mode)),
                    }
                )
                logger.warning(f"🔐 World-writable file detected: {rel}")

        return findings

    def _audit_l0_access(self, root_dir: Path) -> list[dict]:
        """
        Find write/open references to L0 directories (01-philosophy, 02-heaven)
        in .py files that are NOT inside recognised governance script paths.

        Returns:
            List of dicts with keys: file, line, l0_dir, snippet
        """
        findings: list[dict] = []
        write_patterns = re.compile(
            r'(?i)(open\s*\(|write\s*\(|\.write\b|shutil\.copy|os\.rename'
            r'|Path.*\.write|copyfile|move\s*\()'
        )

        for path in root_dir.rglob("*.py"):
            if not path.is_file():
                continue

            rel = str(path.relative_to(root_dir))

            # Allow governance scripts
            if any(marker in rel for marker in _GOVERNANCE_SCRIPT_MARKERS):
                continue

            try:
                text = path.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue

            for lineno, line in enumerate(text.splitlines(), start=1):
                # Does this line reference an L0 directory?
                matched_l0 = next(
                    (d for d in _L0_DIRS if d in line), None
                )
                if matched_l0 is None:
                    continue

                # Does it also contain a write-like operation?
                if write_patterns.search(line):
                    findings.append(
                        {
                            "file": rel,
                            "line": lineno,
                            "l0_dir": matched_l0,
                            "snippet": line.strip()[:120],
                        }
                    )
                    logger.warning(
                        f"🔐 Unauthorised L0 write reference at {rel}:{lineno}"
                    )

        return findings
