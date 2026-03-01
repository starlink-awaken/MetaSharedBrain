"""
HiveMemory 并发压力测试脚本
SEC-004 验证测试

测试场景:
1. 并发压力测试 (1000 TPS)
2. EU 双花攻击测试
3. 转账原子性测试
4. 死锁预防测试
5. 性能基准测试
"""

import logging
import os
import random
import statistics
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from concurrent_hive_memory import ConcurrencyError, ConcurrentHiveMemory, InsufficientBalanceError

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@dataclass
class TestResult:
    """测试结果"""
    name: str
    success: bool
    duration: float
    tps: float = 0.0
    error_count: int = 0
    details: str = ""


class StressTester:
    """并发压力测试器"""

    def __init__(self, db_path: str = ":memory:"):
        self.db_path = db_path
        self.hive: ConcurrentHiveMemory = None

    def setup(self, num_agents: int = 100, initial_balance: float = 10000.0):
        """设置测试环境"""
        self.hive = ConcurrentHiveMemory(db_path=self.db_path)

        # 创建测试 Agent
        for i in range(num_agents):
            agent_id = f"agent_{i:04d}"
            self.hive.create_agent(agent_id, initial_balance)

        logger.info(f"Setup complete: {num_agents} agents created")

    def teardown(self):
        """清理测试环境"""
        if self.hive:
            self.hive.close()

    def run_concurrent_transfers(
        self,
        num_threads: int = 50,
        num_transfers: int = 1000
    ) -> TestResult:
        """
        并发转账压力测试

        模拟多个线程同时进行转账操作
        """
        logger.info(f"Starting concurrent transfer test: "
                   f"threads={num_threads}, transfers={num_transfers}")

        errors = []
        success_count = [0]  # 使用列表避免闭包问题
        start_time = time.time()
        lock = threading.Lock()

        def transfer_task(thread_id: int) -> bool:
            """单线程转账任务"""
            local_success = True
            for _i in range(num_transfers // num_threads):
                from_id = f"agent_{random.randint(0, 99):04d}"
                to_id = f"agent_{random.randint(0, 99):04d}"

                if from_id == to_id:
                    continue

                try:
                    amount = random.uniform(1.0, 100.0)
                    self.hive.transfer(from_id, to_id, amount)
                    with lock:
                        success_count[0] += 1
                except InsufficientBalanceError:
                    # 余额不足是预期内的错误
                    pass
                except Exception as e:
                    errors.append(f"Thread {thread_id}: {e}")
                    local_success = False

            return local_success

        with ThreadPoolExecutor(max_workers=num_threads) as executor:
            futures = [
                executor.submit(transfer_task, i)
                for i in range(num_threads)
            ]

            for future in as_completed(futures):
                try:
                    future.result()
                except Exception as e:
                    errors.append(str(e))

        duration = time.time() - start_time
        tps = num_transfers / duration if duration > 0 else 0

        return TestResult(
            name="Concurrent Transfer Stress Test",
            success=len(errors) == 0,
            duration=duration,
            tps=tps,
            error_count=len(errors),
            details=f"Success: {success_count[0]}/{num_transfers}, Errors: {errors[:5]}"
        )

    def run_double_spend_test(self) -> TestResult:
        """
        EU 双花攻击测试

        尝试同时从同一账户转出超过余额的资金
        """
        logger.info("Starting double-spend attack test")

        # 创建测试账户
        attacker_id = "attacker_001"
        self.hive.create_agent(attacker_id, 1000.0)
        self.hive.create_agent("victim_001", 0.0)
        self.hive.create_agent("victim_002", 0.0)

        errors = []
        success_count = 0
        start_time = time.time()

        def try_double_spend(trial: int) -> bool:
            """尝试双花攻击"""
            nonlocal success_count

            def transfer_to_victim1():
                try:
                    self.hive.transfer(attacker_id, "victim_001", 900.0)
                    return True
                except InsufficientBalanceError:
                    return False

            def transfer_to_victim2():
                try:
                    self.hive.transfer(attacker_id, "victim_002", 900.0)
                    return True
                except InsufficientBalanceError:
                    return False

            # 并发执行两个转账
            with ThreadPoolExecutor(max_workers=2) as executor:
                f1 = executor.submit(transfer_to_victim1)
                f2 = executor.submit(transfer_to_victim2)

                r1 = f1.result()
                r2 = f2.result()

            # 双花攻击成功条件：两个转账都成功
            # 这应该永远不会发生
            if r1 and r2:
                errors.append(f"Double spend succeeded in trial {trial}!")
                return False
            else:
                success_count += 1
                return True

        # 执行 100 次双花尝试
        for i in range(100):
            try_double_spend(i)

        duration = time.time() - start_time

        # 检查攻击者余额
        final_balance = self.hive.get_balance(attacker_id)

        return TestResult(
            name="Double-Spend Attack Prevention Test",
            success=len(errors) == 0,
            duration=duration,
            tps=100 / duration if duration > 0 else 0,
            error_count=len(errors),
            details=f"Prevented: {success_count}/100, Final balance: {final_balance}"
        )

    def run_atomicity_test(self) -> TestResult:
        """
        转账原子性测试

        验证转账操作要么完全成功，要么完全失败
        """
        logger.info("Starting transfer atomicity test")

        agent_a = "atomic_agent_a"
        agent_b = "atomic_agent_b"

        self.hive.create_agent(agent_a, 5000.0)
        self.hive.create_agent(agent_b, 5000.0)

        errors = []
        expected_total = 10000.0  # A + B 应该始终等于这个值

        def transfer_and_check():
            """转账并检查总额"""
            amount = random.uniform(10.0, 100.0)

            try:
                # 随机方向转账
                if random.random() > 0.5:
                    self.hive.transfer(agent_a, agent_b, amount)
                else:
                    self.hive.transfer(agent_b, agent_a, amount)

                # 检查总额
                balance_a = self.hive.get_balance(agent_a)
                balance_b = self.hive.get_balance(agent_b)
                total = balance_a + balance_b

                if abs(total - expected_total) > 0.01:
                    errors.append(f"Total mismatch: {total} != {expected_total}")

            except Exception as e:
                errors.append(str(e))

        # 并发执行 500 次转账
        with ThreadPoolExecutor(max_workers=20) as executor:
            futures = [executor.submit(transfer_and_check) for _ in range(500)]
            for future in as_completed(futures):
                try:
                    future.result()
                except Exception as e:
                    errors.append(str(e))

        # 最终检查
        final_a = self.hive.get_balance(agent_a)
        final_b = self.hive.get_balance(agent_b)

        return TestResult(
            name="Transfer Atomicity Test",
            success=len(errors) == 0 and abs(final_a + final_b - expected_total) < 0.01,
            duration=0,
            details=f"Final: A={final_a}, B={final_b}, Total={final_a + final_b}"
        )

    def run_deadlock_test(self) -> TestResult:
        """
        死锁预防测试

        创建可能导致死锁的场景并验证不会发生
        """
        logger.info("Starting deadlock prevention test")

        # 创建两个 Agent
        agent_x = "deadlock_x"
        agent_y = "deadlock_y"

        self.hive.create_agent(agent_x, 10000.0)
        self.hive.create_agent(agent_y, 10000.0)

        errors = []
        success_count = 0
        start_time = time.time()

        def circular_transfer(direction: int):
            """循环转账尝试"""
            nonlocal success_count

            try:
                if direction == 0:
                    # X -> Y
                    self.hive.transfer(agent_x, agent_y, 100.0)
                else:
                    # Y -> X
                    self.hive.transfer(agent_y, agent_x, 100.0)
                success_count += 1
            except Exception as e:
                errors.append(str(e))

        # 大量并发循环转账
        with ThreadPoolExecutor(max_workers=50) as executor:
            futures = [
                executor.submit(circular_transfer, i % 2)
                for i in range(200)
            ]

            for future in as_completed(futures):
                try:
                    future.result()
                except Exception as e:
                    errors.append(str(e))

        duration = time.time() - start_time

        return TestResult(
            name="Deadlock Prevention Test",
            success=len(errors) == 0,
            duration=duration,
            tps=200 / duration if duration > 0 else 0,
            error_count=len(errors),
            details=f"Completed: {success_count}/200"
        )

    def run_optimistic_lock_test(self) -> TestResult:
        """
        乐观锁测试

        测试基于版本号的乐观锁机制
        """
        logger.info("Starting optimistic lock test")

        agent_id = "optimistic_agent"
        self.hive.create_agent(agent_id, 10000.0)

        errors = []
        success_count = 0

        def optimistic_update():
            nonlocal success_count
            try:
                self.hive.update_with_optimistic_lock(
                    agent_id,
                    lambda bal: bal + random.uniform(-10, 10),
                    max_retries=5
                )
                success_count += 1
            except ConcurrencyError:
                # 并发冲突是预期内的
                pass
            except Exception as e:
                errors.append(str(e))

        # 并发执行乐观锁更新
        with ThreadPoolExecutor(max_workers=30) as executor:
            futures = [executor.submit(optimistic_update) for _ in range(300)]
            for future in as_completed(futures):
                try:
                    future.result()
                except Exception as e:
                    errors.append(str(e))

        return TestResult(
            name="Optimistic Lock Test",
            success=len(errors) == 0,
            duration=0,
            details=f"Success: {success_count}/300"
        )

    def run_benchmark(self) -> TestResult:
        """
        性能基准测试

        测量基础操作的延迟和吞吐量
        """
        logger.info("Starting performance benchmark")

        agent_id = "benchmark_agent"
        self.hive.create_agent(agent_id, 100000.0)

        # 测试读取延迟
        read_latencies = []
        for _ in range(1000):
            start = time.perf_counter()
            self.hive.get_balance(agent_id)
            read_latencies.append(time.perf_counter() - start)

        # 测试写入延迟
        write_latencies = []
        for _ in range(100):
            start = time.perf_counter()
            self.hive.update_balance(agent_id, random.uniform(-10, 10))
            write_latencies.append(time.perf_counter() - start)

        # 测试转账延迟
        transfer_latencies = []
        self.hive.create_agent("bench_target", 0.0)
        for _ in range(100):
            start = time.perf_counter()
            self.hive.transfer(agent_id, "bench_target", 1.0)
            self.hive.transfer("bench_target", agent_id, 1.0)  # 转回
            transfer_latencies.append(time.perf_counter() - start)

        return TestResult(
            name="Performance Benchmark",
            success=True,
            duration=0,
            details=(
                f"Read: avg={statistics.mean(read_latencies)*1000:.3f}ms, "
                f"p95={sorted(read_latencies)[950]*1000:.3f}ms | "
                f"Write: avg={statistics.mean(write_latencies)*1000:.3f}ms, "
                f"p95={sorted(write_latencies)[95]*1000:.3f}ms | "
                f"Transfer: avg={statistics.mean(transfer_latencies)*1000:.3f}ms, "
                f"p95={sorted(transfer_latencies)[95]*1000:.3f}ms"
            )
        )

    def run_all_tests(self) -> list[TestResult]:
        """运行所有测试"""
        results = []

        # 1. 并发压力测试
        results.append(self.run_concurrent_transfers(num_threads=50, num_transfers=1000))

        # 2. 双花攻击测试
        results.append(self.run_double_spend_test())

        # 3. 原子性测试
        results.append(self.run_atomicity_test())

        # 4. 死锁预防测试
        results.append(self.run_deadlock_test())

        # 5. 乐观锁测试
        results.append(self.run_optimistic_lock_test())

        # 6. 性能基准测试
        results.append(self.run_benchmark())

        return results


def print_report(results: list[TestResult]):
    """打印测试报告"""
    print("\n" + "=" * 80)
    print("HiveMemory 并发控制测试报告")
    print("=" * 80)

    for result in results:
        status = "PASS" if result.success else "FAIL"
        print(f"\n[{status}] {result.name}")
        print(f"  Duration: {result.duration:.3f}s")
        print(f"  TPS: {result.tps:.2f}")
        print(f"  Errors: {result.error_count}")
        print(f"  Details: {result.details}")

    # 汇总
    passed = sum(1 for r in results if r.success)
    total = len(results)

    print("\n" + "=" * 80)
    print(f"总计：{passed}/{total} 测试通过")

    if passed == total:
        print("✅ 所有测试通过！HiveMemory 并发控制验证成功")
    else:
        print("❌ 部分测试失败，请检查日志")
    print("=" * 80)


def main():
    """主函数"""
    logger.info("HiveMemory Stress Test Starting...")

    # 使用文件数据库以便调试
    db_path = "stress_test_hive.db"

    # 如果数据库已存在，删除它
    if os.path.exists(db_path):
        os.remove(db_path)

    tester = StressTester(db_path=db_path)

    try:
        # 设置环境
        tester.setup(num_agents=100, initial_balance=10000.0)

        # 运行所有测试
        results = tester.run_all_tests()

        # 打印报告
        print_report(results)

        return all(r.success for r in results)

    finally:
        tester.teardown()
        # 清理测试数据库
        if os.path.exists(db_path):
            os.remove(db_path)


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
