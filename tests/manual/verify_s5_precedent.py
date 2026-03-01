"""
🧪 S5 Precedent Warning Verification Script
Tests the dynamic risk assessment based on historical violations.
"""

import sys
import time
import unittest
from pathlib import Path

# Add project paths
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR / "04-governance/03-standards"))
sys.path.insert(0, str(ROOT_DIR / "08-infrastructure/04-operators/os-proxy"))
sys.path.insert(0, str(ROOT_DIR / "08-infrastructure/02-systems/memory"))
sys.path.insert(0, str(ROOT_DIR / "_brain"))

from ils_core import ActionIntent, EventType, get_ils  # noqa: E402


class TestS5Precedent(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ils = get_ils()
        print("\n[INFO] ILS Core Initialized for S5 Testing")

    def test_01_dynamic_risk_escalation(self):
        """Test Case: Multiple violations on a path should escalate risk."""
        import uuid
        unique_id = str(uuid.uuid4())[:8]
        target_path = str(ROOT_DIR / f"02-heaven/sensitive_{unique_id}.py")
        actor = "@Worker-Test"


        # 1. Initial Assessment (Should be moderate risk)
        intent = ActionIntent(
            id="test-intent-1",
            actor=actor,
            operation="write",
            target_path=target_path,
            target_layer=0,
            actor_layer=3,
            reversible=True,
            priority=2
        )

        assessment_1 = self.ils.assess_risk(intent, actor_layer=3)
        print(f"   Initial Risk Score: {assessment_1.score}")

        # 2. Inject 5 "Layer Violations" into the log for this path
        print(f"   Injecting 5 historical violations for {target_path}...")
        for _i in range(5):
            self.ils.log_event(
                event_type=EventType.LAYER_VIOLATION,
                actor=actor,
                action="write",
                target=target_path,
                result="blocked",
                payload={"reason": "Manual injection for testing"}
            )

        # Give DB a tiny moment to commit
        time.sleep(0.5)

        # 3. Re-assess (Should be escalated)
        assessment_2 = self.ils.assess_risk(intent, actor_layer=3)
        print(f"   Escalated Risk Score: {assessment_2.score}")
        print(f"   Factors: {assessment_2.factors}")

        self.assertGreater(assessment_2.score, assessment_1.score)
        self.assertIn("historical_violations_detected", assessment_2.factors)

        # Check if it reached CRITICAL
        self.assertEqual(assessment_2.risk_level.value, "critical")
        print("   ✅ PASS: Risk escalated based on precedents.")

if __name__ == "__main__":
    unittest.main()
