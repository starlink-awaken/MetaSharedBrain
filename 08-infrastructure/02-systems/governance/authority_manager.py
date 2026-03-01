"""
Authority Manager (Governance Enforcement)
Location: 08-infrastructure/02-systems/governance/authority_manager.py
Description: Validates agent authority for critical actions.
"""

from pathlib import Path


class AuthorityManager:
    def __init__(self, root_dir: Path):
        self.root_dir = root_dir
        self.workers_dir = self.root_dir / "05-actors/03-workers"

    def check_authority(self, worker_id: str, action: str) -> bool:
        """Validates if a worker has the level to perform an action."""
        wid = worker_id if worker_id.startswith("@") else f"@{worker_id}"
        profile_path = self.workers_dir / f"{wid.lower()}.md"

        if not profile_path.exists():
            return False

        try:
            content = profile_path.read_text(encoding='utf-8')
            # Simple YAML scan for level
            import re
            match = re.search(r"level:\s*(\w+)", content)
            level = match.group(1) if match else "JUNIOR"

            if action == "HARDWARE_CONTROL":
                return level in ["SENIOR", "PRIME", "BOARD"]
            return True
        except Exception:
            return False

if __name__ == "__main__":
    current_path = Path(__file__).resolve()
    root = current_path.parents[3]
    am = AuthorityManager(root)
    print(f"Auth check for @Worker-Antigravity: {am.check_authority('@Worker-Antigravity', 'HARDWARE_CONTROL')}")
