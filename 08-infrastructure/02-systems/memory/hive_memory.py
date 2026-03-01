"""
Unified Persistence Layer for SharedBrain V5.0
SEC-004: HiveMemory 并发控制修复

Handles SQLite connections and transactions for the Economy, Resonance, and Residuals.
Implements thread-safe operations with concurrency control to prevent double-spend attacks.
"""

import contextlib
import logging
import sqlite3
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class ConcurrencyError(Exception):
    """并发操作失败异常"""
    pass


class InsufficientBalanceError(Exception):
    """余额不足异常"""
    pass


class DeadlockPreventionLock:
    """
    死锁预防锁 - 通过有序锁定避免死锁
    """
    def __init__(self):
        self._lock = threading.RLock()
        self._resource_locks: dict = {}

    def acquire_ordered(self, *resource_ids: str) -> None:
        """
        按顺序获取资源锁，避免死锁
        所有资源按字典序排序后依次锁定
        """
        sorted_resources = sorted(set(resource_ids))
        acquired = []
        try:
            for resource_id in sorted_resources:
                if resource_id not in self._resource_locks:
                    self._resource_locks[resource_id] = threading.Lock()
                self._resource_locks[resource_id].acquire()
                acquired.append(resource_id)
        except Exception:
            for resource_id in reversed(acquired):
                self._resource_locks[resource_id].release()
            raise

    def release_ordered(self, *resource_ids: str) -> None:
        """
        按相反顺序释放资源锁
        """
        sorted_resources = sorted(set(resource_ids), reverse=True)
        for resource_id in sorted_resources:
            if resource_id in self._resource_locks:
                self._resource_locks[resource_id].release()


class IsolationLevel(Enum):
    """事务隔离级别"""
    READ_UNCOMMITTED = "READ_UNCOMMITTED"
    READ_COMMITTED = "READ_COMMITTED"
    REPEATABLE_READ = "REPEATABLE_READ"
    SERIALIZABLE = "SERIALIZABLE"
    EXCLUSIVE = "EXCLUSIVE"


@dataclass
class TransactionRecord:
    """交易记录"""
    id: str
    agent_id: str
    delta: float
    balance_before: float
    balance_after: float
    timestamp: float
    type: str = "TRANSFER"


