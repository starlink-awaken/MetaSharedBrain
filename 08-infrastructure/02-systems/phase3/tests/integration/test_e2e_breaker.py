"""E2E QA Scenario: Circuit Breaker fires at 90% TotalSpend threshold.

Scenario:
1. Push TotalSpend to 95% of SprintCap (95000 milli-ECU out of 100000)
2. Verify TotalSpend/SprintCap >= 0.90
3. Simulate circuit breaker INT1 injection
4. Attempt to route a non-critical task → should be blocked
5. Verify EARN transactions do NOT reduce TotalSpend
6. Verify INT1 debouncing (only one INT1 per source)
"""

import json
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "..", "memory"))
from event_log import EventLogManager

SPRINT_CAP_MILLI_ECU = 100000


@pytest.fixture
def ecu_manager(tmp_path):
    """Create isolated EventLogManager with temp DB."""
    db_path = str(tmp_path / "test_e2e.db")
    return EventLogManager(db_path=db_path)


@pytest.fixture
def interrupt_queue(tmp_path):
    """Create empty interrupt queue file."""
    queue_path = str(tmp_path / "interrupt_queue.json")
    with open(queue_path, "w") as f:
        json.dump([], f)
    return queue_path


def inject_int1_if_needed(queue_path: str, reason: str) -> bool:
    """Inject INT1 with debouncing. Returns True if injected, False if debounced."""
    with open(queue_path) as f:
        queue = json.load(f)
    if any(
        e.get("level") == 1 and e.get("source") == "CircuitBreaker" and e.get("status") == "pending"
        for e in queue
    ):
        return False  # Debounced
    queue.append(
        {
            "level": 1,
            "source": "CircuitBreaker",
            "reason": reason,
            "timestamp": "2026-02-21T00:00:00Z",
            "status": "pending",
        }
    )
    with open(queue_path, "w") as f:
        json.dump(queue, f)
    return True


def check_circuit_breaker(total_spend: int, sprint_cap: int) -> bool:
    """Check if circuit breaker should fire. Returns True if >= 90%."""
    return total_spend / sprint_cap >= 0.90


def simulate_route_decision(queue_path: str) -> str:
    """Simulate routing decision: BLOCKED if pending INT1 exists, ALLOWED otherwise."""
    with open(queue_path) as f:
        queue = json.load(f)
    if any(
        e.get("level") == 1 and e.get("source") == "CircuitBreaker" and e.get("status") == "pending"
        for e in queue
    ):
        return "BLOCKED"
    return "ALLOWED"


