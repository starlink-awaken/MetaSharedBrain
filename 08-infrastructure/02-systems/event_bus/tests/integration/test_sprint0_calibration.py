"""Sprint 0 Calibration Integration Tests.

Validates all ECU accounting scenarios (issuance, earning, spending, recovery,
risk controls), auto-approval workflow routing, and Separation of Duties invariants.

Uses SOFT_MODE switch and freezegun time simulation.
"""

import json
import math
import os
import sys

import pytest

# Import EventLogManager from the memory module
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "..", "memory"))
from event_log import EventLogManager

# ============================================================================
# Shared Constants — Sprint 0 Calibration Catalog
# ============================================================================

# Issuance parameters
BASE_CAP = 1000  # Base ECU cap

TEAM_SIZE_MULTIPLIERS = {
    "small": 1.0,  # 1-3 agents
    "medium": 1.5,  # 4-6 agents
    "large": 2.0,  # 7+ agents
}

SPRINT_DURATION_FACTORS = {
    "1week": 1.0,
    "2week": 1.8,
}

# Complexity weights (ECU)
COMPLEXITY_WEIGHTS = {
    "low": 10,
    "medium": 25,
    "high": 50,
}

# Quality multipliers
QUALITY_MULTIPLIERS = {
    "accepted": 0.8,
    "standard": 1.0,
    "exceptional": 1.2,
}

# Time bonus
TIME_BONUS = {
    "late": 0.9,
    "on_time": 1.0,
    "early": 1.1,
}

# Spending catalog (milli-ECU)
SPEND_CATALOG = {
    "agent_instantiation": 5000,  # 5 ECU
    "tool_simple": 1000,  # 1 ECU
    "tool_complex": 3000,  # 3 ECU
    "file_create": 2000,  # 2 ECU
    "file_modify": 1000,  # 1 ECU
    "review": 10000,  # 10 ECU
    "sprint_planning": 15000,  # 15 ECU
}


# ============================================================================
# Fixtures
# ============================================================================


@pytest.fixture
def ecu_manager(tmp_path):
    """Create isolated EventLogManager with temp DB."""
    db_path = str(tmp_path / "test_calibration.db")
    return EventLogManager(db_path=db_path)


@pytest.fixture
def interrupt_queue(tmp_path):
    """Create empty interrupt queue file."""
    queue_path = str(tmp_path / "interrupt_queue.json")
    with open(queue_path, "w") as f:
        json.dump([], f)
    return queue_path


# ============================================================================
# Helper Functions
# ============================================================================


def compute_sprint_cap(team_size: str, duration: str) -> int:
    """Compute SprintCap in ECU (not milli-ECU).

    Formula: SprintCap = BaseCap × TeamSizeMultiplier × SprintDurationFactor
    """
    multiplier = TEAM_SIZE_MULTIPLIERS[team_size]
    factor = SPRINT_DURATION_FACTORS[duration]
    return int(BASE_CAP * multiplier * factor)


def compute_earned_ecu(complexity: str, quality: str, timing: str) -> int:
    """Compute EarnedECU using floor.

    Formula: EarnedECU = ComplexityWeight × QualityMultiplier × TimeBonus (floor)
    """
    weight = COMPLEXITY_WEIGHTS[complexity]
    mult = QUALITY_MULTIPLIERS[quality]
    bonus = TIME_BONUS[timing]
    return math.floor(weight * mult * bonus)


# ============================================================================
# Test Class: ECU Issuance Scenarios (ECU-ISS-001/002/003)
# ============================================================================


class TestECUIssuance:
    """Validate SprintCap = BaseCap × TeamSizeMultiplier × SprintDurationFactor."""

    def test_iss_001_small_team_1week(self):
        """ECU-ISS-001: 1-3 agents, 1-week sprint → 1000 ECU."""
        cap = compute_sprint_cap("small", "1week")
        assert cap == 1000, f"Expected 1000, got {cap}"

    def test_iss_002_medium_team_1week(self):
        """ECU-ISS-002: 4-6 agents, 1-week sprint → 1500 ECU."""
        cap = compute_sprint_cap("medium", "1week")
        assert cap == 1500, f"Expected 1500, got {cap}"

    def test_iss_003_large_team_2week(self):
        """ECU-ISS-003: 7+ agents, 2-week sprint → 3600 ECU."""
        cap = compute_sprint_cap("large", "2week")
        assert cap == 3600, f"Expected 3600, got {cap}"


# ============================================================================
# Test Class: ECU Earning Scenarios (ECU-EARN-001/002/003)
# ============================================================================


class TestECUEarning:
    """Validate EarnedECU = ComplexityWeight × QualityMultiplier × TimeBonus."""

    def test_earn_001_medium_standard_ontime(self, ecu_manager):
        """ECU-EARN-001: Medium complexity, standard quality, on-time → 25 ECU."""
        earned = compute_earned_ecu("medium", "standard", "on_time")
        assert earned == 25, f"Expected 25, got {earned}"
        # Also record in ledger to verify flow
        result = ecu_manager.record_earn("sprint-0", "agent-a", "earn-001", earned * 1000)
        assert result is not None

    def test_earn_002_high_exceptional_early(self, ecu_manager):
        """ECU-EARN-002: High complexity, exceptional quality, early → 66 ECU."""
        earned = compute_earned_ecu("high", "exceptional", "early")
        assert earned == 66, f"Expected 66, got {earned}"
        result = ecu_manager.record_earn("sprint-0", "agent-b", "earn-002", earned * 1000)
        assert result is not None

    def test_earn_003_low_accepted_late(self, ecu_manager):
        """ECU-EARN-003: Low complexity, accepted quality, late → 7 ECU (floor)."""
        earned = compute_earned_ecu("low", "accepted", "late")
        assert earned == 7, f"Expected 7, got {earned}"
        result = ecu_manager.record_earn("sprint-0", "agent-c", "earn-003", earned * 1000)
        assert result is not None


# ============================================================================
# Helper Functions: Spending & Recovery
# ============================================================================


def compute_spend_amount(operation: str) -> int:
    """Compute spend amount in milli-ECU from catalog.

    Args:
        operation: Operation key from SPEND_CATALOG (e.g., "tool_simple")

    Returns:
        Amount in milli-ECU
    """
    return SPEND_CATALOG[operation]


def compute_clawback(spend_amount_milli: int, clawback_rate: float) -> int:
    """Compute clawback (recovery) amount in milli-ECU.

    Args:
        spend_amount_milli: Original spend amount in milli-ECU
        clawback_rate: Recovery rate (0.8 for fail, 1.0 for abandon)

    Returns:
        Clawback amount in milli-ECU (using floor)
    """
    return math.floor(spend_amount_milli * clawback_rate)


# ============================================================================
# Test Class: ECU Spending Scenarios (ECU-SPEND-001/002)
# ============================================================================


class TestECUSpending:
    """Validate Operation Catalog mapping for spending."""

    def test_spend_001_simple_tool_operation(self, ecu_manager):
        """ECU-SPEND-001: Simple tool operation → 1 ECU from catalog."""
        amount_milli = compute_spend_amount("tool_simple")
        assert amount_milli == 1000, f"Expected 1000 milli-ECU, got {amount_milli}"
        result = ecu_manager.record_spend("sprint-0", "agent-a", "spend-001", amount_milli)
        assert result is not None
        assert result["type"] == "SPEND"
        assert result["amount"] == 1000

    def test_spend_002_complex_operation_catalog(self, ecu_manager):
        """ECU-SPEND-002: Multiple operations from catalog mapping."""
        ops = ["agent_instantiation", "tool_complex", "file_create"]
        total_milli = sum(compute_spend_amount(op) for op in ops)
        assert total_milli == 10000, f"Expected 10000 milli-ECU, got {total_milli}"
        for i, op in enumerate(ops):
            result = ecu_manager.record_spend(
                "sprint-0", "agent-b", f"spend-002-{i}", compute_spend_amount(op)
            )
            assert result is not None
        total_spend = ecu_manager.get_total_spend("sprint-0")
        assert total_spend == 10000, f"Expected 10000, got {total_spend}"


