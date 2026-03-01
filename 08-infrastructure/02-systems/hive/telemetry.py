import random
import time


class TelemetryAggregator:
    def __init__(self, event_bus=None):
        self.event_bus = event_bus
        self.nodes = {}
        self.edges = []
        self.last_update = time.time()

    def handle_event(self, event):
        """
        Processes Hive events and updates the internal graph state (RFC-016).
        """
        intent = event.get("intent")
        sender = event.get("sender", "unknown")
        payload = event.get("payload", {})

        if intent == "TASK_CREATED":
            task_id = payload.get("task_id", f"task-{int(time.time())}")
            priority = payload.get("priority", 1)
            self.nodes[task_id] = {
                "id": task_id,
                "name": f"Task: {task_id[:8]}",
                "type": "task",
                "mass": priority * 10,
                "red_shift": 0.1,
                "last_pulse": time.time()
            }
        elif intent == "AGENT_ASSIGNED":
            task_id = payload.get("task_id")
            agent_id = sender if sender != "unknown" else payload.get("agent_id", "unknown")
            if agent_id not in self.nodes:
                self.nodes[agent_id] = {
                    "id": agent_id,
                    "name": f"Agent: {agent_id}",
                    "type": "agent",
                    "mass": 15,
                    "red_shift": 0.2,
                    "last_pulse": time.time()
                }
            if task_id:
                self.edges.append({
                    "source": agent_id,
                    "target": task_id,
                    "tension": 0.5,
                    "type": "assignment"
                })
        elif intent == "system_pulse":
            # Update all nodes with a heartbeat 'breathing' effect
            payload.get("pulse_id", 0)
            for node in self.nodes.values():
                node["red_shift"] = 0.1 + (random.random() * 0.2)
                node["last_pulse"] = time.time()
        elif intent == "system_patch_applied":
            gene_id = payload.get("gene_id")
            self.nodes[gene_id] = {
                "id": gene_id,
                "name": f"Patch: {gene_id}",
                "type": "defense",
                "mass": 20,
                "red_shift": 0.0, # High stability
                "last_pulse": time.time()
            }
            # Connect defense patch to system core
            self.edges.append({
                "source": "Brain-Core",
                "target": gene_id,
                "tension": 0.8,
                "type": "shield"
            })

    def get_state_graph(self) -> dict:
        """
        Returns the current state as a dictionary.
        """
        # Ensure base nodes exist
        if "Brain-Core" not in self.nodes:
            self.nodes["Brain-Core"] = {"id": "Brain-Core", "name": "SharedBrain Core", "type": "system", "mass": 50, "red_shift": 0.0}

        return {"nodes": list(self.nodes.values()), "edges": self.edges}
