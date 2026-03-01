"""SharedBrain Dashboard API - FastAPI implementation."""

import json
import os
import sqlite3
import sys
import time
from datetime import datetime
from typing import Any

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


def _resolve_path(relative_path: str) -> str:
    """Resolve path relative to project root."""
    root_dir = '/Volumes/Model/Workspace/SharedBrain'
    return os.path.join(root_dir, relative_path)


def _load_phase3_gates_status() -> dict[str, Any]:
    """Load Phase3 G0-G3 gate status from engine/registry."""
    try:
        sys.path.insert(0, _resolve_path("08-infrastructure/02-systems/phase3"))
        from gate.models import GateLevel, get_gate_registry

        registry = get_gate_registry()

        gate_levels = [GateLevel.G0, GateLevel.G1, GateLevel.G2, GateLevel.G3]
        gate_data = {}

        for level in gate_levels:
            level_str = level.value
            instances = registry.list_instances(level=level)

            passed_count = len([i for i in instances if i.state_machine.current_state == "passed"])
            failed_count = len([i for i in instances if i.state_machine.current_state == "failed"])
            pending_count = len([i for i in instances if i.state_machine.current_state in ["created", "evaluating"]])

            total = len(instances)
            pass_rate = (passed_count / total * 100) if total > 0 else 0.0

            definition = registry.get_definition(level)

            gate_data[level_str] = {
                "name": definition.name,
                "threshold": definition.threshold,
                "pass_score": definition.pass_score,
                "total_instances": total,
                "passed": passed_count,
                "failed": failed_count,
                "pending": pending_count,
                "pass_rate": round(pass_rate, 2),
                "auto_approve": definition.auto_approve,
            }

        return {
            "status": "healthy",
            "gates": gate_data,
            "total_instances": sum(g["total_instances"] for g in gate_data.values()),
            "overall_pass_rate": round(
                sum(g["passed"] for g in gate_data.values()) /
                max(1, sum(g["total_instances"] for g in gate_data.values())) * 100, 2
            )
        }
    except ImportError as e:
        return {"status": "unavailable", "reason": f"Phase3 module not available: {e}"}
    except Exception as e:
        return {"status": "error", "reason": str(e)}


def _load_skills_matrix() -> dict[str, Any]:
    """Load skills matrix from skillforge directory."""
    try:
        skills = []
        categories = {}

        # Scan skillforge directory for skill definitions
        skillforge_dir = _resolve_path("08-infrastructure/02-systems/skillforge")

        # Look for skill definitions in various files
        skill_files = []
        if os.path.exists(skillforge_dir):
            for root, _dirs, files in os.walk(skillforge_dir):
                for f in files:
                    if f.endswith('.py'):
                        skill_files.append(os.path.join(root, f))

        # Parse skill-related content from generator and distiller
        generator_path = os.path.join(skillforge_dir, "generator.py")
        if os.path.exists(generator_path):
            with open(generator_path) as f:
                content = f.read()
                # Extract skill-related classes/functions
                if "SkillGenerator" in content:
                    skills.append({
                        "id": "skillforge_generator",
                        "name": "Skill Generator",
                        "category": "core",
                        "description": "Generates new skills from patterns"
                    })

        distiller_path = os.path.join(skillforge_dir, "distiller.py")
        if os.path.exists(distiller_path):
            with open(distiller_path) as f:
                content = f.read()
                if "SkillDistiller" in content:
                    skills.append({
                        "id": "skillforge_distiller",
                        "name": "Skill Distiller",
                        "category": "core",
                        "description": "Distills and refines skill definitions"
                    })

        sandbox_path = os.path.join(skillforge_dir, "sandbox.py")
        if os.path.exists(sandbox_path):
            with open(sandbox_path) as f:
                content = f.read()
                if "SkillSandbox" in content:
                    skills.append({
                        "id": "skillforge_sandbox",
                        "name": "Skill Sandbox",
                        "category": "testing",
                        "description": "Testing environment for skills"
                    })

        # Also check governance for skill router
        router_path = _resolve_path("08-infrastructure/02-systems/governance/skill-router.py")
        if os.path.exists(router_path):
            with open(router_path) as f:
                content = f.read()
                if "SkillRouter" in content:
                    skills.append({
                        "id": "skill_router",
                        "name": "Skill Router",
                        "category": "governance",
                        "description": "Routes skills to appropriate handlers"
                    })

        # Check matrix for skill metrics
        metrics_path = _resolve_path("08-infrastructure/02-systems/matrix/skill_insight_metrics.py")
        if os.path.exists(metrics_path):
            skills.append({
                "id": "skill_insight_metrics",
                "name": "Skill Insight Metrics",
                "category": "analytics",
                "description": "Metrics and insights for skills"
            })

        # Categorize skills
        for skill in skills:
            cat = skill.get("category", "unknown")
            if cat not in categories:
                categories[cat] = 0
            categories[cat] += 1

        return {
            "status": "healthy",
            "total_skills": len(skills),
            "skills": skills,
            "categories": categories,
            "usage_stats": {
                "active": len(skills),
                "by_category": categories
            }
        }
    except Exception as e:
        return {"status": "error", "reason": str(e)}


