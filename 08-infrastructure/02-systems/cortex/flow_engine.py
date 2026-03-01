import os
from pathlib import Path
from typing import Any

import yaml


class FlowEngine:
    def __init__(self, root_dir: str):
        self.root_dir = Path(root_dir)
        self.sops_dir = self.root_dir / "04-governance/04-sops"
        self.playbooks: dict[str, dict] = {}
        self.active_flow: dict | None = None
        self.tools: dict[str, Any] = {}

    def register_tool(self, name: str, tool_instance: Any):
        self.tools[name] = tool_instance
        print(f"[FlowEngine] Registered tool: {name}")

    def load_playbooks(self):
        print(f"[FlowEngine] Loading Playbooks from {self.sops_dir}...")
        if not self.sops_dir.exists():
            print("[FlowEngine] Warning: SOPs directory not found.")
            return

        for file in self.sops_dir.glob("*.yaml"):
            try:
                with open(file) as f:
                    playbook = yaml.safe_load(f)
                    if playbook and "name" in playbook:
                        self.playbooks[playbook["name"]] = playbook
                        print(f"  - Loaded: {playbook['name']} (v{playbook.get('version', '0.0')})")
            except Exception as e:
                print(f"  - Error loading {file.name}: {e}")

    def execute_playbook(self, name: str):
        if name not in self.playbooks:
            print(f"[FlowEngine] Error: Playbook '{name}' not found.")
            return

        playbook = self.playbooks[name]
        print(f"[FlowEngine] Executing Playbook: {name}")
        self.active_flow = playbook

        steps = playbook.get("steps", [])
        for step in steps:
            self._execute_step(step)

        self.active_flow = None
        print(f"[FlowEngine] Playbook '{name}' complete.")

    def _execute_step(self, step: dict):
        step_id = step.get("id", step.get("name", "unknown"))
        prompt = step.get("prompt", step.get("description", ""))
        action = step.get("action", {})

        print(f"  [Step: {step_id}] {prompt}")

        if "tool" in action:
            tool_name = action["tool"]
            method_name = action.get("method")

            if tool_name in self.tools:
                tool = self.tools[tool_name]
                if hasattr(tool, method_name):
                    print(f"    - Executing {tool_name}.{method_name}()...")
                    try:
                        method = getattr(tool, method_name)
                        if callable(method):
                            method()
                    except Exception as e:
                        print(f"    - Error executing tool: {e}")
                else:
                    print(f"    - Error: Method '{method_name}' not found on tool '{tool_name}'")
            else:
                print(f"    - Error: Tool '{tool_name}' not registered.")
        else:
            print("    - No tool action defined. Mock execution.")


if __name__ == "__main__":
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
    engine = FlowEngine(root)
    engine.load_playbooks()

    if "self-healing" in engine.playbooks:
        engine.execute_playbook("self-healing")
