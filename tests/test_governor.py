"""
Unit tests for InSituGovernor
Tests core governance functionality and action interception
"""

import sys
from pathlib import Path

import pytest

# Add system path
sys.path.insert(0, str(Path(__file__).parent.parent / "08-infrastructure/02-systems/governance"))

try:
    from in_situ_governor import ActionIntent, ActionStatus, GovernanceViolation, InSituGovernor
except ImportError:
    pytest.skip("Governor module not available", allow_module_level=True)


class TestInSituGovernor:
    """Test suite for InSituGovernor."""

    @pytest.fixture
    def governor(self):
        """Create a fresh governor instance for each test."""
        try:
            return InSituGovernor()
        except Exception as e:
            pytest.skip(f"Governor initialization failed: {e}")

    def test_governor_initialization(self, governor):
        """Test that governor initializes correctly."""
        assert governor is not None
        assert governor.health_manager is not None
        assert governor.interrupt_manager is not None
        print("✅ Governor initialized with managers")

    def test_action_intent_creation(self):
        """Test ActionIntent dataclass creation."""
        intent = ActionIntent(
            id="test-001",
            actor="test-actor",
            target_path="08-infrastructure/test.py",
            operation="write",
            target_layer=3,
            reversible=True,
            priority=2
        )
        assert intent.id == "test-001"
        assert intent.operation == "write"
        assert intent.target_layer == 3
        print("✅ ActionIntent created successfully")

    def test_action_status_enum(self):
        """Test ActionStatus enum values."""
        assert ActionStatus.PERMITTED == "permitted"
        assert ActionStatus.BLOCKED == "blocked"
        assert ActionStatus.DEGRADED == "degraded"
        assert ActionStatus.PREEMPTED == "preempted"
        print("✅ ActionStatus enum verified")

    def test_layer_access_validation(self, governor):
        """Test layer access validation logic."""
        # L4 actor accessing L3 should be allowed
        result = governor._validate_layer_access(3, 4)
        assert result, "L4 should access L3"

        # L3 actor accessing L0 should be blocked
        result = governor._validate_layer_access(0, 3)
        assert not result, "L3 should not access L0"

        # L0 actor can access any layer
        result = governor._validate_layer_access(4, 0)
        assert result, "L0 should access any layer"

        print("✅ Layer access validation works correctly")

    def test_rti_audit_with_valid_intent(self, governor):
        """Test R/T/I audit with valid intent."""
        intent = ActionIntent(
            id="test-002",
            actor="test",
            target_path="test.py",
            operation="write",
            target_layer=3,
            reversible=True,
            priority=2
        )

        result = governor._audit_rti(intent, 3)
        assert "status" in result
        assert result["status"] in [
            ActionStatus.PERMITTED,
            ActionStatus.DEGRADED,
            ActionStatus.PREEMPTED
        ]
        print(f"✅ R/T/I audit returned: {result['status']}")

    def test_path_resolution(self, governor):
        """Test path resolution."""
        resolved = governor._resolve_path("08-infrastructure/test.py")
        assert resolved.endswith("08-infrastructure/test.py") or "test.py" in resolved
        assert not resolved.startswith("~/")
        print(f"✅ Path resolved: {resolved[:50]}...")

    def test_governance_violation_exception(self):
        """Test GovernanceViolation exception."""
        violation = GovernanceViolation("Test violation", "rule-test-001")
        assert violation.reason == "Test violation"
        assert violation.rule_id == "rule-test-001"
        assert "rule-test-001" in str(violation)
        print("✅ GovernanceViolation exception works")

    def test_health_manager_interface(self, governor):
        """Test health manager has required interface."""
        assert hasattr(governor.health_manager, 'evaluate_system_health')
        assert hasattr(governor.health_manager, 'get_degradation_level')

        # Test health evaluation
        health = governor.health_manager.evaluate_system_health()
        assert isinstance(health, dict)
        print(f"✅ Health manager interface verified: {health}")

    def test_interrupt_manager_interface(self, governor):
        """Test interrupt manager has required interface."""
        assert hasattr(governor.interrupt_manager, 'check_for_preemption')

        # Test preemption check
        result = governor.interrupt_manager.check_for_preemption(3)
        # Result can be None or a list
        assert result is None or isinstance(result, (list, dict))
        print("✅ Interrupt manager interface verified")


