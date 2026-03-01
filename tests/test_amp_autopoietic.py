import json
import os
import sqlite3
import sys
import time
from pathlib import Path

# 🎯 Path Alignment — _INFRA inserted LAST so event_bus/ package takes priority over hive/event_bus.py
ROOT_DIR = Path(__file__).resolve().parent.parent
_INFRA = ROOT_DIR / '08-infrastructure/02-systems'
sys.path.insert(0, str(_INFRA / 'cortex'))
sys.path.insert(0, str(_INFRA / 'governance'))
sys.path.insert(0, str(_INFRA / 'memory'))
sys.path.insert(0, str(_INFRA / 'hive'))
sys.path.insert(0, str(_INFRA / 'core'))
sys.path.insert(0, str(_INFRA))  # Must be first: provides event_bus/ package (directory)

from event_bus.bus.bridge import EventBusBridge as EventBus  # noqa: E402
from hive_memory import HiveMemory  # noqa: E402
from pulse_engine import HivePulseEngine  # noqa: E402


def test_amp_full_cycle():
    print("--- Testing RFC-029: AMP Full Cycle ---")

    # 1. Test Semantic Ring (Frontmatter Filter)
    deprecated_file = Path("tests/noise_deprecated.md")
    deprecated_file.write_text("---\nStatus: DEPRECATED\n---\n# Junk\nTrash content.")

    import synapse
    synapse_data = synapse.build_graph_data()
    nodes = synapse_data['data']['nodes']

    if str(deprecated_file) in nodes:
        print("❌ FAILURE: Semantic Ring failed to ignore DEPRECATED file.")
    else:
        print("✅ SUCCESS: Semantic Ring ignored DEPRECATED file.")

    # 2. Test Physical Ring (Suffix Contract)
    wal_file = Path("tests/noise.db-wal")
    wal_file.write_text("dummy")

    layer = synapse.resolve_layer(str(wal_file), synapse_data['layer_map'])
    if layer == "L4_IGNORED":
        print("✅ SUCCESS: Physical Ring ignored .db-wal file.")
    else:
        print(f"❌ FAILURE: Physical Ring layer resolution: {layer}")

    # 3. Test Evolutionary Ring (Entropy Radar)
    bus = EventBus()
    memory = HiveMemory(db_path='test_amp.db')
    memory.init_db()

    # Inject high IO for a directory
    audit_db = "l0_audit.db"
    # Back up existing
    backup = False
    if os.path.exists(audit_db):
        os.rename(audit_db, "l0_audit.db.bak")
        backup = True

    conn = sqlite3.connect(audit_db)
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS activity_logs (id INTEGER PRIMARY KEY AUTOINCREMENT, trace_id TEXT, agent_id TEXT, action TEXT, payload TEXT, timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP)")

    noisy_dir = "08-infrastructure/temp_noisy_logs"
    for i in range(50):
        payload = json.dumps({"target": f"{noisy_dir}/log_{i}.tmp"})
        cursor.execute("INSERT INTO activity_logs (trace_id, agent_id, action, payload) VALUES (?, ?, ?, ?)",
                       (f"t-{i}", "@Tool", "WRITE", payload))
    conn.commit()
    conn.close()

    engine = HivePulseEngine(ROOT_DIR, bus, memory, interval=1)

    suggestion_captured = []
    def monitor(event):
        if event.intent == "hygiene_suggestion":
            suggestion_captured.append(event)
            print(f"💡 [TEST] Captured Hygiene Suggestion: {event.payload['directory']}")

    bus.subscribe("test_monitor", monitor)

    print("🚀 Triggering 10 pulses to wake Entropy Radar...")
    for _ in range(10):
        engine.trigger_now()

    time.sleep(1)

    if suggestion_captured:
        print("✅ SUCCESS: Entropy Radar detected high-IO noise.")
    else:
        print("❌ FAILURE: Entropy Radar did not trigger.")

    # Cleanup
    if os.path.exists("test_amp.db"):
        os.remove("test_amp.db")
    if deprecated_file.exists():
        deprecated_file.unlink()
    if wal_file.exists():
        wal_file.unlink()
    if os.path.exists(audit_db):
        os.remove(audit_db)
    if backup:
        os.rename("l0_audit.db.bak", audit_db)

if __name__ == "__main__":
    test_amp_full_cycle()
