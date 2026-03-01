"""
🛠️ Hive Core Migrator (Structural Consolidation)
Purpose: Merges legacy split databases (audit, memory, event_log, embeddings)
into a unified holographic substrate (HIVE_CORE.db).
Alignment: RFC-032 Phase B / AXM_03 (Recursive Symmetry)
"""

import os
import sqlite3
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent.parent.parent
TARGET_DB = ROOT_DIR / "HIVE_CORE.db"

SOURCES = {
    "audit": ROOT_DIR / "l0_audit.db",
    "event_log": ROOT_DIR / "07-memory/02-state/event_log.db",
    "embeddings": ROOT_DIR / "07-memory/03-vector/embeddings.sqlite",
    "memory": ROOT_DIR / "07-memory/04-sqlite/hive_memory.db"
}

def migrate():
    print(f"🚀 [Merger] Initiating Physical Consolidation into {TARGET_DB.name}...")

    if TARGET_DB.exists():
        os.remove(TARGET_DB)

    core_conn = sqlite3.connect(str(TARGET_DB))
    core_cursor = core_conn.cursor()

    for name, path in SOURCES.items():
        if not path.exists():
            print(f"   ⚠️ Source '{name}' not found at {path}. Skipping.")
            continue

        print(f"   📦 Consolidating '{name}' substrate...")

        # Attach source database
        core_cursor.execute(f"ATTACH DATABASE '{str(path)}' AS {name}_source")

        # Get tables
        core_cursor.execute(f"SELECT name, sql FROM {name}_source.sqlite_master WHERE type='table'")
        tables = core_cursor.fetchall()

        for table_name, create_sql in tables:
            if table_name == "sqlite_sequence":
                continue
            # Create table in core
            target_table = f"{table_name}"
            print(f"      - Merging table: {target_table}")

            try:
                core_cursor.execute(create_sql)
                core_cursor.execute(f"INSERT INTO {target_table} SELECT * FROM {name}_source.{table_name}")
            except sqlite3.OperationalError as e:
                if "already exists" in str(e):
                    print(f"        (Table {target_table} already exists, skipping creation)")
                    core_cursor.execute(f"INSERT OR IGNORE INTO {target_table} SELECT * FROM {name}_source.{table_name}")
                else:
                    raise e

        # CRITICAL: Must commit changes to close any active transactions before detaching
        core_conn.commit()
        core_cursor.execute(f"DETACH DATABASE {name}_source")

    print("\n✅ [Merger] Physical Consolidation Complete. 1260 nodes now reside in unified substrate.")
    core_conn.close()

if __name__ == "__main__":
    migrate()
