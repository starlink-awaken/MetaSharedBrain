import os
import sys
from typing import Any

# Ensure systems dir is in path
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))
SYSTEMS_DIR = os.path.join(ROOT_DIR, "08-infrastructure/02-systems")
if SYSTEMS_DIR not in sys.path:
    sys.path.append(SYSTEMS_DIR)

from L1_Router import Router  # noqa: E402
from L2_Memory import MemoryBridge  # noqa: E402

try:
    from cortex.flow_engine import FlowEngine
except ImportError:
    FlowEngine = None
    print("[ReasoningEngine] Warning: FlowEngine not found.")


class ReasoningEngine:
    def __init__(self, root_dir: str = None):
        self.router = Router()
        self.memory = MemoryBridge(root_dir)
        if FlowEngine:
            self.flow_engine = FlowEngine(root_dir or ROOT_DIR)
            self.flow_engine.load_playbooks()
        else:
            self.flow_engine = None

    def detect_gap(self, response: str) -> str | None:
        # Simple heuristic gap detection
        # In a real system, this would use an LLM classifier
        triggers = [
            "I don't know",
            "I don't have information",
            "I cannot find",
            "I am unable to access",
            "my knowledge cutoff",
            "I'm not sure about",
        ]

        lower_response = response.lower()
        for trigger in triggers:
            if trigger.lower() in lower_response:
                return f"Detected uncertainty: '{trigger}'"
        return None

    def formulate_search(self, query: str, context: dict[str, Any] = None) -> str:
        # Simple query extraction
        # Could be improved with LLM extraction
        return query

    def think(self, query: str, context: dict[str, Any] = None, mode: str = "intuition") -> str:
        print(f"[ReasoningEngine] Thinking about: {query} (Mode: {mode})")

        memories = self.memory.retrieve(query)
        memory_context = "\n".join(memories)

        adapter = self.router.route(context or {})

        full_prompt = f"""
Context:
{memory_context}

Query:
{query}
"""
        if mode == "intuition":
            return adapter.generate(full_prompt)
        elif mode == "analysis":
            plan = adapter.generate(f"Plan how to answer: {query}")
            execution = adapter.generate(f"Execute plan: {plan}")
            return execution
        elif mode == "flow":
            if self.flow_engine:
                playbook_name = context.get("playbook", "complex-reasoning")
                if playbook_name in self.flow_engine.playbooks:
                    self.flow_engine.execute_playbook(playbook_name)
                    return f"Executed playbook: {playbook_name}"
                else:
                    return f"Playbook '{playbook_name}' not found."
            else:
                return "FlowEngine not available."
        else:
            return adapter.generate(full_prompt)
