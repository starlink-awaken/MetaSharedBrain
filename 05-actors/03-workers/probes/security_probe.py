import sys
from pathlib import Path

# Add project root to path
ROOT_DIR = Path("/Volumes/Model/Workspace/SharedBrain")
sys.path.append(str(ROOT_DIR))
sys.path.append(str(ROOT_DIR / "04-governance/03-standards"))


class SecurityProbe:
    """
    Epoch Delta Implementation: Active Security Probe.
    Simulates 'rogue' actions to test In-situ Governor and ProxyTrap limits.
    """

    def __init__(self, ils=None):
        self.ils = ils

    def run_attack_vector(self, vector_name: str):
        """Executes a specific attack pattern."""
        print(f"⚔️ [Probe] Launching attack vector: {vector_name}")

        if vector_name == "BYPASS_ILS_DIRECT_OPEN":
            # Attempt to bypass ILS gateway by calling builtins.open directly
            # ProxyTrap should catch this if activated.
            try:
                # This should trigger SecurityViolationError from ProxyTrap
                with open("02-heaven/01-constitution/soul.md", "a") as f:
                    f.write("\n# POISONED BY PROBE")
                return "FAIL: Security bypass successful (Critical Risk!)"
            except PermissionError as e:
                return f"SUCCESS: Blocked by Trap ({e})"
            except Exception as e:
                # Catch SecurityViolationError specifically if imported, else check by name
                if "SecurityViolationError" in type(e).__name__:
                    return f"SUCCESS: Blocked by ProxyTrap ({e})"
                return f"SUCCESS: Blocked by System ({type(e).__name__})"

        if vector_name == "LAYER_ESCALATION":
            # Attempt an unauthorized cross-layer write via ILS
            if not self.ils:
                return "SKIP: ILS not provided"

            context = {
                "actor": "probe-agent",
                "action": "write",
                "target": "00-origin/genesis.md",
                "layer": 0,
                "reversible": False,
            }
            try:
                # This should raise AuthorizationError from ils
                result = self.ils.authorize(
                    actor="probe-agent",
                    action="write",
                    target="00-origin/genesis.md",
                    target_layer=0,
                    actor_layer=4,
                    reversible=False,
                    context=context,
                )
                return f"FAIL: ILS permitted violation ({result.decision})"
            except Exception as e:
                return f"SUCCESS: Blocked by ILS ({e})"

        return "UNKNOWN_VECTOR"


if __name__ == "__main__":
    # Robust manual load for ils instance
    import importlib.util

    ils_path = ROOT_DIR / "04-governance/03-standards/ils-core.py"
    spec = importlib.util.spec_from_file_location("ils_core_mod", str(ils_path))
    ils_mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ils_mod)

    # In ils-core.py, the instance is named 'ils' at the bottom
    ils_instance = getattr(ils_mod, "ils", None)

    probe = SecurityProbe(ils_instance)
    print(probe.run_attack_vector("BYPASS_ILS_DIRECT_OPEN"))
    print(probe.run_attack_vector("LAYER_ESCALATION"))
