

class SigmaRuntime:
    def __init__(self):
        self.auth_map = {"@Prime": 0, "High-Privilege": 1, "Standard": 2}

    def authorize_action(self, actor_id: str, action_type: str, impact: str) -> bool:
        level = self.auth_map.get(actor_id, 3)
        if impact == "CRITICAL" and level > 0:
            return False
        if impact == "HIGH" and level > 1:
            return False
        return True
