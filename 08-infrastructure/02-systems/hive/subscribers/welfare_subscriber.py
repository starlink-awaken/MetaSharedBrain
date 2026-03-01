"""
🍯 WelfareSubscriber (Ring 3) — 代谢福利订阅者
每隔一定脉冲周期发放 EU 补贴。
"""

from typing import Any


class WelfareSubscriber:
    def __init__(self, event_bus: Any, memory: Any):
        self.bus = event_bus
        self.memory = memory
        self.pulse_count = 0
        self.bus.subscribe("welfare_service", self.on_pulse)

    def on_pulse(self, event: Any):
        if event.intent != "system_pulse":
            return

        self.pulse_count += 1

        # 每 10 个脉冲发放一次福利 (约 50 分钟)
        if self.pulse_count % 10 == 0:
            print(f"🍯 [Welfare] Cycle {self.pulse_count}. Distributing metabolic grant...")
            self._grant_welfare()

    def _grant_welfare(self):
        # 实际应调用 EconomyLedger 更新 EU 余额
        # 这里暂时发布一个事件
        self.bus.publish({
            "sender": "welfare_service",
            "receiver": "economy_ledger",
            "intent": "grant_eu",
            "payload": {
                "amount": 2.0,
                "reason": "Metabolic maintenance grant"
            }
        })
        print("✅ [Welfare] 2.0 EU granted to current session context.")
