"""
🤖 AGE (Autonomous Governance Engine)
Unified policy-driven governance framework for SharedBrain.

Version: 0.1.0 (Phase 1 - Foundation)
RFC: RFC-036
Layer: L0
"""

__version__ = "0.1.0"
__author__ = "@Prime, @Architect"
__status__ = "Phase 1 - Foundation"

from .capability_manager import CapabilityManager
from .execution_engine import ExecutionEngine
from .policy_engine import PolicyEngine
from .scheduler import Scheduler

__all__ = [
    "PolicyEngine",
    "Scheduler",
    "CapabilityManager",
    "ExecutionEngine",
]
