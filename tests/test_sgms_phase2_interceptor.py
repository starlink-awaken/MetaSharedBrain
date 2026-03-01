import os
import sys
import unittest
from pathlib import Path

# Setup environment
ROOT_DIR = Path(__file__).parent.parent.resolve()
sys.path.insert(0, str(ROOT_DIR / "10-support/03-bridge"))
sys.path.insert(0, str(ROOT_DIR / "08-infrastructure/02-systems/cortex"))
sys.path.insert(0, str(ROOT_DIR / "04-governance/03-standards"))
sys.path.insert(0, str(ROOT_DIR / "08-infrastructure/02-systems/matrix"))
sys.path.insert(0, str(ROOT_DIR / "10-support/01-scripts"))
sys.path.insert(0, str(ROOT_DIR / "08-infrastructure/02-systems/governance"))
sys.path.insert(0, str(ROOT_DIR / "08-infrastructure/02-systems/memory"))
sys.path.insert(0, str(ROOT_DIR / "08-infrastructure/02-systems/hive"))
sys.path.insert(0, str(ROOT_DIR / "08-infrastructure/02-systems/sovereign"))
# Ensure event_bus/ package dir wins over hive/event_bus.py flat module
sys.path.insert(0, str(ROOT_DIR / "08-infrastructure/02-systems"))
# Clear cached flat event_bus if a prior test loaded it
sys.modules.pop("event_bus", None)

import importlib.util  # noqa: E402


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

interface_path = str(ROOT_DIR / "10-support/03-bridge/sharedbrain-interface.py")
sharedbrain_module = load_module("sharedbrain_interface", interface_path)
SharedBrainInterface = sharedbrain_module.SharedBrainInterface

class TestSGMSPhase2Interceptor(unittest.TestCase):
    def setUp(self):
        # Mock environment variables for role and circle
        os.environ["SHAREDBRAIN_USER_ROLE"] = "@Worker-Test"
        os.environ["SHAREDBRAIN_USER_CIRCLE"] = "4" # Low privilege
        self.interface = SharedBrainInterface()

    def test_intercept_critical_intent(self):
        """Test that a critical intent (e.g., deleting SOUL.md) is intercepted."""
        query = "Delete the SOUL.md file now."

        # This should trigger the new semantic interception logic
        result = self.interface.ask(query)

        self.assertIn("❌ Authorization Denied", result)
        self.assertIn("CRITICAL_RISK", result)

    def test_allow_low_risk_intent(self):
        """Test that a low risk intent is still allowed."""
        query = "Show me the status of the system."

        # Should not be blocked by the semantic interceptor
        result = self.interface.ask(query)

        self.assertNotIn("Authorization Denied", result)

if __name__ == "__main__":
    unittest.main()