def _load_memory_sync_status() -> dict[str, Any]:
    """Load SQLite/Git/Vector triple sync status."""
    try:
        db_path = _resolve_path("07-memory/02-state/event_log.db")
        root_dir = _resolve_path("")

        if not os.path.exists(db_path):
            return {"status": "error", "reason": "Event database not found"}

        sqlite_status = "unknown"
        git_status = "unknown"
        vector_status = "unknown"
        last_sync = None

        with sqlite3.connect(db_path) as conn:
            # SQLite health check
            cursor = conn.execute("SELECT COUNT(*) FROM events")
            total_events = cursor.fetchone()[0] or 0

            # Get sync status breakdown
            cursor = conn.execute(
                "SELECT status, COUNT(*) FROM events WHERE status IS NOT NULL GROUP BY status"
            )
            status_breakdown = dict(cursor.fetchall())

            # Get last event timestamp
            cursor = conn.execute("SELECT MAX(timestamp) FROM events")
            last_event_ts = cursor.fetchone()[0]

            if last_event_ts:
                last_sync = datetime.fromtimestamp(last_event_ts).isoformat()

            # Determine SQLite status
            synced_count = status_breakdown.get("synced", 0)
            sync_rate = (synced_count / total_events * 100) if total_events > 0 else 0

            if sync_rate >= 80:
                sqlite_status = "healthy"
            elif sync_rate >= 50:
                sqlite_status = "degraded"
            else:
                sqlite_status = "critical"

            # Git sync status
            cursor = conn.execute(
                "SELECT git_status, COUNT(*) FROM events WHERE git_status IS NOT NULL GROUP BY git_status"
            )
            git_breakdown = dict(cursor.fetchall())
            git_synced = git_breakdown.get("synced", 0)
            git_sync_rate = (git_synced / total_events * 100) if total_events > 0 else 0

            if git_sync_rate >= 80:
                git_status = "healthy"
            elif git_sync_rate >= 50:
                git_status = "degraded"
            else:
                git_status = "syncing" if git_sync_rate > 0 else "pending"

            # Vector sync status
            cursor = conn.execute(
                "SELECT vector_status, COUNT(*) FROM events WHERE vector_status IS NOT NULL GROUP BY vector_status"
            )
            vector_breakdown = dict(cursor.fetchall())
            vector_synced = vector_breakdown.get("synced", 0)
            vector_sync_rate = (vector_synced / total_events * 100) if total_events > 0 else 0

            if vector_sync_rate >= 80:
                vector_status = "healthy"
            elif vector_sync_rate >= 50:
                vector_status = "degraded"
            else:
                vector_status = "syncing" if vector_sync_rate > 0 else "pending"

        # Check git directory status
        git_dir = os.path.join(root_dir, ".git")
        git_available = os.path.exists(git_dir)

        return {
            "status": "healthy" if sqlite_status == "healthy" else "degraded",
            "sqlite": {
                "status": sqlite_status,
                "total_events": total_events,
                "synced": synced_count,
                "sync_rate": round(sync_rate, 2)
            },
            "git": {
                "status": git_status,
                "available": git_available,
                "synced": git_synced,
                "sync_rate": round(git_sync_rate, 2)
            },
            "vector": {
                "status": vector_status,
                "synced": vector_synced,
                "sync_rate": round(vector_sync_rate, 2)
            },
            "last_sync_timestamp": last_sync,
            "overall_sync_rate": round((sync_rate + git_sync_rate + vector_sync_rate) / 3, 2)
        }
    except Exception as e:
        return {"status": "error", "reason": str(e)}


