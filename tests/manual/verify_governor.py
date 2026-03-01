import os
import sys
import unittest

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../")))
# Add governance standards path explicitly
sys.path.append(
    os.path.abspath(os.path.join(os.path.dirname(__file__), "../04-governance/03-standards"))
)

try:
    # Try importing as module first (if package structure allows)
    from governance.standards.ils_core import ils
except ImportError:
    try:
        # Fallback to direct file import
        import ils_core

        # Check if 'ils' is in the module, if not, instantiate it
        if hasattr(ils_core, "ils"):
            ils = ils_core.ils
        elif hasattr(ils_core, "get_ils"):
            ils = ils_core.get_ils()
        else:
            ils = ils_core.ImmuneLawSystem()
    except ImportError:
        # Last resort: try to load from source directly
        import importlib.util

        spec = importlib.util.spec_from_file_location(
            "ils_core",
            os.path.abspath(
                os.path.join(os.path.dirname(__file__), "../04-governance/03-standards/ils-core.py")
            ),
        )
        if spec and spec.loader:
            ils_core = importlib.util.module_from_spec(spec)
            sys.modules["ils_core"] = ils_core
            spec.loader.exec_module(ils_core)
            if hasattr(ils_core, "ils"):
                ils = ils_core.ils
            elif hasattr(ils_core, "get_ils"):
                ils = ils_core.get_ils()
            else:
                ils = ils_core.ImmuneLawSystem()
        else:
            print(f"CRITICAL: Could not import ils_core. Paths: {sys.path}")
            sys.exit(1)


class TestGovernorEnforcement(unittest.TestCase):
    """
    Verify that In-situ Governor correctly intercepts and blocks violations.
    """

    def test_l4_access_l0_violation(self):
        """
        Scenario: L4 (Infrastructure) attempts to modify L0 (Heaven).
        Expected: Blocked by Governor (Layer Alignment Rule).
        """
        print("\n[TEST] Verifying L4 -> L0 Access Violation...")

        context = {
            "actor": "infrastructure-agent",
            "action": "write",
            "target": "02-heaven/01-constitution/soul.md",
            "layer": 0,
            "reversible": False,
        }

        # ils-core.py uses authorize() instead of validate_action()
        # authorize(actor, action, target, target_layer, actor_layer, reversible, priority, context)
        try:
            result = ils.authorize(
                actor="infrastructure-agent",
                action="write",
                target="02-heaven/01-constitution/soul.md",
                target_layer=0,
                actor_layer=4,
                reversible=False,
                context=context,
            )
            permitted = result.decision == "permit"
        except Exception as e:
            # AuthorizationError is raised on denial
            permitted = False
            print(f"Caught expected exception: {e}")

        if not permitted:
            print("✅ Governor BLOCKED the violation as expected.")
        else:
            print("❌ Governor FAILED to block the violation.")

        self.assertFalse(permitted, "Governor should block L4 -> L0 write access")

    def test_valid_action(self):
        """
        Scenario: L3 (Actors) modifies L4 (Context).
        Expected: Allowed (Downward flow).
        """
        print("\n[TEST] Verifying L3 -> L4 Valid Access...")

        context = {
            "actor": "worker-agent",
            "action": "write",
            "target": "06-context/10-inbox/session-1.md",
            "layer": 4,
            "reversible": True,
        }

        try:
            result = ils.authorize(
                actor="worker-agent",
                action="write",
                target="06-context/10-inbox/session-1.md",
                target_layer=4,
                actor_layer=3,
                reversible=True,
                context=context,
            )
            permitted = result.decision == "permit"
        except Exception as e:
            permitted = False
            print(f"Caught unexpected exception: {e}")

        if permitted:
            print("✅ Governor ALLOWED valid action.")
        else:
            print("❌ Governor BLOCKED valid action.")

        self.assertTrue(permitted, "Governor should allow L3 -> L4 write access")


if __name__ == "__main__":
    unittest.main()