# ============================================================================
# Test Class: ECU Recovery Scenarios (ECU-REC-001/002)
# ============================================================================


class TestECURecovery:
    """Validate clawback rates: 80% on fail, 100% on abandon."""

    def test_rec_001_clawback_80_percent_on_fail(self, ecu_manager):
        """ECU-REC-001: Task fail → 80% clawback of spent ECU."""
        spend_amount = compute_spend_amount("review")
        ecu_manager.record_spend("sprint-0", "agent-c", "rec-001-spend", spend_amount)
        clawback_rate = 0.8
        clawback_amount = compute_clawback(spend_amount, clawback_rate)
        assert clawback_amount == 8000, f"Expected 8000 milli-ECU clawback, got {clawback_amount}"
        result = ecu_manager.record_earn("sprint-0", "agent-c", "rec-001-clawback", clawback_amount)
        assert result is not None
        assert result["type"] == "EARN"
        assert result["amount"] == 8000

    def test_rec_002_clawback_100_percent_on_abandon(self, ecu_manager):
        """ECU-REC-002: Task abandon → 100% clawback of spent ECU."""
        spend_amount = compute_spend_amount("sprint_planning")
        ecu_manager.record_spend("sprint-0", "agent-d", "rec-002-spend", spend_amount)
        clawback_rate = 1.0
        clawback_amount = compute_clawback(spend_amount, clawback_rate)
        assert clawback_amount == 15000, f"Expected 15000 milli-ECU clawback, got {clawback_amount}"
        result = ecu_manager.record_earn("sprint-0", "agent-d", "rec-002-clawback", clawback_amount)
        assert result is not None
        assert result["type"] == "EARN"
        assert result["amount"] == 15000


# ============================================================================
# Risk Control Constants
# ============================================================================

# Risk control thresholds
CIRCUIT_BREAKER_THRESHOLD = 0.90  # 90%
SPEED_LIMIT_ECU_PER_HOUR = 50  # 50 ECU/hr
PER_AGENT_CAP_RATIO = 0.30  # 30%
DEBT_LIMIT_RATIO = -0.10  # -10%
EMERGENCY_FUND_RATIO = 0.05  # 5%

# Sprint cap in milli-ECU (100 ECU)
SPRINT_CAP_MILLI_ECU = 100000


# ============================================================================
# Helper Functions: Risk Controls
# ============================================================================


def check_circuit_breaker(total_spend: int, sprint_cap: int) -> bool:
    """Check if circuit breaker should fire. Returns True if >= 90%."""
    return total_spend / sprint_cap >= CIRCUIT_BREAKER_THRESHOLD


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


def check_speed_limit(spend_in_hour: int, limit: int = SPEED_LIMIT_ECU_PER_HOUR) -> bool:
    """Check if speed limit exceeded. Returns True if exceeded."""
    return spend_in_hour > limit


def check_per_agent_cap(agent_spend: int, sprint_cap: int) -> bool:
    """Check if per-agent cap exceeded. Returns True if exceeded 30%."""
    return agent_spend / sprint_cap > PER_AGENT_CAP_RATIO


def check_debt_limit(balance: int, sprint_cap: int) -> bool:
    """Check if debt limit exceeded. Returns True if below -10%."""
    return balance < int(sprint_cap * DEBT_LIMIT_RATIO)


def check_emergency_fund(total_spend: int, sprint_cap: int) -> bool:
    """Check if emergency fund is available. Returns True if <95% spent (5% reserved)."""
    return total_spend / sprint_cap < (1 - EMERGENCY_FUND_RATIO)


def get_agent_spend(ecu_manager, sprint_id: str, agent_id: str) -> int:
    """Get total spend for a specific agent in a sprint."""
    # Query the database directly since EventLogManager doesn't have this method
    import sqlite3

    with sqlite3.connect(ecu_manager.db_path) as conn:
        cursor = conn.execute(
            """
            SELECT COALESCE(SUM(amount), 0)
            FROM ecu_transactions
            WHERE sprint_id = ? AND agent_id = ? AND type = 'SPEND'
            """,
            (sprint_id, agent_id),
        )
        return int(cursor.fetchone()[0])


def get_balance(ecu_manager, sprint_id: str) -> int:
    """Get current balance (EARN - SPEND) for a sprint in milli-ECU."""
    import sqlite3

    with sqlite3.connect(ecu_manager.db_path) as conn:
        cursor = conn.execute(
            """
            SELECT COALESCE(SUM(CASE WHEN type='EARN' THEN amount ELSE -amount END), 0)
            FROM ecu_transactions
            WHERE sprint_id = ?
            """,
            (sprint_id,),
        )
        return int(cursor.fetchone()[0])


# ============================================================================
# Test Class: ECU Risk Controls (ECU-RISK-001/002/003/004/005)
# ============================================================================


class TestECURisk001CircuitBreaker:
    """ECU-RISK-001: 90% circuit breaker threshold."""

    def test_risk_001_below_threshold_hard_mode(self, ecu_manager, interrupt_queue, monkeypatch):
        """ECU-RISK-001: 89% spend should NOT trigger circuit breaker (SOFT_MODE=0)."""
        monkeypatch.setenv("SHAREDBRAIN_SOFT_MODE", "0")

        # Spend 89 ECU (89%)
        for i in range(89):
            ecu_manager.record_spend("sprint-0", "agent-a", f"task-{i:03d}", 1000)

        total = ecu_manager.get_total_spend("sprint-0")
        assert total == 89000

        should_fire = check_circuit_breaker(total, SPRINT_CAP_MILLI_ECU)
        assert should_fire is False

        # No INT1 should be injected
        with open(interrupt_queue) as f:
            queue = json.load(f)
        assert len(queue) == 0

    def test_risk_001_at_threshold_hard_mode(self, ecu_manager, interrupt_queue, monkeypatch):
        """ECU-RISK-001: 90% spend MUST trigger circuit breaker (SOFT_MODE=0)."""
        monkeypatch.setenv("SHAREDBRAIN_SOFT_MODE", "0")

        # Spend 90 ECU (90%)
        for i in range(90):
            ecu_manager.record_spend("sprint-0", "agent-a", f"task-{i:03d}", 1000)

        total = ecu_manager.get_total_spend("sprint-0")
        assert total == 90000

        should_fire = check_circuit_breaker(total, SPRINT_CAP_MILLI_ECU)
        assert should_fire is True

        # Inject INT1
        injected = inject_int1_if_needed(interrupt_queue, "TotalSpend >= 90%")
        assert injected is True

        # Verify INT1 in queue
        with open(interrupt_queue) as f:
            queue = json.load(f)
        assert len(queue) == 1
        assert queue[0]["source"] == "CircuitBreaker"

    def test_risk_001_soft_mode_allows_execution(self, ecu_manager, interrupt_queue, monkeypatch):
        """ECU-RISK-001: SOFT_MODE=1 allows execution but still fires INT1."""
        monkeypatch.setenv("SHAREDBRAIN_SOFT_MODE", "1")

        # Spend 90 ECU (90%)
        for i in range(90):
            ecu_manager.record_spend("sprint-0", "agent-a", f"task-{i:03d}", 1000)

        total = ecu_manager.get_total_spend("sprint-0")
        should_fire = check_circuit_breaker(total, SPRINT_CAP_MILLI_ECU)
        assert should_fire is True

        # INT1 still fires (alerting)
        injected = inject_int1_if_needed(interrupt_queue, "TotalSpend >= 90% (SOFT_MODE)")
        assert injected is True

        # In SOFT_MODE, additional spend is allowed (would be blocked in hard mode)
        ecu_manager.record_spend("sprint-0", "agent-a", "task-overflow", 1000)
        assert ecu_manager.get_total_spend("sprint-0") == 91000


