"""
🚑 HealthSubscriber (Ring 2) — 系统健康订阅者
监控资源占用，并在高负载时发布告警事件。
使用内置 os 模块替代 psutil 以减少核心依赖。
"""

import json
import os
import sqlite3
from pathlib import Path
from typing import Any


class HealthSubscriber:
    def __init__(self, event_bus: Any, root_dir: Path):
        self.bus = event_bus
        self.root_dir = root_dir
        self.pulse_count = 0
        self.bus.subscribe("health_service", self.on_pulse)

    def on_pulse(self, event: Any):
        if event.intent != "system_pulse":
            return

        self.pulse_count += 1

        # 1. Resource Monitoring
        self._check_load()

        # 2. RFC-029: Entropy Radar (Every 10 pulses ~50 min)
        if self.pulse_count % 10 == 0:
            self._scan_for_entropy()

    def _check_load(self):
        # 使用 os.getloadavg 获取负载 (1min, 5min, 15min)
        if hasattr(os, "getloadavg"):
            load1, _, _ = os.getloadavg()
            cpu_count = os.cpu_count() or 1
            load_percent = (load1 / cpu_count) * 100
        else:
            load_percent = 0.0

        if load_percent > 90:
            print(f"⚠️ [Health] High CPU load detected: {load_percent:.1f}%")
            self.bus.publish({
                "sender": "health_service",
                "receiver": "governor",
                "intent": "resource_warning",
                "payload": {"cpu": load_percent, "level": "CRITICAL"}
            })
        else:
            print(f"🚑 [Health] System nominal. Load: {load_percent:.1f}%")

    def _scan_for_entropy(self):
        """RFC-029: Entropy Radar - Identifies high-IO noise directories."""
        print("📡 [Health] Entropy Radar scanning for noise...")
        audit_db = self.root_dir / "l0_audit.db"
        if not audit_db.exists():
            return

        try:
            conn = sqlite3.connect(str(audit_db))
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            # Count activities per directory in last hour
            query = """
                SELECT action, payload FROM activity_logs
                WHERE timestamp > datetime('now', '-1 hour')
            """
            cursor.execute(query)
            rows = cursor.fetchall()
            conn.close()

            if not rows:
                return

            dir_stats = {}
            total_io = len(rows)

            for row in rows:
                try:
                    payload = json.loads(row['payload'])
                    target = payload.get('target', '')
                    if not target:
                        continue

                    # Extract parent directory
                    directory = str(Path(target).parent)
                    dir_stats[directory] = dir_stats.get(directory, 0) + 1
                except Exception:
                    continue

            # Detect Hotspots (> 30% of total IO)
            for directory, count in dir_stats.items():
                ratio = count / total_io
                if ratio > 0.3 and count > 20: # Significant noise
                    print(f"💡 [Health] Noise detected in '{directory}' ({ratio:.1%})")
                    self.bus.publish({
                        "sender": "health_service",
                        "receiver": "all",
                        "intent": "hygiene_suggestion",
                        "payload": {
                            "directory": directory,
                            "io_ratio": ratio,
                            "io_count": count,
                            "reason": "High entropy detected via Entropy Radar."
                        }
                    })
        except Exception as e:
            print(f"⚠️ [Health] Entropy Radar failed: {e}")
