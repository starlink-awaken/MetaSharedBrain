import sys
from pathlib import Path

# Add core systems to path
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/core"))
sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/cortex"))
sys.path.append(str(ROOT_DIR / "04-governance/06-hive-org"))

from closed_loop import ProjectLifeCycle  # noqa: E402
from consensus_engine import ConsensusEngine  # noqa: E402


def verify_evolution():
    print("🚀 Starting Final Evolution Verification...")

    # 1. Verify ConsensusEngine Weighted Logic
    print("\n--- ConsensusEngine Audit ---")
    ce = ConsensusEngine(root_dir=ROOT_DIR)
    pid = "PROPOSAL-2026-BETA"
    ce.initiate_vote(pid, {"desc": "Unify state databases", "threshold": 0.5})

    # @Worker-Antigravity (0.92) votes YES
    ce.register_vote(pid, "@Worker-Antigravity", True, "Aligned with cleanup roadmap.")
    print(f"Status after Antigravity vote: {ce.get_status(pid)}")

    # Standard role (0.5) votes NO
    ce.register_vote(pid, "@Unknown-Worker", False, "Experimental bias.")
    print(f"Status after Unknown vote: {ce.get_status(pid)}")

    # 2. Verify ProjectLifeCycle Persistence
    print("\n--- ProjectLifeCycle Audit ---")
    plc = ProjectLifeCycle(root_dir=ROOT_DIR)
    proj_id = "BETA-ALIGNMENT"

    success = plc.advance(proj_id, "RESEARCH")
    print(f"Advance to RESEARCH: {success}")
    print(f"Current Stage: {plc.get_stage(proj_id)}")

    # Verify persistence by reloading
    plc2 = ProjectLifeCycle(root_dir=ROOT_DIR)
    print(f"Reloaded Stage: {plc2.get_stage(proj_id)}")

    print("\n✅ Verification Complete.")


if __name__ == "__main__":
    verify_evolution()