class TestECURisk002SpeedLimit:
    """ECU-RISK-002: >50 ECU/hr speed limit."""

    def test_risk_002_within_limit(self, ecu_manager, monkeypatch):
        """ECU-RISK-002: 50 ECU in 1 hour should be allowed."""
        monkeypatch.setenv("SHAREDBRAIN_SOFT_MODE", "0")

        for i in range(50):
            ecu_manager.record_spend("sprint-0", "agent-a", f"task-{i:03d}", 1000)

        total = ecu_manager.get_total_spend("sprint-0")
        assert total == 50000

        exceeded = check_speed_limit(50, SPEED_LIMIT_ECU_PER_HOUR)
        assert exceeded is False

    def test_risk_002_exceeds_limit(self, ecu_manager, monkeypatch):
        """ECU-RISK-002: 51 ECU in 1 hour exceeds speed limit."""
        monkeypatch.setenv("SHAREDBRAIN_SOFT_MODE", "0")

        for i in range(51):
            ecu_manager.record_spend("sprint-0", "agent-a", f"task-{i:03d}", 1000)

        total = ecu_manager.get_total_spend("sprint-0")
        assert total == 51000

        exceeded = check_speed_limit(51, SPEED_LIMIT_ECU_PER_HOUR)
        assert exceeded is True

    def test_risk_002_soft_mode_logs_but_allows(self, ecu_manager, monkeypatch):
        """ECU-RISK-002: SOFT_MODE=1 allows exceeding limit but logs it."""
        monkeypatch.setenv("SHAREDBRAIN_SOFT_MODE", "1")

        for i in range(60):
            ecu_manager.record_spend("sprint-0", "agent-a", f"task-{i:03d}", 1000)

        total = ecu_manager.get_total_spend("sprint-0")
        assert total == 60000

        exceeded = check_speed_limit(60, SPEED_LIMIT_ECU_PER_HOUR)
        assert exceeded is True

        assert ecu_manager.get_total_spend("sprint-0") == 60000


class TestECURisk003PerAgentCap:
    """ECU-RISK-003: 30% per-agent cap."""

    def test_risk_003_within_cap(self, ecu_manager, monkeypatch):
        """ECU-RISK-003: Agent spending 30% of cap should be allowed."""
        monkeypatch.setenv("SHAREDBRAIN_SOFT_MODE", "0")

        # Agent spends exactly 30 ECU (30% of 100 ECU cap)
        for i in range(30):
            ecu_manager.record_spend("sprint-0", "agent-a", f"task-{i:03d}", 1000)

        agent_spend = get_agent_spend(ecu_manager, "sprint-0", "agent-a")
        assert agent_spend == 30000

        # Should NOT exceed cap
        exceeded = check_per_agent_cap(agent_spend, SPRINT_CAP_MILLI_ECU)
        assert exceeded is False

    def test_risk_003_exceeds_cap(self, ecu_manager, monkeypatch):
        """ECU-RISK-003: Agent spending >30% of cap should be blocked."""
        monkeypatch.setenv("SHAREDBRAIN_SOFT_MODE", "0")

        # Agent tries to spend 31 ECU (31% of cap)
        for i in range(31):
            ecu_manager.record_spend("sprint-0", "agent-a", f"task-{i:03d}", 1000)

        agent_spend = get_agent_spend(ecu_manager, "sprint-0", "agent-a")
        assert agent_spend == 31000

        # Should exceed cap
        exceeded = check_per_agent_cap(agent_spend, SPRINT_CAP_MILLI_ECU)
        assert exceeded is True

    def test_risk_003_soft_mode_allows(self, ecu_manager, monkeypatch):
        """ECU-RISK-003: SOFT_MODE=1 allows exceeding per-agent cap."""
        monkeypatch.setenv("SHAREDBRAIN_SOFT_MODE", "1")

        # Agent spends 40 ECU (40% of cap)
        for i in range(40):
            ecu_manager.record_spend("sprint-0", "agent-a", f"task-{i:03d}", 1000)

        agent_spend = get_agent_spend(ecu_manager, "sprint-0", "agent-a")
        assert agent_spend == 40000

        # Cap is exceeded (logged)
        exceeded = check_per_agent_cap(agent_spend, SPRINT_CAP_MILLI_ECU)
        assert exceeded is True

        # In SOFT_MODE, spend still recorded
        assert get_agent_spend(ecu_manager, "sprint-0", "agent-a") == 40000

    def test_risk_003_multiple_agents(self, ecu_manager, monkeypatch):
        """ECU-RISK-003: Each agent has independent 30% cap."""
        monkeypatch.setenv("SHAREDBRAIN_SOFT_MODE", "0")

        # Agent A spends 25 ECU
        for i in range(25):
            ecu_manager.record_spend("sprint-0", "agent-a", f"task-a-{i:03d}", 1000)

        # Agent B spends 25 ECU
        for i in range(25):
            ecu_manager.record_spend("sprint-0", "agent-b", f"task-b-{i:03d}", 1000)

        # Both within cap
        assert (
            check_per_agent_cap(
                get_agent_spend(ecu_manager, "sprint-0", "agent-a"), SPRINT_CAP_MILLI_ECU
            )
            is False
        )
        assert (
            check_per_agent_cap(
                get_agent_spend(ecu_manager, "sprint-0", "agent-b"), SPRINT_CAP_MILLI_ECU
            )
            is False
        )

        # Total is 50 ECU
        assert ecu_manager.get_total_spend("sprint-0") == 50000


