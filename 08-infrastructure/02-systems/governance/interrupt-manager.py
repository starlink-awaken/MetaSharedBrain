import json
import os
import sys
import time
from enum import IntEnum
from pathlib import Path
from typing import Any

# Authority levels required for each interrupt level
INTERRUPT_AUTH_MATRIX = {
    0: ["BOARD", "PRIME"],  # INT0: BOARD or PRIME only
    1: ["SENIOR", "PRIME", "BOARD"],  # INT1: SENIOR+
    2: ["JUNIOR", "SENIOR", "PRIME", "BOARD"],  # INT2: JUNIOR+
    3: ["JUNIOR", "SENIOR", "PRIME", "BOARD", "SYSTEM"],  # INT3: Any authenticated
}


class InterruptLevel(IntEnum):
    INT3 = 3
    INT2 = 2
    INT1 = 1
    INT0 = 0


class InterruptAuthError(Exception):
    """Raised when interrupt authentication fails."""
    pass


class InterruptManager:
    def __init__(
        self,
        queue_path: str = "07-memory/02-state/interrupt_queue.json",
        root_dir: Path | None = None
    ):
        self.queue_path = queue_path
        self._ensure_queue_exists()
        self._authority_manager = None
        self._init_authority_manager(root_dir)

    def _ensure_queue_exists(self):
        if not os.path.exists(self.queue_path):
            with open(self.queue_path, "w", encoding="utf-8") as f:
                json.dump([], f)

    def _init_authority_manager(self, root_dir: Path | None):
        """Initialize AuthorityManager with graceful degradation."""
        try:
            if root_dir is None:
                root_dir = Path(__file__).resolve().parents[3]
            # Add governance path to sys.path for AuthorityManager
            governance_path = str(Path(__file__).resolve().parent)
            if governance_path not in sys.path:
                sys.path.insert(0, governance_path)
            from authority_manager import AuthorityManager
            self._authority_manager = AuthorityManager(root_dir)
        except Exception as e:
            print(f"[InterruptManager] AuthorityManager not available: {e}")
            self._authority_manager = None

    def _get_worker_level(self, caller: str) -> str | None:
        """Get the authority level of a worker."""
        if not self._authority_manager:
            return None

        # Handle SYSTEM caller (internal services)
        if caller == "SYSTEM":
            return "SYSTEM"

        try:
            # Try to get level from worker profile
            wid = caller if caller.startswith("@") else f"@{caller}"
            worker_path = self._authority_manager.workers_dir / f"{wid.lower()}.md"
            if worker_path.exists():
                content = worker_path.read_text(encoding='utf-8')
                import re
                match = re.search(r"Level:\s*(\w+)", content)
                if match:
                    return match.group(1)
        except Exception:
            pass
        return None

    def _check_interrupt_auth(self, level: InterruptLevel, caller: str) -> bool:
        """Check if caller has authority to raise this interrupt level."""
        required_levels = INTERRUPT_AUTH_MATRIX.get(int(level), [])

        # SYSTEM callers are always allowed
        if caller == "SYSTEM":
            return True

        # Get caller's level
        caller_level = self._get_worker_level(caller)

        # If authority manager unavailable, allow with warning
        if caller_level is None:
            print(f"[InterruptManager] ⚠️ No authority info for {caller}, allowing interrupt")
            return True

        # Check if caller's level is in allowed levels
        if caller_level in required_levels:
            return True

        print(f"[InterruptManager] 🛑 Auth denied: {caller} (Level:{caller_level}) cannot raise INT{level}")
        return False

    def raise_interrupt(
        self,
        level: InterruptLevel,
        source: str,
        payload: dict[str, Any],
        caller: str = "SYSTEM"
    ):
        """Raise an interrupt with authentication check."""
        # Authenticate before processing
        if not self._check_interrupt_auth(level, caller):
            raise InterruptAuthError(
                f"Unauthorized: {caller} cannot raise INT{int(level)} interrupt"
            )
        with open(self.queue_path, encoding="utf-8") as f:
            queue = json.load(f)

        interrupt = {
            "id": f"INT-{int(time.time())}",
            "level": int(level),
            "source": source,
            "payload": payload,
            "timestamp": time.time(),
            "status": "pending",
        }
        queue.append(interrupt)
        queue.sort(key=lambda x: x["level"])

        with open(self.queue_path, "w", encoding="utf-8") as f:
            json.dump(queue, f, indent=2)
        return interrupt["id"]

    def check_for_preemption(self, current_level: int) -> dict[str, Any] | None:
        with open(self.queue_path, encoding="utf-8") as f:
            queue = json.load(f)

        pending = [i for i in queue if i["status"] == "pending"]
        if not pending:
            return None

        highest_priority = pending[0]
        if highest_priority["level"] < current_level:
            return highest_priority
        return None

    def resolve_interrupt(self, interrupt_id: str):
        with open(self.queue_path, encoding="utf-8") as f:
            queue = json.load(f)

        for i in queue:
            if i["id"] == interrupt_id:
                i["status"] = "resolved"
                break

        with open(self.queue_path, "w", encoding="utf-8") as f:
            json.dump(queue, f, indent=2)


if __name__ == "__main__":
    mgr = InterruptManager()
    # Test with SYSTEM caller (should work)
    mgr.raise_interrupt(InterruptLevel.INT1, "SystemMonitor", {"msg": "Memory Leak Detected"}, caller="SYSTEM")
    preempt = mgr.check_for_preemption(3)
    print(f"Preemption detected: {preempt['payload'] if preempt else 'None'}")
