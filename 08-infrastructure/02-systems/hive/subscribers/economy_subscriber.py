"""
🪙 EconomySubscriber (Ring 2) — 经济代谢订阅者
负责异步处理任务分红、通胀调节与遗产发放。
遵循 RFC-015。
"""

import time
from typing import Any


class EconomySubscriber:
    def __init__(self, event_bus: Any, ledger: Any):
        self.bus = event_bus
        self.ledger = ledger

        # 订阅任务完成事件
        self.bus.subscribe("economy_service", self.on_task_finalized)
        # RFC-029: 订阅治理建议事件
        self.bus.subscribe("hygiene_logger", self.on_hygiene_suggestion)

    def on_hygiene_suggestion(self, event: Any):
        if event.intent != "hygiene_suggestion":
            return

        payload = event.payload
        print(f"🧹 [Economy] Logging hygiene suggestion for {payload.get('directory')}")

        # 将建议持久化到 economy_logs 供 ./brain hygiene 读取
        import json
        self.ledger._log_transaction(
            agent_id="system",
            action="HYGIENE_SUGGESTION",
            amount=0.0,
            trace_id=f"hygiene-{int(time.time())}",
            # 扩展 ledger._log_transaction 或直接写入
        )
        # 考虑到 _log_transaction 可能不支持复杂 payload，直接操作 memory
        try:
            self.ledger.memory.execute_write(
                "INSERT INTO economy_logs (agent_id, action, amount, trace_id, payload) VALUES (?, ?, ?, ?, ?)",
                ("system", "HYGIENE_SUGGESTION", 0.0, f"hygiene-{int(time.time())}", json.dumps(payload))
            )
        except Exception as e:
            print(f"❌ [Economy] Failed to log hygiene suggestion: {e}")

    def on_task_finalized(self, event: Any):
        """
        当任务最终确认时，执行分红与代谢逻辑。
        """
        if event.intent != "task_finalized":
            return

        payload = event.payload
        payload.get("agent_id")
        task_id = payload.get("task_id")
        utility = payload.get("utility", 0.0)
        authors = payload.get("authors", [])

        print(f"🪙 [Economy] Processing task finalization for {task_id}...")

        # 1. 执行分红 (Royalty Dividends)
        # 假设奖励金额与效用挂钩 (由 mint_reward 在 bridge 中完成)
        # 这里计算应付作者的分红
        if authors:
            # 基础奖励比例（假设奖励是 utility * 2.0，分红是奖励的 5%）
            # 实际上由于 mint_reward 是在 bridge 中同步完成的，
            # 我们在这里计算对应的 5% 份额并 Mint 给作者。
            total_minted_base = utility * 2.0
            self.ledger.distribute_royalty(task_id, total_minted_base, authors)

        # 2. 发布经济审计事件
        self.bus.publish({
            "sender": "economy_service",
            "receiver": "audit_log",
            "intent": "royalty_processed",
            "payload": {
                "task_id": task_id,
                "authors_count": len(authors)
            }
        })
