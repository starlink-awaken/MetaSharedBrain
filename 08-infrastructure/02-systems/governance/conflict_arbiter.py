import time
from typing import Any


class ConflictArbiter:
    """
    RFC-007 Implementation: Logic Conflict Arbiter (L2).
    Resolves semantic-level conflicts between concurrent Agent actions.
    """

    def __init__(self):
        # Priority mapping for roles
        self.role_priority = {
            "@Prime": 100,
            "@Worker-Antigravity": 90,
            "governance-agent": 80,
            "pulsar-agent": 70,
            "worker-agent": 50,
        }
        self.active_locks: dict[str, dict[str, Any]] = {}

    def resolve(self, target_resource: str, requestor: str, intent: str) -> bool:
        """
        Arbitrates access based on semantic weight and role priority.
        """
        now = time.time()

        # Cleanup expired locks (TTL 30s for non-completed actions)
        self.active_locks = {
            k: v for k, v in self.active_locks.items() if now - v["timestamp"] < 30
        }

        if target_resource not in self.active_locks:
            self.active_locks[target_resource] = {
                "owner": requestor,
                "intent": intent,
                "timestamp": now,
                "priority": self.role_priority.get(requestor, 10),
            }
            return True

        current_lock = self.active_locks[target_resource]
        new_priority = self.role_priority.get(requestor, 10)

        # Scenario 1: Same owner
        if current_lock["owner"] == requestor:
            current_lock["timestamp"] = now
            return True

        # Scenario 2: Higher priority preemption
        if new_priority > current_lock["priority"]:
            print(
                f"⚠️ [Arbiter] Preempting {current_lock['owner']} with {requestor} on {target_resource}"
            )
            self.active_locks[target_resource] = {
                "owner": requestor,
                "intent": intent,
                "timestamp": now,
                "priority": new_priority,
            }
            return True

        # Scenario 3: Lower priority denied
        return False

    def release(self, target_resource: str, owner: str):
        if (
            target_resource in self.active_locks
            and self.active_locks[target_resource]["owner"] == owner
        ):
            del self.active_locks[target_resource]
