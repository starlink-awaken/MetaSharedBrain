"""
Tests for DistributedSkillForge — MEMRL → Sovereign Relay bridge.
RFC-019 Phase 7 (Sovereignty Protocol Hardening)
"""

import asyncio
import json
import os
import sys
from unittest.mock import AsyncMock, MagicMock

# ---------------------------------------------------------------------------
# Path setup — allow running from project root or tests/ directory
# ---------------------------------------------------------------------------
_PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
_SKILLFORGE_DIR = os.path.join(_PROJECT_ROOT, "08-infrastructure", "02-systems", "skillforge")
_SOVEREIGN_DIR = os.path.join(_PROJECT_ROOT, "08-infrastructure", "02-systems", "sovereign")

for _p in [_SKILLFORGE_DIR, _SOVEREIGN_DIR]:
    if _p not in sys.path:
        sys.path.insert(0, _p)

from distiller import SkillDistiller  # noqa: E402
from distributed import DistributedSkillForge  # noqa: E402

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _run(coro):
    """Run an async coroutine synchronously (Python 3.13 compatible)."""
    return asyncio.run(coro)


def _make_mock_websocket() -> AsyncMock:
    ws = AsyncMock()
    ws.send = AsyncMock()
    return ws


def _make_relay_with_clients(n: int = 2):
    relay = MagicMock()
    clients = {f"client-{i}": _make_mock_websocket() for i in range(n)}
    relay.clients = clients
    return relay, clients


def _distiller_with_stats() -> SkillDistiller:
    distiller = SkillDistiller.__new__(SkillDistiller)
    distiller.registry_path = ""
    distiller.stats_file = "/dev/null"
    distiller.stats = {
        "skill-alpha": {"success": 8, "fail": 2, "total": 10, "avg_gain": 0.9},
        "skill-beta":  {"success": 3, "fail": 7, "total": 10, "avg_gain": 0.4},
        "skill-gamma": {"success": 5, "fail": 0, "total": 5,  "avg_gain": 0.7},
    }
    return distiller


# ---------------------------------------------------------------------------
# Test 1 — broadcast sends to all clients
# ---------------------------------------------------------------------------
def test_broadcast_skill_update_sends_to_all_clients():
    """broadcast_skill_update must call send() on every connected client."""
    relay, clients = _make_relay_with_clients(n=3)
    forge = DistributedSkillForge(relay=relay, distiller=_distiller_with_stats())
    notified = _run(forge.broadcast_skill_update("skill-x", {"success": 5, "fail": 1, "total": 6, "avg_gain": 0.75}))
    assert notified == 3
    for ws in clients.values():
        ws.send.assert_awaited_once()


# ---------------------------------------------------------------------------
# Test 2 — broadcast message has correct structure
# ---------------------------------------------------------------------------
def test_broadcast_skill_update_message_structure():
    """The JSON sent must contain type=SKILL_UPDATE and correct payload keys."""
    relay, clients = _make_relay_with_clients(n=1)
    forge = DistributedSkillForge(relay=relay, distiller=_distiller_with_stats())
    stats = {"success": 2, "fail": 0, "total": 2, "avg_gain": 1.0}
    _run(forge.broadcast_skill_update("my-skill", stats))

    ws = next(iter(clients.values()))
    data = json.loads(ws.send.call_args[0][0])
    assert data["type"] == "SKILL_UPDATE"
    payload = data["payload"]
    assert payload["skill_id"] == "my-skill"
    assert payload["stats"] == stats
    assert payload["source_node"] == "local"
    assert "timestamp" in payload


# ---------------------------------------------------------------------------
# Test 3 — broadcast returns 0 when relay is None
# ---------------------------------------------------------------------------
def test_broadcast_returns_zero_without_relay():
    forge = DistributedSkillForge(relay=None, distiller=_distiller_with_stats())
    assert _run(forge.broadcast_skill_update("skill-y", {"total": 0})) == 0


# ---------------------------------------------------------------------------
# Test 4 — broadcast returns 0 when no clients connected
# ---------------------------------------------------------------------------
def test_broadcast_returns_zero_with_no_clients():
    relay = MagicMock()
    relay.clients = {}
    forge = DistributedSkillForge(relay=relay)
    assert _run(forge.broadcast_skill_update("skill-z", {})) == 0


