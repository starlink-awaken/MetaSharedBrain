import sys
import unittest
from pathlib import Path

# Add project root to path
ROOT_DIR = Path("/Volumes/Model/Workspace/SharedBrain")
sys.path.append(str(ROOT_DIR))
sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/cortex"))

from consensus_engine import ConsensusEngine  # noqa: E402


class TestConsensusConflict(unittest.TestCase):
    """
    Verify Consensus Engine handling of model disagreements.
    """

    def setUp(self):
        self.engine = ConsensusEngine()
        self.proposal_id = "rfc-test-001"
        self.engine.initiate_vote(self.proposal_id, {"target": "L0 Architecture"})

    def test_majority_pass(self):
        """Scenario: 2 models approve, 1 rejects. Result: PASSED."""
        print("\n[TEST] Verifying Majority Consensus (2/3)...")
        self.engine.register_vote(self.proposal_id, "Antigravity", True, "Safe change")
        self.engine.register_vote(self.proposal_id, "Claude", True, "Correct logic")
        self.engine.register_vote(self.proposal_id, "DeepSeek", False, "Minor risk")

        status = self.engine.get_status(self.proposal_id)
        self.assertEqual(status, "CONSENSUS_REACHED")
        print("✅ Majority reached correctly.")

    def test_consensus_failure(self):
        """Scenario: 2 models reject. Result: FAILED."""
        print("\n[TEST] Verifying Consensus Failure (1/3)...")
        self.proposal_id = "rfc-test-002"
        self.engine.initiate_vote(self.proposal_id, {"target": "L0 Kernel"})

        self.engine.register_vote(self.proposal_id, "Antigravity", False, "Unsafe")
        self.engine.register_vote(self.proposal_id, "Claude", False, "Bypass risk")
        self.engine.register_vote(self.proposal_id, "DeepSeek", True, "Looks fine")

        status = self.engine.get_status(self.proposal_id)
        self.assertEqual(status, "CONSENSUS_FAILED")
        print("✅ Correctly rejected unsafe proposal.")


if __name__ == "__main__":
    unittest.main()
