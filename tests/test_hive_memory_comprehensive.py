"""
Comprehensive test suite for hive_memory.py
Target: Achieve >=50% test coverage for HiveMemory module

Test Categories:
1. Initialization and Setup
2. Transaction Management
3. Agent Management
4. Balance Operations
5. Transfer Operations
6. Optimistic Locking
7. Transaction History
8. Utility Methods
9. Error Handling
"""

import os
import threading
import time

import pytest

# Import the module under test
from hive_memory import (
    ConcurrencyError,
    DeadlockPreventionLock,
    HiveMemory,
    InsufficientBalanceError,
    IsolationLevel,
    TransactionRecord,
)

# Constants for testing
TEST_DB_PATH = "test_hive_memory_comprehensive.db"


@pytest.fixture
def temp_db_path():
    """Provide a temporary database path and cleanup after test."""
    db_path = f"test_hive_{threading.current_thread().ident}_{int(time.time() * 1000)}.db"
    yield db_path
    # Cleanup
    if os.path.exists(db_path):
        try:
            os.remove(db_path)
        except OSError:
            pass


@pytest.fixture
def hive_memory(temp_db_path):
    """Create a fresh HiveMemory instance for testing."""
    memory = HiveMemory(db_path=temp_db_path, connection_pool_size=2)
    yield memory
    memory.close()


class TestInitialization:
    """Test HiveMemory initialization and setup."""

    def test_init_default_parameters(self, temp_db_path):
        """Test initialization with default parameters."""
        memory = HiveMemory(db_path=temp_db_path)
        assert memory.db_path == temp_db_path
        assert memory.isolation_level == IsolationLevel.EXCLUSIVE
        assert len(memory._connection_pool) == 5  # Default pool size
        memory.close()

    def test_init_custom_parameters(self, temp_db_path):
        """Test initialization with custom parameters."""
        memory = HiveMemory(
            db_path=temp_db_path,
            isolation_level=IsolationLevel.SERIALIZABLE,
            connection_pool_size=3
        )
        assert memory.db_path == temp_db_path
        assert memory.isolation_level == IsolationLevel.SERIALIZABLE
        assert len(memory._connection_pool) == 3
        memory.close()

    def test_init_creates_database_file(self, temp_db_path):
        """Test that initialization creates the database file."""
        memory = HiveMemory(db_path=temp_db_path)
        assert os.path.exists(temp_db_path)
        memory.close()

    def test_init_creates_schema(self, temp_db_path):
        """Test that initialization creates all required tables."""
        memory = HiveMemory(db_path=temp_db_path)

        # Verify tables exist by querying sqlite_master
        with memory.transaction() as cursor:
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = {row[0] for row in cursor.fetchall()}

        expected_tables = {
            'agents', 'agent_balances', 'resonance_buckets',
            'role_residuals', 'transactions', 'economy_logs', 'genes', 'gene_fragments'
        }
        assert expected_tables.issubset(tables)
        memory.close()

    def test_init_creates_indexes(self, temp_db_path):
        """Test that initialization creates required indexes."""
        memory = HiveMemory(db_path=temp_db_path)

        with memory.transaction() as cursor:
            cursor.execute("SELECT name FROM sqlite_master WHERE type='index'")
            indexes = {row[0] for row in cursor.fetchall()}

        assert 'idx_transactions_agent' in indexes
        assert 'idx_agents_updated' in indexes
        memory.close()


