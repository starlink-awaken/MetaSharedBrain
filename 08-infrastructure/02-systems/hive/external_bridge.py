"""
External Bridge (Hive-Link Gateway)
Location: 08-infrastructure/02-systems/hive/external_bridge.py
Description: Dispatches internal signals to external APIs/Interfaces.
"""

import os
import sys
from pathlib import Path
from typing import Any

# Robust path detection
current_path = Path(__file__).resolve()
for parent in current_path.parents:
    if parent.name == "SharedBrain":
        ROOT_DIR = parent
        break
else:
    ROOT_DIR = current_path.parents[3]

sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/zeroclaw"))

try:
    from driver import ZeroClawDriver
except ImportError:
    ZeroClawDriver = None

import subprocess  # noqa: E402
from datetime import datetime  # noqa: E402


class ExternalBridge:
    def __init__(self, root_dir: Path):
        self.root_dir = root_dir
        self.driver = ZeroClawDriver(root_dir) if ZeroClawDriver else None
        self.obsidian_path = root_dir  # Current root is the vault
        self.brain_dir = root_dir / ".brain"
        os.makedirs(self.brain_dir, exist_ok=True)

    def dispatch(self, signal: dict[str, Any]):
        """Map internal signals to external actions."""
        topic = signal.get("topic")
        payload = signal.get("payload", {})

        if topic == "PULSE_START":
            if self.driver:
                self.driver.trigger_physical_action("LED_SIGNAL", {"state": "PULSING"})

        if topic == "PULSE_COMPLETE":
            if self.driver:
                self.driver.trigger_physical_action("LED_SIGNAL", {"state": "STABLE"})
            self.sync_knowledge_graph()

        if topic == "SECURITY_ALERT":
            self.notify_external_system("Security Alert", payload)

    def sync_knowledge_graph(self):
        """Triggers Synapse build to update graph.json for Obsidian."""
        print(f"🔄 [ExternalBridge] Triggering Synapse build at {datetime.now()}")
        synapse_script = self.root_dir / "10-support/01-scripts/synapse.py"
        if synapse_script.exists():
            try:
                subprocess.run(
                    [sys.executable, str(synapse_script)], check=True, capture_output=True
                )
            except Exception as e:
                print(f"⚠️ [ExternalBridge] Synapse build failed: {e}")

    def notify_external_system(self, title: str, message: Any):
        """Placeholder for push notifications/webhooks."""
        print(f"🔔 [ExternalBridge] Notification: {title} - {message}")


if __name__ == "__main__":
    bridge = ExternalBridge(ROOT_DIR)
    bridge.dispatch({"topic": "PULSE_START"})
