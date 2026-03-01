"""
tests/test_gene_registry.py
Tests for GeneRegistry capability pack management API (RFC-012 SQLite migration).
Covers: _ensure_capability_metadata, add_capability_pack, remove_capability_pack,
        list_capability_packs, get_pack_genes, load_capability_pack.
"""
from __future__ import annotations

# Force the real gene_master by loading directly from file path,
# bypassing any stubs injected into sys.modules by other test files.
import importlib.util as _ilu
import sqlite3
from pathlib import Path

import pytest

_GENE_MASTER_FILE = (
    Path(__file__).parent.parent
    / "08-infrastructure" / "02-systems" / "cortex" / "gene_master.py"
)
_spec = _ilu.spec_from_file_location("_gene_master_real", _GENE_MASTER_FILE)
_gm = _ilu.module_from_spec(_spec)
_spec.loader.exec_module(_gm)
GeneRegistry = _gm.GeneRegistry


# ---------------------------------------------------------------------------
# In-memory SQLite mock matching HiveMemory execute_read / execute_write API
# ---------------------------------------------------------------------------

class _InMemoryDB:
    """Thin SQLite in-memory backend that matches HiveMemory's API."""

    def __init__(self):
        self._con = sqlite3.connect(":memory:")
        self._con.row_factory = sqlite3.Row

    def execute_write(self, sql: str, params: tuple = ()) -> None:
        self._con.execute(sql, params)
        self._con.commit()

    def execute_read(self, sql: str, params: tuple = ()) -> list[dict]:
        cur = self._con.execute(sql, params)
        return [dict(r) for r in cur.fetchall()]


@pytest.fixture
def db():
    return _InMemoryDB()


@pytest.fixture
def registry(db):
    pass  # GeneRegistry imported at module level
    return GeneRegistry(memory=db, key_manager=None, auditor=None)


# ════════════════════════════════════════════════════════════════════════════
# Schema & seeding
# ════════════════════════════════════════════════════════════════════════════

class TestEnsureCapabilityMetadata:
    def test_table_created_on_init(self, db):
        pass  # GeneRegistry imported at module level
        GeneRegistry(memory=db)
        rows = db.execute_read("SELECT name FROM sqlite_master WHERE type='table' AND name='capability_packs'")
        assert rows, "capability_packs table must exist after GeneRegistry.__init__"

    def test_default_packs_seeded(self, registry):
        rows = registry.db.execute_read("SELECT DISTINCT pack_id FROM capability_packs") \
            if hasattr(registry, 'db') else \
            registry.memory.execute_read("SELECT DISTINCT pack_id FROM capability_packs")
        pack_ids = {r["pack_id"] for r in rows}
        assert "Architect_Hardener" in pack_ids
        assert "Security_Auditor" in pack_ids
        assert "Speed_Optimizer" in pack_ids

    def test_seeding_is_idempotent(self, db):
        pass  # GeneRegistry imported at module level
        GeneRegistry(memory=db)  # first init seeds
        GeneRegistry(memory=db)  # second init must not duplicate
        rows = db.execute_read("SELECT * FROM capability_packs WHERE pack_id='Architect_Hardener'")
        gene_ids = [r["gene_id"] for r in rows]
        assert len(gene_ids) == len(set(gene_ids)), "No duplicate gene_ids per pack_id"

    def test_name_and_description_columns_exist(self, db):
        pass  # GeneRegistry imported at module level
        GeneRegistry(memory=db)
        cols = {r["name"] for r in db.execute_read("PRAGMA table_info(capability_packs)")}
        assert "name" in cols
        assert "description" in cols


# ════════════════════════════════════════════════════════════════════════════
# add_capability_pack
# ════════════════════════════════════════════════════════════════════════════