class TestTransactionManagement:
    """Test transaction context manager."""

    def test_transaction_commit(self, hive_memory):
        """Test that transaction commits successfully."""
        with hive_memory.transaction() as cursor:
            cursor.execute(
                "INSERT INTO agents (agent_id, eu_balance) VALUES (?, ?)",
                ("test-agent", 100.0)
            )

        # Verify data was committed
        result = hive_memory.execute_read(
            "SELECT * FROM agents WHERE agent_id = ?", ("test-agent",)
        )
        assert len(result) == 1
        assert result[0]["eu_balance"] == 100.0

    def test_transaction_rollback_on_exception(self, hive_memory):
        """Test that transaction rolls back on exception."""
        # Insert initial data
        with hive_memory.transaction() as cursor:
            cursor.execute(
                "INSERT INTO agents (agent_id, eu_balance) VALUES (?, ?)",
                ("rollback-test", 100.0)
            )

        # Attempt update that should rollback
        try:
            with hive_memory.transaction() as cursor:
                cursor.execute(
                    "UPDATE agents SET eu_balance = ? WHERE agent_id = ?",
                    (50.0, "rollback-test")
                )
                raise ValueError("Simulated failure")
        except ValueError:
            pass

        # Verify data was not changed
        result = hive_memory.execute_read(
            "SELECT eu_balance FROM agents WHERE agent_id = ?", ("rollback-test",)
        )
        assert result[0]["eu_balance"] == 100.0

    def test_transaction_isolation(self, hive_memory):
        """Test transaction isolation with concurrent operations."""
        results = []

        def insert_agent(agent_id):
            with hive_memory.transaction() as cursor:
                cursor.execute(
                    "INSERT INTO agents (agent_id) VALUES (?)",
                    (agent_id,)
                )
            results.append(agent_id)

        # Run concurrent inserts
        threads = [
            threading.Thread(target=insert_agent, args=(f"agent-{i}",))
            for i in range(5)
        ]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        # Verify all inserts succeeded
        assert len(results) == 5


class TestAgentManagement:
    """Test agent creation and management."""

    def test_create_agent(self, hive_memory):
        """Test creating a new agent."""
        hive_memory.create_agent("new-agent", initial_balance=500.0)

        # Verify agent was created in both tables
        result = hive_memory.execute_read(
            "SELECT * FROM agent_balances WHERE agent_id = ?", ("new-agent",)
        )
        assert len(result) == 1
        assert result[0]["balance"] == 500.0

        result = hive_memory.execute_read(
            "SELECT * FROM agents WHERE agent_id = ?", ("new-agent",)
        )
        assert len(result) == 1
        assert result[0]["eu_balance"] == 500.0

    def test_create_agent_default_balance(self, hive_memory):
        """Test creating agent with default balance (0.0)."""
        hive_memory.create_agent("agent-zero")

        result = hive_memory.execute_read(
            "SELECT balance FROM agent_balances WHERE agent_id = ?", ("agent-zero",)
        )
        assert result[0]["balance"] == 0.0

    def test_create_agent_idempotent(self, hive_memory):
        """Test that creating same agent twice is idempotent."""
        hive_memory.create_agent("idempotent-agent", 100.0)
        hive_memory.create_agent("idempotent-agent", 200.0)  # Should not update

        result = hive_memory.execute_read(
            "SELECT balance FROM agent_balances WHERE agent_id = ?",
            ("idempotent-agent",)
        )
        assert result[0]["balance"] == 100.0

    def test_get_balance_existing_agent(self, hive_memory):
        """Test getting balance for existing agent."""
        hive_memory.create_agent("balance-test", 750.0)
        balance = hive_memory.get_balance("balance-test")
        assert balance == 750.0

    def test_get_balance_nonexistent_agent(self, hive_memory):
        """Test getting balance for non-existent agent returns None."""
        balance = hive_memory.get_balance("nonexistent-agent")
        assert balance is None