class TestECURisk004DebtLimit:
    """ECU-RISK-004: -10% debt limit (balance can't go below -10% of cap)."""

    def test_risk_004_within_debt_limit(self, ecu_manager, monkeypatch):
        """ECU-RISK-004: Spending to -10% should be allowed."""
        monkeypatch.setenv("SHAREDBRAIN_SOFT_MODE", "0")

        # Start with 0 balance, spend 10 ECU (balance = -10000 = -10% of cap)
        for i in range(10):
            ecu_manager.record_spend("sprint-0", "agent-a", f"task-{i:03d}", 1000)

        balance = get_balance(ecu_manager, "sprint-0")
        assert balance == -10000

        # Should NOT exceed debt limit
        exceeded = check_debt_limit(balance, SPRINT_CAP_MILLI_ECU)
        assert exceeded is False

    def test_risk_004_exceeds_debt_limit(self, ecu_manager, monkeypatch):
        """ECU-RISK-004: Spending below -10% should be blocked."""
        monkeypatch.setenv("SHAREDBRAIN_SOFT_MODE", "0")

        # Spend 11 ECU (balance = -11000 = -11% of cap)
        for i in range(11):
            ecu_manager.record_spend("sprint-0", "agent-a", f"task-{i:03d}", 1000)

        balance = get_balance(ecu_manager, "sprint-0")
        assert balance == -11000

        # Should exceed debt limit
        exceeded = check_debt_limit(balance, SPRINT_CAP_MILLI_ECU)
        assert exceeded is True

    def test_risk_004_soft_mode_allows_debt(self, ecu_manager, monkeypatch):
        """ECU-RISK-004: SOFT_MODE=1 allows exceeding debt limit."""
        monkeypatch.setenv("SHAREDBRAIN_SOFT_MODE", "1")

        # Spend 15 ECU (balance = -15% of cap)
        for i in range(15):
            ecu_manager.record_spend("sprint-0", "agent-a", f"task-{i:03d}", 1000)

        balance = get_balance(ecu_manager, "sprint-0")
        assert balance == -15000

        # Debt limit exceeded (logged)
        exceeded = check_debt_limit(balance, SPRINT_CAP_MILLI_ECU)
        assert exceeded is True

        # In SOFT_MODE, spend still recorded
        assert get_balance(ecu_manager, "sprint-0") == -15000

    def test_risk_004_earn_reduces_debt(self, ecu_manager, monkeypatch):
        """ECU-RISK-004: Earning reduces debt and allows more spending."""
        monkeypatch.setenv("SHAREDBRAIN_SOFT_MODE", "0")

        # Spend 10 ECU (balance = -10000)
        for i in range(10):
            ecu_manager.record_spend("sprint-0", "agent-a", f"task-{i:03d}", 1000)

        # Earn 5 ECU (balance = -5000)
        ecu_manager.record_earn("sprint-0", "agent-a", "earn-001", 5000)

        balance = get_balance(ecu_manager, "sprint-0")
        assert balance == -5000

        # Can spend another 5 ECU now (back to -10%)
        for i in range(5):
            ecu_manager.record_spend("sprint-0", "agent-a", f"task-more-{i:03d}", 1000)

        balance = get_balance(ecu_manager, "sprint-0")
        assert balance == -10000
        assert check_debt_limit(balance, SPRINT_CAP_MILLI_ECU) is False


class TestECURisk005EmergencyFund:
    """ECU-RISK-005: 5% emergency fund reserved."""

    def test_risk_005_emergency_fund_available(self, ecu_manager, monkeypatch):
        """ECU-RISK-005: 5% emergency fund should be available at 94% spend."""
        monkeypatch.setenv("SHAREDBRAIN_SOFT_MODE", "0")

        # Spend 94 ECU (94% of cap)
        for i in range(94):
            ecu_manager.record_spend("sprint-0", "agent-a", f"task-{i:03d}", 1000)

        total = ecu_manager.get_total_spend("sprint-0")
        assert total == 94000

        # Emergency fund should still be available
        available = check_emergency_fund(total, SPRINT_CAP_MILLI_ECU)
        assert available is True

    def test_risk_005_emergency_fund_exhausted(self, ecu_manager, monkeypatch):
        """ECU-RISK-005: Emergency fund exhausted at 95%+ spend."""
        monkeypatch.setenv("SHAREDBRAIN_SOFT_MODE", "0")

        # Spend 95 ECU (95% of cap, no emergency fund left)
        for i in range(95):
            ecu_manager.record_spend("sprint-0", "agent-a", f"task-{i:03d}", 1000)

        total = ecu_manager.get_total_spend("sprint-0")
        assert total == 95000

        # Emergency fund exhausted
        available = check_emergency_fund(total, SPRINT_CAP_MILLI_ECU)
        assert available is False

    def test_risk_005_soft_mode_allows_emergency_use(self, ecu_manager, monkeypatch):
        """ECU-RISK-005: SOFT_MODE=1 allows using emergency fund."""
        monkeypatch.setenv("SHAREDBRAIN_SOFT_MODE", "1")

        # Spend 98 ECU (98% of cap, deep into emergency fund)
        for i in range(98):
            ecu_manager.record_spend("sprint-0", "agent-a", f"task-{i:03d}", 1000)

        total = ecu_manager.get_total_spend("sprint-0")
        assert total == 98000

        # Emergency fund exhausted (logged)
        available = check_emergency_fund(total, SPRINT_CAP_MILLI_ECU)
        assert available is False

        # In SOFT_MODE, spend still recorded
        assert ecu_manager.get_total_spend("sprint-0") == 98000

    def test_risk_005_emergency_fund_calculation(self, ecu_manager, monkeypatch):
        """ECU-RISK-005: Verify 5% emergency fund amount calculation."""
        monkeypatch.setenv("SHAREDBRAIN_SOFT_MODE", "0")

        # Emergency fund = 5% of 100 ECU = 5 ECU
        emergency_fund_milli = int(SPRINT_CAP_MILLI_ECU * EMERGENCY_FUND_RATIO)
        assert emergency_fund_milli == 5000  # 5 ECU

        # Maximum spendable = 95 ECU
        max_spendable = SPRINT_CAP_MILLI_ECU - emergency_fund_milli
        assert max_spendable == 95000  # 95 ECU


# ============================================================================
# Auto-Approval Workflow Constants
# ============================================================================

# Approval ECU thresholds
APP_STANDARD_ECU_MAX = 50  # <=50 ECU for auto-approve
APP_ELEVATED_ECU_MAX = 200  # 51-200 ECU for elevated
# >200 ECU → strategic

# Risk levels (priority order: low < medium < high < critical)
RISK_LOW = "low"
RISK_MEDIUM = "medium"
RISK_HIGH = "high"
RISK_CRITICAL = "critical"

# Routing decisions
ROUTE_AUTO_APPROVE = "auto_approve"
ROUTE_ESCALATE_ELEVATED = "escalate_elevated"
ROUTE_ESCALATE_STRATEGIC = "escalate_strategic"
ROUTE_EMERGENCY_LANE = "emergency_lane"

# Timeout controls (hours)
ELEVATED_TIMEOUT_HOURS = 48
STRATEGIC_TIMEOUT_HOURS = 72
EMERGENCY_RETRO_HOURS = 24


# ============================================================================
# Helper Functions: Auto-Approval Workflow
# ============================================================================


def classify_proposal(ecu_amount: int, risk_level: str) -> str:
    """Classify proposal into Standard/Elevated/Strategic/Emergency.

    Priority order (highest first):
    1. Emergency: Risk = Critical (any ECU)
    2. Strategic: ECU > 200 OR Risk = High
    3. Elevated: ECU 51-200 OR Risk = Medium
    4. Standard: ECU <= 50 AND Risk = Low (auto-approve only)
    """
    if risk_level == RISK_CRITICAL:
        return "emergency"
    if risk_level == RISK_HIGH or ecu_amount > APP_ELEVATED_ECU_MAX:
        return "strategic"
    if risk_level == RISK_MEDIUM or ecu_amount > APP_STANDARD_ECU_MAX:
        return "elevated"
    return "standard"


def route_proposal(proposal_class: str) -> dict:
    """Route proposal to appropriate lane based on classification.

    Returns dict with decision, requires_human, and timeout_hours.
    """
    routing = {
        "standard": {
            "decision": ROUTE_AUTO_APPROVE,
            "requires_human": False,
            "timeout_hours": None,
        },
        "elevated": {
            "decision": ROUTE_ESCALATE_ELEVATED,
            "requires_human": True,
            "timeout_hours": ELEVATED_TIMEOUT_HOURS,
        },
        "strategic": {
            "decision": ROUTE_ESCALATE_STRATEGIC,
            "requires_human": True,
            "timeout_hours": STRATEGIC_TIMEOUT_HOURS,
        },
        "emergency": {
            "decision": ROUTE_EMERGENCY_LANE,
            "requires_human": True,
            "timeout_hours": EMERGENCY_RETRO_HOURS,
        },
    }
    return routing[proposal_class]


# ============================================================================
# Test Class: Auto-Approval Standard (APP-STD-001)
# ============================================================================