def _load_governance_compliance() -> dict[str, Any]:
    """Load governance compliance status from constraints/rules."""
    try:
        constraints_dir = _resolve_path("08-infrastructure/02-systems/governance/constraints")

        active_rules = 0
        conflicts = 0

        # Check constraints directory structure
        if os.path.exists(constraints_dir):
            for _root, _dirs, files in os.walk(constraints_dir):
                for f in files:
                    if f.endswith('.py'):
                        active_rules += 1

        # Check for rule definitions in constitution
        constitution_path = _resolve_path("04-governance/01-constitution/governance-index.md")
        if os.path.exists(constitution_path):
            with open(constitution_path) as f:
                content = f.read()
                # Count rule references
                if "rule" in content.lower():
                    active_rules += 5  # Baseline rules from constitution

        # Check matrix data for governance rules
        matrix_path = _resolve_path("08-infrastructure/02-systems/matrix/matrix_data.json")
        if os.path.exists(matrix_path):
            with open(matrix_path) as f:
                data = json.load(f)
                nodes = data.get("nodes", [])

                # Filter for governance-related nodes
                gov_nodes = [n for n in nodes if n.get("layer") in ["L2", "governance"]]
                active_rules = len(gov_nodes) if gov_nodes else active_rules

                # Check for conflicts in relations
                relations = data.get("relations", [])
                # Simple conflict detection: multiple nodes targeting same resource
                target_counts = {}
                for rel in relations:
                    target = rel.get("target")
                    if target:
                        target_counts[target] = target_counts.get(target, 0) + 1

                conflicts = sum(1 for count in target_counts.values() if count > 1)

        compliance_rate = ((active_rules - conflicts) / active_rules * 100) if active_rules > 0 else 100.0

        return {
            "status": "compliant" if compliance_rate >= 80 else "warning",
            "active_rules": active_rules,
            "conflicts": conflicts,
            "compliance_rate": round(compliance_rate, 2),
            "violations": conflicts
        }
    except Exception as e:
        return {"status": "error", "reason": str(e)}


def _load_pulse_history() -> dict[str, Any]:
    """Load pulse history from event_log.db."""
    try:
        db_path = _resolve_path("07-memory/02-state/event_log.db")

        if not os.path.exists(db_path):
            return {"status": "error", "reason": "Event database not found"}

        with sqlite3.connect(db_path) as conn:
            # Get pulse events (start and end)
            cursor = conn.execute(
                "SELECT COUNT(*) FROM events WHERE type LIKE '%pulse%'"
            )
            pulse_count = cursor.fetchone()[0] or 0

            # Get pulse_start events
            cursor = conn.execute(
                "SELECT COUNT(*) FROM events WHERE type = 'pulse_start'"
            )
            pulse_starts = cursor.fetchone()[0] or 0

            # Get pulse_end events
            cursor = conn.execute(
                "SELECT COUNT(*) FROM events WHERE type = 'pulse_end'"
            )
            pulse_ends = cursor.fetchone()[0] or 0

            # Get preempted pulses
            cursor = conn.execute(
                "SELECT COUNT(*) FROM events WHERE type = 'pulse_preempted'"
            )
            pulse_preempted = cursor.fetchone()[0] or 0

            # Get last pulse timestamp
            cursor = conn.execute(
                "SELECT MAX(timestamp) FROM events WHERE type LIKE '%pulse%'"
            )
            last_pulse_ts = cursor.fetchone()[0]

            # Get first pulse timestamp for frequency calculation
            cursor = conn.execute(
                "SELECT MIN(timestamp) FROM events WHERE type LIKE '%pulse%'"
            )
            first_pulse_ts = cursor.fetchone()[0]

            # Calculate pulse frequency
            frequency = 0.0
            if first_pulse_ts and last_pulse_ts:
                duration_seconds = last_pulse_ts - first_pulse_ts
                if duration_seconds > 0:
                    frequency = pulse_starts / (duration_seconds / 3600)  # pulses per hour

            # Recent pulse activity (last 24 hours)
            cutoff_24h = time.time() - (24 * 3600)
            cursor = conn.execute(
                "SELECT COUNT(*) FROM events WHERE type LIKE '%pulse%' AND timestamp > ?",
                (cutoff_24h,)
            )
            recent_pulses = cursor.fetchone()[0] or 0

            return {
                "status": "active" if pulse_count > 0 else "inactive",
                "total_pulses": pulse_count,
                "pulse_starts": pulse_starts,
                "pulse_ends": pulse_ends,
                "pulse_preempted": pulse_preempted,
                "last_pulse_timestamp": datetime.fromtimestamp(last_pulse_ts).isoformat() if last_pulse_ts else None,
                "first_pulse_timestamp": datetime.fromtimestamp(first_pulse_ts).isoformat() if first_pulse_ts else None,
                "pulse_frequency_per_hour": round(frequency, 2),
                "recent_24h_pulses": recent_pulses,
                "success_rate": round((pulse_ends / pulse_starts * 100) if pulse_starts > 0 else 0, 2)
            }
    except Exception as e:
        return {"status": "error", "reason": str(e)}


