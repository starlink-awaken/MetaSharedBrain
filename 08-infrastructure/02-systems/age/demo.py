#!/usr/bin/env python3
"""
AGE Demo Script
Demonstrates basic AGE functionality without external dependencies.
"""

import logging
import sys
import time
from pathlib import Path

# ── Path bootstrap so `age.*` and all SharedBrain imports resolve correctly ─
_ROOT = Path(__file__).resolve().parent.parent.parent.parent  # SharedBrain root
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

try:
    import lib.bootstrap  # noqa: F401 — sets up all source-root paths
except ImportError:
    pass  # Running from a context that already has paths configured

from age.age_engine import AGEEngine  # noqa: E402
from age.capabilities.example_capability import ExampleCapability  # noqa: E402

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def main():
    """Run AGE demo"""
    logger.info("=" * 60)
    logger.info("AGE (Autonomous Governance Engine) Demo")
    logger.info("=" * 60)

    # Get root directory
    root_dir = Path(__file__).parent.parent.parent.parent.parent
    logger.info(f"Root directory: {root_dir}")

    # Initialize AGE (without event bus for demo)
    logger.info("\n1. Initializing AGE Engine...")
    age = AGEEngine(root_dir, event_bus=None)

    # Register example capability
    logger.info("\n2. Registering example capability...")
    example_cap = ExampleCapability(root_dir)
    age.capability_manager.register(example_cap)

    # Start AGE
    logger.info("\n3. Starting AGE Engine...")
    age.start()

    # Get status
    logger.info("\n4. Getting AGE status...")
    status = age.get_status()
    logger.info(f"Status: {status}")

    # Manually trigger example policy
    logger.info("\n5. Manually triggering example policy...")
    execution_id = age.trigger_manual("example-policy")
    if execution_id:
        logger.info(f"Execution scheduled: {execution_id}")
    else:
        logger.warning("Failed to schedule execution")

    # Wait for execution to complete
    logger.info("\n6. Waiting for execution to complete...")
    time.sleep(2)

    # Get final status
    logger.info("\n7. Getting final status...")
    final_status = age.get_status()
    logger.info(f"Final status: {final_status}")

    # Stop AGE
    logger.info("\n8. Stopping AGE Engine...")
    age.stop()

    logger.info("\n" + "=" * 60)
    logger.info("Demo completed successfully!")
    logger.info("=" * 60)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        logger.error(f"Demo failed: {e}", exc_info=True)
        sys.exit(1)