class TestE2EBreakerScenario:
    """Full E2E scenario: spend to 95%, trigger breaker, verify blocking."""

    def test_scenario_push_spend_to_95_percent(self, ecu_manager, interrupt_queue):
        """Push TotalSpend to 95% of SprintCap and verify threshold detection."""
        # Record 95 SPEND transactions (each 1000 milli-ECU = 1 ECU)
        for i in range(95):
            ecu_manager.record_spend("sprint-0", "agent-a", f"task-{i:03d}", 1000)

        total = ecu_manager.get_total_spend("sprint-0")
        assert total == 95000
        ratio = total / SPRINT_CAP_MILLI_ECU
        assert ratio == 0.95
        assert ratio >= 0.90  # Circuit breaker threshold

    def test_scenario_circuit_breaker_fires(self, ecu_manager, interrupt_queue):
        """Circuit breaker fires at 90%+ spend."""
        for i in range(95):
            ecu_manager.record_spend("sprint-0", "agent-a", f"task-{i:03d}", 1000)

        total = ecu_manager.get_total_spend("sprint-0")
        should_fire = check_circuit_breaker(total, SPRINT_CAP_MILLI_ECU)
        assert should_fire is True

        # Inject INT1
        injected = inject_int1_if_needed(
            interrupt_queue, f"TotalSpend/SprintCap = {total}/{SPRINT_CAP_MILLI_ECU} >= 0.90"
        )
        assert injected is True

        # Verify INT1 in queue
        with open(interrupt_queue) as f:
            queue = json.load(f)
        assert len(queue) == 1
        assert queue[0]["source"] == "CircuitBreaker"
        assert queue[0]["level"] == 1
        assert queue[0]["status"] == "pending"

    def test_scenario_route_blocked_after_breaker(self, ecu_manager, interrupt_queue):
        """Non-critical task routing is BLOCKED after circuit breaker fires."""
        # Push to 95%
        for i in range(95):
            ecu_manager.record_spend("sprint-0", "agent-a", f"task-{i:03d}", 1000)

        # Fire breaker
        inject_int1_if_needed(interrupt_queue, "95% threshold reached")

        # Attempt to route → BLOCKED
        decision = simulate_route_decision(interrupt_queue)
        assert decision == "BLOCKED"

    def test_scenario_earn_does_not_reduce_total_spend(self, ecu_manager):
        """EARN transactions do not reduce TotalSpend (spend-only accounting)."""
        # Spend 95 ECU
        for i in range(95):
            ecu_manager.record_spend("sprint-0", "agent-a", f"task-{i:03d}", 1000)

        spend_before_earn = ecu_manager.get_total_spend("sprint-0")
        assert spend_before_earn == 95000

        # Earn 20 ECU (should NOT reduce TotalSpend)
        for i in range(40):
            ecu_manager.record_earn("sprint-0", "agent-a", f"earn-{i:03d}", 500)

        spend_after_earn = ecu_manager.get_total_spend("sprint-0")
        assert spend_after_earn == 95000  # Unchanged!
        assert spend_after_earn == spend_before_earn

    def test_scenario_int1_debouncing(self, interrupt_queue):
        """Only one INT1 per source is injected (debouncing)."""
        # First injection
        result1 = inject_int1_if_needed(interrupt_queue, "First trigger")
        assert result1 is True

        # Second injection attempt
        result2 = inject_int1_if_needed(interrupt_queue, "Second trigger")
        assert result2 is False  # Debounced!

        # Third injection attempt
        result3 = inject_int1_if_needed(interrupt_queue, "Third trigger")
        assert result3 is False  # Still debounced!

        # Verify only 1 INT1 exists
        with open(interrupt_queue) as f:
            queue = json.load(f)
        cb_entries = [e for e in queue if e.get("source") == "CircuitBreaker"]
        assert len(cb_entries) == 1

    def test_scenario_below_threshold_no_breaker(self, ecu_manager, interrupt_queue):
        """Below 90% threshold, circuit breaker should NOT fire."""
        # Spend 89 ECU (89%)
        for i in range(89):
            ecu_manager.record_spend("sprint-0", "agent-a", f"task-{i:03d}", 1000)

        total = ecu_manager.get_total_spend("sprint-0")
        should_fire = check_circuit_breaker(total, SPRINT_CAP_MILLI_ECU)
        assert should_fire is False

        # Route should be ALLOWED
        decision = simulate_route_decision(interrupt_queue)
        assert decision == "ALLOWED"

    def test_scenario_full_lifecycle(self, ecu_manager, interrupt_queue):
        """Complete lifecycle: spend → trigger → block → earn (no help) → still blocked."""
        # Phase 1: Spend to 90%
        for i in range(90):
            ecu_manager.record_spend("sprint-0", "agent-a", f"task-{i:03d}", 1000)
        total = ecu_manager.get_total_spend("sprint-0")
        assert total == 90000
        assert check_circuit_breaker(total, SPRINT_CAP_MILLI_ECU) is True

        # Phase 2: Fire breaker
        injected = inject_int1_if_needed(interrupt_queue, "90% threshold")
        assert injected is True

        # Phase 3: Routing blocked
        assert simulate_route_decision(interrupt_queue) == "BLOCKED"

        # Phase 4: Earn 10 ECU (doesn't help)
        for i in range(20):
            ecu_manager.record_earn("sprint-0", "agent-a", f"earn-{i:03d}", 500)
        assert ecu_manager.get_total_spend("sprint-0") == 90000  # Unchanged

        # Phase 5: Still blocked (INT1 still pending)
        assert simulate_route_decision(interrupt_queue) == "BLOCKED"

        # Phase 6: More spend still accumulates
        ecu_manager.record_spend("sprint-0", "agent-a", "task-overflow-001", 5000)
        assert ecu_manager.get_total_spend("sprint-0") == 95000