class TestBalanceOperations:
    """Test balance update operations."""

    def test_update_balance_add(self, hive_memory):
        """Test adding to balance."""
        hive_memory.create_agent("update-test", 100.0)
        new_balance = hive_memory.update_balance("update-test", 50.0)
        assert new_balance == 150.0

        # Verify in database
        balance = hive_memory.get_balance("update-test")
        assert balance == 150.0

    def test_update_balance_subtract(self, hive_memory):
        """Test subtracting from balance."""
        hive_memory.create_agent("subtract-test", 100.0)
        new_balance = hive_memory.update_balance("subtract-test", -30.0)
        assert new_balance == 70.0

    def test_update_balance_insufficient_funds(self, hive_memory):
        """Test that insufficient balance raises InsufficientBalanceError."""
        hive_memory.create_agent("insufficient-test", 50.0)

        with pytest.raises(InsufficientBalanceError) as exc_info:
            hive_memory.update_balance("insufficient-test", -100.0)

        assert "insufficient balance" in str(exc_info.value)

    def test_update_balance_nonexistent_agent(self, hive_memory):
        """Test updating balance for non-existent agent raises ValueError."""
        with pytest.raises(ValueError) as exc_info:
            hive_memory.update_balance("nonexistent", 100.0)

        assert "not found" in str(exc_info.value)

    def test_update_balance_no_constraints(self, hive_memory):
        """Test update without constraint checking allows negative balance."""
        hive_memory.create_agent("no-constraint", 50.0)
        new_balance = hive_memory.update_balance(
            "no-constraint", -100.0, check_constraints=False
        )
        assert new_balance == -50.0

    def test_update_balance_logs_transaction(self, hive_memory):
        """Test that balance update logs a transaction."""
        hive_memory.create_agent("log-test", 100.0)
        hive_memory.update_balance("log-test", 50.0)

        transactions = hive_memory.get_transaction_history("log-test")
        assert len(transactions) >= 1
        assert transactions[0]["delta"] == 50.0