def _load_governor_health() -> dict[str, Any]:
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


def _load_matrix_consistency() -> dict[str, Any]:
    """Check Matrix consistency metrics."""
    try:
        matrix_data_path = _resolve_path("08-infrastructure/02-systems/matrix/matrix_data.json")
        if os.path.exists(matrix_data_path):
            with open(matrix_data_path) as f:
                data = json.load(f)

            nodes = data.get("nodes", [])
            if nodes:
                coherences = [n.get("maturity", 0) for n in nodes if n.get("maturity") is not None]
                total_rules = len(nodes)
                avg_coherence = sum(coherences) / len(coherences) if coherences else 0
                data["consistency"] = avg_coherence
                data["total_rules"] = total_rules

            return {"status": "healthy", "data": data}
    except Exception as e:
        return {"status": "error", "reason": str(e)}
    return {"status": "no_data"}


def _load_event_log_status() -> dict[str, Any]:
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

                cursor = conn.execute("SELECT MAX(timestamp) FROM events")
                last_event = cursor.fetchone()[0]

            sync_rate = (synced / total * 100) if total > 0 else 0
            return {
                "status": "healthy" if sync_rate > 80 else "degraded" if sync_rate >= 50 else "critical",
                "total_events": total,
                "synced": synced,
                "pending": pending,
                "sync_rate": round(sync_rate, 2),
                "last_event_timestamp": last_event
            }
    except Exception as e:
        return {"status": "error", "reason": str(e)}
    return {"status": "no_data"}


def _load_pulsar_status() -> dict[str, Any]:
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


def get_dashboard_metrics() -> dict[str, Any]:
    """Comprehensive dashboard metrics."""
    governance_health = _load_governor_health()
    matrix_consistency = _load_matrix_consistency()
    event_log_status = _load_event_log_status()
    pulsar_status = _load_pulsar_status()
    worker_load = _load_worker_load()
    intercepts = _load_ils_intercepts(5)
    reports = _load_distilled_reports(3)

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
        },
        "worker_load": worker_load,
        "recent_intercepts": intercepts,
        "latest_reports": reports
    }


def get_matrix_data() -> dict[str, Any]:
    """Load matrix data for visualization."""
    try:
        matrix_data_path = _resolve_path("08-infrastructure/02-systems/matrix/matrix_data.json")
        if os.path.exists(matrix_data_path):
            with open(matrix_data_path) as f:
                return json.load(f)
    except Exception as e:
        return {"error": str(e)}
    return {"nodes": [], "edges": []}


def _load_worker_load() -> dict[str, int]:
    """Count active tasks per worker from GLOBAL_TODO.md."""
    load = {}
    todo_path = "/Volumes/Model/Workspace/SharedBrain/06-context/20-projects/todos/GLOBAL_TODO.md"
    if not os.path.exists(todo_path):
        return load
    try:
        import re
        with open(todo_path, encoding="utf-8") as f:
            content = f.read()
            lines = content.split("\n")
            for line in lines:
                if "- [ ]" in line:
                    match = re.search(r"@Worker-([\w-]+)", line, re.IGNORECASE)
                    if match:
                        name = match.group(1).lower()
                        load[name] = load.get(name, 0) + 1
    except Exception:
        pass
    return load


def _load_ils_intercepts(limit: int = 20) -> list[dict[str, Any]]:
    """Fetch recent ILS governance/audit events."""
    db_path = "/Volumes/Model/Workspace/SharedBrain/07-memory/02-state/event_log.db"
    intercepts = []
    if not os.path.exists(db_path):
        return intercepts
    try:
        with sqlite3.connect(db_path) as conn:
            cursor = conn.execute(
                "SELECT type, payload, timestamp FROM events "
                "WHERE type IN ('governance', 'authorization', 'audit_access') "
                "ORDER BY timestamp DESC LIMIT ?",
                (limit,)
            )
            for r_type, payload_str, ts in cursor:
                payload = json.loads(payload_str)
                intercepts.append({
                    "type": r_type,
                    "payload": payload,
                    "timestamp": datetime.fromtimestamp(ts).isoformat(),
                    "permitted": payload.get("permitted", True) in [True, "permitted"]
                })
    except Exception:
        pass
    return intercepts