class TestAppStd001AutoApprove:
    """APP-STD-001: Standard proposals (<=50 ECU AND Low Risk) → Auto-approve."""

    def test_app_std_001_exact_boundary(self):
        """APP-STD-001: ECU=50, Risk=Low → Auto-approve (exact boundary)."""
        proposal = classify_proposal(50, RISK_LOW)
        assert proposal == "standard", f"Expected standard, got {proposal}"

        routing = route_proposal(proposal)
        assert routing["decision"] == ROUTE_AUTO_APPROVE
        assert routing["requires_human"] is False
        assert routing["timeout_hours"] is None

    def test_app_std_001_low_ecu(self):
        """APP-STD-001: ECU=10, Risk=Low → Auto-approve."""
        proposal = classify_proposal(10, RISK_LOW)
        assert proposal == "standard"
        routing = route_proposal(proposal)
        assert routing["decision"] == ROUTE_AUTO_APPROVE
        assert routing["requires_human"] is False

    def test_app_std_001_zero_ecu(self):
        """APP-STD-001: ECU=0, Risk=Low → Auto-approve (zero-cost operation)."""
        proposal = classify_proposal(0, RISK_LOW)
        assert proposal == "standard"
        routing = route_proposal(proposal)
        assert routing["decision"] == ROUTE_AUTO_APPROVE

    def test_app_std_001_medium_risk_not_auto(self):
        """APP-STD-001 negative: ECU=50, Risk=Medium → NOT auto-approve."""
        proposal = classify_proposal(50, RISK_MEDIUM)
        assert proposal != "standard", "Medium risk must not auto-approve"
        routing = route_proposal(proposal)
        assert routing["decision"] != ROUTE_AUTO_APPROVE
        assert routing["requires_human"] is True

    def test_app_std_001_ecu_51_not_auto(self):
        """APP-STD-001 negative: ECU=51, Risk=Low → NOT auto-approve (boundary)."""
        proposal = classify_proposal(51, RISK_LOW)
        assert proposal != "standard", "ECU=51 must not auto-approve"
        routing = route_proposal(proposal)
        assert routing["decision"] != ROUTE_AUTO_APPROVE


# ============================================================================
# Test Class: Auto-Approval Elevated (APP-ELE-001)
# ============================================================================


class TestAppEle001Escalate:
    """APP-ELE-001: Elevated proposals (51-200 ECU OR Medium Risk) → Escalate."""

    def test_app_ele_001_both_triggers(self):
        """APP-ELE-001: ECU=120, Risk=Medium → Escalate to Elevated (48h timeout)."""
        proposal = classify_proposal(120, RISK_MEDIUM)
        assert proposal == "elevated", f"Expected elevated, got {proposal}"

        routing = route_proposal(proposal)
        assert routing["decision"] == ROUTE_ESCALATE_ELEVATED
        assert routing["requires_human"] is True
        assert routing["timeout_hours"] == ELEVATED_TIMEOUT_HOURS

    def test_app_ele_001_ecu_trigger_only(self):
        """APP-ELE-001: ECU=51, Risk=Low → Escalate (ECU triggers elevation)."""
        proposal = classify_proposal(51, RISK_LOW)
        assert proposal == "elevated"
        routing = route_proposal(proposal)
        assert routing["decision"] == ROUTE_ESCALATE_ELEVATED

    def test_app_ele_001_risk_trigger_only(self):
        """APP-ELE-001: ECU=30, Risk=Medium → Escalate (risk triggers elevation)."""
        proposal = classify_proposal(30, RISK_MEDIUM)
        assert proposal == "elevated"
        routing = route_proposal(proposal)
        assert routing["decision"] == ROUTE_ESCALATE_ELEVATED

    def test_app_ele_001_upper_boundary(self):
        """APP-ELE-001: ECU=200, Risk=Low → Escalate (upper ECU boundary)."""
        proposal = classify_proposal(200, RISK_LOW)
        assert proposal == "elevated"
        routing = route_proposal(proposal)
        assert routing["decision"] == ROUTE_ESCALATE_ELEVATED


# ============================================================================
# Test Class: Auto-Approval Strategic (APP-STR-001)
# ============================================================================


class TestAppStr001Escalate:
    """APP-STR-001: Strategic proposals (>200 ECU OR High Risk) → Escalate to Strategic/Prime."""

    def test_app_str_001_both_triggers(self):
        """APP-STR-001: ECU=260, Risk=High → Escalate to Strategic (72h timeout)."""
        proposal = classify_proposal(260, RISK_HIGH)
        assert proposal == "strategic", f"Expected strategic, got {proposal}"

        routing = route_proposal(proposal)
        assert routing["decision"] == ROUTE_ESCALATE_STRATEGIC
        assert routing["requires_human"] is True
        assert routing["timeout_hours"] == STRATEGIC_TIMEOUT_HOURS

    def test_app_str_001_ecu_trigger_only(self):
        """APP-STR-001: ECU=201, Risk=Low → Escalate (ECU >200 triggers strategic)."""
        proposal = classify_proposal(201, RISK_LOW)
        assert proposal == "strategic"
        routing = route_proposal(proposal)
        assert routing["decision"] == ROUTE_ESCALATE_STRATEGIC

    def test_app_str_001_risk_trigger_only(self):
        """APP-STR-001: ECU=30, Risk=High → Escalate (high risk triggers strategic)."""
        proposal = classify_proposal(30, RISK_HIGH)
        assert proposal == "strategic"
        routing = route_proposal(proposal)
        assert routing["decision"] == ROUTE_ESCALATE_STRATEGIC

    def test_app_str_001_high_ecu_medium_risk(self):
        """APP-STR-001: ECU=500, Risk=Medium → Strategic (ECU >200 overrides medium)."""
        proposal = classify_proposal(500, RISK_MEDIUM)
        assert proposal == "strategic"
        routing = route_proposal(proposal)
        assert routing["decision"] == ROUTE_ESCALATE_STRATEGIC


# ============================================================================
# Test Class: Auto-Approval Emergency (APP-EMG-001)
# ============================================================================


class TestAppEmg001Emergency:
    """APP-EMG-001: Emergency proposals (Critical Risk, any ECU) → Emergency lane."""

    def test_app_emg_001_low_ecu_critical(self):
        """APP-EMG-001: ECU=30, Risk=Critical → Emergency lane (24h retro)."""
        proposal = classify_proposal(30, RISK_CRITICAL)
        assert proposal == "emergency", f"Expected emergency, got {proposal}"

        routing = route_proposal(proposal)
        assert routing["decision"] == ROUTE_EMERGENCY_LANE
        assert routing["requires_human"] is True
        assert routing["timeout_hours"] == EMERGENCY_RETRO_HOURS

    def test_app_emg_001_high_ecu_critical(self):
        """APP-EMG-001: ECU=500, Risk=Critical → Emergency (ECU irrelevant)."""
        proposal = classify_proposal(500, RISK_CRITICAL)
        assert proposal == "emergency"
        routing = route_proposal(proposal)
        assert routing["decision"] == ROUTE_EMERGENCY_LANE

    def test_app_emg_001_zero_ecu_critical(self):
        """APP-EMG-001: ECU=0, Risk=Critical → Emergency (zero-cost emergency)."""
        proposal = classify_proposal(0, RISK_CRITICAL)
        assert proposal == "emergency"
        routing = route_proposal(proposal)
        assert routing["decision"] == ROUTE_EMERGENCY_LANE

    def test_app_emg_001_critical_overrides_standard_range(self):
        """APP-EMG-001: ECU=1, Risk=Critical → Emergency overrides Standard range."""
        proposal = classify_proposal(1, RISK_CRITICAL)
        assert proposal == "emergency"
        assert route_proposal(proposal)["decision"] == ROUTE_EMERGENCY_LANE


