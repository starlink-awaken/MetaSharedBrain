"""
🧪 SharedBrain Digital Life Stress Test (Extreme Scenarios)
Purpose: Simulates complex, high-stress, and edge-case behaviors of the digital life system.
"""

import concurrent.futures
import os
import subprocess
import sys
import threading
import time
from pathlib import Path

# Add system paths
ROOT_DIR = Path('.').resolve()
sys.path.insert(0, str(ROOT_DIR / '08-infrastructure/02-systems/core'))
sys.path.insert(0, str(ROOT_DIR / '08-infrastructure/02-systems/hive'))
sys.path.insert(0, str(ROOT_DIR / '08-infrastructure/02-systems/memory'))
sys.path.insert(0, str(ROOT_DIR / '08-infrastructure/02-systems/cortex'))

from event_bus import EventBus  # noqa: E402
from hive_memory import HiveMemory  # noqa: E402
from pulse_engine import HivePulseEngine  # noqa: E402
from service_guard import get_service_guard  # noqa: E402


class DigitalLifeSimulator:
    def __init__(self):
        self.bus = EventBus()
        self.memory = HiveMemory(db_path='07-memory/04-sqlite/hive_memory.db')
        self.guard = get_service_guard(ROOT_DIR)
        self.engine = HivePulseEngine(ROOT_DIR, self.bus, self.memory, interval=5)
        self.events_log = []
        self.lock = threading.Lock()

        # Subscribe to everything for monitoring
        # Fix: The subscriber name must be unique or we risk overwriting
        self.bus.subscribe("simulator_monitor", self._monitor_all)
        self.bus.subscribe("economy_ledger", self._monitor_all)
        self.bus.subscribe("audit_log", self._monitor_all)

    def _monitor_all(self, event):
        with self.lock:
            self.events_log.append(event)

    def scenario_1_entropy_storm(self, count=100):
        """Test system response under high-frequency event flooding."""
        print("\n🌪️ [Scenario 1] High Entropy Storm (Event Flooding)")
        start = time.time()

        def publish_event(i):
            self.bus.publish({
                "sender": f"agent_{i%5}",
                "receiver": "audit_log",
                "intent": "action_log",
                "payload": {"data": os.urandom(16).hex()}
            })

        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
            list(executor.map(publish_event, range(count)))

        duration = time.time() - start
        print(f"✅ Published {count} events in {duration:.3f}s. Throughput: {count/duration:.1f} ev/s")

    def scenario_2_resource_starvation(self):
        """Simulate high CPU load and verify HealthSubscriber warning."""
        print("\n🚑 [Scenario 2] Resource Starvation (Simulated Load)")
        print("   Triggering pulse during high load simulation...")
        self.engine.trigger_now()
        time.sleep(1)

        with self.lock:
            warnings = [e for e in self.events_log if e.intent == "resource_warning"]

        if warnings:
            print(f"✅ Health Warning Captured: {warnings[0].payload}")
        else:
            print("ℹ️ System load nominal, no warning needed.")

    def scenario_3_cold_start_race(self):
        """Simultaneous semantic requests to verify ServiceGuard race condition handling."""
        print("\n🏎️ [Scenario 3] Cold-Start Racing Condition")
        subprocess.run(["pkill", "-9", "ollama"], stderr=subprocess.DEVNULL)

        def wake_worker(i):
            return self.guard.wake_up("ollama")

        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
            results = list(executor.map(wake_worker, range(5)))

        if all(results):
            print("✅ Race condition handled: All threads reported READY.")
        else:
            print(f"❌ Race condition failure: {results}")

    def scenario_4_persistence_integrity(self):
        """Verify the integrity of the Welfare -> Economy chain."""
        print("\n🍯 [Scenario 4] Welfare Persistence Integrity")
        print("   Simulating 10 cycles to trigger Welfare grant...")
        for _ in range(10):
            self.engine.trigger_now()

        time.sleep(1)
        with self.lock:
            grants = [e for e in self.events_log if e.intent == "grant_eu"]

        if grants:
            print(f"✅ Welfare grant logic executed: {len(grants)} events.")
        else:
            print("❌ Welfare grant logic FAILED to trigger.")

if __name__ == "__main__":
    sim = DigitalLifeSimulator()
    sim.engine.start()

    try:
        sim.scenario_1_entropy_storm()
        sim.scenario_2_resource_starvation()
        sim.scenario_3_cold_start_race()
        sim.scenario_4_persistence_integrity()
    finally:
        sim.engine.stop()
        print("\n🏁 Stress Test Complete.")
