"""
Identity Guard (The Ego)
Location: 08-infrastructure/02-systems/cortex/identity_guard.py
Description: Validates that every system action is signed by an authenticated Worker PROFILE.
"""

import os
from pathlib import Path


class IdentityGuard:
    def __init__(self, root_dir: Path):
        self.root_dir = root_dir
        self.active_role = os.getenv("SHAREDBRAIN_ROLE", "@Unknown")

    def verify_session(self) -> bool:
        """Checks if the current session has a valid worker profile anchored."""
        if self.active_role == "@Unknown":
            print("[IdentityGuard] ❌ ERROR: Stateless session. No role anchored.")
            return False

        profile_path = self.root_dir / f"05-actors/03-workers/{self.active_role.lower()}.md"
        if not profile_path.exists():
            print(f"[IdentityGuard] ❌ ERROR: Profile not found for {self.active_role}")
            return False

        print(f"[IdentityGuard] ✅ Session Verified: Logged in as {self.active_role}")
        return True

    def get_role_signature(self) -> str:
        return f"Signed-by: {self.active_role}"