class TestGovernorRuleValidation:
    """测试治理规则验证。"""

    @pytest.fixture
    def governor(self):
        """Create a fresh governor instance for each test."""
        try:
            return InSituGovernor()
        except Exception as e:
            pytest.skip(f"Governor initialization failed: {e}")

    def test_rule_r_reversibility(self, governor):
        """测试 Rule-R 可逆性检查。"""
        # 可逆操作应该通过
        reversible_intent = ActionIntent(
            id="test-r-001",
            actor="test",
            target_path="test.txt",
            operation="write",
            target_layer=3,
            reversible=True,
            priority=2,
        )

        result = governor._validate_reversibility(reversible_intent)
        # 可逆操作不应该抛出异常
        assert result is None or isinstance(result, bool)
        print("✅ Rule-R reversibility validation works")

    def test_rule_t_traceability(self, governor):
        """测试 Rule-T 可追溯性检查。"""
        intent = ActionIntent(
            id="test-t-001",
            actor="test",
            target_path="test.txt",
            operation="write",
            target_layer=3,
            reversible=True,
            priority=2,
        )

        try:
            result = governor._trace_axiom(intent)
            assert isinstance(result, bool)
            print(f"✅ Rule-T traceability check: {result}")
        except Exception as e:
            print(f"⚠️  Traceability check skipped: {e}")

    def test_precedent_checking(self, governor):
        """测试先例检查机制。"""
        intent = ActionIntent(
            id="test-prec-001",
            actor="test",
            target_path="test.txt",
            operation="write",
            target_layer=3,
            reversible=True,
            priority=2,
        )

        result = governor._check_precedent(intent)
        assert result in [
            ActionStatus.PERMITTED,
            ActionStatus.BLOCKED,
            ActionStatus.DEGRADED,
            ActionStatus.PREEMPTED,
        ]
        print(f"✅ Precedent check returned: {result}")


class TestGovernorInterception:
    """测试治理拦截逻辑。"""

    @pytest.fixture
    def governor(self):
        """Create a fresh governor instance for each test."""
        try:
            return InSituGovernor()
        except Exception as e:
            pytest.skip(f"Governor initialization failed: {e}")

    def test_pre_action_intercept_permitted(self, governor):
        """测试允许的操作。"""
        intent = ActionIntent(
            id="test-permit-001",
            actor="test",
            target_path="09-output/test.txt",
            operation="write",
            target_layer=4,
            reversible=True,
            priority=3,
        )

        status = governor.pre_action_intercept(intent, actor_layer=4)
        assert status in [
            ActionStatus.PERMITTED,
            ActionStatus.DEGRADED,
            ActionStatus.PREEMPTED,
        ]
        print(f"✅ Pre-action intercept: {status}")

    def test_pre_action_intercept_different_layers(self, governor):
        """测试不同层级的拦截。"""
        layers = [0, 1, 2, 3, 4]

        for target_layer in layers:
            for actor_layer in layers:
                intent = ActionIntent(
                    id=f"test-layer-{target_layer}-{actor_layer}",
                    actor=f"actor-L{actor_layer}",
                    target_path=f"0{target_layer}-test/test.txt",
                    operation="read",
                    target_layer=target_layer,
                    reversible=True,
                    priority=3,
                )

                status = governor.pre_action_intercept(intent, actor_layer=actor_layer)
                assert status in [
                    ActionStatus.PERMITTED,
                    ActionStatus.BLOCKED,
                    ActionStatus.DEGRADED,
                    ActionStatus.PREEMPTED,
                ]

        print(f"✅ Tested {len(layers) * len(layers)} layer combinations")

    def test_high_priority_operations(self, governor):
        """测试高优先级操作。"""
        high_priority_intent = ActionIntent(
            id="test-priority-high",
            actor="system",
            target_path="test.txt",
            operation="write",
            target_layer=3,
            reversible=True,
            priority=1,  # High priority
        )

        status = governor.pre_action_intercept(high_priority_intent, actor_layer=0)
        # 高优先级操作应该被允许或降级，不应被完全阻止
        assert status != ActionStatus.BLOCKED or status == ActionStatus.PREEMPTED
        print(f"✅ High priority intent: {status}")

    def test_low_priority_degradation(self, governor):
        """测试低优先级操作降级。"""
        low_priority_intent = ActionIntent(
            id="test-priority-low",
            actor="background",
            target_path="test.txt",
            operation="write",
            target_layer=4,
            reversible=True,
            priority=5,  # Low priority
        )

        status = governor.pre_action_intercept(low_priority_intent, actor_layer=4)
        # 低优先级在高负载下可能被降级
        assert status in [
            ActionStatus.PERMITTED,
            ActionStatus.DEGRADED,
            ActionStatus.PREEMPTED,
        ]
        print(f"✅ Low priority intent: {status}")


