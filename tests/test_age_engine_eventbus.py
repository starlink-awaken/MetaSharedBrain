"""
Tests for AGEEngine EventBus wiring.
Covers _subscribe_to_events, _on_pulse, and _on_file_event using MagicMock bus.
"""

import tempfile
from pathlib import Path
from unittest.mock import MagicMock

import pytest
import yaml
from age.age_engine import AGEEngine

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def policy_root():
    """Minimal root dir with an event-triggered policy."""
    with tempfile.TemporaryDirectory() as tmpdir:
        root = Path(tmpdir)
        gov_dir = root / "04-governance" / "04-policies"
        gov_dir.mkdir(parents=True)

        policy_config = {
            "version": "1.0",
            "policies": [
                {
                    "name": "file-policy",
                    "description": "Reacts to file edits",
                    "layer": "L4",
                    "capability": "noop",
                    "triggers": [{"type": "event", "pattern": "file.edited:*.md"}],
                    "constraints": {
                        "max_duration": 30,
                        "priority": "low",
                        "conflict_resolution": "skip",
                        "resource_limits": {"cpu_percent": 1, "memory_mb": 10},
                    },
                },
                {
                    "name": "pulse-policy",
                    "description": "Reacts to pulse ring 3",
                    "layer": "L4",
                    "capability": "noop",
                    "triggers": [{"type": "pulse", "interval": 3}],
                    "constraints": {
                        "max_duration": 30,
                        "priority": "low",
                        "conflict_resolution": "skip",
                        "resource_limits": {"cpu_percent": 1, "memory_mb": 10},
                    },
                },
            ],
        }

        with open(gov_dir / "age-policies.yaml", "w") as f:
            yaml.dump(policy_config, f)

        yield root


# ---------------------------------------------------------------------------
# _subscribe_to_events
# ---------------------------------------------------------------------------


def test_subscribe_to_events_registers_handlers(policy_root):
    """AGEEngine subscribes to system_pulse, file.edited, file.committed."""
    bus = MagicMock()
    AGEEngine(policy_root, event_bus=bus)

    subscribed_events = {c.args[0] for c in bus.subscribe.call_args_list}
    assert "system_pulse" in subscribed_events
    assert "file.edited" in subscribed_events
    assert "file.committed" in subscribed_events


def test_no_subscribe_without_bus(policy_root):
    """AGEEngine does NOT call subscribe when no bus is given."""
    age = AGEEngine(policy_root)
    # Should not raise and bus should still be None
    assert age.bus is None


# ---------------------------------------------------------------------------
# _on_pulse
# ---------------------------------------------------------------------------


def test_on_pulse_calls_trigger_pulse(policy_root):
    """_on_pulse extracts 'level' and calls trigger_pulse(level)."""
    bus = MagicMock()
    age = AGEEngine(policy_root, event_bus=bus)

    # Load policies so trigger_pulse has something to match
    age.policy_engine.load_policies()

    # Patch trigger_pulse to intercept calls
    age.trigger_pulse = MagicMock(return_value=0)

    age._on_pulse({"level": 3})

    age.trigger_pulse.assert_called_once_with(3)


def test_on_pulse_uses_zero_when_level_missing(policy_root):
    """_on_pulse defaults to level 0 when 'level' key is absent."""
    bus = MagicMock()
    age = AGEEngine(policy_root, event_bus=bus)
    age.trigger_pulse = MagicMock(return_value=0)

    age._on_pulse({})

    age.trigger_pulse.assert_called_once_with(0)


# ---------------------------------------------------------------------------
# _on_file_event
# ---------------------------------------------------------------------------


def test_on_file_event_calls_trigger_event(policy_root):
    """_on_file_event extracts 'path' and calls trigger_event(file.edited:<path>)."""
    bus = MagicMock()
    age = AGEEngine(policy_root, event_bus=bus)
    age.trigger_event = MagicMock(return_value=0)

    age._on_file_event({"path": "docs/README.md"})

    age.trigger_event.assert_called_once_with("file.edited:docs/README.md")


def test_on_file_event_ignores_empty_path(policy_root):
    """_on_file_event does NOT call trigger_event when path is empty."""
    bus = MagicMock()
    age = AGEEngine(policy_root, event_bus=bus)
    age.trigger_event = MagicMock(return_value=0)

    age._on_file_event({})
    age._on_file_event({"path": ""})

    age.trigger_event.assert_not_called()


# ---------------------------------------------------------------------------
# Full round-trip: bus event → handler → trigger
# ---------------------------------------------------------------------------


def test_pulse_event_triggers_policies(policy_root):
    """Simulating a system_pulse event causes pulse-policy to be scheduled."""
    # Capture the handler registered for system_pulse
    bus = MagicMock()
    age = AGEEngine(policy_root, event_bus=bus)
    age.policy_engine.load_policies()

    # Find the handler that was registered for system_pulse
    handler = None
    for c in bus.subscribe.call_args_list:
        if c.args[0] == "system_pulse":
            handler = c.args[1]
            break

    assert handler is not None, "system_pulse handler not registered"

    # Call handler directly (simulating bus dispatch)
    scheduled = []
    original_schedule = age.scheduler.schedule

    def mock_schedule(policies, trigger):
        ids = original_schedule(policies, trigger)
        scheduled.extend(ids)
        return ids

    age.scheduler.schedule = mock_schedule

    handler({"level": 3})

    assert len(scheduled) == 1
