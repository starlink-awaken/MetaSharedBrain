import json
import os
import shutil
import sqlite3
import time
from datetime import datetime
from typing import Any

from health_manager_emergency import EmergencyMixin

# Optional: psutil for detailed system metrics
try:
    import psutil
    HAS_PSUTIL = True
except ImportError:
    HAS_PSUTIL = False


# Status code constants
STATUS_HEALTHY = 0
STATUS_WARNING = 1
STATUS_ERROR = 2


class SystemHealthManager(EmergencyMixin):
    def __init__(self, context_limit: float = 0.90):
        self.context_limit = context_limit
        self.db_path = "07-memory/02-state/event_log.db"
        self.archive_dir = "07-memory/12-archive"
        self.matrix_path = "08-infrastructure/02-systems/matrix/matrix_data.json"
        self.pulse_threshold_seconds = 600  # 10 minutes
        os.makedirs(self.archive_dir, exist_ok=True)

    def get_degradation_level(self, current_load: float) -> int:
        if current_load < 0.70:
            return 0
        elif current_load < 0.90:
            return 1
        elif current_load < 0.95:
            return 2
        else:
            return 3

    # ==================== Health Check Methods ====================

    def check_neural_pulsar_heartbeat(self) -> dict[str, Any]:
        """
        Check Neural Pulsar daemon heartbeat status.
        Returns: status code, details about pulse events and timing.
        """
        result = {
            "name": "neural_pulsar_heartbeat",
            "status_code": STATUS_HEALTHY,
            "message": "Pulsar is beating normally",
            "details": {}
        }

        try:
            if not os.path.exists(self.db_path):
                result["status_code"] = STATUS_ERROR
                result["message"] = "Event database not found"
                return result

            with sqlite3.connect(self.db_path) as conn:
                # Check for recent pulse events
                cursor = conn.execute(
                    "SELECT MAX(timestamp) FROM events WHERE type LIKE '%pulse%' OR type LIKE '%heartbeat%'"
                )
                last_pulse_ts = cursor.fetchone()[0]

                if last_pulse_ts is None:
                    result["status_code"] = STATUS_WARNING
                    result["message"] = "No pulse events found"
                    return result

                # Calculate time since last pulse
                time_since_pulse = time.time() - last_pulse_ts
                result["details"]["last_pulse_timestamp"] = last_pulse_ts
                result["details"]["seconds_since_pulse"] = round(time_since_pulse, 2)

                if time_since_pulse > self.pulse_threshold_seconds:
                    result["status_code"] = STATUS_ERROR
                    result["message"] = f"No pulse for {time_since_pulse:.0f}s (threshold: {self.pulse_threshold_seconds}s)"
                elif time_since_pulse > self.pulse_threshold_seconds / 2:
                    result["status_code"] = STATUS_WARNING
                    result["message"] = f"Pulse delayed ({time_since_pulse:.0f}s ago)"

        except sqlite3.Error as e:
            result["status_code"] = STATUS_ERROR
            result["message"] = f"Database error: {str(e)}"
        except Exception as e:
            result["status_code"] = STATUS_ERROR
            result["message"] = f"Check failed: {str(e)}"

        return result

    def check_matrix_consistency(self) -> dict[str, Any]:
        """
        Check Matrix consistency - nodes and relations integrity.
        """
        result = {
            "name": "matrix_consistency",
            "status_code": STATUS_HEALTHY,
            "message": "Matrix is consistent",
            "details": {}
        }

        try:
            if not os.path.exists(self.matrix_path):
                result["status_code"] = STATUS_WARNING
                result["message"] = "Matrix data file not found"
                return result

            with open(self.matrix_path) as f:
                data = json.load(f)

            nodes = data.get("nodes", [])
            relations = data.get("relations", [])

            result["details"]["total_nodes"] = len(nodes)
            result["details"]["total_relations"] = len(relations)

            if not nodes:
                result["status_code"] = STATUS_WARNING
                result["message"] = "No nodes in matrix"
                return result

            # Check for orphaned nodes (nodes without relations)
            node_ids = {n.get("id") for n in nodes}
            related_ids = set()
            for rel in relations:
                related_ids.add(rel.get("source"))
                related_ids.add(rel.get("target"))
            orphaned = node_ids - related_ids
            result["details"]["orphaned_nodes"] = len(orphaned)

            # Check coherence if available
            coherences = [n.get("coherence", 0) for n in nodes if n.get("coherence") is not None]
            if coherences:
                avg_coherence = sum(coherences) / len(coherences)
                result["details"]["avg_coherence"] = round(avg_coherence, 3)
                if avg_coherence < 0.5:
                    result["status_code"] = STATUS_WARNING
                    result["message"] = f"Low average coherence: {avg_coherence:.2f}"

            # Check for critical issues
            if len(orphaned) > len(nodes) * 0.5:
                result["status_code"] = STATUS_ERROR
                result["message"] = f"Too many orphaned nodes: {len(orphaned)}"

        except json.JSONDecodeError as e:
            result["status_code"] = STATUS_ERROR
            result["message"] = f"Invalid matrix JSON: {str(e)}"
        except Exception as e:
            result["status_code"] = STATUS_ERROR
            result["message"] = f"Check failed: {str(e)}"

        return result

    def check_3pc_sync_status(self) -> dict[str, Any]:
        """
        Check 3PC (Three-Phase Commit) synchronization status.
        Tracks git_status, vector_status, and overall sync progress.
        """
        result = {
            "name": "3pc_sync",
            "status_code": STATUS_HEALTHY,
            "message": "3PC sync is healthy",
            "details": {}
        }

        try:
            if not os.path.exists(self.db_path):
                result["status_code"] = STATUS_ERROR
                result["message"] = "Event database not found"
                return result

            with sqlite3.connect(self.db_path) as conn:
                # Get total event count
                cursor = conn.execute("SELECT COUNT(*) FROM events")
                total = cursor.fetchone()[0] or 0
                result["details"]["total_events"] = total

                if total == 0:
                    result["details"]["sync_rate"] = 100.0
                    return result

                # Get sync status counts
                cursor = conn.execute("SELECT status, COUNT(*) FROM events GROUP BY status")
                status_counts = dict(cursor.fetchall())
                result["details"]["status_breakdown"] = dict(status_counts.items())

                # Get 3PC phase statuses
                cursor = conn.execute("SELECT git_status, COUNT(*) FROM events GROUP BY git_status")
                git_counts = dict(cursor.fetchall())
                result["details"]["git_sync_breakdown"] = dict(git_counts.items())

                cursor = conn.execute("SELECT vector_status, COUNT(*) FROM events GROUP BY vector_status")
                vector_counts = dict(cursor.fetchall())
                result["details"]["vector_sync_breakdown"] = dict(vector_counts.items())

                # Calculate sync rates
                synced = status_counts.get("synced", 0)
                pending = status_counts.get("pending", 0)
                sync_rate = (synced / total) * 100 if total > 0 else 100

                result["details"]["sync_rate"] = round(sync_rate, 2)
                result["details"]["pending_events"] = pending

                # Determine status based on sync rate
                if sync_rate < 50:
                    result["status_code"] = STATUS_ERROR
                    result["message"] = f"Critical sync lag: {sync_rate:.1f}% synced"
                elif sync_rate < 80:
                    result["status_code"] = STATUS_WARNING
                    result["message"] = f"Sync degraded: {sync_rate:.1f}% synced"

        except sqlite3.Error as e:
            result["status_code"] = STATUS_ERROR
            result["message"] = f"Database error: {str(e)}"
        except Exception as e:
            result["status_code"] = STATUS_ERROR
            result["message"] = f"Check failed: {str(e)}"

        return result

    def check_database_connection(self) -> dict[str, Any]:
        """
        Check database connectivity and basic operations.
        """
        result = {
            "name": "database_connection",
            "status_code": STATUS_HEALTHY,
            "message": "Database connection healthy",
            "details": {}
        }

        try:
            if not os.path.exists(self.db_path):
                result["status_code"] = STATUS_ERROR
                result["message"] = "Database file not found"
                return result

            # Test connection and basic query
            start_time = time.time()
            with sqlite3.connect(self.db_path, timeout=5.0) as conn:
                cursor = conn.execute("SELECT COUNT(*) FROM events")
                count = cursor.fetchone()[0]
                cursor = conn.execute("PRAGMA integrity_check")
                integrity = cursor.fetchone()[0]

            query_time = (time.time() - start_time) * 1000  # ms

            result["details"]["event_count"] = count
            result["details"]["query_time_ms"] = round(query_time, 2)
            result["details"]["integrity_check"] = integrity

            if integrity != "ok":
                result["status_code"] = STATUS_ERROR
                result["message"] = f"Database integrity issue: {integrity}"

            if query_time > 1000:  # > 1 second
                result["status_code"] = STATUS_WARNING
                result["message"] = f"Slow query: {query_time:.0f}ms"

        except sqlite3.Error as e:
            result["status_code"] = STATUS_ERROR
            result["message"] = f"Connection failed: {str(e)}"
        except Exception as e:
            result["status_code"] = STATUS_ERROR
            result["message"] = f"Check failed: {str(e)}"

        return result

    def check_disk_space(self) -> dict[str, Any]:
        """
        Check available disk space for critical directories.
        """
        result = {
            "name": "disk_space",
            "status_code": STATUS_HEALTHY,
            "message": "Disk space adequate",
            "details": {}
        }

        try:
            # Check root and data directories
            paths_to_check = [
                "/",
                os.path.dirname(os.path.abspath(self.db_path)),
                os.path.dirname(os.path.abspath(self.matrix_path)),
            ]

            critical_threshold = 90  # 90% usage = warning
            critical_limit = 95     # 95% usage = error

            for path in paths_to_check:
                if os.path.exists(path):
                    if HAS_PSUTIL:
                        usage = psutil.disk_usage(path)
                        path_key = path if path != "/" else "root"

                        result["details"][path_key] = {
                            "total_gb": round(usage.total / (1024**3), 2),
                            "used_gb": round(usage.used / (1024**3), 2),
                            "free_gb": round(usage.free / (1024**3), 2),
                            "percent_used": usage.percent
                        }

                        # Update overall status based on worst case
                        if usage.percent >= critical_limit:
                            result["status_code"] = STATUS_ERROR
                            result["message"] = f"Disk nearly full: {path} at {usage.percent:.1f}%"
                        elif usage.percent >= critical_threshold and result["status_code"] == STATUS_HEALTHY:
                            result["status_code"] = STATUS_WARNING
                            result["message"] = f"Disk usage high: {path} at {usage.percent:.1f}%"
                    else:
                        # Fallback using shutil
                        try:
                            stat = shutil.disk_usage(path)
                            path_key = path if path != "/" else "root"
                            percent_used = (stat.used / stat.total) * 100 if stat.total > 0 else 0

                            result["details"][path_key] = {
                                "total_gb": round(stat.total / (1024**3), 2),
                                "used_gb": round(stat.used / (1024**3), 2),
                                "free_gb": round(stat.free / (1024**3), 2),
                                "percent_used": round(percent_used, 1)
                            }

                            if percent_used >= critical_limit:
                                result["status_code"] = STATUS_ERROR
                                result["message"] = f"Disk nearly full: {path} at {percent_used:.1f}%"
                            elif percent_used >= critical_threshold and result["status_code"] == STATUS_HEALTHY:
                                result["status_code"] = STATUS_WARNING
                                result["message"] = f"Disk usage high: {path} at {percent_used:.1f}%"
                        except Exception:
                            pass

        except Exception as e:
            result["status_code"] = STATUS_ERROR
            result["message"] = f"Check failed: {str(e)}"

        return result

    def check_memory_usage(self) -> dict[str, Any]:
        """
        Check system memory usage.
        """
        result = {
            "name": "memory_usage",
            "status_code": STATUS_HEALTHY,
            "message": "Memory usage normal",
            "details": {}
        }

        try:
            if HAS_PSUTIL:
                virtual_mem = psutil.virtual_memory()
                swap_mem = psutil.swap_memory()

                result["details"]["virtual"] = {
                    "total_gb": round(virtual_mem.total / (1024**3), 2),
                    "available_gb": round(virtual_mem.available / (1024**3), 2),
                    "used_gb": round(virtual_mem.used / (1024**3), 2),
                    "percent_used": virtual_mem.percent
                }

                result["details"]["swap"] = {
                    "total_gb": round(swap_mem.total / (1024**3), 2),
                    "used_gb": round(swap_mem.used / (1024**3), 2),
                    "percent_used": swap_mem.percent
                }

                # Determine status
                if virtual_mem.percent >= 95:
                    result["status_code"] = STATUS_ERROR
                    result["message"] = f"Memory critical: {virtual_mem.percent:.1f}% used"
                elif virtual_mem.percent >= 90:
                    result["status_code"] = STATUS_WARNING
                    result["message"] = f"Memory high: {virtual_mem.percent:.1f}% used"

                # Check for swapping (indicates memory pressure)
                if swap_mem.percent > 50:
                    result["status_code"] = STATUS_WARNING
                    result["message"] = f"Swap active: {swap_mem.percent:.1f}% used"
            else:
                # Fallback: Basic check
                result["details"]["note"] = "psutil not available, limited memory info"
                result["message"] = "Memory check limited (psutil not installed)"
                result["status_code"] = STATUS_WARNING

        except Exception as e:
            result["status_code"] = STATUS_ERROR
            result["message"] = f"Check failed: {str(e)}"

        return result

    def check_api_response_time(self, api_port: int = 8000) -> dict[str, Any]:
        """
        Check API endpoint response time (if API is running).
        """
        result = {
            "name": "api_response_time",
            "status_code": STATUS_HEALTHY,
            "message": "API responding normally",
            "details": {}
        }

        try:
            import socket

            # First check if port is open
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(2)
            port_open = sock.connect_ex(("localhost", api_port)) == 0
            sock.close()

            if not port_open:
                result["status_code"] = STATUS_WARNING
                result["message"] = f"API not listening on port {api_port}"
                result["details"]["port_open"] = False
                return result

            result["details"]["port_open"] = True

            # Try to fetch status endpoint
            import urllib.request
            start_time = time.time()
            try:
                response = urllib.request.urlopen(f"http://localhost:{api_port}/status/", timeout=5)
                response_time = (time.time() - start_time) * 1000  # ms
                result["details"]["response_time_ms"] = round(response_time, 2)
                result["details"]["status_code"] = response.getcode()

                if response_time > 2000:  # > 2 seconds
                    result["status_code"] = STATUS_WARNING
                    result["message"] = f"Slow API response: {response_time:.0f}ms"
                elif response_time > 5000:  # > 5 seconds
                    result["status_code"] = STATUS_ERROR
                    result["message"] = f"API timeout: {response_time:.0f}ms"

            except urllib.error.URLError:
                result["status_code"] = STATUS_WARNING
                result["message"] = "API port open but endpoint not responding"

        except Exception as e:
            result["status_code"] = STATUS_WARNING
            result["message"] = f"API check skipped: {str(e)}"

        return result

    # ==================== Combined Health Checks ====================

    def check_liveness(self) -> dict[str, Any]:
        """
        Liveness check: Is the process running?
        Basic check - if we can read the database, we're alive.
        """
        result = {
            "level": "liveness",
            "status_code": STATUS_HEALTHY,
            "message": "Process is running",
            "timestamp": datetime.now().isoformat()
        }

        try:
            if not os.path.exists(self.db_path):
                result["status_code"] = STATUS_ERROR
                result["message"] = "Critical: Database not accessible"
        except Exception as e:
            result["status_code"] = STATUS_ERROR
            result["message"] = f"Liveness check failed: {str(e)}"

        return result

    def check_readiness(self) -> dict[str, Any]:
        """
        Readiness check: Can we handle requests?
        Checks database responsiveness and sync status.
        """
        result = {
            "level": "readiness",
            "status_code": STATUS_HEALTHY,
            "message": "Ready to handle requests",
            "timestamp": datetime.now().isoformat(),
            "checks": []
        }

        # Check database readiness
        db_check = self.check_database_connection()
        result["checks"].append(db_check)
        if db_check["status_code"] > result["status_code"]:
            result["status_code"] = db_check["status_code"]
            result["message"] = db_check["message"]

        # Check sync readiness
        sync_check = self.check_3pc_sync_status()
        result["checks"].append(sync_check)
        if sync_check["status_code"] > result["status_code"]:
            result["status_code"] = sync_check["status_code"]
            result["message"] = sync_check["message"]

        # Check memory readiness
        mem_check = self.check_memory_usage()
        result["checks"].append(mem_check)
        if mem_check["status_code"] > result["status_code"]:
            result["status_code"] = mem_check["status_code"]
            result["message"] = mem_check["message"]

        return result

    def check_health(self) -> dict[str, Any]:
        """
        Full health check: Overall system health status.
        Returns comprehensive health report with all checks.
        """
        result = {
            "level": "health",
            "timestamp": datetime.now().isoformat(),
            "overall_status_code": STATUS_HEALTHY,
            "checks": {}
        }

        # Run all health checks
        checks = [
            ("neural_pulsar", self.check_neural_pulsar_heartbeat()),
            ("matrix", self.check_matrix_consistency()),
            ("3pc_sync", self.check_3pc_sync_status()),
            ("database", self.check_database_connection()),
            ("disk_space", self.check_disk_space()),
            ("memory", self.check_memory_usage()),
            ("api", self.check_api_response_time()),
        ]

        for name, check_result in checks:
            result["checks"][name] = check_result
            if check_result["status_code"] > result["overall_status_code"]:
                result["overall_status_code"] = check_result["status_code"]

        # Determine overall message
        if result["overall_status_code"] == STATUS_ERROR:
            result["overall_status"] = "error"
            result["message"] = "System health is critical"
        elif result["overall_status_code"] == STATUS_WARNING:
            result["overall_status"] = "warning"
            result["message"] = "System health has warnings"
        else:
            result["overall_status"] = "healthy"
            result["message"] = "System is healthy"

        return result

    def get_json_health_report(self, check_type: str = "health") -> dict[str, Any]:
        """
        Get health report as JSON with specified check type.
        Types: "liveness", "readiness", "health"
        """
        if check_type == "liveness":
            return self.check_liveness()
        elif check_type == "readiness":
            return self.check_readiness()
        elif check_type == "health":
            return self.check_health()
        else:
            return {
                "error": f"Unknown check type: {check_type}",
                "valid_types": ["liveness", "readiness", "health"]
            }

    def evaluate_system_health(self) -> dict[str, Any]:
        """
        Evaluate actual system health by checking database metrics.
        Returns real health status instead of stubbed 'ok' response.
        """
        db_path = getattr(self, "db_path", None)
        if not db_path or not os.path.exists(db_path):
            return {"status": "degraded", "load": 1.0, "fallback": False, "reason": "db_not_found"}

        try:
            size_ratio = 0.0
            pending_ratio = 0.0
            danger_signals = []

            # Check database size
            try:
                db_size = os.path.getsize(db_path)
                size_ratio = min(1.0, db_size / (100 * 1024 * 1024))  # 100MB threshold
                if size_ratio > 0.9:
                    danger_signals.append(
                        {"type": "disk_pressure", "level": "CRITICAL", "value": size_ratio}
                    )
            except OSError:
                size_ratio = 0.5

            # Check pending event ratio (exclude danger_signal to prevent feedback loop)
            try:
                with sqlite3.connect(db_path) as conn:
                    cursor = conn.execute(
                        "SELECT COUNT(*) FROM events WHERE type != 'danger_signal'"
                    )
                    total = int(cursor.fetchone()[0] or 0)

                    if total > 0:
                        cursor = conn.execute(
                            "SELECT COUNT(*) FROM events "
                            "WHERE status IN ('pending', 'frozen') "
                            "AND type != 'danger_signal'"
                        )
                        pending = int(cursor.fetchone()[0] or 0)
                        pending_ratio = pending / total
                        if pending_ratio > 0.5:
                            danger_signals.append(
                                {
                                    "type": "event_backlog",
                                    "level": "WARNING",
                                    "value": pending_ratio,
                                }
                            )
            except sqlite3.Error:
                pending_ratio = 0.0

            # Calculate combined load
            load = min(1.0, size_ratio * 0.55 + pending_ratio * 0.45)

            # Determine status based on load thresholds
            if load >= 0.95:
                status = "critical"
            elif load >= 0.90:
                status = "degraded"
            elif load >= 0.70:
                status = "warning"
            else:
                status = "healthy"

            # Propagate danger signals if needed
            if danger_signals:
                self._propagate_danger(danger_signals)

            return {
                "status": status,
                "load": round(load, 3),
                "fallback": False,
                "metrics": {
                    "db_size_ratio": round(size_ratio, 3),
                    "pending_ratio": round(pending_ratio, 3),
                    "total_events": total if "total" in dir() else 0,
                    "danger_signals": danger_signals,
                },
            }
        except Exception as e:
            return {"status": "error", "load": 1.0, "fallback": False, "reason": str(e)}

    def _propagate_danger(self, signals: list[dict[str, Any]]):
        """Propagate danger signals to the Event Log for Immune System consumption.

        Rate-limited: max 1 signal per type per calendar day to prevent
        positive feedback loops (danger_signal → backlog → more danger_signal).
        """
        try:
            import sqlite3 as _sql

            from event_log import EventLogManager

            logger = EventLogManager()
            today = datetime.now().strftime("%Y%m%d")
            db_path = getattr(self, "db_path", None)

            for signal in signals:
                sig_type = signal.get("type", "unknown")
                causality = f"health_check_{today}"

                # Rate-limit: check if we already emitted this signal type today
                if db_path:
                    try:
                        with _sql.connect(db_path, timeout=2) as conn:
                            existing = conn.execute(
                                "SELECT count(*) FROM events "
                                "WHERE type = 'danger_signal' AND causality_id = ? "
                                "AND payload LIKE ?",
                                (causality, f'%"{sig_type}"%'),
                            ).fetchone()[0]
                            if existing > 0:
                                continue  # Already emitted today, skip
                    except _sql.Error:
                        pass  # On error, allow emission

                logger.append_event(
                    "danger_signal",
                    payload=signal,
                    intent_id="system_immunity",
                    causality_id=causality,
                )
        except Exception:
            # Fallback to local admin log if EventLog is circular or failing
            self._notify_admin(datetime.now().isoformat())



if __name__ == "__main__":
    health = SystemHealthManager()
    print("=" * 60)
    print("SharedBrain Health Check System")
    print("=" * 60)

    # Legacy tests
    print(f"\n[Legacy] Level at 0.85: {health.get_degradation_level(0.85)}")
    print(f"[Legacy] Should inject (0.85 load, 0.6 relevance): {health.should_inject_context(0.85, 0.6)}")

    # New health check system
    print("\n" + "=" * 60)
    print("LIVENESS CHECK")
    print("=" * 60)
    liveness = health.check_liveness()
    print(json.dumps(liveness, indent=2))

    print("\n" + "=" * 60)
    print("READINESS CHECK")
    print("=" * 60)
    readiness = health.check_readiness()
    print(json.dumps(readiness, indent=2))

    print("\n" + "=" * 60)
    print("FULL HEALTH CHECK")
    print("=" * 60)
    full_health = health.check_health()
    print(json.dumps(full_health, indent=2))

    # Status code explanation
    print("\n" + "=" * 60)
    print("STATUS CODES")
    print("=" * 60)
    print("0 = HEALTHY (green)")
    print("1 = WARNING (yellow)")
    print("2 = ERROR (red)")