class TestAddCapabilityPack:
    def test_add_new_pack(self, registry):
        registry.add_capability_pack(
            "Test_Pack",
            ["gene_a", "gene_b"],
            name="Test Pack",
            description="For testing",
        )
        genes = registry.get_pack_genes("Test_Pack")
        assert "gene_a" in genes
        assert "gene_b" in genes

    def test_add_pack_stores_name_description(self, registry):
        registry.add_capability_pack("Named_Pack", ["g1"], name="Named", description="Desc")
        rows = registry.memory.execute_read(
            "SELECT name, description FROM capability_packs WHERE pack_id = ?", ("Named_Pack",)
        )
        assert rows[0]["name"] == "Named"
        assert rows[0]["description"] == "Desc"

    def test_add_pack_idempotent(self, registry):
        registry.add_capability_pack("Dup_Pack", ["g1", "g2"])
        registry.add_capability_pack("Dup_Pack", ["g1", "g2"])  # second add is no-op
        genes = registry.get_pack_genes("Dup_Pack")
        assert len(genes) == len(set(genes))

    def test_add_extends_existing_pack(self, registry):
        registry.add_capability_pack("Ext_Pack", ["g1"])
        registry.add_capability_pack("Ext_Pack", ["g2"])
        genes = registry.get_pack_genes("Ext_Pack")
        assert "g1" in genes
        assert "g2" in genes

    def test_add_empty_gene_list(self, registry):
        registry.add_capability_pack("Empty_Pack", [])
        genes = registry.get_pack_genes("Empty_Pack")
        assert genes == []


# ════════════════════════════════════════════════════════════════════════════
# remove_capability_pack
# ════════════════════════════════════════════════════════════════════════════

class TestRemoveCapabilityPack:
    def test_remove_existing_pack(self, registry):
        registry.add_capability_pack("To_Remove", ["g1", "g2"])
        count = registry.remove_capability_pack("To_Remove")
        assert count == 2
        genes = registry.get_pack_genes("To_Remove")
        assert genes == []

    def test_remove_nonexistent_pack_returns_zero(self, registry):
        count = registry.remove_capability_pack("Nonexistent_Pack_XYZ")
        assert count == 0

    def test_remove_does_not_affect_other_packs(self, registry):
        registry.add_capability_pack("Pack_A", ["g1"])
        registry.add_capability_pack("Pack_B", ["g2"])
        registry.remove_capability_pack("Pack_A")
        assert registry.get_pack_genes("Pack_B") == ["g2"]


# ════════════════════════════════════════════════════════════════════════════
# list_capability_packs
# ════════════════════════════════════════════════════════════════════════════

class TestListCapabilityPacks:
    def test_list_returns_all_default_packs(self, registry):
        packs = registry.list_capability_packs()
        pack_ids = {p["pack_id"] for p in packs}
        assert {"Architect_Hardener", "Security_Auditor", "Speed_Optimizer"}.issubset(pack_ids)

    def test_list_pack_has_required_keys(self, registry):
        packs = registry.list_capability_packs()
        for p in packs:
            assert "pack_id" in p
            assert "name" in p
            assert "description" in p
            assert "gene_ids" in p
            assert isinstance(p["gene_ids"], list)

    def test_list_reflects_added_pack(self, registry):
        registry.add_capability_pack("List_Test", ["g1"], name="LT", description="test")
        packs = registry.list_capability_packs()
        ids = {p["pack_id"] for p in packs}
        assert "List_Test" in ids

    def test_list_does_not_include_removed_pack(self, registry):
        registry.add_capability_pack("To_Remove2", ["g1"])
        registry.remove_capability_pack("To_Remove2")
        packs = registry.list_capability_packs()
        ids = {p["pack_id"] for p in packs}
        assert "To_Remove2" not in ids

    def test_list_gene_ids_correct(self, registry):
        registry.add_capability_pack("Gene_List_Test", ["x1", "x2", "x3"])
        packs = registry.list_capability_packs()
        target = next(p for p in packs if p["pack_id"] == "Gene_List_Test")
        assert set(target["gene_ids"]) == {"x1", "x2", "x3"}
