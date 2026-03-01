import os
import sys
import threading
import time

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../..")))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../reflex")))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), ".")))

from reflex import reflex
from skillforge import SkillForge


def trigger_evolution():
    print("\n[TEST] Triggering EVOLUTION event...")
    reflex.dispatch("EVOLUTION", {"source": "test_script"})


if __name__ == "__main__":
    print("Setting up SkillForge test...")

    # Initialize SkillForge
    forge = SkillForge()

    # Trigger event after a short delay
    threading.Timer(1.0, trigger_evolution).start()

    # Run for a few seconds
    try:
        time.sleep(3)
    except KeyboardInterrupt:
        pass

    print("Test complete.")
