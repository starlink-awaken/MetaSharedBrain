import json
import os
import sqlite3
import sys
from datetime import datetime, timedelta
from pathlib import Path


# 🎯 Path Resolution for SharedBrain
def resolve_root() -> Path:
    current = Path(__file__).resolve()
    for parent in current.parents:
        if (parent / "00-origin").exists() and (parent / "08-infrastructure").exists():
            return parent
    return current.parents[3]

ROOT_DIR = resolve_root()
CORE_PATH = ROOT_DIR / "08-infrastructure/02-systems/core"
if str(CORE_PATH) not in sys.path:
    sys.path.insert(0, str(CORE_PATH))

try:
    from system_loader import SystemLoader
    ModelRouter = SystemLoader.load(
        candidates=["cortex.hybrid.router", "router"],
        symbol="ModelRouter",
        required=False
    )
except ImportError:
    ModelRouter = None

DB_PATH = ROOT_DIR / "07-memory/02-state/event_log.db"
OUTPUT_DIR = ROOT_DIR / "07-memory/05-knowledge/distilled"

class KnowledgeDistiller:
    """
    KnowledgeDistiller: Synthesizes long-term knowledge from event logs.
    """

    def __init__(self):
        self.router = ModelRouter() if ModelRouter else None
        os.makedirs(OUTPUT_DIR, exist_ok=True)

    def distill_recent_events(self, hours=24):
        print(f"🧠 [Distiller] Processing events from the last {hours} hours...")

        if not os.path.exists(DB_PATH):
            print(f"❌ [Distiller] Event log database not found at {DB_PATH}")
            return

        since_ts = (datetime.now() - timedelta(hours=hours)).timestamp()

        try:
            conn = sqlite3.connect(str(DB_PATH))
            cursor = conn.cursor()
            cursor.execute(
                "SELECT type, payload, timestamp FROM events WHERE timestamp > ? ORDER BY timestamp ASC",
                (since_ts,)
            )
            rows = cursor.fetchall()
            conn.close()
        except Exception as e:
            print(f"❌ [Distiller] Database error: {e}")
            return

        if not rows:
            print("ℹ️ [Distiller] No recent events to distill.")
            return

        events_summary = []
        for r_type, payload_str, ts in rows[-100:]:
            try:
                payload = json.loads(payload_str)
                clean_payload = {k: v for k, v in payload.items() if k not in ['context', 'metadata']}
                events_summary.append({
                    "type": r_type,
                    "time": datetime.fromtimestamp(ts).isoformat(),
                    "summary": str(clean_payload)[:300]
                })
            except Exception:
                continue

        if not self.router:
            print("⚠️ [Distiller] ModelRouter not available. Mocking distillation.")
            summary = "# Mock Distillation\n\nAutomated summary of events (Mock)."
        else:
            prompt = f"""You are the SharedBrain Knowledge Distiller.
Analyze the following stream of system events and synthesize them into a 'SharedBrain Evolution Report'.
Focus on: Successfully completed tasks, key architectural changes, and any recurring issues or patterns.

Events Stream:
{json.dumps(events_summary, indent=2)}

Output the report in Markdown format with frontmatter (Type: Knowledge, Layer: L4)."""

            try:
                print("🚦 [Distiller] Routing to LLM...")
                summary = self.router.route(prompt, layer="L3")
            except Exception as e:
                print(f"❌ [Distiller] LLM Routing failed: {e}")
                summary = f"# Distillation Error\n\nFailed to call LLM: {e}"

        timestamp_str = datetime.now().strftime('%Y%m%d-%H%M%S')
        filename = f"distilled-report-{timestamp_str}.md"
        output_path = OUTPUT_DIR / filename

        if not summary.startswith("---"):
            summary = f"""---
Type: Knowledge
Status: ACTIVE
Version: 1.0
Created: '{datetime.now().strftime('%Y-%m-%d')}'
Layer: L4
Source: event_log_distillation
---

{summary}"""

        output_path.write_text(summary, encoding="utf-8")
        print(f"✅ [Distiller] Knowledge saved to: {output_path}")

if __name__ == "__main__":
    distiller = KnowledgeDistiller()
    distiller.distill_recent_events()