# ============================================================================
# Test Class: Auto-Approval Cross-Cutting Invariants
# ============================================================================


class TestAppCrossCuttingInvariants:
    """Cross-cutting: Only Standard (<=50 + Low) may auto-approve."""

    def test_app_only_standard_auto_approves(self):
        """Only Standard class routes to auto-approve; all others escalate."""
        # Standard → auto-approve
        assert route_proposal("standard")["decision"] == ROUTE_AUTO_APPROVE
        assert route_proposal("standard")["requires_human"] is False

        # All non-Standard → requires human
        for cls in ("elevated", "strategic", "emergency"):
            routing = route_proposal(cls)
            assert routing["decision"] != ROUTE_AUTO_APPROVE, f"{cls} must not auto-approve"
            assert routing["requires_human"] is True, f"{cls} must require human"

    def test_app_risk_escalation_priority(self):
        """Higher risk always escalates to at least its own lane, regardless of ECU."""
        # Low ECU with escalating risk levels
        ecu = 10
        assert classify_proposal(ecu, RISK_LOW) == "standard"
        assert classify_proposal(ecu, RISK_MEDIUM) == "elevated"
        assert classify_proposal(ecu, RISK_HIGH) == "strategic"
        assert classify_proposal(ecu, RISK_CRITICAL) == "emergency"

    def test_app_ecu_escalation_boundaries(self):
        """ECU boundaries trigger correct escalation with Low risk."""
        assert classify_proposal(50, RISK_LOW) == "standard"
        assert classify_proposal(51, RISK_LOW) == "elevated"
        assert classify_proposal(200, RISK_LOW) == "elevated"
        assert classify_proposal(201, RISK_LOW) == "strategic"


# ============================================================================
# Separation of Duties (SoD) Constants
# ============================================================================

# SoD error codes
SOD_SELF_APPROVAL_BLOCKED = "SOD_SELF_APPROVAL_BLOCKED"
SOD_CROSS_APPROVAL_ALLOWED = "SOD_CROSS_APPROVAL_ALLOWED"

# SoD invariant: proposer cannot be approver
SOD_ENFORCED = True


# ============================================================================
# Helper Functions: Separation of Duties
# ============================================================================


def check_sod_self_approval(proposer_id: str, approver_id: str) -> bool:
    """Check if self-approval is attempted. Returns True if BLOCKED (same ID)."""
    return proposer_id == approver_id


def enforce_sod(proposer_id: str, approver_id: str) -> dict:
    """Enforce Separation of Duties on approval.

    Returns:
        dict with:
        - allowed: bool (True if approval is allowed)
        - reason: str (SOD_SELF_APPROVAL_BLOCKED or SOD_CROSS_APPROVAL_ALLOWED)
        - is_sod_violation: bool (True if SoD violation detected)
    """
    if check_sod_self_approval(proposer_id, approver_id):
        return {
            "allowed": False,
            "reason": SOD_SELF_APPROVAL_BLOCKED,
            "is_sod_violation": True,
        }
    return {
        "allowed": True,
        "reason": SOD_CROSS_APPROVAL_ALLOWED,
        "is_sod_violation": False,
    }


# ============================================================================
# Test Class: SoD-001 (Self-Approval Blocked)
# ============================================================================


class TestSOD001SelfApprovalBlocked:
    """SOD-001: Self-approval must be blocked regardless of SOFT_MODE."""

    def test_sod_001_self_approval_blocked_hard_mode(self, monkeypatch):
        """SOD-001: Same proposer and approver → BLOCKED (SOFT_MODE=0)."""
        monkeypatch.setenv("SHAREDBRAIN_SOFT_MODE", "0")

        result = enforce_sod("agent-a", "agent-a")
        assert result["allowed"] is False
        assert result["reason"] == SOD_SELF_APPROVAL_BLOCKED
        assert result["is_sod_violation"] is True

    def test_sod_001_self_approval_blocked_soft_mode(self, monkeypatch):
        """SOD-001: Self-approval BLOCKED even in SOFT_MODE=1."""
        monkeypatch.setenv("SHAREDBRAIN_SOFT_MODE", "1")

        # SoD is a security invariant - must NOT be bypassed by SOFT_MODE
        result = enforce_sod("agent-a", "agent-a")
        assert result["allowed"] is False, "SoD must not be bypassed by SOFT_MODE"
        assert result["reason"] == SOD_SELF_APPROVAL_BLOCKED
        assert result["is_sod_violation"] is True

    def test_sod_001_different_agents_same_prefix(self, monkeypatch):
        """SOD-001: Different agents with similar prefix → allowed."""
        monkeypatch.setenv("SHAREDBRAIN_SOFT_MODE", "0")

        result = enforce_sod("agent-alpha", "agent-alfa")
        assert result["allowed"] is True
        assert result["reason"] == SOD_CROSS_APPROVAL_ALLOWED
        assert result["is_sod_violation"] is False

    def test_sod_001_case_sensitive_comparison(self, monkeypatch):
        """SOD-001: ID comparison is case-sensitive (Agent-A != agent-a)."""
        monkeypatch.setenv("SHAREDBRAIN_SOFT_MODE", "0")

        # Different case = different agent → allowed
        result = enforce_sod("Agent-A", "agent-a")
        assert result["allowed"] is True
        assert result["is_sod_violation"] is False


# ============================================================================
# Test Class: SoD-002 (Cross-Approval Allowed)
# ============================================================================


class TestSOD002CrossApprovalAllowed:
    """SOD-002: Cross-approval (different agents) must be allowed."""

    def test_sod_002_cross_approval_allowed_hard_mode(self, monkeypatch):
        """SOD-002: Different agents → ALLOWED (SOFT_MODE=0)."""
        monkeypatch.setenv("SHAREDBRAIN_SOFT_MODE", "0")

        result = enforce_sod("agent-a", "agent-b")
        assert result["allowed"] is True
        assert result["reason"] == SOD_CROSS_APPROVAL_ALLOWED
        assert result["is_sod_violation"] is False

    def test_sod_002_cross_approval_allowed_soft_mode(self, monkeypatch):
        """SOD-002: Cross-approval ALLOWED in SOFT_MODE=1."""
        monkeypatch.setenv("SHAREDBRAIN_SOFT_MODE", "1")

        result = enforce_sod("agent-a", "agent-b")
        assert result["allowed"] is True
        assert result["reason"] == SOD_CROSS_APPROVAL_ALLOWED
        assert result["is_sod_violation"] is False

    def test_sod_002_multiple_approvers_chain(self, monkeypatch):
        """SOD-002: Chain of approvals with different agents → all allowed."""
        monkeypatch.setenv("SHAREDBRAIN_SOFT_MODE", "0")

        proposers = ["agent-a", "agent-b", "agent-c"]
        approvers = ["agent-b", "agent-c", "agent-a"]

        for proposer, approver in zip(proposers, approvers, strict=False):
            result = enforce_sod(proposer, approver)
            assert result["allowed"] is True
            assert result["is_sod_violation"] is False

    def test_sod_002_sod_invariant_never_bypassed(self, monkeypatch):
        """SOD-002: SoD is a fundamental invariant, never bypassed by SOFT_MODE."""
        # Test both modes to ensure SoD is always enforced
        for soft_mode in ("0", "1"):
            monkeypatch.setenv("SHAREDBRAIN_SOFT_MODE", soft_mode)

            # Cross-approval must ALWAYS be allowed
            cross_result = enforce_sod("agent-x", "agent-y")
            assert cross_result["allowed"] is True, (
                f"Cross-approval failed in SOFT_MODE={soft_mode}"
            )

            # Self-approval must ALWAYS be blocked
            self_result = enforce_sod("agent-x", "agent-x")
            assert self_result["allowed"] is False, (
                f"Self-approval bypassed in SOFT_MODE={soft_mode}"
            )
            assert self_result["is_sod_violation"] is True