class TestTransferOperations:
    """Test transfer operations between agents."""

    def test_transfer_success(self, hive_memory):
        """Test successful transfer between agents."""
        hive_memory.create_agent("sender", 1000.0)
        hive_memory.create_agent("receiver", 100.0)

        new_from, new_to = hive_memory.transfer("sender", "receiver", 300.0)

        assert new_from == 700.0
        assert new_to == 400.0

        # Verify balances
        assert hive_memory.get_balance("sender") == 700.0
        assert hive_memory.get_balance("receiver") == 400.0

    def test_transfer_insufficient_balance(self, hive_memory):
        """Test transfer with insufficient balance."""
        hive_memory.create_agent("poor-sender", 50.0)
        hive_memory.create_agent("rich-receiver", 1000.0)

        with pytest.raises(InsufficientBalanceError):
            hive_memory.transfer("poor-sender", "rich-receiver", 100.0)

    def test_transfer_nonexistent_sender(self, hive_memory):
        """Test transfer from non-existent sender."""
        hive_memory.create_agent("only-receiver", 1000.0)

        with pytest.raises(ValueError) as exc_info:
            hive_memory.transfer("ghost-sender", "only-receiver", 100.0)

        assert "ghost-sender" in str(exc_info.value)

    def test_transfer_nonexistent_receiver(self, hive_memory):
        """Test transfer to non-existent receiver."""
        hive_memory.create_agent("only-sender", 1000.0)

        with pytest.raises(ValueError) as exc_info:
            hive_memory.transfer("only-sender", "ghost-receiver", 100.0)

        assert "ghost-receiver" in str(exc_info.value)

    def test_transfer_zero_amount(self, hive_memory):
        """Test transfer with zero amount raises ValueError."""
        hive_memory.create_agent("sender-zero", 1000.0)
        hive_memory.create_agent("receiver-zero", 1000.0)

        with pytest.raises(ValueError) as exc_info:
            hive_memory.transfer("sender-zero", "receiver-zero", 0.0)

        assert "positive" in str(exc_info.value)

    def test_transfer_negative_amount(self, hive_memory):
        """Test transfer with negative amount raises ValueError."""
        hive_memory.create_agent("sender-neg", 1000.0)
        hive_memory.create_agent("receiver-neg", 1000.0)

        with pytest.raises(ValueError):
            hive_memory.transfer("sender-neg", "receiver-neg", -100.0)

    def test_transfer_logs_both_transactions(self, hive_memory):
        """Test that transfer logs transactions for both agents."""
        hive_memory.create_agent("sender-log", 1000.0)
        hive_memory.create_agent("receiver-log", 100.0)

        hive_memory.transfer("sender-log", "receiver-log", 200.0)

        sender_txns = hive_memory.get_transaction_history("sender-log")
        receiver_txns = hive_memory.get_transaction_history("receiver-log")

        assert len(sender_txns) >= 1
        assert len(receiver_txns) >= 1

        # Find transfer transactions
        sender_transfer = [t for t in sender_txns if t["type"] == "TRANSFER_OUT"]
        receiver_transfer = [t for t in receiver_txns if t["type"] == "TRANSFER_IN"]

        assert len(sender_transfer) == 1
        assert len(receiver_transfer) == 1
        assert sender_transfer[0]["delta"] == -200.0
        assert receiver_transfer[0]["delta"] == 200.0

    def test_concurrent_transfers(self, hive_memory):
        """Test concurrent transfers maintain consistency."""
        hive_memory.create_agent("concurrent-a", 1000.0)
        hive_memory.create_agent("concurrent-b", 1000.0)

        results = []

        def do_transfer():
            try:
                hive_memory.transfer("concurrent-a", "concurrent-b", 10.0)
                results.append("success")
            except Exception as e:
                results.append(f"error: {e}")

        threads = [threading.Thread(target=do_transfer) for _ in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        # All transfers should succeed
        assert all(r == "success" for r in results)

        # Verify final balances
        assert hive_memory.get_balance("concurrent-a") == 900.0
        assert hive_memory.get_balance("concurrent-b") == 1100.0


class TestOptimisticLocking:
    """Test optimistic locking functionality."""

    def test_optimistic_update_success(self, hive_memory):
        """Test successful optimistic update."""
        hive_memory.create_agent("optimistic", 100.0)

        def add_fifty(current):
            return current + 50.0

        new_balance = hive_memory.update_with_optimistic_lock("optimistic", add_fifty)
        assert new_balance == 150.0

    def test_optimistic_update_nonexistent_agent(self, hive_memory):
        """Test optimistic update on non-existent agent."""
        def noop(current):
            return current

        with pytest.raises(ValueError) as exc_info:
            hive_memory.update_with_optimistic_lock("ghost", noop)

        assert "not found" in str(exc_info.value)

    def test_optimistic_update_max_retries_exceeded(self, hive_memory):
        """Test that max retries raises ConcurrencyError."""
        hive_memory.create_agent("retry-test", 100.0)

        # Create a function that always expects a different value
        call_count = [0]

        def conflicting_update(current):
            call_count[0] += 1
            # Simulate external modification by directly updating DB
            with hive_memory.transaction() as cursor:
                cursor.execute(
                    "UPDATE agent_balances SET balance = balance + 1, version = version + 1 WHERE agent_id = ?",
                    ("retry-test",)
                )
            return current + 50

        with pytest.raises(ConcurrencyError) as exc_info:
            hive_memory.update_with_optimistic_lock(
                "retry-test", conflicting_update, max_retries=2
            )

        assert "Max retries" in str(exc_info.value)


class TestTransactionHistory:
    """Test transaction history retrieval."""

    def test_get_transaction_history_empty(self, hive_memory):
        """Test getting history for agent with no transactions."""
        hive_memory.create_agent("no-txns", 100.0)
        history = hive_memory.get_transaction_history("no-txns")
        assert history == []

    def test_get_transaction_history_with_data(self, hive_memory):
        """Test getting history with transactions."""
        hive_memory.create_agent("with-txns", 100.0)
        hive_memory.update_balance("with-txns", 50.0)
        hive_memory.update_balance("with-txns", -20.0)

        history = hive_memory.get_transaction_history("with-txns")
        assert len(history) == 2

    def test_get_transaction_history_limit(self, hive_memory):
        """Test history limit parameter."""
        hive_memory.create_agent("limit-test", 100.0)

        # Create multiple transactions
        for _ in range(10):
            hive_memory.update_balance("limit-test", 1.0)

        history = hive_memory.get_transaction_history("limit-test", limit=5)
        assert len(history) == 5

    def test_transaction_record_structure(self, hive_memory):
        """Test that transaction records have expected fields."""
        hive_memory.create_agent("record-test", 100.0)
        hive_memory.update_balance("record-test", 50.0)

        history = hive_memory.get_transaction_history("record-test")
        assert len(history) == 1

        record = history[0]
        expected_fields = {'id', 'agent_id', 'delta', 'balance_before', 'balance_after', 'timestamp', 'type'}
        assert set(record.keys()) == expected_fields


class TestUtilityMethods:
    """Test utility methods."""

    def test_execute_read(self, hive_memory):
        """Test generic read execution."""
        hive_memory.create_agent("read-test", 100.0)

        results = hive_memory.execute_read(
            "SELECT * FROM agents WHERE agent_id = ?", ("read-test",)
        )
        assert len(results) == 1
        assert results[0]["agent_id"] == "read-test"

    def test_execute_write(self, hive_memory):
        """Test generic write execution."""
        rows_affected = hive_memory.execute_write(
            "INSERT INTO agents (agent_id, eu_balance) VALUES (?, ?)",
            ("write-test", 200.0)
        )
        assert rows_affected == 1

    def test_close(self, temp_db_path):
        """Test that close properly cleans up connections."""
        memory = HiveMemory(db_path=temp_db_path, connection_pool_size=2)
        assert len(memory._connection_pool) == 2

        memory.close()
        assert len(memory._connection_pool) == 0


class TestDeadlockPreventionLock:
    """Test DeadlockPreventionLock functionality."""

    def test_acquire_ordered_single_resource(self):
        """Test acquiring single resource."""
        lock = DeadlockPreventionLock()
        lock.acquire_ordered("resource-a")
        lock.release_ordered("resource-a")
        # Should complete without deadlock

    def test_acquire_ordered_multiple_resources(self):
        """Test acquiring multiple resources in order."""
        lock = DeadlockPreventionLock()
        lock.acquire_ordered("resource-c", "resource-a", "resource-b")
        lock.release_ordered("resource-c", "resource-a", "resource-b")
        # Should complete without deadlock

    def test_acquire_ordered_duplicate_resources(self):
        """Test that duplicate resources are deduplicated."""
        lock = DeadlockPreventionLock()
        lock.acquire_ordered("resource-a", "resource-a", "resource-b")
        lock.release_ordered("resource-a", "resource-a", "resource-b")
        # Should complete without issues


class TestTransactionRecord:
    """Test TransactionRecord dataclass."""

    def test_transaction_record_creation(self):
        """Test creating a TransactionRecord."""
        record = TransactionRecord(
            id="txn-123",
            agent_id="agent-1",
            delta=100.0,
            balance_before=0.0,
            balance_after=100.0,
            timestamp=time.time(),
            type="TEST"
        )
        assert record.id == "txn-123"
        assert record.agent_id == "agent-1"
        assert record.delta == 100.0


class TestIsolationLevel:
    """Test IsolationLevel enum."""

    def test_isolation_level_values(self):
        """Test that isolation levels have correct values."""
        assert IsolationLevel.READ_UNCOMMITTED.value == "READ_UNCOMMITTED"
        assert IsolationLevel.READ_COMMITTED.value == "READ_COMMITTED"
        assert IsolationLevel.REPEATABLE_READ.value == "REPEATABLE_READ"
        assert IsolationLevel.SERIALIZABLE.value == "SERIALIZABLE"
        assert IsolationLevel.EXCLUSIVE.value == "EXCLUSIVE"


class TestErrorClasses:
    """Test custom exception classes."""

    def test_concurrency_error(self):
        """Test ConcurrencyError can be raised and caught."""
        with pytest.raises(ConcurrencyError):
            raise ConcurrencyError("Test concurrency error")

    def test_insufficient_balance_error(self):
        """Test InsufficientBalanceError can be raised and caught."""
        with pytest.raises(InsufficientBalanceError):
            raise InsufficientBalanceError("Test insufficient balance")

    def test_error_inheritance(self):
        """Test that custom errors inherit from Exception."""
        assert issubclass(ConcurrencyError, Exception)
        assert issubclass(InsufficientBalanceError, Exception)
