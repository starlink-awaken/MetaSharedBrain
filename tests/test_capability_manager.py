"""
Test Capability Manager
"""


import pytest
from age.capability import Capability
from age.capability_manager import CapabilityManager
from age.models import CapabilityMetadata, ExecutionContext, ExecutionResult, HealthStatus


class MockCapability(Capability):
    """Mock capability for testing"""

    def __init__(self, name='mock', healthy=True):
        self.name = name
        self.healthy = healthy
        self.loaded = False
        self.unloaded = False

    def execute(self, context: ExecutionContext) -> ExecutionResult:
        return ExecutionResult(success=True)

    def validate(self, config: dict) -> bool:
        return True

    def get_metadata(self) -> CapabilityMetadata:
        return CapabilityMetadata(
            name=self.name,
            version='1.0.0',
            description='Mock capability'
        )

    def on_load(self) -> None:
        self.loaded = True

    def on_unload(self) -> None:
        self.unloaded = True

    def health_check(self) -> bool:
        return self.healthy


def test_capability_manager_register():
    """Test registering capability"""
    manager = CapabilityManager()
    capability = MockCapability()

    manager.register(capability)

    assert 'mock' in manager.capabilities
    assert capability.loaded


def test_capability_manager_unregister():
    """Test unregistering capability"""
    manager = CapabilityManager()
    capability = MockCapability()

    manager.register(capability)
    manager.unregister('mock')

    assert 'mock' not in manager.capabilities
    assert capability.unloaded


def test_capability_manager_get():
    """Test getting capability"""
    manager = CapabilityManager()
    capability = MockCapability()

    manager.register(capability)

    result = manager.get('mock')
    assert result == capability

    result = manager.get('nonexistent')
    assert result is None


def test_capability_manager_health_check():
    """Test health check"""
    manager = CapabilityManager()

    healthy_cap = MockCapability('healthy', healthy=True)
    unhealthy_cap = MockCapability('unhealthy', healthy=False)

    manager.register(healthy_cap)
    manager.register(unhealthy_cap)

    results = manager.health_check()

    assert results['healthy'] == HealthStatus.HEALTHY
    assert results['unhealthy'] == HealthStatus.DEGRADED


def test_capability_manager_list():
    """Test listing capabilities"""
    manager = CapabilityManager()

    cap1 = MockCapability('cap1')
    cap2 = MockCapability('cap2')

    manager.register(cap1)
    manager.register(cap2)

    capabilities = manager.list_capabilities()

    assert len(capabilities) == 2
    assert any(c['name'] == 'cap1' for c in capabilities)
    assert any(c['name'] == 'cap2' for c in capabilities)


def test_capability_manager_dependency_check():
    """Test dependency checking"""
    manager = CapabilityManager()

    # Create capability with dependency
    class DependentCapability(MockCapability):
        def get_metadata(self) -> CapabilityMetadata:
            return CapabilityMetadata(
                name='dependent',
                version='1.0.0',
                description='Dependent capability',
                dependencies=['mock']
            )

    # Should fail without dependency
    dependent = DependentCapability('dependent')
    with pytest.raises(ValueError):
        manager.register(dependent)

    # Should succeed with dependency
    manager.register(MockCapability('mock'))
    manager.register(dependent)

    assert 'dependent' in manager.capabilities


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
