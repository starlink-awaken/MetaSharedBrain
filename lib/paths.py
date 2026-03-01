"""
lib/paths.py — Centralized path resolution for SharedBrain.

Usage:
    from lib.paths import ROOT_DIR, HIVE_CORE_DB, MEMORY_DIR

All modules should import from here instead of computing paths locally.
This eliminates the 125+ scattered ROOT_DIR = Path(...) definitions.
"""
from pathlib import Path

# ── Root ────────────────────────────────────────────────────────────────────
# Resolved relative to this file (lib/paths.py → SharedBrain/)
ROOT_DIR: Path = Path(__file__).resolve().parent.parent

# ── Pillars ──────────────────────────────────────────────────────────────────
HEAVEN_DIR: Path = ROOT_DIR / "02-heaven"
GOVERNANCE_DIR: Path = ROOT_DIR / "04-governance"
ACTORS_DIR: Path = ROOT_DIR / "05-actors"
CONTEXT_DIR: Path = ROOT_DIR / "06-context"
MEMORY_DIR: Path = ROOT_DIR / "07-memory"
INFRA_DIR: Path = ROOT_DIR / "08-infrastructure"
OUTPUT_DIR: Path = ROOT_DIR / "09-output"
SUPPORT_DIR: Path = ROOT_DIR / "10-support"

# ── Key sub-paths ─────────────────────────────────────────────────────────────
SCRIPTS_DIR: Path = SUPPORT_DIR / "01-scripts"
BRIDGE_DIR: Path = SUPPORT_DIR / "03-bridge"
SYSTEMS_DIR: Path = INFRA_DIR / "02-systems"
SQLITE_DIR: Path = MEMORY_DIR / "04-sqlite"
BACKUPS_DIR: Path = MEMORY_DIR / "11-backups"

# ── Databases ─────────────────────────────────────────────────────────────────
HIVE_CORE_DB: Path = ROOT_DIR / "HIVE_CORE.db"
HIVE_MEMORY_DB: Path = SQLITE_DIR / "hive_memory.db"

# ── Logs ──────────────────────────────────────────────────────────────────────
LOGS_DIR: Path = ROOT_DIR / "logs"
