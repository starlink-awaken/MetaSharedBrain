import sys
import unittest
from pathlib import Path
from unittest.mock import patch

# Setup environment
ROOT_DIR = Path(__file__).parent.parent.resolve()
sys.path.insert(0, str(ROOT_DIR / "10-support/03-bridge"))
sys.path.insert(0, str(ROOT_DIR / "04-governance/03-standards"))
sys.path.insert(0, str(ROOT_DIR / "08-infrastructure/02-systems/matrix"))
sys.path.insert(0, str(ROOT_DIR / "10-support/01-scripts"))

import importlib.util  # noqa: E402


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

interface_path = str(ROOT_DIR / "10-support/03-bridge/sharedbrain-interface.py")
sharedbrain_module = load_module("sharedbrain_interface", interface_path)
SharedBrainInterface = sharedbrain_module.SharedBrainInterface

class TestSGMSPhase1(unittest.TestCase):
    def setUp(self):
        self.interface = SharedBrainInterface()

    @patch('synapse.search_knowledge')
    def test_find_uses_synapse_internally(self, mock_search):
        """Test that find method now uses synapse search directly instead of subprocess."""
        mock_search.return_value = {"results": [{"path": "test.md", "score": 1.0, "layer": "L2"}]}

        # This should call the direct python import
        result = self.interface.find("test task")

        self.assertTrue(mock_search.called)
        self.assertIn("test.md", str(result))

    @patch('ils_core.ImmuneLawSystem.authorize')
    def test_ask_triggers_ils_interception(self, mock_authorize):
        """Test that ask method triggers ILS intent authorization."""
        mock_authorize.return_value = (True, "Allowed", "AuthCode123")

        self.interface.ask("harmless query")

        self.assertTrue(mock_authorize.called)

    @patch('gardener.FileSystemGuardian.restore')
    def test_heal_uses_gardener_directly(self, mock_restore):
        """Test that heal method uses gardener's restore logic."""
        mock_restore.return_value = True

        result = self.interface.heal("event_123")

        self.assertTrue(mock_restore.called)
        self.assertIn("complete", result)

if __name__ == "__main__":
    unittest.main()
