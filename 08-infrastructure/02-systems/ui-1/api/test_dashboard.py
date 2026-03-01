#!/usr/bin/env python3
"""Test script to verify dashboard API works correctly."""

import json
import os
import sqlite3
import sys
from datetime import datetime

ROOT_DIR = '/Volumes/Model/Workspace/SharedBrain'

def _resolve_path(relative_path):
    return os.path.join(ROOT_DIR, relative_path)


def _load_governor_health():
    """Load governance health from health_manager."""
    try:
        sys.path.insert(0, _resolve_path("08-infrastructure/02-systems/core"))
        from system_loader import ModuleLoaders
        HealthManagerClass = ModuleLoaders.load_health_manager()
        if HealthManagerClass:
            health_mgr = HealthManagerClass()
            health_mgr.db_path = _resolve_path("07-memory/02-state/event_log.db")
            return health_mgr.evaluate_system_health()
    except Exception as e:
        return {"status": "error", "reason": str(e)}
    return {"status": "unknown"}


def _load_matrix_consistency():
    """Check Matrix consistency metrics."""
    try:
        matrix_data_path = _resolve_path("08-infrastructure/02-systems/matrix/matrix_data.json")
        if os.path.exists(matrix_data_path):
            with open(matrix_data_path) as f:
                data = json.load(f)

            # Calculate consistency from nodes
            nodes = data.get("nodes", [])
            if nodes:
                coherences = [n.get("coherence", 0) for n in nodes if n.get("coherence") is not None]
                total_rules = len(nodes)
                avg_coherence = sum(coherences) / len(coherences) if coherences else 0
                data["consistency"] = avg_coherence
                data["total_rules"] = total_rules

            return {"status": "healthy", "data": data}
    except Exception as e:
        return {"status": "error", "reason": str(e)}
    return {"status": "no_data"}


def _load_event_log_status():
    """Check event log (3PC) status."""
    try:
        db_path = _resolve_path("07-memory/02-state/event_log.db")
        if os.path.exists(db_path):
            with sqlite3.connect(db_path) as conn:
                cursor = conn.execute("SELECT COUNT(*) FROM events")
                total = cursor.fetchone()[0] or 0

                cursor = conn.execute("SELECT COUNT(*) FROM events WHERE status = 'synced'")
                synced = cursor.fetchone()[0] or 0

                cursor = conn.execute("SELECT COUNT(*) FROM events WHERE status = 'pending'")
                pending = cursor.fetchone()[0] or 0

                cursor = conn.execute("SELECT COUNT(*) FROM events WHERE git_status = 'synced'")
                git_synced = cursor.fetchone()[0] or 0

                cursor = conn.execute("SELECT COUNT(*) FROM events WHERE vector_status = 'synced'")
                vector_synced = cursor.fetchone()[0] or 0

                cursor = conn.execute("SELECT MAX(timestamp) FROM events")
                last_event = cursor.fetchone()[0]

            sync_rate = (synced / total * 100) if total > 0 else 0
            return {
                "status": "healthy" if sync_rate > 80 else "degraded",
                "total_events": total,
                "synced": synced,
                "pending": pending,
                "git_synced": git_synced,
                "vector_synced": vector_synced,
                "sync_rate": round(sync_rate, 2),
                "last_event_timestamp": last_event
            }
    except Exception as e:
        return {"status": "error", "reason": str(e)}
    return {"status": "no_data"}


def _load_pulsar_status():
    """Check Neural Pulsar daemon status."""
    try:
        db_path = _resolve_path("07-memory/02-state/event_log.db")
        if os.path.exists(db_path):
            with sqlite3.connect(db_path) as conn:
                cursor = conn.execute(
                    "SELECT COUNT(*) FROM events WHERE type LIKE '%pulse%' OR type LIKE '%heartbeat%'"
                )
                pulse_count = cursor.fetchone()[0] or 0

                cursor = conn.execute("SELECT MAX(timestamp) FROM events WHERE type LIKE '%pulse%'")
                last_pulse = cursor.fetchone()[0]

            return {
                "status": "active" if pulse_count > 0 else "inactive",
                "pulse_events": pulse_count,
                "last_pulse_timestamp": last_pulse
            }
    except Exception as e:
        return {"status": "error", "reason": str(e)}
    return {"status": "unknown"}


def get_dashboard_metrics():
    """Comprehensive dashboard metrics."""
    governance_health = _load_governor_health()
    matrix_consistency = _load_matrix_consistency()
    event_log_status = _load_event_log_status()
    pulsar_status = _load_pulsar_status()

    # Calculate overall health score
    health_score = 0.0

    if governance_health.get("status") == "healthy":
        health_score += 25
    elif governance_health.get("status") in ["warning", "degraded"]:
        health_score += 10

    if matrix_consistency.get("status") == "healthy":
        health_score += 25

    if event_log_status.get("status") == "healthy":
        health_score += 25
    elif event_log_status.get("sync_rate", 0) > 50:
        health_score += 15

    if pulsar_status.get("status") == "active":
        health_score += 25

    return {
        "timestamp": datetime.now().isoformat(),
        "overall_health_score": round(health_score, 2),
        "overall_status": "healthy" if health_score >= 70 else "degraded" if health_score >= 40 else "critical",
        "components": {
            "neural_pulsar": pulsar_status,
            "matrix": matrix_consistency,
            "3pc_sync": event_log_status,
            "governance": governance_health
        }
    }


if __name__ == "__main__":
    print("=" * 60)
    print("SharedBrain Dashboard API Test")
    print("=" * 60)

    result = get_dashboard_metrics()
    print(json.dumps(result, indent=2))
