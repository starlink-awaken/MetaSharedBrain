import os
import sys
import time

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../..")))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../cronos")))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), ".")))

from cronos import Cronos
from reflex import reflex


def test_listener(payload):
    print(f"\n[TEST LISTENER] Received event: {payload['_event_type']}")
    print(f"[TEST LISTENER] Payload: {payload}\n")


if __name__ == "__main__":
    print("Setting up Reflex test...")

    # Register a test listener
    reflex.on("HEARTBEAT", test_listener)
    reflex.on("SYSTEM_START", test_listener)

    # Start Cronos with a short interval
    print("Starting Cronos...")
    cronos = Cronos(interval_seconds=2)

    # Run for a few seconds then stop
    try:
        # We run start() in a separate thread or just let it run for a bit if we modified start to be non-blocking
        # But start() is blocking. So we'll just run it and expect the user to kill it or we rely on the fact
        # that we can't easily kill it from code without threading.
        # For this test, let's just run it for 5 seconds by hacking Cronos or just running it.

        # Actually, let's just manually trigger tick() to test integration without blocking
        cronos.reflex.dispatch("SYSTEM_START", {"mode": "test"})
        time.sleep(1)
        cronos.tick()
        time.sleep(1)
        cronos.tick()

    except KeyboardInterrupt:
        pass

    print("Test complete.")
