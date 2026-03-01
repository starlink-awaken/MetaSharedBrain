import sys
import unittest
from pathlib import Path

# Add project root to path
ROOT_DIR = Path("/Volumes/Model/Workspace/SharedBrain")
sys.path.append(str(ROOT_DIR))
sys.path.append(str(ROOT_DIR / "08-infrastructure/03-core/Network"))

import importlib.util  # noqa: E402


def load_mod(name, path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestDeltaPhase3(unittest.TestCase):
    """
    Verify stability of Epoch Delta Phase 3: Aesthetic Economy & P2P Bus.
    """

    def test_neural_bus_p2p(self):
        print("\n[TEST] Verifying Neural Bus V2 P2P Sync...")
        bus_mod = load_mod(
            "neural_bus_v2", ROOT_DIR / "08-infrastructure/03-core/Network/neural_bus_v2.py"
        )

        node_a = bus_mod.NeuralBusV2("node_A")
        node_b = bus_mod.NeuralBusV2("node_B")

        # Node A broadcasts
        node_a.broadcast("DATA_SYNC", {"val": 100})

        # Node B listens
        messages = node_b.listen()
        self.assertEqual(len(messages), 1)
        self.assertEqual(messages[0]["source"], "node_A")
        self.assertEqual(messages[0]["payload"]["val"], 100)
        print("✅ P2P message delivery confirmed.")


if __name__ == "__main__":
    unittest.main()