# ---------------------------------------------------------------------------
# Test 5 — get_distillation_summary shape
# ---------------------------------------------------------------------------
def test_get_distillation_summary_shape():
    forge = DistributedSkillForge(relay=None, distiller=_distiller_with_stats())
    summary = forge.get_distillation_summary()
    assert isinstance(summary, dict)
    assert "skill_count" in summary
    assert "top_skill" in summary
    assert "relay_connected" in summary


# ---------------------------------------------------------------------------
# Test 6 — get_distillation_summary values
# ---------------------------------------------------------------------------
def test_get_distillation_summary_values():
    relay, _ = _make_relay_with_clients(n=2)
    forge = DistributedSkillForge(relay=relay, distiller=_distiller_with_stats())
    summary = forge.get_distillation_summary()
    assert summary["skill_count"] == 3
    assert summary["top_skill"] == "skill-gamma"  # reliability=1.0 wins
    assert summary["relay_connected"] is True


# ---------------------------------------------------------------------------
# Test 7 — relay_connected=False when no authenticated clients
# ---------------------------------------------------------------------------
def test_get_distillation_summary_relay_connected_false():
    relay = MagicMock()
    relay.clients = {}
    forge = DistributedSkillForge(relay=relay, distiller=_distiller_with_stats())
    assert forge.get_distillation_summary()["relay_connected"] is False


# ---------------------------------------------------------------------------
# Test 8 — pull_remote_experiences returns empty list (stub)
# ---------------------------------------------------------------------------
def test_pull_remote_experiences_returns_list():
    forge = DistributedSkillForge(relay=None)
    result = _run(forge.pull_remote_experiences(timeout=1.0))
    assert isinstance(result, list)
    assert result == []


# ---------------------------------------------------------------------------
# Test 9 — pull_remote_experiences with relay also returns list
# ---------------------------------------------------------------------------
def test_pull_remote_experiences_with_relay_returns_list():
    relay, _ = _make_relay_with_clients(n=2)
    forge = DistributedSkillForge(relay=relay)
    result = _run(forge.pull_remote_experiences(timeout=2.0))
    assert isinstance(result, list)


# ---------------------------------------------------------------------------
# Test 10 — broadcast tolerates a failing client
# ---------------------------------------------------------------------------
def test_broadcast_tolerates_failing_client():
    relay = MagicMock()
    good_ws = _make_mock_websocket()
    bad_ws = AsyncMock()
    bad_ws.send = AsyncMock(side_effect=ConnectionResetError("gone"))
    relay.clients = {"good": good_ws, "bad": bad_ws}
    forge = DistributedSkillForge(relay=relay, distiller=_distiller_with_stats())
    notified = _run(forge.broadcast_skill_update("skill-resilient", {"total": 1}))
    assert notified == 1
    good_ws.send.assert_awaited_once()


# ---------------------------------------------------------------------------
# Test 11 — SkillDistiller.get_top_skills ranking order
# ---------------------------------------------------------------------------
def test_distiller_get_top_skills_ranking():
    distiller = _distiller_with_stats()
    top = distiller.get_top_skills(n=3)
    assert len(top) == 3
    for entry in top:
        assert "skill_id" in entry
        assert "quality_score" in entry
    scores = [e["quality_score"] for e in top]
    assert scores == sorted(scores, reverse=True)


# ---------------------------------------------------------------------------
# Test 12 — SkillDistiller.get_top_skills respects n
# ---------------------------------------------------------------------------
def test_distiller_get_top_skills_respects_n():
    distiller = _distiller_with_stats()
    assert len(distiller.get_top_skills(n=1)) == 1


# ---------------------------------------------------------------------------
# Test 13 — get_distillation_summary handles empty distiller
# ---------------------------------------------------------------------------
def test_get_distillation_summary_empty_distiller():
    distiller = SkillDistiller.__new__(SkillDistiller)
    distiller.registry_path = ""
    distiller.stats_file = "/dev/null"
    distiller.stats = {}
    forge = DistributedSkillForge(relay=None, distiller=distiller)
    summary = forge.get_distillation_summary()
    assert summary["skill_count"] == 0
    assert summary["top_skill"] is None
    assert summary["relay_connected"] is False