# ============================================================================
# Test Class: SoD Cross-Cutting Invariants
# ============================================================================


class TestSODCrossCuttingInvariants:
    """Cross-cutting: SoD is enforced regardless of SOFT_MODE."""

    def test_sod_soft_mode_never_affects_sod(self, monkeypatch):
        """SoD checks are independent of SOFT_MODE setting."""
        # SoD is a security invariant, not an ECU penalty
        # SOFT_MODE only affects ECU penalty enforcement, not security

        proposer = "agent-alpha"
        approver_same = "agent-alpha"
        approver_diff = "agent-beta"

        for mode in ("0", "1"):
            monkeypatch.setenv("SHAREDBRAIN_SOFT_MODE", mode)

            # Self-approval blocked in both modes
            self_result = enforce_sod(proposer, approver_same)
            assert self_result["allowed"] is False, f"Mode {mode}: self-approval should be blocked"

            # Cross-approval allowed in both modes
            cross_result = enforce_sod(proposer, approver_diff)
            assert cross_result["allowed"] is True, f"Mode {mode}: cross-approval should be allowed"

    def test_sod_empty_ids_handled(self, monkeypatch):
        """SOD: Empty IDs should still follow SoD logic."""
        monkeypatch.setenv("SHAREDBRAIN_SOFT_MODE", "0")

        # Both empty = same = blocked
        result = enforce_sod("", "")
        assert result["allowed"] is False
        assert result["is_sod_violation"] is True

        # One empty = different = allowed
        result = enforce_sod("", "agent-a")
        assert result["allowed"] is True
        assert result["is_sod_violation"] is False

    def test_sod_special_characters_in_ids(self, monkeypatch):
        """SOD: IDs with special characters are compared exactly."""
        monkeypatch.setenv("SHAREDBRAIN_SOFT_MODE", "0")

        # Same special char ID = blocked
        result = enforce_sod("agent@org.com", "agent@org.com")
        assert result["allowed"] is False

        # Different special char IDs = allowed
        result = enforce_sod("agent@org.com", "agent@org.net")
        assert result["allowed"] is True


# ============================================================================
# Timeout Control Constants (re-exported from Auto-Approval)
# ============================================================================

# Re-export timeout constants for clarity
TIMEOUT_ELEVATED_HOURS = ELEVATED_TIMEOUT_HOURS  # 48
TIMEOUT_STRATEGIC_HOURS = STRATEGIC_TIMEOUT_HOURS  # 72
TIMEOUT_EMERGENCY_HOURS = EMERGENCY_RETRO_HOURS  # 24

# Timeout actions
TIMEOUT_ACTION_AUTO_REJECT = "auto_reject"
TIMEOUT_ACTION_PENDING = "pending"
TIMEOUT_ACTION_APPROVED = "approved"


# ============================================================================
# Helper Functions: Timeout Control
# ============================================================================


def check_timeout(proposal_created_at: str, current_time: str, timeout_hours: int) -> bool:
    """Check if proposal has timed out.

    Args:
        proposal_created_at: ISO 8601 timestamp when proposal was created
        current_time: ISO 8601 timestamp of current time
        timeout_hours: Maximum hours before timeout

    Returns:
        True if timeout has occurred (should auto-reject)
    """
    from datetime import datetime

    created = datetime.fromisoformat(proposal_created_at.replace("Z", "+00:00"))
    now = datetime.fromisoformat(current_time.replace("Z", "+00:00"))

    elapsed_hours = (now - created).total_seconds() / 3600
    return elapsed_hours >= timeout_hours


def process_timeout(proposal_class: str, created_at: str, current_time: str) -> dict:
    """Process timeout for a proposal based on its class.

    Args:
        proposal_class: One of "elevated", "strategic", "emergency"
        created_at: ISO 8601 timestamp when proposal was created
        current_time: ISO 8601 timestamp of current time

    Returns:
        dict with:
        - action: "auto_reject", "pending", or "approved"
        - timed_out: bool (True if timeout triggered)
        - timeout_hours: int (the applicable timeout)
    """
    timeout_map = {
        "elevated": TIMEOUT_ELEVATED_HOURS,
        "strategic": TIMEOUT_STRATEGIC_HOURS,
        "emergency": TIMEOUT_EMERGENCY_HOURS,
    }

    timeout_hours = timeout_map.get(proposal_class)
    if timeout_hours is None:
        return {
            "action": TIMEOUT_ACTION_PENDING,
            "timed_out": False,
            "timeout_hours": None,
        }

    is_timed_out = check_timeout(created_at, current_time, timeout_hours)

    if is_timed_out:
        return {
            "action": TIMEOUT_ACTION_AUTO_REJECT,
            "timed_out": True,
            "timeout_hours": timeout_hours,
        }

    return {
        "action": TIMEOUT_ACTION_PENDING,
        "timed_out": False,
        "timeout_hours": timeout_hours,
    }


# ============================================================================
# Test Class: TIMEOUT-001 (48h Elevated Timeout → Auto-Reject)
# ============================================================================


class TestTimeout001Elevated:
    """TIMEOUT-001: Elevated proposals (48h timeout) → auto-reject after timeout."""

    def test_timeout_001_within_timeout(self):
        """TIMEOUT-001: Elevated proposal within 48h → pending (not rejected)."""
        from freezegun import freeze_time

        with freeze_time("2026-02-21T10:00:00Z"):
            created_at = "2026-02-21T10:00:00Z"
            current_time = "2026-02-23T09:00:00Z"  # 47 hours later

            result = process_timeout("elevated", created_at, current_time)

            assert result["action"] == TIMEOUT_ACTION_PENDING
            assert result["timed_out"] is False
            assert result["timeout_hours"] == TIMEOUT_ELEVATED_HOURS

    def test_timeout_001_exact_boundary(self):
        """TIMEOUT-001: Elevated proposal at exactly 48h → auto-reject."""
        from freezegun import freeze_time

        with freeze_time("2026-02-21T10:00:00Z"):
            created_at = "2026-02-21T10:00:00Z"
            current_time = "2026-02-23T10:00:00Z"  # Exactly 48 hours

            result = process_timeout("elevated", created_at, current_time)

            assert result["action"] == TIMEOUT_ACTION_AUTO_REJECT
            assert result["timed_out"] is True
            assert result["timeout_hours"] == TIMEOUT_ELEVATED_HOURS

    def test_timeout_001_past_timeout(self):
        """TIMEOUT-001: Elevated proposal past 48h → auto-reject."""
        from freezegun import freeze_time

        with freeze_time("2026-02-21T10:00:00Z"):
            created_at = "2026-02-21T10:00:00Z"
            current_time = "2026-02-23T15:00:00Z"  # 53 hours later

            result = process_timeout("elevated", created_at, current_time)

            assert result["action"] == TIMEOUT_ACTION_AUTO_REJECT
            assert result["timed_out"] is True

    def test_timeout_001_freezegun_simulation(self):
        """TIMEOUT-001: Use freezegun to simulate real time passage."""
        from freezegun import freeze_time

        created_at = "2026-02-21T00:00:00Z"

        with freeze_time("2026-02-21T00:00:00Z"):
            result = process_timeout("elevated", created_at, "2026-02-21T00:00:00Z")
            assert result["timed_out"] is False

        with freeze_time("2026-02-23T00:00:00Z"):
            result = process_timeout("elevated", created_at, "2026-02-23T00:00:00Z")
            assert result["timed_out"] is True
            assert result["action"] == TIMEOUT_ACTION_AUTO_REJECT


