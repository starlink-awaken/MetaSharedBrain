"""
Concurrent HiveMemory - Thread-Safe Implementation for SharedBrain V5.0
SEC-004: HiveMemory 并发控制修复

实现线程安全的 SQLite 访问，防止 EU 双花攻击和数据竞争。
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
            # 发生异常时释放已获取的锁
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


class ConcurrentHiveMemory:
    """
    线程安全的 HiveMemory 实现

    特性:
    - 悲观锁 (行级 FOR UPDATE 锁定)
    - 乐观锁 (基于版本号的 CAS 操作)
    - 死锁预防 (有序锁定)
    - 转账原子性
    - 交易审计日志

    线程安全保证:
    - 使用 threading.Lock 实现互斥访问
    - SQLite 排他锁模式 (isolation_level='EXCLUSIVE')
    - 事务回滚保护
    """

    def __init__(
        self,
        db_path: str = "hive_memory.db",
        isolation_level: IsolationLevel = IsolationLevel.EXCLUSIVE,
        connection_pool_size: int = 5
    ):
        """
        初始化并发 HiveMemory

        Args:
            db_path: SQLite 数据库路径
            isolation_level: 事务隔离级别
            connection_pool_size: 连接池大小
        """
        self.db_path = db_path
        self.isolation_level = isolation_level
        self._global_lock = threading.RLock()
        self._deadlock_lock = DeadlockPreventionLock()
        self._connection_pool: list = []
        self._pool_lock = threading.Lock()

        # 初始化连接池
        self._init_connection_pool(connection_pool_size)

        # 初始化数据库
        self.init_db()

        logger.info(f"ConcurrentHiveMemory initialized with db={db_path}, "
                   f"isolation={isolation_level.value}, pool_size={connection_pool_size}")

    def _init_connection_pool(self, size: int) -> None:
        """初始化 SQLite 连接池"""
        for _i in range(size):
            conn = sqlite3.connect(
                self.db_path,
                isolation_level='EXCLUSIVE',
                check_same_thread=False
            )
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA journal_mode=WAL")  # WAL 模式提高并发性
            conn.execute("PRAGMA busy_timeout=5000")  # 5 秒忙等待超时
            self._connection_pool.append(conn)
        logger.debug(f"Initialized connection pool with {size} connections")

    def _get_connection(self) -> sqlite3.Connection:
        """从连接池获取连接"""
        with self._pool_lock:
            if self._connection_pool:
                return self._connection_pool.pop()
            # 连接池耗尽时创建新连接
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
        """归还连接到连接池"""
        with self._pool_lock:
            self._connection_pool.append(conn)

    @contextlib.contextmanager
    def transaction(self):
        """
        线程安全的事务上下文管理器

        使用全局锁保证同一时间只有一个事务在执行写操作，
        配合 SQLite 的排他锁实现完整的并发控制。

        Yields:
            sqlite3.Cursor: 事务游标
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
        """初始化数据库表结构"""
        with self.transaction() as cursor:
            # Agents 表 (EU 和 Reputation)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS agents (
                    agent_id TEXT PRIMARY KEY,
                    eu_balance REAL DEFAULT 0.0,
                    reputation REAL DEFAULT 0.0,
                    version INTEGER DEFAULT 0,
                    created_at REAL DEFAULT (strftime('%s', 'now')),
                    updated_at REAL DEFAULT (strftime('%s', 'now'))
                )
            """)

            # Agent 余额表 (带行级锁支持)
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

            # Resonance Buckets 表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS resonance_buckets (
                    agent_id TEXT PRIMARY KEY,
                    tokens REAL DEFAULT 0.0,
                    last_refill REAL,
                    version INTEGER DEFAULT 0
                )
            """)

            # Role Residuals 表
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS role_residuals (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    role_class TEXT,
                    trait TEXT,
                    timestamp REAL
                )
            """)

            # 交易日志表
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

            # 创建索引提高查询性能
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
        获取 Agent 余额 (线程安全)

        Args:
            agent_id: Agent 标识

        Returns:
            当前余额，如果 Agent 不存在返回 None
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
        创建新 Agent (线程安全)

        Args:
            agent_id: Agent 标识
            initial_balance: 初始余额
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
        线程安全的余额更新 (悲观锁实现)

        使用 SQLite 排他事务锁定，防止并发修改导致的数据竞争。
        注意：SQLite 不支持 FOR UPDATE 语法，使用 EXCLUSIVE 事务模式替代。

        Args:
            agent_id: Agent 标识
            delta: 余额变化量 (正数增加，负数减少)
            check_constraints: 是否检查余额约束 (不能为负)

        Returns:
            更新后的余额

        Raises:
            ValueError: Agent 不存在
            InsufficientBalanceError: 余额不足
        """
        with self.transaction() as cursor:
            # SQLite 使用排他事务实现行级锁定效果
            # 先执行 UPDATE 锁定行，再 SELECT 读取
            cursor.execute("""
                UPDATE agent_balances
                SET version = version + 1
                WHERE agent_id = ?
            """, (agent_id,))

            # 读取当前余额
            cursor.execute("""
                SELECT balance FROM agent_balances
                WHERE agent_id = ?
            """, (agent_id,))

            row = cursor.fetchone()
            if not row:
                raise ValueError(f"Agent {agent_id} not found")

            current_balance = row[0]
            new_balance = current_balance + delta

            # 检查约束
            if check_constraints and new_balance < 0:
                raise InsufficientBalanceError(
                    f"Agent {agent_id} has insufficient balance: "
                    f"current={current_balance}, delta={delta}"
                )

            # 更新实际余额
            cursor.execute("""
                UPDATE agent_balances
                SET balance = ?,
                    updated_at = strftime('%s', 'now')
                WHERE agent_id = ?
            """, (new_balance, agent_id))

            # 记录交易日志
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
        线程安全的转账操作 (原子性保证)

        使用死锁预防机制:
        - 按 Agent ID 字典序排序后锁定，避免循环等待

        使用 SQLite 排他事务锁定保证:
        - 转账原子性
        - 防止双花攻击

        Args:
            from_agent: 转出方 Agent ID
            to_agent: 转入方 Agent ID
            amount: 转账金额

        Returns:
            (转出方新余额，转入方新余额)

        Raises:
            ValueError: Agent 不存在
            InsufficientBalanceError: 余额不足
        """
        if amount <= 0:
            raise ValueError("Transfer amount must be positive")

        # 使用有序锁定预防死锁
        self._deadlock_lock.acquire_ordered(from_agent, to_agent)

        try:
            with self.transaction() as cursor:
                # SQLite 使用 UPDATE 锁定行 (替代 FOR UPDATE)
                # 先锁定双方账户 (通过更新版本号)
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

                # 读取余额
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

                # 检查余额
                if from_balance < amount:
                    raise InsufficientBalanceError(
                        f"Agent {from_agent} has insufficient balance: "
                        f"current={from_balance}, required={amount}"
                    )

                # 执行转账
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

                # 记录交易日志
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
        使用乐观锁更新余额 (CAS 操作)

        适用于读多写少场景，通过版本号检测冲突并重试。

        Args:
            agent_id: Agent 标识
            update_fn: 更新函数，接收当前余额返回新余额
            max_retries: 最大重试次数

        Returns:
            更新后的余额

        Raises:
            ConcurrencyError: 超过最大重试次数
            ValueError: Agent 不存在
        """
        for attempt in range(max_retries):
            with self.transaction() as cursor:
                # 获取当前值和版本号
                cursor.execute("""
                    SELECT balance, version FROM agent_balances
                    WHERE agent_id = ?
                """, (agent_id,))

                row = cursor.fetchone()
                if not row:
                    raise ValueError(f"Agent {agent_id} not found")

                current_balance, version = row[0], row[1]

                # 计算新值
                new_balance = update_fn(current_balance)

                # CAS 更新 (带版本号检查)
                cursor.execute("""
                    UPDATE agent_balances
                    SET balance = ?, version = version + 1,
                        updated_at = strftime('%s', 'now')
                    WHERE agent_id = ? AND version = ?
                """, (new_balance, agent_id, version))

                if cursor.rowcount == 1:
                    # 更新成功
                    logger.debug(f"Optimistic update succeeded: agent={agent_id}, "
                                f"attempt={attempt + 1}")
                    return new_balance

                # 更新失败，版本号冲突，重试
                logger.warning(f"Optimistic update conflict: agent={agent_id}, "
                             f"attempt={attempt + 1}, version={version}")

                if attempt < max_retries - 1:
                    # 指数退避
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
        """记录交易日志"""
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
        获取 Agent 交易历史

        Args:
            agent_id: Agent 标识
            limit: 返回记录数限制

        Returns:
            交易记录列表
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
        """执行读查询"""
        with self.transaction() as cursor:
            cursor.execute(query, params)
            return [dict(row) for row in cursor.fetchall()]

    def execute_write(self, query: str, params: tuple = ()) -> int:
        """执行写查询，返回受影响的行数"""
        with self.transaction() as cursor:
            cursor.execute(query, params)
            return cursor.rowcount

    def close(self) -> None:
        """关闭连接池"""
        with self._pool_lock:
            for conn in self._connection_pool:
                conn.close()
            self._connection_pool.clear()
        logger.info("Connection pool closed")


# 向后兼容的别名
HiveMemory = ConcurrentHiveMemory
