import sys
from pathlib import Path

# Add the hive system to path
sys.path.insert(0, str(Path(__file__).parent.parent / "08-infrastructure" / "02-systems" / "hive"))

from telemetry import TelemetryAggregator


def test_telemetry_aggregator():
    aggregator = TelemetryAggregator()

    # Test TASK_CREATED
    aggregator.handle_event(
        {"intent": "TASK_CREATED", "payload": {"task_id": "task-1", "priority": 2}}
    )

    # Test AGENT_ASSIGNED
    aggregator.handle_event(
        {"intent": "AGENT_ASSIGNED", "sender": "agent-A", "payload": {"task_id": "task-1"}}
    )

    state_json = aggregator.get_state_graph()
    state = state_json  # get_state_graph returns a dict directly

    # 3 nodes: task-1, agent-A, plus the always-present Brain-Core system node
    assert len(state["nodes"]) == 3
    assert len(state["edges"]) == 1
    assert state["edges"][0]["source"] == "agent-A"
    assert state["edges"][0]["target"] == "task-1"
    node_ids = {n["id"] for n in state["nodes"]}
    assert "task-1" in node_ids
    assert "agent-A" in node_ids