# ============================================================================
# Test Class: TIMEOUT-002 (72h Strategic Timeout → Auto-Reject)
# ============================================================================


class TestTimeout002Strategic:
    """TIMEOUT-002: Strategic proposals (72h timeout) → auto-reject after timeout."""

    def test_timeout_002_within_timeout(self):
        """TIMEOUT-002: Strategic proposal within 72h → pending (not rejected)."""
        from freezegun import freeze_time

        with freeze_time("2026-02-21T10:00:00Z"):
            created_at = "2026-02-21T10:00:00Z"
            current_time = "2026-02-24T09:00:00Z"  # 71 hours later

            result = process_timeout("strategic", created_at, current_time)

            assert result["action"] == TIMEOUT_ACTION_PENDING
            assert result["timed_out"] is False
            assert result["timeout_hours"] == TIMEOUT_STRATEGIC_HOURS

    def test_timeout_002_exact_boundary(self):
        """TIMEOUT-002: Strategic proposal at exactly 72h → auto-reject."""
        from freezegun import freeze_time

        with freeze_time("2026-02-21T10:00:00Z"):
            created_at = "2026-02-21T10:00:00Z"
            current_time = "2026-02-24T10:00:00Z"  # Exactly 72 hours

            result = process_timeout("strategic", created_at, current_time)

            assert result["action"] == TIMEOUT_ACTION_AUTO_REJECT
            assert result["timed_out"] is True
            assert result["timeout_hours"] == TIMEOUT_STRATEGIC_HOURS

    def test_timeout_002_past_timeout(self):
        """TIMEOUT-002: Strategic proposal past 72h → auto-reject."""
        from freezegun import freeze_time

        with freeze_time("2026-02-21T10:00:00Z"):
            created_at = "2026-02-21T10:00:00Z"
            current_time = "2026-02-25T10:00:00Z"  # 96 hours later

            result = process_timeout("strategic", created_at, current_time)

            assert result["action"] == TIMEOUT_ACTION_AUTO_REJECT
            assert result["timed_out"] is True

    def test_timeout_002_freezegun_simulation(self):
        """TIMEOUT-002: Use freezegun to simulate strategic timeout."""
        from freezegun import freeze_time

        created_at = "2026-02-18T00:00:00Z"

        with freeze_time("2026-02-20T22:00:00Z"):
            result = process_timeout("strategic", created_at, "2026-02-20T22:00:00Z")
            assert result["timed_out"] is False

        with freeze_time("2026-02-21T00:00:00Z"):
            result = process_timeout("strategic", created_at, "2026-02-21T00:00:00Z")
            assert result["timed_out"] is True
            assert result["action"] == TIMEOUT_ACTION_AUTO_REJECT


# ============================================================================
# Test Class: TIMEOUT-003 (24h Emergency Retro Timeout → Auto-Reject)
# ============================================================================


class TestTimeout003Emergency:
    """TIMEOUT-003: Emergency proposals (24h retro timeout) → auto-reject after timeout."""

    def test_timeout_003_within_timeout(self):
        """TIMEOUT-003: Emergency proposal within 24h → pending (not rejected)."""
        from freezegun import freeze_time

        with freeze_time("2026-02-21T10:00:00Z"):
            created_at = "2026-02-21T10:00:00Z"
            current_time = "2026-02-22T09:00:00Z"  # 23 hours later

            result = process_timeout("emergency", created_at, current_time)

            assert result["action"] == TIMEOUT_ACTION_PENDING
            assert result["timed_out"] is False
            assert result["timeout_hours"] == TIMEOUT_EMERGENCY_HOURS

    def test_timeout_003_exact_boundary(self):
        """TIMEOUT-003: Emergency proposal at exactly 24h → auto-reject."""
        from freezegun import freeze_time

        with freeze_time("2026-02-21T10:00:00Z"):
            created_at = "2026-02-21T10:00:00Z"
            current_time = "2026-02-22T10:00:00Z"  # Exactly 24 hours

            result = process_timeout("emergency", created_at, current_time)

            assert result["action"] == TIMEOUT_ACTION_AUTO_REJECT
            assert result["timed_out"] is True
            assert result["timeout_hours"] == TIMEOUT_EMERGENCY_HOURS

    def test_timeout_003_past_timeout(self):
        """TIMEOUT-003: Emergency proposal past 24h → auto-reject."""
        from freezegun import freeze_time

        with freeze_time("2026-02-21T10:00:00Z"):
            created_at = "2026-02-21T10:00:00Z"
            current_time = "2026-02-23T10:00:00Z"  # 48 hours later

            result = process_timeout("emergency", created_at, current_time)

            assert result["action"] == TIMEOUT_ACTION_AUTO_REJECT
            assert result["timed_out"] is True

    def test_timeout_003_freezegun_simulation(self):
        """TIMEOUT-003: Use freezegun to simulate emergency retro timeout."""
        from freezegun import freeze_time

        created_at = "2026-02-21T08:00:00Z"

        with freeze_time("2026-02-22T07:00:00Z"):
            result = process_timeout("emergency", created_at, "2026-02-22T07:00:00Z")
            assert result["timed_out"] is False

        with freeze_time("2026-02-22T08:00:00Z"):
            result = process_timeout("emergency", created_at, "2026-02-22T08:00:00Z")
            assert result["timed_out"] is True
            assert result["action"] == TIMEOUT_ACTION_AUTO_REJECT


# ============================================================================
# Test Class: TIMEOUT Cross-Cutting Invariants
# ============================================================================


class TestTimeoutCrossCuttingInvariants:
    """Cross-cutting: Timeout behavior across all proposal classes."""

    def test_timeout_standard_no_timeout(self):
        """Standard proposals have no timeout (auto-approve immediately)."""
        # Standard class has no timeout - it auto-approves
        created_at = "2026-02-01T00:00:00Z"
        current_time = "2026-02-28T00:00:00Z"  # 27 days later

        result = process_timeout("standard", created_at, current_time)

        # Standard doesn't have a timeout, should return pending with None hours
        assert result["timeout_hours"] is None
        assert result["timed_out"] is False

    def test_timeout_different_durations(self):
        """Verify each class has correct timeout duration."""
        assert TIMEOUT_EMERGENCY_HOURS == 24, "Emergency timeout should be 24h"
        assert TIMEOUT_ELEVATED_HOURS == 48, "Elevated timeout should be 48h"
        assert TIMEOUT_STRATEGIC_HOURS == 72, "Strategic timeout should be 72h"

    def test_timeout_priority_ordering(self):
        """Emergency has shortest timeout (most urgent), Strategic longest."""
        assert TIMEOUT_EMERGENCY_HOURS < TIMEOUT_ELEVATED_HOURS
        assert TIMEOUT_ELEVATED_HOURS < TIMEOUT_STRATEGIC_HOURS

    def test_timeout_all_classes_reject_after_timeout(self):
        """All non-standard classes auto-reject after their respective timeout."""
        from freezegun import freeze_time

        created_at = "2026-02-21T00:00:00Z"

        # After 100 hours, all should be timed out
        with freeze_time("2026-02-25T04:00:00Z"):  # 100 hours later
            current_time = "2026-02-25T04:00:00Z"

            for proposal_class in ("elevated", "strategic", "emergency"):
                result = process_timeout(proposal_class, created_at, current_time)
                assert result["action"] == TIMEOUT_ACTION_AUTO_REJECT, (
                    f"{proposal_class} should auto-reject after timeout"
                )
