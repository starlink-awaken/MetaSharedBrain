"""
Performance Capability for AGE

This capability analyses system performance including:
- SQLite database file sizes (bottleneck detection)
- Policy execution time statistics from age_metrics.db
- Detection of policies exceeding a slowness threshold
"""

import logging
import sqlite3
from pathlib import Path

from ..capability import Capability
from ..models import CapabilityMetadata, ExecutionContext, ExecutionResult

logger = logging.getLogger(__name__)

_DB_SIZE_THRESHOLD_BYTES = 10 * 1024 * 1024  # 10 MB


class PerformanceCapability(Capability):
    """
    Performance analysis capability.

    Analyses:
    - Large SQLite DB files that may be performance bottlenecks
    - Execution time statistics stored in age_metrics.db
    - Policies exceeding configurable slowness threshold
    """

    def __init__(self, root_dir: Path) -> None:
        self.root_dir = root_dir
        self.metrics_db = root_dir / "age_metrics.db"
        logger.info("⚡ PerformanceCapability initialized")

    # ------------------------------------------------------------------
    # Capability interface
    # ------------------------------------------------------------------

    def execute(self, context: ExecutionContext) -> ExecutionResult:
        """
        Run performance analysis.

        Context parameters:
        - analysis_type: 'db_sizes' | 'execution_history' | 'slow_policies' | 'full'
        - threshold_ms: slowness threshold in milliseconds (default: 5000)
        - root_dir: override root directory path (optional)
        """
        try:
            analysis_type = context.parameters.get("analysis_type", "full")
            threshold_ms = int(context.parameters.get("threshold_ms", 5000))
            root_dir = Path(context.parameters.get("root_dir", str(self.root_dir)))

            logger.info(f"⚡ Starting performance analysis (type: {analysis_type})")

            report: dict = {}

            if analysis_type in ("db_sizes", "full"):
                report["large_databases"] = self._analyze_db_sizes(root_dir)

            if analysis_type in ("execution_history", "full"):
                db_path = context.parameters.get("metrics_db", str(self.metrics_db))
                report["execution_history"] = self._check_execution_history(
                    Path(db_path)
                )

            if analysis_type in ("slow_policies", "full"):
                report["slow_policies"] = self._detect_slow_policies(threshold_ms)

            bottleneck_count = len(report.get("large_databases", []))
            slow_count = len(report.get("slow_policies", []))
            total_concerns = bottleneck_count + slow_count

            success = total_concerns == 0

            if total_concerns:
                logger.warning(
                    f"⚡ Performance analysis found {total_concerns} concern(s)"
                )
            else:
                logger.info("⚡ ✅ Performance nominal")

            return ExecutionResult(
                success=success,
                data={
                    "analysis_type": analysis_type,
                    "performance_report": report,
                    "total_concerns": total_concerns,
                },
                metrics={
                    "large_db_count": bottleneck_count,
                    "slow_policy_count": slow_count,
                },
            )

        except Exception as exc:
            logger.error(f"⚡ Performance analysis failed: {exc}")
            return ExecutionResult(success=False, error=str(exc))

    def validate(self, config: dict) -> bool:
        """Validate configuration — requires 'root_dir'."""
        return "root_dir" in config

    def get_metadata(self) -> CapabilityMetadata:
        return CapabilityMetadata(
            name="performance_analyzer",
            version="1.0.0",
            description=(
                "Performance analysis: DB size bottleneck detection, "
                "execution time statistics, and slow-policy identification"
            ),
            dependencies=[],
            author="@Prime",
        )

    def on_load(self) -> None:
        logger.info("⚡ PerformanceCapability loaded")

    def on_unload(self) -> None:
        logger.info("⚡ PerformanceCapability unloaded")

    def health_check(self) -> bool:
        """Always healthy — gracefully handles missing metrics DB."""
        return True

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _analyze_db_sizes(self, root_dir: Path) -> list[dict]:
        """
        List SQLite .db files larger than 10 MB as potential bottlenecks.

        Returns:
            List of dicts with keys: file, size_bytes, size_mb
        """
        findings: list[dict] = []

        for path in root_dir.rglob("*.db"):
            if not path.is_file():
                continue
            try:
                size = path.stat().st_size
            except OSError:
                continue

            if size > _DB_SIZE_THRESHOLD_BYTES:
                rel = str(path.relative_to(root_dir))
                findings.append(
                    {
                        "file": rel,
                        "size_bytes": size,
                        "size_mb": round(size / (1024 * 1024), 2),
                    }
                )
                logger.warning(
                    f"⚡ Large DB detected: {rel} ({size / (1024*1024):.1f} MB)"
                )

        return findings

    def _check_execution_history(self, db_path: Path) -> dict:
        """
        Read execution time stats from age_metrics.db (if present).

        Expected schema:
            CREATE TABLE policy_executions (
                policy_id TEXT,
                duration_ms REAL,
                executed_at TEXT
            );

        Returns:
            Dict with avg_ms, p95_ms, max_ms, sample_count, or status='missing'
        """
        if not db_path.exists():
            logger.debug("⚡ age_metrics.db not found — skipping execution history")
            return {"status": "missing", "reason": "age_metrics.db not found"}

        try:
            conn = sqlite3.connect(str(db_path))
            conn.row_factory = sqlite3.Row
            cur = conn.cursor()

            # Check the table exists
            cur.execute(
                "SELECT name FROM sqlite_master "
                "WHERE type='table' AND name='policy_executions'"
            )
            if not cur.fetchone():
                conn.close()
                return {"status": "missing", "reason": "policy_executions table not found"}

            cur.execute(
                """
                SELECT
                    COUNT(*)                                          AS cnt,
                    AVG(duration_ms)                                  AS avg_ms,
                    MAX(duration_ms)                                  AS max_ms
                FROM policy_executions
                """
            )
            row = cur.fetchone()

            if not row or row["cnt"] == 0:
                conn.close()
                return {"status": "empty", "sample_count": 0}

            # Approximate p95 via ORDER BY + OFFSET
            cnt = row["cnt"]
            p95_offset = max(0, int(cnt * 0.95) - 1)
            cur.execute(
                "SELECT duration_ms FROM policy_executions "
                "ORDER BY duration_ms ASC LIMIT 1 OFFSET ?",
                (p95_offset,),
            )
            p95_row = cur.fetchone()
            conn.close()

            return {
                "status": "ok",
                "sample_count": cnt,
                "avg_ms": round(row["avg_ms"] or 0, 2),
                "p95_ms": round(p95_row["duration_ms"] if p95_row else 0, 2),
                "max_ms": round(row["max_ms"] or 0, 2),
            }

        except Exception as exc:
            logger.error(f"⚡ Execution history read failed: {exc}")
            return {"status": "error", "error": str(exc)}

    def _detect_slow_policies(self, threshold_ms: int = 5000) -> list[str]:
        """
        Return policy_ids whose average execution time exceeds *threshold_ms*.

        Returns:
            List of policy_id strings
        """
        if not self.metrics_db.exists():
            return []

        try:
            conn = sqlite3.connect(str(self.metrics_db))
            conn.row_factory = sqlite3.Row
            cur = conn.cursor()

            cur.execute(
                "SELECT name FROM sqlite_master "
                "WHERE type='table' AND name='policy_executions'"
            )
            if not cur.fetchone():
                conn.close()
                return []

            cur.execute(
                """
                SELECT policy_id, AVG(duration_ms) AS avg_ms
                FROM policy_executions
                GROUP BY policy_id
                HAVING avg_ms > ?
                """,
                (threshold_ms,),
            )
            rows = cur.fetchall()
            conn.close()

            slow = [row["policy_id"] for row in rows]
            if slow:
                logger.warning(
                    f"⚡ {len(slow)} slow policy/policies detected "
                    f"(>{threshold_ms} ms avg): {slow}"
                )
            return slow

        except Exception as exc:
            logger.error(f"⚡ Slow-policy detection failed: {exc}")
            return []
