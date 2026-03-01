import os
import sys
import unittest
from pathlib import Path

# Add project root to path
ROOT_DIR = Path("/Volumes/Model/Workspace/SharedBrain")
sys.path.append(str(ROOT_DIR))
sys.path.append(str(ROOT_DIR / "08-infrastructure/03-core/Cost"))
sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/governance"))

from energy_ledger import BiddingEngine, EnergyLedger  # noqa: E402
from ethic_engine import EthicEngine  # noqa: E402


class TestResourceMarketplace(unittest.TestCase):
    """
    Verify Energy Marketplace logic: charging, bidding, and ethic linkage.
    """

    def setUp(self):
        # Use a temporary test database
        self.db_path = "/tmp/test_energy_ledger.db"
        if os.path.exists(self.db_path):
            os.remove(self.db_path)
        self.ledger = EnergyLedger(self.db_path)
        self.bidding = BiddingEngine(self.ledger)
        self.ethics = EthicEngine(ROOT_DIR)
        self.ethics.ledger = self.ledger

    def test_wallet_initialization(self):
        """Verify core wallets are initialized with EU."""
        balance = self.ledger.get_balance("@Prime")
        self.assertEqual(balance, 5000.0)
        print(f"✅ Wallet init: @Prime has {balance} EU")

    def test_charge_and_balance(self):
        """Verify EU deduction."""
        self.ledger.charge("@Prime", 100.0, "Testing deduction")
        balance = self.ledger.get_balance("@Prime")
        self.assertEqual(balance, 4900.0)
        print(f"✅ Charge test: @Prime balance updated to {balance} EU")

    def test_insufficient_funds(self):
        """Verify charge failure on insufficient funds."""
        # Create a poor agent
        with sqlite3_connect(self.db_path) as conn:
            conn.execute("INSERT INTO wallets (agent_id, balance) VALUES ('@PoorAgent', 5.0)")
            conn.commit()

        success = self.ledger.charge("@PoorAgent", 10.0, "Overdraft attempt")
        self.assertFalse(success)
        print("✅ Insufficient funds handled correctly.")

    def test_bidding_roi(self):
        """Verify ROI-based bidding score."""
        # Bid 1: 10 EU for 0.5 Coherence gain -> Score 0.05
        score1 = self.bidding.evaluate_bid("@Prime", 10.0, 0.5)
        # Bid 2: 5 EU for 0.5 Coherence gain -> Score 0.1
        score2 = self.bidding.evaluate_bid("@Prime", 5.0, 0.5)

        self.assertTrue(score2 > score1)
        print(f"✅ Bidding ROI: {score2} > {score1}")

    def test_ethics_economic_starvation(self):
        """Verify EthicEngine rejects actions from bankrupt agents."""
        # Mock a bankrupt agent
        with sqlite3_connect(self.db_path) as conn:
            conn.execute(
                "INSERT OR REPLACE INTO wallets (agent_id, balance) VALUES ('@Bankrupt', 1.0)"
            )
            conn.commit()

        result = self.ethics.audit_action("CODE_GEN", {"owner": "@Bankrupt"})
        self.assertEqual(result["status"], "REJECTED")
        self.assertIn("Economic Starvation", result["reason"])
        print("✅ Ethics blocked bankrupt agent successfully.")


def sqlite3_connect(path):
    import sqlite3

    return sqlite3.connect(path)


if __name__ == "__main__":
    unittest.main()
