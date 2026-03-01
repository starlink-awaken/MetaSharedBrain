"""
CLI Dashboard for AGE using Rich library

Provides real-time monitoring and management interface for AGE.
"""

import logging
import sqlite3
from datetime import datetime, timedelta
from typing import Any

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

logger = logging.getLogger(__name__)


class AGEDashboard:
    """CLI Dashboard for AGE monitoring and management."""

    def __init__(self, metrics_db_path: str = "07-memory/05-state/age_metrics.db"):
        self.db_path = metrics_db_path
        self.console = Console()

    def _get_metrics_summary(self, hours: int = 24) -> dict[str, Any]:
        """Get summary metrics."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            since = (datetime.now() - timedelta(hours=hours)).isoformat()

            # Total executions
            cursor.execute("""
                SELECT COUNT(*), SUM(success), AVG(duration_ms)
                FROM execution_metrics WHERE timestamp > ?
            """, (since,))
            exec_count, success_count, avg_duration = cursor.fetchone()

            # Total violations
            cursor.execute("""
                SELECT COUNT(*) FROM violation_metrics WHERE timestamp > ?
            """, (since,))
            violation_count = cursor.fetchone()[0]

            # Active policies
            cursor.execute("""
                SELECT COUNT(DISTINCT policy_name) FROM execution_metrics WHERE timestamp > ?
            """, (since,))
            active_policies = cursor.fetchone()[0]

            conn.close()

            return {
                'execution_count': exec_count or 0,
                'success_count': success_count or 0,
                'success_rate': (success_count / exec_count) if exec_count else 1.0,
                'violation_count': violation_count or 0,
                'avg_duration_ms': avg_duration or 0,
                'active_policies': active_policies or 0
            }
        except Exception as e:
            logger.error(f"Failed to get metrics summary: {e}")
            return {}

    def _get_policy_stats(self, limit: int = 10) -> list[dict]:
        """Get per-policy statistics."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute("""
                SELECT
                    policy_name,
                    COUNT(*) as executions,
                    SUM(success) as successes,
                    AVG(duration_ms) as avg_duration,
                    MAX(timestamp) as last_run
                FROM execution_metrics
                WHERE timestamp > datetime('now', '-24 hours')
                GROUP BY policy_name
                ORDER BY executions DESC
                LIMIT ?
            """, (limit,))

            columns = [desc[0] for desc in cursor.description]
            results = [dict(zip(columns, row, strict=False)) for row in cursor.fetchall()]

            conn.close()
            return results
        except Exception as e:
            logger.error(f"Failed to get policy stats: {e}")
            return []

    def _create_summary_panel(self, metrics: dict[str, Any]) -> Panel:
        """Create summary statistics panel."""
        table = Table(show_header=False, box=None, padding=(0, 2))
        table.add_column("Metric", style="cyan")
        table.add_column("Value", style="green bold")

        table.add_row("Total Executions", str(metrics.get('execution_count', 0)))
        table.add_row("Success Rate", f"{metrics.get('success_rate', 0):.1%}")
        table.add_row("Violations", str(metrics.get('violation_count', 0)))
        table.add_row("Avg Duration", f"{metrics.get('avg_duration_ms', 0):.0f}ms")
        table.add_row("Active Policies", str(metrics.get('active_policies', 0)))

        return Panel(table, title="📊 System Summary (24h)", border_style="blue")

    def _create_policy_table(self, stats: list[dict]) -> Panel:
        """Create policy statistics table."""
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("Policy", style="cyan")
        table.add_column("Runs", justify="right")
        table.add_column("Success", justify="right")
        table.add_column("Avg Duration", justify="right")
        table.add_column("Last Run", style="dim")

        for stat in stats:
            success_rate = (stat['successes'] / stat['executions']) if stat['executions'] else 0
            success_style = "green" if success_rate > 0.9 else "yellow" if success_rate > 0.7 else "red"

            table.add_row(
                stat['policy_name'],
                str(stat['executions']),
                f"[{success_style}]{stat['successes']}/{stat['executions']}[/{success_style}]",
                f"{stat['avg_duration']:.0f}ms",
                stat['last_run'][:19] if stat['last_run'] else "N/A"
            )

        return Panel(table, title="📋 Policy Statistics", border_style="green")

    def show_dashboard(self) -> None:
        """Display dashboard."""
        self.console.clear()
        self.console.print("\n[bold blue]🤖 AGE Dashboard[/bold blue]\n")

        # Get data
        metrics = self._get_metrics_summary()
        policy_stats = self._get_policy_stats()

        # Display panels
        self.console.print(self._create_summary_panel(metrics))
        self.console.print()
        self.console.print(self._create_policy_table(policy_stats))

        self.console.print(f"\n[dim]Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}[/dim]")

    def show_policy_detail(self, policy_name: str) -> None:
        """Show detailed view of a specific policy."""
        self.console.clear()
        self.console.print(f"\n[bold blue]📋 Policy: {policy_name}[/bold blue]\n")

        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # Recent executions
            cursor.execute("""
                SELECT timestamp, success, duration_ms, error
                FROM execution_metrics
                WHERE policy_name = ?
                ORDER BY timestamp DESC
                LIMIT 20
            """, (policy_name,))

            table = Table(show_header=True, header_style="bold magenta")
            table.add_column("Timestamp")
            table.add_column("Status")
            table.add_column("Duration")
            table.add_column("Error", style="red")

            for row in cursor.fetchall():
                timestamp, success, duration, error = row
                status = "[green]✓[/green]" if success else "[red]✗[/red]"
                table.add_row(
                    timestamp[:19],
                    status,
                    f"{duration:.0f}ms" if duration else "N/A",
                    error or ""
                )

            self.console.print(Panel(table, title="Recent Executions", border_style="blue"))

            conn.close()
        except Exception as e:
            self.console.print(f"[red]Error: {e}[/red]")


def main():
    """Main entry point for CLI dashboard."""
    import sys

    dashboard = AGEDashboard()

    if len(sys.argv) > 1 and sys.argv[1] == "policy":
        if len(sys.argv) > 2:
            dashboard.show_policy_detail(sys.argv[2])
        else:
            print("Usage: dashboard_cli.py policy <policy_name>")
    else:
        dashboard.show_dashboard()


if __name__ == '__main__':
    main()
