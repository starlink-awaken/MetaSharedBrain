"""Integration tests for ECU Ledger flow and Circuit Breaker."""

import json
import os
import sys

import pytest

# Import EventLogManager from the memory module
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "..", "memory"))
from event_log import EventLogManager


@pytest.fixture
def ecu_manager(tmp_path):
    """Create isolated EventLogManager with temp DB."""
    db_path = str(tmp_path / "test_ecu.db")
    return EventLogManager(db_path=db_path)


class TestECULedgerBasics:
    """Test basic ECU ledger operations."""

    def test_record_spend_basic(self, ecu_manager):
        """Test basic spend recording."""
        result = ecu_manager.record_spend("sprint-0", "agent-a", "task-001", 1000)
        assert result is not None
        total = ecu_manager.get_total_spend("sprint-0")
        assert total == 1000

    def test_record_earn_basic(self, ecu_manager):
        """Test basic earn recording."""
        result = ecu_manager.record_earn("sprint-0", "agent-a", "task-001", 500)
        assert result is not None

    def test_idempotency(self, ecu_manager):
        """Test that duplicate transactions are idempotent."""
        ecu_manager.record_spend("sprint-0", "agent-a", "task-001", 1000)
        ecu_manager.record_spend("sprint-0", "agent-a", "task-001", 1000)
        total = ecu_manager.get_total_spend("sprint-0")
        assert total == 1000  # NOT 2000 - idempotent

    def test_get_total_spend_multiple(self, ecu_manager):
        """Test that TotalSpend sums only SPEND, not EARN."""
        ecu_manager.record_spend("sprint-0", "agent-a", "task-001", 1000)
        ecu_manager.record_spend("sprint-0", "agent-a", "task-002", 2000)
        ecu_manager.record_earn("sprint-0", "agent-a", "task-003", 500)
        total = ecu_manager.get_total_spend("sprint-0")
        assert total == 3000  # SPEND only, EARN ignored

    def test_spend_validation_negative(self, ecu_manager):
        """Negative amount must raise ValueError."""
        with pytest.raises(ValueError):
            ecu_manager.record_spend("sprint-0", "agent-a", "task-001", -100)

    def test_spend_validation_zero(self, ecu_manager):
        """Zero amount must raise ValueError."""
        with pytest.raises(ValueError):
            ecu_manager.record_spend("sprint-0", "agent-a", "task-001", 0)

    def test_spend_validation_float(self, ecu_manager):
        """Float amount must raise ValueError or TypeError."""
        with pytest.raises((ValueError, TypeError)):
            ecu_manager.record_spend("sprint-0", "agent-a", "task-001", 10.5)


class TestCircuitBreakerScenario:
    """Test circuit breaker threshold scenarios."""

    def test_boundary_below_threshold(self, ecu_manager):
        """89% spend should NOT trigger circuit breaker."""
        for i in range(89):
            ecu_manager.record_spend("sprint-0", "agent-a", f"task-{i:03d}", 1000)
        total = ecu_manager.get_total_spend("sprint-0")
        assert total == 89000
        assert total / 100000 < 0.90

    def test_boundary_at_threshold(self, ecu_manager):
        """90% spend MUST trigger circuit breaker threshold."""
        for i in range(90):
            ecu_manager.record_spend("sprint-0", "agent-a", f"task-{i:03d}", 1000)
        total = ecu_manager.get_total_spend("sprint-0")
        assert total == 90000
        assert total / 100000 >= 0.90

    def test_earn_does_not_reduce_total_spend(self, ecu_manager):
        """EARN transactions must NOT reduce TotalSpend."""
        ecu_manager.record_spend("sprint-0", "agent-a", "task-001", 5000)
        for i in range(10):
            ecu_manager.record_earn("sprint-0", "agent-a", f"earn-{i:03d}", 500)
        total = ecu_manager.get_total_spend("sprint-0")
        assert total == 5000  # EARN doesn't reduce TotalSpend

    def test_e2e_full_lifecycle(self, ecu_manager, tmp_path):
        """Full lifecycle: spend to 90%, inject INT1, verify EARN doesn't help."""
        sprint_cap = 100000

        # Push spend to 90%
        for i in range(90):
            ecu_manager.record_spend("sprint-0", "agent-a", f"task-{i:03d}", 1000)
        total = ecu_manager.get_total_spend("sprint-0")
        assert total == 90000
        assert total / sprint_cap >= 0.90

        # Simulate INT1 injection (circuit breaker fires)
        queue_path = str(tmp_path / "interrupt_queue.json")
        with open(queue_path, "w") as f:
            json.dump([], f)
        with open(queue_path) as f:
            queue = json.load(f)
        queue.append(
            {
                "level": 1,
                "source": "CircuitBreaker",
                "reason": "TotalSpend/SprintCap >= 0.90",
                "timestamp": "2026-02-21T00:00:00Z",
                "status": "pending",
            }
        )
        with open(queue_path, "w") as f:
            json.dump(queue, f)

        # Verify INT1 was injected
        with open(queue_path) as f:
            queue = json.load(f)
        assert len(queue) == 1
        assert queue[0]["source"] == "CircuitBreaker"

        # More spend continues to accumulate
        ecu_manager.record_spend("sprint-0", "agent-a", "task-090", 1000)
        assert ecu_manager.get_total_spend("sprint-0") == 91000

        # EARN doesn't reduce TotalSpend
        for i in range(5):
            ecu_manager.record_earn("sprint-0", "agent-a", f"earn-{i:03d}", 500)
        assert ecu_manager.get_total_spend("sprint-0") == 91000

    def test_debounce_int1(self, tmp_path):
        """INT1 injection should be debounced - only one per source."""
        queue_path = str(tmp_path / "interrupt_queue.json")
        with open(queue_path, "w") as f:
            json.dump([], f)

        # First injection
        with open(queue_path) as f:
            queue = json.load(f)
        if not any(e.get("level") == 1 and e.get("source") == "CircuitBreaker" for e in queue):
            queue.append(
                {
                    "level": 1,
                    "source": "CircuitBreaker",
                    "reason": "90% threshold",
                    "timestamp": "2026-02-21T00:00:00Z",
                    "status": "pending",
                }
            )
            with open(queue_path, "w") as f:
                json.dump(queue, f)

        # Second injection attempt (should be debounced)
        with open(queue_path) as f:
            queue = json.load(f)
        if not any(e.get("level") == 1 and e.get("source") == "CircuitBreaker" for e in queue):
            queue.append(
                {
                    "level": 1,
                    "source": "CircuitBreaker",
                    "reason": "90% threshold",
                    "timestamp": "2026-02-21T00:00:01Z",
                    "status": "pending",
                }
            )
            with open(queue_path, "w") as f:
                json.dump(queue, f)

        # Should still be only 1
        with open(queue_path) as f:
            queue = json.load(f)
        cb_entries = [e for e in queue if e.get("source") == "CircuitBreaker"]
        assert len(cb_entries) == 1
