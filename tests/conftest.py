"""
pytest configuration and fixtures for SharedBrain tests.

Authority: 04-governance/03-standards/testing-standard.md
"""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT_DIR))  # makes `from lib.xxx import ...` work
sys.path.insert(0, str(ROOT_DIR / "10-support" / "01-scripts"))

# Add system module paths for testing
sys.path.insert(0, str(ROOT_DIR / "08-infrastructure" / "02-systems" / "memory"))
sys.path.insert(0, str(ROOT_DIR / "08-infrastructure" / "02-systems" / "hive"))
sys.path.insert(0, str(ROOT_DIR / "08-infrastructure" / "02-systems" / "cortex"))
# AGE (Autonomous Governance Engine) — required for AGE feature tests
sys.path.insert(0, str(ROOT_DIR / "08-infrastructure" / "02-systems"))
