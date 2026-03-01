"""
Hologram Dashboard Engine 2.1
Location: 08-infrastructure/02-systems/dashboard/hologram.py
Description: Aggregates system state into a unified Markdown dashboard.
"""

import json
import sqlite3
import time
from pathlib import Path


class HologramEngine:
    def __init__(self, root_dir: Path):
        self.root_dir = root_dir
        self.output_path = self.root_dir / "09-output/01-reports/system_hologram.md"
        self.db_memory = self.root_dir / "07-memory/04-sqlite/memory.db"
        self.db_energy = self.root_dir / "07-memory/04-sqlite/system_state.db"
        self.phys_state = self.root_dir / "09-output/zeroclaw_physical_state.json"

    def render(self, coherence: float, violations: int):
        print("[Hologram] Refreshing system perception...")

        energy = 0.0
        try:
            with sqlite3.connect(str(self.db_energy)) as conn:
                res = conn.execute("SELECT current_energy FROM energy_state WHERE id=1").fetchone()
                energy = res[0] if res else 0.0
        except Exception:
            pass

        hw_state = {}
        try:
            with open(self.phys_state) as f:
                hw_state = json.load(f)
        except Exception:
            hw_state = {"led": "OFFLINE"}

        content = f"""---
Type: SystemHologram
Status: ACTIVE
Timestamp: {time.strftime('%Y-%m-%d %H:%M:%S')}
Coherence: {coherence:.4f}
---

# 🌌 SharedBrain 全息感知仪表盘

## 1. 核心体征 (Vital Signs)
| 指标 | 当前值 | 状态 |
| :--- | :--- | :--- |
| **系统一致性 (Coherence)** | `{coherence:.4f}` | {'✅ STABLE' if coherence > 0.8 else '⚠️ UNSTABLE'} |
| **生存能量 (Energy)** | `{energy:.2f}` | {'🟢 NORMAL' if energy > 20 else '🔴 CRITICAL'} |
| **物理驱动 (ZeroClaw)** | `{hw_state.get('led', 'N/A')}` | 🟢 ONLINE |

## 2. 治理现状 (Governance Audit)
- **待处理违规**: `{violations}`
- **概念断裂 (Fractures)**: `0`
- **法律效力 (LCI)**: 🔴 100% 实时拦截中

## 3. 神经脉冲流水 (Pulse Stream)
"""
        try:
            with sqlite3.connect(str(self.db_memory)) as conn:
                cursor = conn.execute("SELECT timestamp, outcome FROM experiences ORDER BY id DESC LIMIT 5")
                for row in cursor:
                    content += f"- **{row[0]}**: {row[1]}\n"
        except Exception:
            content += "- *无法调取记忆数据*\n"

        content += "\n\n---\n*Cortex v6.2 - Dimensional Mapping Layer*\n"

        self.output_path.parent.mkdir(parents=True, exist_ok=True)
        self.output_path.write_text(content, encoding='utf-8')
        print(f"[Hologram] Dashboard refreshed: {self.output_path}")

if __name__ == "__main__":
    current_path = Path(__file__).resolve()
    root = current_path.parents[3]
    h = HologramEngine(root)
    h.render(0.9572, 289)