def _load_distilled_reports(limit: int = 5) -> list[dict[str, Any]]:
    """List latest distilled reports."""
    distilled_dir = "/Volumes/Model/Workspace/SharedBrain/07-memory/05-knowledge/distilled"
    reports = []
    if not os.path.exists(distilled_dir):
        return reports
    try:
        for f in sorted(os.listdir(distilled_dir), reverse=True):
            if f.endswith(".md") and len(reports) < limit:
                path = os.path.join(distilled_dir, f)
                reports.append({
                    "filename": f,
                    "created_at": datetime.fromtimestamp(os.path.getmtime(path)).isoformat(),
                    "title": f.replace(".md", "").replace("-", " ").title()
                })
    except Exception:
        pass
    return reports


def _load_system_overview() -> dict[str, Any]:
    """Load complete system overview including pillars, workers, and OKR."""
    try:
        root = "/Volumes/Model/Workspace/SharedBrain"

        # Load pillars from matrix data
        pillars = []
        matrix_path = os.path.join(root, "08-infrastructure/02-systems/matrix/matrix_data.json")
        if os.path.exists(matrix_path):
            with open(matrix_path) as f:
                data = json.load(f)
                nodes = data.get("nodes", [])
                for node in nodes:
                    if node.get("layer"):
                        pillars.append({
                            "name": node.get("name", "Unknown"),
                            "layer": node.get("layer", "L3"),
                            "maturity": node.get("maturity", 0),
                            "status": "active"
                        })

        # Unique pillars
        unique_pillars = {}
        for p in pillars:
            key = p["name"]
            if key not in unique_pillars:
                unique_pillars[key] = p
        pillars = list(unique_pillars.values())[:10]

        # Load workers
        workers = []
        workers_dir = os.path.join(root, "05-actors/03-workers")
        if os.path.exists(workers_dir):
            for f in os.listdir(workers_dir):
                if f.startswith("@worker-") and f.endswith(".md"):
                    worker_name = f.replace("@worker-", "").replace(".md", "").title()
                    workers.append({
                        "id": f.replace(".md", ""),
                        "name": worker_name,
                        "platform": "unknown",
                        "status": "active"
                    })

        # Load OKR from GLOBAL_TODO
        okr = {"p0": [], "p1": [], "p2": [], "p3": []}
        todo_path = os.path.join(root, "06-context/20-projects/todos/GLOBAL_TODO.md")
        if os.path.exists(todo_path):
            with open(todo_path) as f:
                content = f.read()
                # Parse TODO sections
                current_priority = None
                for line in content.split('\n'):
                    if "P0" in line and "Critical" in line:
                        current_priority = "p0"
                    elif "P1" in line and "High Priority" in line:
                        current_priority = "p1"
                    elif "P2" in line and "Medium Priority" in line:
                        current_priority = "p2"
                    elif "P3" in line and "Low Priority" in line:
                        current_priority = "p3"
                    elif current_priority and line.strip().startswith("- [x]"):
                        task = line.replace("- [x]", "").strip()
                        if task:
                            okr[current_priority].append({"task": task, "completed": True})
                    elif current_priority and line.strip().startswith("- [ ]"):
                        task = line.replace("- [ ]", "").strip()
                        if task:
                            okr[current_priority].append({"task": task, "completed": False})

        return {
            "status": "ok",
            "pillars": pillars,
            "workers": workers,
            "okr": okr,
            "total_workers": len(workers),
            "total_pillars": len(pillars)
        }
    except Exception as e:
        return {"status": "error", "reason": str(e)}


