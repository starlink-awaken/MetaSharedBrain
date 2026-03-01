#!/usr/bin/env python3
"""
测试统计脚本 - 统计所有测试文件的测试用例数量和覆盖情况
"""

import subprocess
import sys
from pathlib import Path


def count_tests_in_file(filepath):
    """统计文件中的测试方法数量"""
    count = 0
    try:
        with open(filepath, encoding='utf-8') as f:
            for line in f:
                if line.strip().startswith('def test_'):
                    count += 1
    except Exception as e:
        print(f"Error reading {filepath}: {e}")
    return count

def main():
    test_dir = Path("/Users/xiamingxing/SharedBrain/tests")

    test_files = [
        "test_exceptions.py",
        "test_system_loader.py",
        "test_pulsar.py",
        "test_governor.py",
        "test_p0_fixes.py",
        "test_governance_check.py",
        "test_task_scanner.py",
        "test_metadata_fixer.py",
    ]

    print("=" * 70)
    print("📊 测试覆盖率统计")
    print("=" * 70)
    print()

    total_tests = 0
    for test_file in test_files:
        filepath = test_dir / test_file
        if filepath.exists():
            count = count_tests_in_file(filepath)
            total_tests += count
            status = "✅" if count > 0 else "⚠️"
            print(f"{status} {test_file:30s} {count:3d} tests")
        else:
            print(f"❌ {test_file:30s} [NOT FOUND]")

    print()
    print("=" * 70)
    print(f"Total: {total_tests} test cases")
    print("=" * 70)
    print()

    # 运行实际测试看通过率
    print("Running pytest...")
    result = subprocess.run(
        [sys.executable, "-m", "pytest", str(test_dir), "-v", "--tb=no", "--co", "-q"],
        capture_output=True,
        text=True,
        cwd="/Users/xiamingxing/SharedBrain"
    )

    # 解析测试收集输出
    for line in result.stdout.split('\n'):
        if 'test session starts' in line.lower() or 'collected' in line.lower():
            print(line)

if __name__ == "__main__":
    main()
