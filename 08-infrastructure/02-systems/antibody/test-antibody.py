import os
import sys
import threading
import time

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../..")))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../reflex")))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), ".")))

from antibody import Antibody
from reflex import reflex


def trigger_maintenance():
    print("\n[TEST] Triggering MAINTENANCE event...")
    reflex.dispatch("MAINTENANCE", {"source": "test_script"})


if __name__ == "__main__":
    print("Setting up Antibody test...")

    # Initialize Antibody (it registers itself with Reflex)
    antibody = Antibody()

    # Trigger event after a short delay
    threading.Timer(1.0, trigger_maintenance).start()

    # Run for a few seconds
    try:
        time.sleep(3)
    except KeyboardInterrupt:
        pass

    print("Test complete.")
