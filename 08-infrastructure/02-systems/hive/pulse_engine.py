"""
💓 HivePulseEngine (Ring 2) — 蜂巢脉冲引擎
取代旧的单体 NeuralPulsarDaemon。
通过 EventBus 发布 system_pulse 事件，驱动所有解耦的子系统。
"""

import logging
import threading
import time
from pathlib import Path
from typing import Any

from subscribers.economy_subscriber import EconomySubscriber

# 动态加载订阅者
from subscribers.evolution_subscriber import EvolutionSubscriber
from subscribers.governance_pulse_subscriber import GovernancePulseSubscriber  # RFC-035: Ring 6
from subscribers.health_subscriber import HealthSubscriber
from subscribers.terminology_pulse_subscriber import TerminologyPulseSubscriber
from subscribers.welfare_subscriber import WelfareSubscriber

logger = logging.getLogger(__name__)

class HivePulseEngine:
    def __init__(self, root_dir: Path, event_bus: Any, memory: Any, interval: int = 300):
        self.root_dir = root_dir
        self.bus = event_bus
        self.memory = memory
        self.interval = interval
        self.running = False
        self.pulse_thread = None
        self.pulse_id = 0

        # 使用 ModuleLoaders 统一加载 Ledger
        from system_loader import ModuleLoaders
        LedgerClass = ModuleLoaders.load_economy_ledger()
        ledger = LedgerClass(self.memory)

        # 初始化订阅者
        self.subscribers = [
            HealthSubscriber(self.bus, self.root_dir),
            EvolutionSubscriber(self.root_dir, self.bus, self.memory),
            WelfareSubscriber(self.bus, self.memory),
            EconomySubscriber(self.bus, ledger),
            TerminologyPulseSubscriber(self.bus, self.root_dir, scan_interval=3),  # Ring 7: Quality assurance
            GovernancePulseSubscriber(self.bus, self.root_dir),  # RFC-035: Ring 6 — governance scan every 2 pulses (~10 min)
            # Opt-in subscribers (heavier I/O — activate when resources allow):
            # ImmuneSubscriber(self.bus, self.root_dir)   # RFC-032: Ring 4 — L0 threat scan every 6 pulses
            # DreamingSubscriber(self.bus, self.root_dir)  # RFC-033: Ring 5 — knowledge consolidation every 4 pulses
        ]

    def start(self, daemon: bool = True):
        if self.running:
            return

        print(f"💓 [Hive] Starting Pulse Engine (Interval: {self.interval}s)...")
        self.running = True
        self.pulse_thread = threading.Thread(target=self._run_loop, daemon=daemon)
        self.pulse_thread.start()

    def stop(self):
        self.running = False
        if self.pulse_thread:
            self.pulse_thread.join(timeout=1)

    def _run_loop(self):
        while self.running:
            self._emit_pulse()
            time.sleep(self.interval)

    def _emit_pulse(self):
        self.pulse_id += 1
        # print(f"💓 [Hive] Emitting system_pulse #{self.pulse_id}")

        self.bus.publish({
            "sender": "pulse_engine",
            "receiver": "all",
            "intent": "system_pulse",
            "payload": {
                "pulse_id": self.pulse_id,
                "timestamp": time.time()
            }
        })

    def trigger_now(self):
        """手动触发一次脉冲"""
        self._emit_pulse()
