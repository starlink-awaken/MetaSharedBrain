#!/usr/bin/env python3
"""
Verification script for P1-2: Layer Access Logic Fix

This script verifies that the layer access control in file_rule.py
follows the correct principle:
- Higher layer (smaller index) can access lower layer (larger index)
- Lower layer needs permission to access higher layer
"""

import os
import sys

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../")))


# Import the FileRuleEngine
try:
    from governance.constraints.file_rule import LAYER_MAP, FileRuleEngine
except ImportError:
    # Try alternative import path
    sys.path.append(
        os.path.abspath(os.path.join(os.path.dirname(__file__), "../08-infrastructure/02-systems/governance/"))
    )
    from constraints.file_rule import LAYER_MAP, FileRuleEngine


def test_layer_mapping():
    """Test that layer mapping is correctly defined."""
    print("\n=== Test 1: Layer Mapping Definition ===")

    expected = {
        "00-origin": -2,
        "01-philosophy": -1,
        "02-heaven": 0,
        "03-vision": 1,
        "04-governance": 2,
        "05-actors": 3,
        "06-context": 3,
    }

    for prefix, expected_layer in expected.items():
        actual = LAYER_MAP.get(prefix)
        status = "✅" if actual == expected_layer else "❌"
        print(f"  {status} {prefix} -> L{actual} (expected L{expected_layer})")
        assert actual == expected_layer, f"Layer mapping for {prefix} is {actual}, expected {expected_layer}"

    print("  All layer mappings correct!")
    return True


def test_get_layer_from_path():
    """Test the _get_layer_from_path method."""
    print("\n=== Test 2: _get_layer_from_path Method ===")

    engine = FileRuleEngine("/tmp")

    test_cases = [
        ("00-origin/01-meta/soul.md", -2),
        ("01-philosophy/02-dimensions/index.md", -1),
        ("02-heaven/03-constraint/rules.md", 0),
        ("03-vision/01-mission/mission.md", 1),
        ("04-governance/03-standards/protocol.md", 2),
        ("05-actors/01-board/board.md", 3),
        ("06-context/30-areas/rfc/active/test.md", 3),
        ("07-memory/01-state/db.json", 4),  # Default L4
        ("08-infrastructure/01-hive/config.yaml", 4),  # Default L4
        ("09-output/01-reports/report.md", 4),  # Default L4
    ]

    all_passed = True
    for filepath, expected_layer in test_cases:
        actual = engine._get_layer_from_path(filepath)
        status = "✅" if actual == expected_layer else "❌"
        print(f"  {status} {filepath} -> L{actual} (expected L{expected_layer})")
        if actual != expected_layer:
            all_passed = False
            print(f"      ❌ FAIL: Expected L{expected_layer}, got L{actual}")

    return all_passed


def test_validate_access_downward():
    """Test that higher layer can access lower layer (downward flow)."""
    print("\n=== Test 3: Downward Access (Higher -> Lower) ===")

    engine = FileRuleEngine("/tmp")

    # Test cases: (actor_layer, target_filepath, should_allow)
    test_cases = [
        # L0 can access all lower layers
        (0, "02-heaven/01-constitution/soul.md", True),
        (0, "03-vision/01-mission/mission.md", True),
        (0, "04-governance/03-standards/test.md", True),
        (0, "05-actors/01-board/board.md", True),
        (0, "07-memory/01-state/data.json", True),

        # L1 can access L2-L4
        (1, "04-governance/03-standards/test.md", True),
        (1, "05-actors/01-board/board.md", True),
        (1, "07-memory/01-state/data.json", True),

        # L2 can access L3-L4
        (2, "05-actors/01-board/board.md", True),
        (2, "07-memory/01-state/data.json", True),

        # L3 can access L4
        (3, "07-memory/01-state/data.json", True),
    ]

    all_passed = True
    for actor_layer, target_path, should_allow in test_cases:
        result = engine.validate_access(target_path, actor_layer)
        status = "✅" if result == should_allow else "❌"
        print(f"  {status} L{actor_layer} -> {target_path}: {'ALLOW' if result else 'DENY'} (expected {'ALLOW' if should_allow else 'DENY'})")
        if result != should_allow:
            all_passed = False
            print(f"      ❌ FAIL: Expected {should_allow}, got {result}")

    return all_passed


def test_validate_access_upward():
    """Test that lower layer cannot access higher layer without permission."""
    print("\n=== Test 4: Upward Access (Lower -> Higher) ===")

    engine = FileRuleEngine("/tmp")

    # Test cases: (actor_layer, target_filepath, should_allow)
    test_cases = [
        # L4 cannot access L0-L3
        (4, "02-heaven/01-constitution/soul.md", False),
        (4, "03-vision/01-mission/mission.md", False),
        (4, "04-governance/03-standards/test.md", False),
        (4, "05-actors/01-board/board.md", False),

        # L3 cannot access L0-L2
        (3, "02-heaven/01-constitution/soul.md", False),
        (3, "03-vision/01-mission/mission.md", False),
        (3, "04-governance/03-standards/test.md", False),

        # L2 cannot access L0-L1
        (2, "02-heaven/01-constitution/soul.md", False),
        (2, "03-vision/01-mission/mission.md", False),

        # L1 cannot access L0 (the key fix!)
        (1, "02-heaven/01-constitution/soul.md", False),

        # L0 can access L0
        (0, "02-heaven/01-constitution/soul.md", True),
    ]

    all_passed = True
    for actor_layer, target_path, should_allow in test_cases:
        result = engine.validate_access(target_path, actor_layer)
        status = "✅" if result == should_allow else "❌"
        print(f"  {status} L{actor_layer} -> {target_path}: {'ALLOW' if result else 'DENY'} (expected {'ALLOW' if should_allow else 'DENY'})")
        if result != should_allow:
            all_passed = False
            print(f"      ❌ FAIL: Expected {should_allow}, got {result}")

    return all_passed


def test_original_bug_fixed():
    """Test the specific bug that was fixed."""
    print("\n=== Test 5: Original Bug Verification (P1-2) ===")

    engine = FileRuleEngine("/tmp")

    # This was the original bug:
    # if filepath.startswith("02-heaven"):
    #     return actor_layer <= 1  # This allowed L1 to access L0!

    # Now it should correctly deny L1 access to 02-heaven (L0)
    result = engine.validate_access("02-heaven/01-constitution/soul.md", actor_layer=1)

    if result:
        print("  ❌ FAIL: L1 can still access 02-heaven (BUG NOT FIXED)")
        return False
    else:
        print("  ✅ PASS: L1 correctly DENIED from accessing 02-heaven")
        print("      (Before fix: actor_layer <= 1 would return True for L1)")
        return True


def main():
    """Run all verification tests."""
    print("=" * 60)
    print("P1-2 Layer Access Logic Fix - Verification")
    print("=" * 60)

    results = []

    results.append(("Layer Mapping", test_layer_mapping()))
    results.append(("_get_layer_from_path", test_get_layer_from_path()))
    results.append(("Downward Access", test_validate_access_downward()))
    results.append(("Upward Access", test_validate_access_upward()))
    results.append(("Original Bug Fixed", test_original_bug_fixed()))

    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)

    all_passed = True
    for name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"  {status}: {name}")
        if not passed:
            all_passed = False

    print("=" * 60)

    if all_passed:
        print("\n🎉 ALL TESTS PASSED - P1-2 FIX VERIFIED!")
        return 0
    else:
        print("\n❌ SOME TESTS FAILED - FIX NEEDS REVISION")
        return 1


if __name__ == "__main__":
    sys.exit(main())
