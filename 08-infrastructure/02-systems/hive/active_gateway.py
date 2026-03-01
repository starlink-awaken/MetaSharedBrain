"""
Active Gateway (Phase 10: Bi-directional Integration)
Location: 08-infrastructure/02-systems/hive/active_gateway.py
Description: Manages inbound and outbound system signals.
"""

import json
import os
from pathlib import Path
from typing import Any


class ActiveGateway:
    def __init__(self, root_dir: Path):
        self.root_dir = root_dir
        self.inbound_dir = self.root_dir / "09-output/gateways/inbound"
        self.outbound_dir = self.root_dir / "09-output/gateways/outbound"
        self.inbound_dir.mkdir(parents=True, exist_ok=True)
        self.outbound_dir.mkdir(parents=True, exist_ok=True)

    def listen_for_signals(self) -> list[dict[str, Any]]:
        """Scans the inbound directory for new signal files."""
        signals = []
        for file in self.inbound_dir.glob("*.json"):
            try:
                data = json.loads(file.read_text())
                signals.append(data)
                archive_dir = self.inbound_dir / "archive"
                archive_dir.mkdir(exist_ok=True)
                file.rename(archive_dir / file.name)
            except Exception:
                continue
        return signals

    def emit_signal(self, topic: str, data: dict[str, Any]):
        """Emits a signal for external consumption (e.g., Cloud Sync)."""
        signal = {
            "topic": topic,
            "timestamp": os.popen("date").read().strip(),
            "payload": data
        }
        filename = f"out--{topic.lower()}--{int(time.time())}.json"
        target_path = self.outbound_dir / filename
        target_path.write_text(json.dumps(signal, indent=2))
        print(f"[Gateway] Signal Emitted to Outbound: {target_path.name}")

import time  # noqa: E402