def _load_capability_map() -> dict[str, Any]:
    """Load capability map from skills and workers."""
    try:
        root = "/Volumes/Model/Workspace/SharedBrain"
        capabilities = {
            "core": [],
            "agents": [],
            "infrastructure": [],
            "governance": []
        }

        # Load from workers
        workers_dir = os.path.join(root, "05-actors/03-workers")
        if os.path.exists(workers_dir):
            for f in os.listdir(workers_dir):
                if f.startswith("@worker-") and f.endswith(".md"):
                    worker_name = f.replace("@worker-", "").replace(".md", "").upper()
                    capabilities["agents"].append({
                        "id": f.replace(".md", ""),
                        "name": worker_name,
                        "type": "worker"
                    })

        # Core capabilities
        capabilities["core"] = [
            {"id": "governance", "name": "Governance Engine", "type": "core"},
            {"id": "cortex", "name": "Cortex Perception", "type": "core"},
            {"id": "matrix", "name": "Matrix Engine", "type": "core"},
            {"id": "skillforge", "name": "Skill Forge", "type": "core"},
            {"id": "ils", "name": "ILS Core", "type": "core"},
        ]

        # Infrastructure
        capabilities["infrastructure"] = [
            {"id": "neural_pulsar", "name": "Neural Pulsar", "type": "infra"},
            {"id": "3pc_sync", "name": "3PC Sync", "type": "infra"},
            {"id": "event_log", "name": "Event Log", "type": "infra"},
        ]

        # Governance
        capabilities["governance"] = [
            {"id": "raci", "name": "RACI Enforcement", "type": "gov"},
            {"id": "gate", "name": "Quality Gates", "type": "gov"},
            {"id": "compliance", "name": "Compliance", "type": "gov"},
        ]

        return {"status": "ok", "capabilities": capabilities}
    except Exception as e:
        return {"status": "error", "reason": str(e)}


# FastAPI app
try:
    from fastapi import FastAPI
    from fastapi.middleware.cors import CORSMiddleware

    app = FastAPI(
        title="SharedBrain Dashboard API",
        description="Real-time observability metrics for SharedBrain system",
        version="1.0.0"
    )

    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/api/governance/intercepts")
    async def governance_intercepts(limit: int = 20):
        """Get recent ILS intercepts."""
        return _load_ils_intercepts(limit)

    @app.get("/api/knowledge/reports")
    async def knowledge_reports(limit: int = 10):
        """Get distilled knowledge reports."""
        return _load_distilled_reports(limit)

    @app.get("/api/system/overview")
    async def system_overview():
        """Get complete system overview including pillars, workers, OKR."""
        return _load_system_overview()

    @app.get("/api/system/capabilities")
    async def capability_map():
        """Get capability map."""
        return _load_capability_map()

    @app.get("/api/dashboard")
    async def dashboard_metrics():
        """Get comprehensive dashboard metrics."""
        return get_dashboard_metrics()

    @app.get("/api/matrix")
    async def matrix_data():
        """Get matrix data for visualization."""
        return get_matrix_data()

    @app.get("/api/health")
    async def health_check():
        """Health check endpoint."""
        return {"status": "healthy", "timestamp": datetime.now().isoformat()}

    @app.get("/api/phase3/gates")
    async def phase3_gates():
        """Get Phase3 G0-G3 quality gate status."""
        return _load_phase3_gates_status()

    @app.get("/api/skills")
    async def skills_matrix():
        """Get skills matrix with categories and usage."""
        return _load_skills_matrix()

    @app.get("/api/memory/sync")
    async def memory_sync():
        """Get SQLite/Git/Vector triple sync status."""
        return _load_memory_sync_status()

    @app.get("/api/governance/compliance")
    async def governance_compliance():
        """Get governance compliance status."""
        return _load_governance_compliance()

    @app.get("/api/pulse/history")
    async def pulse_history():
        """Get pulse history and statistics."""
        return _load_pulse_history()

    @app.get("/")
    async def root():
        """Root endpoint."""
        return {
            "name": "SharedBrain Dashboard API",
            "version": "1.0.0",
            "endpoints": [
                "/api/dashboard",
                "/api/matrix",
                "/api/health",
                "/api/phase3/gates",
                "/api/skills",
                "/api/memory/sync",
                "/api/governance/compliance",
                "/api/pulse/history",
                "/api/system/overview",
                "/api/system/capabilities"
            ]
        }

    if __name__ == "__main__":
        import uvicorn
        uvicorn.run(app, host="0.0.0.0", port=8000)

except ImportError:
    # FastAPI not installed, provide CLI interface
    if __name__ == "__main__":
        print("=" * 60)
        print("SharedBrain Dashboard API Test")
        print("=" * 60)
        result = get_dashboard_metrics()
        print(json.dumps(result, indent=2))
