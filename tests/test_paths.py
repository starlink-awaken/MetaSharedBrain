"""
Tests for lib/paths.py

Covers: ROOT_DIR validity, all pillar Path objects, DB suffix conventions,
        key sub-path relationships, and LOGS_DIR naming.

NOTE: lib/paths.py is loaded via importlib.util.spec_from_file_location to
avoid import-shadowing by 10-support/01-scripts/lib/ (which also has an
__init__.py but no paths.py).  This is safe for all pytest collection orders.
"""

import importlib.util
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

# Load lib/paths.py directly to avoid package-resolution shadowing
_spec = importlib.util.spec_from_file_location(
    "lib.paths", REPO_ROOT / "lib" / "paths.py"
)
_paths_mod = importlib.util.module_from_spec(_spec)
sys.modules.setdefault("lib.paths", _paths_mod)
_spec.loader.exec_module(_paths_mod)

ACTORS_DIR   = _paths_mod.ACTORS_DIR
BACKUPS_DIR  = _paths_mod.BACKUPS_DIR
BRIDGE_DIR   = _paths_mod.BRIDGE_DIR
CONTEXT_DIR  = _paths_mod.CONTEXT_DIR
GOVERNANCE_DIR = _paths_mod.GOVERNANCE_DIR
HEAVEN_DIR   = _paths_mod.HEAVEN_DIR
HIVE_CORE_DB = _paths_mod.HIVE_CORE_DB
HIVE_MEMORY_DB = _paths_mod.HIVE_MEMORY_DB
INFRA_DIR    = _paths_mod.INFRA_DIR
LOGS_DIR     = _paths_mod.LOGS_DIR
MEMORY_DIR   = _paths_mod.MEMORY_DIR
OUTPUT_DIR   = _paths_mod.OUTPUT_DIR
ROOT_DIR     = _paths_mod.ROOT_DIR
SCRIPTS_DIR  = _paths_mod.SCRIPTS_DIR
SQLITE_DIR   = _paths_mod.SQLITE_DIR
SUPPORT_DIR  = _paths_mod.SUPPORT_DIR
SYSTEMS_DIR  = _paths_mod.SYSTEMS_DIR


class TestRootDir:
    def test_root_dir_is_path_instance(self):
        assert isinstance(ROOT_DIR, Path)

    def test_root_dir_is_absolute(self):
        assert ROOT_DIR.is_absolute()

    def test_root_dir_exists(self):
        assert ROOT_DIR.exists(), "ROOT_DIR should resolve to a real directory"

    def test_root_dir_is_directory(self):
        assert ROOT_DIR.is_dir()


class TestPillarDirs:
    """All pillar directories should be Path instances under ROOT_DIR."""

    PILLARS = [
        ("HEAVEN_DIR", HEAVEN_DIR, "02-heaven"),
        ("GOVERNANCE_DIR", GOVERNANCE_DIR, "04-governance"),
        ("ACTORS_DIR", ACTORS_DIR, "05-actors"),
        ("CONTEXT_DIR", CONTEXT_DIR, "06-context"),
        ("MEMORY_DIR", MEMORY_DIR, "07-memory"),
        ("INFRA_DIR", INFRA_DIR, "08-infrastructure"),
        ("OUTPUT_DIR", OUTPUT_DIR, "09-output"),
        ("SUPPORT_DIR", SUPPORT_DIR, "10-support"),
    ]

    def test_all_pillars_are_path_objects(self):
        for name, p, _ in self.PILLARS:
            assert isinstance(p, Path), f"{name} should be a Path"

    def test_all_pillars_are_absolute(self):
        for name, p, _ in self.PILLARS:
            assert p.is_absolute(), f"{name} should be absolute"

    def test_all_pillars_under_root(self):
        for name, p, folder in self.PILLARS:
            assert p == ROOT_DIR / folder, f"{name} should be ROOT_DIR / '{folder}'"


class TestSubPaths:
    """Key sub-paths should be correctly derived from their parent dirs."""

    def test_scripts_dir_under_support(self):
        assert SCRIPTS_DIR == SUPPORT_DIR / "01-scripts"

    def test_bridge_dir_under_support(self):
        assert BRIDGE_DIR == SUPPORT_DIR / "03-bridge"

    def test_systems_dir_under_infra(self):
        assert SYSTEMS_DIR == INFRA_DIR / "02-systems"

    def test_sqlite_dir_under_memory(self):
        assert SQLITE_DIR == MEMORY_DIR / "04-sqlite"

    def test_backups_dir_under_memory(self):
        assert BACKUPS_DIR == MEMORY_DIR / "11-backups"

    def test_logs_dir_under_root(self):
        assert LOGS_DIR == ROOT_DIR / "logs"


class TestDatabasePaths:
    """All DB paths should end in .db and be Path objects."""

    DB_PATHS = [
        ("HIVE_CORE_DB", HIVE_CORE_DB),
        ("HIVE_MEMORY_DB", HIVE_MEMORY_DB),
    ]

    def test_db_paths_are_path_objects(self):
        for name, p in self.DB_PATHS:
            assert isinstance(p, Path), f"{name} should be a Path"

    def test_db_paths_end_with_dot_db(self):
        for name, p in self.DB_PATHS:
            assert p.suffix == ".db", f"{name} should end with .db, got {p.suffix!r}"

    def test_hive_core_db_at_root(self):
        assert HIVE_CORE_DB.parent == ROOT_DIR

    def test_hive_memory_db_under_sqlite(self):
        assert HIVE_MEMORY_DB.parent == SQLITE_DIR
