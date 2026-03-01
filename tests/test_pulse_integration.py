"""
Tests for AGEPulseAdapter (pulse_integration.py).
"""

import tempfile
from pathlib import Path
from unittest.mock import MagicMock

import pytest
import yaml
from age.age_engine import AGEEngine
from age.pulse_integration import AGEPulseAdapter

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


@pytest.fixture()
def policy_root():
    with tempfile.TemporaryDirectory() as tmpdir:
        root = Path(tmpdir)
        gov_dir = root / "04-governance" / "04-policies"
        gov_dir.mkdir(parents=True)

        policy_config = {
            "version": "1.0",
            "policies": [
                {
                    "name": "pulse-policy",
                    "description": "Pulse policy",
                    "layer": "L4",
                    "capability": "noop",
                    "triggers": [{"type": "pulse", "interval": 2}],
                    "constraints": {
                        "max_duration": 30,
                        "priority": "low",
                        "conflict_resolution": "skip",
                        "resource_limits": {"cpu_percent": 1, "memory_mb": 10},
                    },
                }
            ],
        }

        with open(gov_dir / "age-policies.yaml", "w") as f:
            yaml.dump(policy_config, f)

        yield root


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


def test_adapter_register_subscribes_to_bus(policy_root):
    """AGEPulseAdapter.register() wires the engine to the given bus."""
    age = AGEEngine(policy_root)
    adapter = AGEPulseAdapter(age)

    bus = MagicMock()
    adapter.register(bus)

    # Bus should have been subscribed to at least system_pulse and file events
    subscribed_events = {c.args[0] for c in bus.subscribe.call_args_list}
    assert "system_pulse" in subscribed_events
    assert "file.edited" in subscribed_events
    assert "file.committed" in subscribed_events


def test_adapter_sets_engine_bus(policy_root):
    """AGEPulseAdapter.register() assigns the bus to the AGEEngine."""
    age = AGEEngine(policy_root)
    adapter = AGEPulseAdapter(age)

    bus = MagicMock()
    adapter.register(bus)

    assert age.bus is bus


def test_adapter_rejects_none_bus(policy_root):
    """AGEPulseAdapter.register(None) raises ValueError."""
    age = AGEEngine(policy_root)
    adapter = AGEPulseAdapter(age)

    with pytest.raises(ValueError, match="None"):
        adapter.register(None)


def test_adapter_wraps_engine(policy_root):
    """AGEPulseAdapter stores reference to the provided AGEEngine."""
    age = AGEEngine(policy_root)
    adapter = AGEPulseAdapter(age)

    assert adapter.age_engine is age


def test_adapter_pulse_handler_forwards_level(policy_root):
    """After register(), pulse events dispatched via bus reach trigger_pulse."""
    age = AGEEngine(policy_root)
    age.policy_engine.load_policies()

    adapter = AGEPulseAdapter(age)

    bus = MagicMock()
    adapter.register(bus)

    # Patch trigger_pulse to capture calls
    age.trigger_pulse = MagicMock(return_value=0)

    # Find registered handler for system_pulse and call it
    handler = None
    for c in bus.subscribe.call_args_list:
        if c.args[0] == "system_pulse":
            handler = c.args[1]
            break

    assert handler is not None
    handler({"level": 2})

    age.trigger_pulse.assert_called_once_with(2)
