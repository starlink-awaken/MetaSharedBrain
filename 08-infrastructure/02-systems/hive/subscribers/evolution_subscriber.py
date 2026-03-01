"""
🧬 EvolutionSubscriber (Ring 2) — 矩阵演化订阅者
负责监听 system_pulse 并根据系统运行指标动态更新矩阵成熟度。
遵循 RFC-026。
"""

import json
import os
import time
from datetime import datetime
from pathlib import Path
from typing import Any

# RFC-012: Evo-Loop Core Integration
try:
    from evo_engine import (
        AutoRfcGenerator,
        PatternAnalyzer,
        RuleReversibilityLog,
        ViolationClusterer,
    )
except ImportError:
    ViolationClusterer = None

class EvolutionSubscriber:
    def __init__(self, root_dir: Path, event_bus: Any, memory: Any):
        self.root_dir = root_dir
        self.bus = event_bus
        self.memory = memory
        self.matrix_path = root_dir / "08-infrastructure/02-systems/matrix/matrix_data.json"
        self.core_db = root_dir / "HIVE_CORE.db"
        self.pulse_count = 0
        self.backprop_frequency = 100 # Ω.3.0 Resonance Frequency

        # RFC-012 Engines
        if ViolationClusterer:
            self.clusterer = ViolationClusterer(str(self.core_db))
            self.analyzer = PatternAnalyzer()
            # registry 延迟加载以防循环依赖
            self._registry = None
            self.rev_log = RuleReversibilityLog(self.memory)

        # 订阅脉冲事件
        self.bus.subscribe("evolution_service", self.on_pulse)

    def on_pulse(self, event: Any):
        if event.intent != "system_pulse":
            return

        self.pulse_count += 1
        print(f"🧬 [Evolution] Pulse {self.pulse_count} received. Processing maturation cycle...")
        self._process_cycle()

        # RFC-012: Self-Healing Trigger
        self._run_self_heal_diagnostics()

        # RFC-030: Automatic Back-propagation (Self-Reflection)
        if self.pulse_count % self.backprop_frequency == 0:
            self._run_meta_reflection()

    def _run_meta_reflection(self):
        """执行全息自省与元建模提炼 (RFC-030)."""
        print("🧠 [Evolution] Initiating Axiom Resonance (Back-propagation)...")
        try:
            # 动态导入反向传播助手逻辑
            import sys
            tools_dir = str(self.root_dir / "10-support/02-tools")
            if tools_dir not in sys.path:
                sys.path.append(tools_dir)

            from back_propagation_assistant import analyze_patterns
            analyze_patterns()

            print("✅ [Evolution] Back-propagation complete. Check Nomos for suggested standards.")
        except Exception as e:
            print(f"⚠️ [Evolution] Reflection failed: {e}")

    def _run_self_heal_diagnostics(self):
        """执行自主诊断与自愈循环 (RFC-012)."""
        if not hasattr(self, "clusterer"):
            return

        try:
            patterns = self.clusterer.get_recent_patterns()
            if not patterns:
                return

            print(f"🛡️ [Evo-Loop] Detected {len(patterns)} recurring violation patterns. Analyzing...")

            for pattern in patterns:
                threat = self.analyzer.analyze_pattern(pattern)
                if threat['level'] == "HIGH":
                    print(f"🔥 [Evo-Loop] HIGH THREAT detected from {threat['actor']}. Generating defense...")
                    self._apply_emergency_patch(threat)
        except Exception as e:
            print(f"⚠️ [Evo-Loop] Diagnostic failed: {e}")

    def _apply_emergency_patch(self, threat: dict):
        """生成并应用紧急防御补丁."""
        try:
            # 延迟获取 registry
            if self._registry is None:
                from gene_registry import GeneRegistry
                self._registry = GeneRegistry(self.memory)

            generator = AutoRfcGenerator(self._registry)
            gene_id = generator.generate_defensive_gene(threat)

            self.rev_log.record_change(gene_id, "apply_patch", f"evo-pulse-{int(time.time())}")

            # 发布系统修复事件
            self.bus.publish({
                "sender": "evolution_service",
                "receiver": "all",
                "intent": "system_patch_applied",
                "payload": {
                    "gene_id": gene_id,
                    "threat": threat
                }
            })
        except Exception as e:
            print(f"❌ [Evo-Loop] Failed to apply patch: {e}")

    def _process_cycle(self):
        try:
            # 1. 采集指标
            metrics = self._collect_metrics()

            # 2. 更新矩阵
            self._update_matrix(metrics)

            # 3. 发布演化事件
            self.bus.publish({
                "sender": "evolution_service",
                "receiver": "audit_log",
                "intent": "system_evolution",
                "payload": {
                    "metrics": metrics,
                    "timestamp": datetime.now().isoformat()
                }
            })
        except Exception as e:
            print(f"❌ [Evolution] Cycle failed: {e}")

    def _collect_metrics(self) -> dict[str, Any]:
        # 模拟旧 Pulsar 的指标采集逻辑
        # 实际应从 self.memory (HiveMemory) 读取事件统计
        events = self.memory.read_all_events() if hasattr(self.memory, "read_all_events") else []
        total = len(events)
        synced = sum(1 for ev in events if ev.get("status") == "synced")

        # 基础指标
        return {
            "total_events": total,
            "sync_rate": round((synced / total) if total else 1.0, 4),
            "context_load": self._estimate_load(),
            "timestamp": time.time()
        }

    def _estimate_load(self) -> float:
        if hasattr(os, "getloadavg"):
            return round(os.getloadavg()[0] / 8.0, 4) # 假设 8 核
        return 0.1

    def _update_matrix(self, metrics: dict[str, Any]):
        if not self.matrix_path.exists():
            return

        try:
            with open(self.matrix_path, encoding="utf-8") as f:
                content = f.read()
            if not content.strip():
                return  # File being written by another process; skip this cycle
            matrix = json.loads(content)
        except (json.JSONDecodeError, OSError):
            return  # Race condition or I/O error; skip silently

        nodes = matrix.get("nodes", [])
        # 简单的演化逻辑：如果同步率高且负载低，提升 infra 节点的成熟度
        sync_rate = metrics.get("sync_rate", 1.0)
        load = metrics.get("context_load", 0.0)

        delta = 0
        if sync_rate > 0.9 and load < 0.5:
            delta = 1
        elif sync_rate < 0.5:
            delta = -1

        for node in nodes:
            if node.get("pillar") == 8: # Infrastructure
                node["maturity"] = max(0, min(100, node.get("maturity", 0) + delta))
                node["last_evolved"] = datetime.now().isoformat()

        with open(self.matrix_path, "w", encoding="utf-8") as f:
            json.dump(matrix, f, indent=2, ensure_ascii=False)

        print(f"✅ [Evolution] Matrix updated. Infra maturation delta: {delta}")