class HiveMemory:
    """
    Unified Persistence Layer for SharedBrain V5.0.
    Handles SQLite connections and transactions for the Economy, Resonance, and Residuals.

    Thread-Safe Implementation (SEC-004):
    - Uses threading.RLock for mutual exclusion
    - SQLite EXCLUSIVE transaction mode
    - Connection pooling for performance
    - Deadlock prevention via ordered locking
    - Optimistic lock support for read-heavy workloads
    """

    def __init__(
        self,
        db_path: str = "HIVE_CORE.db",
        isolation_level: IsolationLevel = IsolationLevel.EXCLUSIVE,
        connection_pool_size: int = 5
    ):
        """
        Initialize HiveMemory with concurrency control.

        Args:
            db_path: SQLite database path
            isolation_level: Transaction isolation level
            connection_pool_size: Number of connections in pool
        """
        self.db_path = db_path
        self.isolation_level = isolation_level
        self._global_lock = threading.RLock()
        self._deadlock_lock = DeadlockPreventionLock()
        self._connection_pool: list = []
        self._pool_lock = threading.Lock()

        # Initialize connection pool
        self._init_connection_pool(connection_pool_size)

        # Initialize database schema
        self.init_db()

        logger.info(f"HiveMemory initialized with db={db_path}, "
                   f"isolation={isolation_level.value}, pool_size={connection_pool_size}")

    def _init_connection_pool(self, size: int) -> None:
        """Initialize SQLite connection pool"""
        for _i in range(size):
            conn = sqlite3.connect(
                self.db_path,
                isolation_level='EXCLUSIVE',
                check_same_thread=False
            )
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA journal_mode=WAL")  # WAL mode for better concurrency
            conn.execute("PRAGMA busy_timeout=5000")  # 5 second busy timeout
            self._connection_pool.append(conn)
        logger.debug(f"Initialized connection pool with {size} connections")

    def _get_connection(self) -> sqlite3.Connection:
        """Get connection from pool"""
        with self._pool_lock:
            if self._connection_pool:
                return self._connection_pool.pop()
            # Create new connection if pool is exhausted
            conn = sqlite3.connect(
                self.db_path,
                isolation_level='EXCLUSIVE',
                check_same_thread=False
            )
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA journal_mode=WAL")
            conn.execute("PRAGMA busy_timeout=5000")
            return conn

    def _return_connection(self, conn: sqlite3.Connection) -> None:
        """Return connection to pool"""
        with self._pool_lock:
            self._connection_pool.append(conn)

    @contextlib.contextmanager
    def transaction(self):
        """
        Thread-safe transaction context manager.

        Uses global lock to ensure only one write transaction executes at a time,
        combined with SQLite EXCLUSIVE mode for full concurrency control.

        Yields:
            sqlite3.Cursor: Transaction cursor
        """
        conn = self._get_connection()
        try:
            with self._global_lock:
                cursor = conn.cursor()
                try:
                    yield cursor
                    conn.commit()
                except Exception as e:
                    conn.rollback()
                    logger.error(f"Transaction rolled back: {e}")
                    raise
        finally:
            self._return_connection(conn)

    def init_db(self) -> None:
        """Initialize database schema"""
        with self.transaction() as cursor:
            # Agents Table (EU and Reputation)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS agents (
                    agent_id TEXT PRIMARY KEY,
                    eu_balance REAL DEFAULT 0.0,
                    reputation REAL DEFAULT 0.0,
                    status TEXT DEFAULT 'ACTIVE', -- RFC-015: ACTIVE / HIBERNATING
                    circle INTEGER DEFAULT 4,
                    last_active TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    version INTEGER DEFAULT 0,
                    created_at REAL DEFAULT (strftime('%s', 'now')),
                    updated_at REAL DEFAULT (strftime('%s', 'now'))
                )
            """)

            # Migration check for existing installations
            cursor.execute("PRAGMA table_info(agents)")
            columns = [row[1] for row in cursor.fetchall()]
            if 'status' not in columns:
                cursor.execute("ALTER TABLE agents ADD COLUMN status TEXT DEFAULT 'ACTIVE'")

            # Agent Balances Table (with version for optimistic locking)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS agent_balances (
                    agent_id TEXT PRIMARY KEY,
                    balance REAL DEFAULT 0.0,
                    version INTEGER DEFAULT 0,
                    locked BOOLEAN DEFAULT 0,
                    locked_at REAL,
                    updated_at REAL DEFAULT (strftime('%s', 'now'))
                )
            """)

            # Resonance Buckets Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS resonance_buckets (
                    agent_id TEXT PRIMARY KEY,
                    tokens REAL DEFAULT 0.0,
                    last_refill REAL,
                    version INTEGER DEFAULT 0
                )
            """)

            # Role Residuals Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS role_residuals (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    role_class TEXT,
                    trait TEXT,
                    timestamp REAL
                )
            """)

            # Transactions Log Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS transactions (
                    id TEXT PRIMARY KEY,
                    agent_id TEXT,
                    delta REAL,
                    balance_before REAL,
                    balance_after REAL,
                    timestamp REAL,
                    type TEXT,
                    FOREIGN KEY (agent_id) REFERENCES agent_balances(agent_id)
                )
            """)

            # RFC-010: Economy Logs for Hive Sovereignty
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS economy_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    agent_id TEXT,
                    action TEXT,
                    amount REAL,
                    trace_id TEXT,
                    payload TEXT, -- RFC-015/029: Metadata for suggestions/dividends
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Migration check for payload column
            cursor.execute("PRAGMA table_info(economy_logs)")
            columns = [row[1] for row in cursor.fetchall()]
            if 'payload' not in columns:
                cursor.execute("ALTER TABLE economy_logs ADD COLUMN payload TEXT")

            # RFC-012: GENE Library Persistence
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS genes (
                    gene_id TEXT PRIMARY KEY,
                    name TEXT,
                    type TEXT, -- 'skill', 'persona', 'constraint', 'logic_scaffolding'
                    description TEXT,
                    version TEXT,
                    author TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS gene_fragments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    gene_id TEXT,
                    parent_id TEXT, -- RFC-014: Inheritance support
                    fragment_key TEXT, -- e.g., 'intent_penetration', 'verification', 'logic_scaffolding'
                    content TEXT,
                    signature TEXT, -- RFC-014: Sovereign HMAC signature
                    priority INTEGER DEFAULT 0,
                    FOREIGN KEY (gene_id) REFERENCES genes(gene_id)
                )
            """)

            # Create indexes for performance
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_transactions_agent
                ON transactions(agent_id, timestamp)
            """)

            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_agents_updated
                ON agents(updated_at)
            """)

    def get_balance(self, agent_id: str) -> float | None:
        """
        Get agent balance (thread-safe).

        Args:
            agent_id: Agent identifier

        Returns:
            Current balance, or None if agent doesn't exist
        """
        with self.transaction() as cursor:
            cursor.execute(
                "SELECT balance FROM agent_balances WHERE agent_id = ?",
                (agent_id,)
            )
            row = cursor.fetchone()
            return row[0] if row else None

    def create_agent(self, agent_id: str, initial_balance: float = 0.0) -> None:
        """
        Create new agent (thread-safe).

        Args:
            agent_id: Agent identifier
            initial_balance: Initial balance
        """
        with self.transaction() as cursor:
            cursor.execute("""
                INSERT OR IGNORE INTO agent_balances
                (agent_id, balance, version, updated_at)
                VALUES (?, ?, 0, strftime('%s', 'now'))
            """, (agent_id, initial_balance))

            cursor.execute("""
                INSERT OR IGNORE INTO agents
                (agent_id, eu_balance, reputation, updated_at)
                VALUES (?, ?, 0.0, strftime('%s', 'now'))
            """, (agent_id, initial_balance))

    def update_balance(
        self,
        agent_id: str,
        delta: float,
        check_constraints: bool = True
    ) -> float:
        """
        Thread-safe balance update using pessimistic locking.

        Uses SQLite EXCLUSIVE transaction to prevent concurrent modifications.

        Args:
            agent_id: Agent identifier
            delta: Balance delta (positive to add, negative to subtract)
            check_constraints: Whether to check balance constraints

        Returns:
            New balance after update

        Raises:
            ValueError: If agent doesn't exist
            InsufficientBalanceError: If resulting balance would be negative
        """
        with self.transaction() as cursor:
            # Lock row by updating version first
            cursor.execute("""
                UPDATE agent_balances
                SET version = version + 1
                WHERE agent_id = ?
            """, (agent_id,))

            # Read current balance
            cursor.execute("""
                SELECT balance FROM agent_balances
                WHERE agent_id = ?
            """, (agent_id,))

            row = cursor.fetchone()
            if not row:
                raise ValueError(f"Agent {agent_id} not found")

            current_balance = row[0]
            new_balance = current_balance + delta

            # Check constraints
            if check_constraints and new_balance < 0:
                raise InsufficientBalanceError(
                    f"Agent {agent_id} has insufficient balance: "
                    f"current={current_balance}, delta={delta}"
                )

            # Update balance
            cursor.execute("""
                UPDATE agent_balances
                SET balance = ?,
                    updated_at = strftime('%s', 'now')
                WHERE agent_id = ?
            """, (new_balance, agent_id))

            # Log transaction
            self._log_transaction(
                cursor=cursor,
                agent_id=agent_id,
                delta=delta,
                balance_before=current_balance,
                balance_after=new_balance,
                type="UPDATE"
            )

            logger.debug(f"Balance updated: agent={agent_id}, "
                        f"delta={delta}, new_balance={new_balance}")
            return new_balance

    def transfer(
        self,
        from_agent: str,
        to_agent: str,
        amount: float
    ) -> tuple[float, float]:
        """
        Thread-safe transfer operation with atomicity guarantee.

        Uses deadlock prevention via ordered locking:
        - Locks accounts in alphabetical order to prevent circular wait

        Args:
            from_agent: Sender agent ID
            to_agent: Receiver agent ID
            amount: Transfer amount

        Returns:
            (new_from_balance, new_to_balance)

        Raises:
            ValueError: If either agent doesn't exist
            InsufficientBalanceError: If sender has insufficient balance
        """
        if amount <= 0:
            raise ValueError("Transfer amount must be positive")

        # Use ordered locking to prevent deadlock
        self._deadlock_lock.acquire_ordered(from_agent, to_agent)

        try:
            with self.transaction() as cursor:
                # Lock both accounts by updating version
                cursor.execute("""
                    UPDATE agent_balances
                    SET version = version + 1
                    WHERE agent_id = ?
                """, (from_agent,))
                cursor.execute("""
                    UPDATE agent_balances
                    SET version = version + 1
                    WHERE agent_id = ?
                """, (to_agent,))

                # Read balances
                cursor.execute("""
                    SELECT balance FROM agent_balances
                    WHERE agent_id = ?
                """, (from_agent,))
                from_row = cursor.fetchone()
                if not from_row:
                    raise ValueError(f"Agent {from_agent} not found")

                cursor.execute("""
                    SELECT balance FROM agent_balances
                    WHERE agent_id = ?
                """, (to_agent,))
                to_row = cursor.fetchone()
                if not to_row:
                    raise ValueError(f"Agent {to_agent} not found")

                from_balance = from_row[0]
                to_balance = to_row[0]

                # Check balance
                if from_balance < amount:
                    raise InsufficientBalanceError(
                        f"Agent {from_agent} has insufficient balance: "
                        f"current={from_balance}, required={amount}"
                    )

                # Execute transfer
                new_from_balance = from_balance - amount
                new_to_balance = to_balance + amount

                cursor.execute("""
                    UPDATE agent_balances
                    SET balance = ?,
                        updated_at = strftime('%s', 'now')
                    WHERE agent_id = ?
                """, (new_from_balance, from_agent))

                cursor.execute("""
                    UPDATE agent_balances
                    SET balance = ?,
                        updated_at = strftime('%s', 'now')
                    WHERE agent_id = ?
                """, (new_to_balance, to_agent))

                # Log transactions
                transaction_id = f"txn_{time.time()}_{from_agent}_to_{to_agent}"
                cursor.execute("""
                    INSERT INTO transactions
                    (id, agent_id, delta, balance_before, balance_after,
                     timestamp, type)
                    VALUES (?, ?, ?, ?, ?, strftime('%s', 'now'), 'TRANSFER_OUT')
                """, (transaction_id, from_agent, -amount,
                      from_balance, new_from_balance))

                cursor.execute("""
                    INSERT INTO transactions
                    (id, agent_id, delta, balance_before, balance_after,
                     timestamp, type)
                    VALUES (?, ?, ?, ?, ?, strftime('%s', 'now'), 'TRANSFER_IN')
                """, (transaction_id + "_in", to_agent, amount,
                      to_balance, new_to_balance))

                logger.info(f"Transfer completed: {from_agent} -> {to_agent}, "
                           f"amount={amount}")

                return new_from_balance, new_to_balance

        finally:
            self._deadlock_lock.release_ordered(from_agent, to_agent)

    def update_with_optimistic_lock(
        self,
        agent_id: str,
        update_fn: Callable[[float], float],
        max_retries: int = 3
    ) -> float:
        """
        Update balance using optimistic locking (CAS operation).

        Suitable for read-heavy workloads. Detects conflicts via version
        number and retries.

        Args:
            agent_id: Agent identifier
            update_fn: Function that takes current balance and returns new balance
            max_retries: Maximum retry attempts

        Returns:
            New balance after update

        Raises:
            ConcurrencyError: If max retries exceeded
            ValueError: If agent doesn't exist
        """
        for attempt in range(max_retries):
            with self.transaction() as cursor:
                # Get current value and version
                cursor.execute("""
                    SELECT balance, version FROM agent_balances
                    WHERE agent_id = ?
                """, (agent_id,))

                row = cursor.fetchone()
                if not row:
                    raise ValueError(f"Agent {agent_id} not found")

                current_balance, version = row[0], row[1]

                # Calculate new value
                new_balance = update_fn(current_balance)

                # CAS update with version check
                cursor.execute("""
                    UPDATE agent_balances
                    SET balance = ?, version = version + 1,
                        updated_at = strftime('%s', 'now')
                    WHERE agent_id = ? AND version = ?
                """, (new_balance, agent_id, version))

                if cursor.rowcount == 1:
                    # Update succeeded
                    logger.debug(f"Optimistic update succeeded: agent={agent_id}, "
                                f"attempt={attempt + 1}")
                    return new_balance

                # Update failed due to version conflict, retry
                logger.warning(f"Optimistic update conflict: agent={agent_id}, "
                             f"attempt={attempt + 1}, version={version}")

                if attempt < max_retries - 1:
                    # Exponential backoff
                    time.sleep(0.1 * (2 ** attempt))

        raise ConcurrencyError(
            f"Max retries ({max_retries}) exceeded for agent {agent_id}"
        )

    def _log_transaction(
        self,
        cursor: sqlite3.Cursor,
        agent_id: str,
        delta: float,
        balance_before: float,
        balance_after: float,
        type: str = "UPDATE"
    ) -> None:
        """Log transaction to history"""
        transaction_id = f"txn_{time.time()}_{agent_id}"
        cursor.execute("""
            INSERT INTO transactions
            (id, agent_id, delta, balance_before, balance_after,
             timestamp, type)
            VALUES (?, ?, ?, ?, ?, strftime('%s', 'now'), ?)
        """, (transaction_id, agent_id, delta, balance_before,
              balance_after, type))

    def get_transaction_history(
        self,
        agent_id: str,
        limit: int = 100
    ) -> list:
        """
        Get agent transaction history.

        Args:
            agent_id: Agent identifier
            limit: Maximum number of records to return

        Returns:
            List of transaction records
        """
        with self.transaction() as cursor:
            cursor.execute("""
                SELECT id, agent_id, delta, balance_before, balance_after,
                       timestamp, type
                FROM transactions
                WHERE agent_id = ?
                ORDER BY timestamp DESC
                LIMIT ?
            """, (agent_id, limit))

            return [dict(row) for row in cursor.fetchall()]

    def execute_read(self, query: str, params: tuple = ()) -> list:
        """Execute read query"""
        with self.transaction() as cursor:
            cursor.execute(query, params)
            return [dict(row) for row in cursor.fetchall()]

    def execute_write(self, query: str, params: tuple = ()) -> int:
        """Execute write query, returns affected rows"""
        with self.transaction() as cursor:
            cursor.execute(query, params)
            return cursor.rowcount

    def close(self) -> None:
        """Close connection pool"""
        with self._pool_lock:
            for conn in self._connection_pool:
                conn.close()
            self._connection_pool.clear()
        logger.info("Connection pool closed")