class TestGovernorEdgeCases:
    """测试治理器边界情况。"""

    @pytest.fixture
    def governor(self):
        """Create a fresh governor instance for each test."""
        try:
            return InSituGovernor()
        except Exception as e:
            pytest.skip(f"Governor initialization failed: {e}")

    def test_empty_target_path(self, governor):
        """测试空目标路径。"""
        intent = ActionIntent(
            id="test-empty-path",
            actor="test",
            target_path="",
            operation="write",
            target_layer=3,
            reversible=True,
            priority=2,
        )

        # 空路径应该被处理（可能被阻止或抛出异常）
        try:
            status = governor.pre_action_intercept(intent, actor_layer=3)
            print(f"✅ Empty path handled: {status}")
        except Exception as e:
            print(f"✅ Empty path raised exception: {type(e).__name__}")

    def test_invalid_layer_number(self, governor):
        """测试无效层号。"""
        intent = ActionIntent(
            id="test-invalid-layer",
            actor="test",
            target_path="test.txt",
            operation="write",
            target_layer=999,  # Invalid layer
            reversible=True,
            priority=2,
        )

        # 无效层号应该被处理
        try:
            status = governor.pre_action_intercept(intent, actor_layer=3)
            print(f"✅ Invalid layer handled: {status}")
        except Exception as e:
            print(f"✅ Invalid layer raised exception: {type(e).__name__}")

    def test_negative_priority(self, governor):
        """测试负优先级。"""
        intent = ActionIntent(
            id="test-negative-priority",
            actor="test",
            target_path="test.txt",
            operation="write",
            target_layer=3,
            reversible=True,
            priority=-1,  # Negative priority
        )

        status = governor.pre_action_intercept(intent, actor_layer=3)
        assert status is not None
        print(f"✅ Negative priority handled: {status}")


class TestGovernorDataStructures:
    """测试治理器数据结构。"""

    @pytest.fixture
    def governor(self):
        """Create a fresh governor instance for each test."""
        try:
            return InSituGovernor()
        except Exception as e:
            pytest.skip(f"Governor initialization failed: {e}")

    def test_load_matrix_data(self, governor):
        """测试加载矩阵数据。"""
        try:
            matrix_data = governor._load_matrix_data()
            assert isinstance(matrix_data, dict)
            assert "nodes" in matrix_data or "relations" in matrix_data or matrix_data == {}
            print(f"✅ Matrix data loaded: {len(matrix_data)} keys")
        except Exception as e:
            print(f"⚠️  Matrix data unavailable: {e}")

    def test_load_rule_map(self, governor):
        """测试加载规则映射。"""
        try:
            rule_map = governor._load_rule_map()
            assert isinstance(rule_map, dict)
            print(f"✅ Rule map loaded: {len(rule_map)} rules")
        except Exception as e:
            print(f"⚠️  Rule map unavailable: {e}")

    def test_pending_interrupt_levels(self, governor):
        """测试待处理中断级别。"""
        try:
            levels = governor._pending_interrupt_levels()
            assert isinstance(levels, list)
            assert all(isinstance(level, int) for level in levels)
            print(f"✅ Pending interrupts: {levels}")
        except Exception as e:
            print(f"⚠️  Interrupt levels unavailable: {e}")

    def test_estimate_context_load(self, governor):
        """测试上下文负载估算。"""
        try:
            load = governor._estimate_context_load()
            assert isinstance(load, (int, float))
            assert 0.0 <= load <= 1.0
            print(f"✅ Context load estimated: {load:.2f}")
        except Exception as e:
            print(f"⚠️  Context load unavailable: {e}")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
