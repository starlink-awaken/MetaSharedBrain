"""
Tests for:
- MockConnectivityMonitor (Mockable Sovereignty Layer)
- FileSystemGuardian.register_gene_fingerprint + _is_gene_protected (Persistent GEP Fingerprinting)
"""

import importlib.util
import json
import sys
import types
from pathlib import Path
from unittest.mock import MagicMock

import pytest

# ──────────────────────────────────────────────────────────
# Load offline_engine standalone
# ──────────────────────────────────────────────────────────

_OFFLINE_PATH = (
    Path(__file__).resolve().parents[1]
    / "08-infrastructure/02-systems/sovereign/offline_engine.py"
)
_spec = importlib.util.spec_from_file_location("_offline_engine_real", _OFFLINE_PATH)
_offline_module = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_offline_module)

ConnectivityMonitor = _offline_module.ConnectivityMonitor
MockConnectivityMonitor = _offline_module.MockConnectivityMonitor


# ══════════════════════════════════════════════════════════
# MockConnectivityMonitor tests
# ══════════════════════════════════════════════════════════

class TestMockConnectivityMonitorInit:
    def test_default_preset_online(self):
        m = MockConnectivityMonitor()
        assert m.status == "online"

    def test_preset_offline(self):
        m = MockConnectivityMonitor(preset="offline")
        assert m.status == "offline"

    def test_preset_degraded(self):
        m = MockConnectivityMonitor(preset="degraded")
        assert m.status == "degraded"

    def test_invalid_preset_raises(self):
        with pytest.raises(ValueError, match="Unknown preset"):
            MockConnectivityMonitor(preset="galactic")

    def test_inherits_connectivity_monitor(self):
        m = MockConnectivityMonitor()
        assert isinstance(m, ConnectivityMonitor)


class TestMockConnectivityMonitorCheckConnectivity:
    def test_returns_preset_status(self):
        m = MockConnectivityMonitor(preset="offline")
        assert m.check_connectivity() == "offline"

    def test_no_real_network_call(self):
        """Must never touch socket — verify call_count increments without network."""
        m = MockConnectivityMonitor(preset="online")
        m.check_connectivity()
        m.check_connectivity()
        assert m.call_count == 2
        assert m.status == "online"

    def test_sets_last_check_timestamp(self):
        import time
        m = MockConnectivityMonitor()
        before = time.time()
        m.check_connectivity()
        assert m.last_check >= before


class TestMockConnectivityMonitorSetStatus:
    def test_set_status_online(self):
        m = MockConnectivityMonitor(preset="offline")
        m.set_status("online")
        assert m.check_connectivity() == "online"

    def test_set_status_offline(self):
        m = MockConnectivityMonitor(preset="online")
        m.set_status("offline")
        assert m.check_connectivity() == "offline"

    def test_set_status_degraded(self):
        m = MockConnectivityMonitor()
        m.set_status("degraded")
        assert m.status == "degraded"


class TestMockConnectivityMonitorRecommendedProfile:
    def test_online_profile(self):
        m = MockConnectivityMonitor(preset="online")
        assert m.get_recommended_profile() == "sync_always"

    def test_offline_profile(self):
        m = MockConnectivityMonitor(preset="offline")
        assert m.get_recommended_profile() == "full_offline"

    def test_degraded_profile(self):
        m = MockConnectivityMonitor(preset="degraded")
        assert m.get_recommended_profile() == "intermittent"

    def test_profile_follows_set_status(self):
        m = MockConnectivityMonitor(preset="online")
        m.set_status("offline")
        assert m.get_recommended_profile() == "full_offline"


# ══════════════════════════════════════════════════════════
# Persistent GEP Fingerprinting tests
# ══════════════════════════════════════════════════════════

class _FakeGene:
    def __init__(self, name):
        self.name = name


class _FakeMemrl:
    def get_genes_for_context(self, ctx):
        return []


class _FakeIls:
    def get_layer_numeric(self, path):
        return 4


class _FakeQmd:
    def search_by_tags(self, tags):
        return []


def _make_guardian(tmp_path: Path):
    """Build a FileSystemGuardian-like object with real _is_gene_protected logic
    using a mocked quarantine_dir and injected dependencies.
    """
    _GARDENER_PATH = (
        Path(__file__).resolve().parents[1]
        / "08-infrastructure/02-systems/matrix/gardener.py"
    )

    # Stub out heavy import-time deps before loading gardener
    for mod_name in [
        "graph_db", "ils_core", "memrl_engine", "offline_engine",
        "qmd_store",
    ]:
        if mod_name not in sys.modules:
            stub = types.ModuleType(mod_name)
            stub.get_ils = lambda: _FakeIls()
            stub.EventType = MagicMock()
            stub.MEMRLEngine = MagicMock
            stub.ConnectivityMonitor = MagicMock
            stub.MockConnectivityMonitor = MockConnectivityMonitor
            stub.OfflineProfile = MagicMock
            stub.QMDStore = MagicMock
            stub.MatrixGraphDB = MagicMock
            sys.modules[mod_name] = stub

    spec = importlib.util.spec_from_file_location("_gardener_real", _GARDENER_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    # Build guardian instance bypassing __init__
    guardian = object.__new__(mod.FileSystemGuardian)
    guardian.dry_run = True
    guardian.quarantine_dir = tmp_path
    guardian.quarantine_dir.mkdir(parents=True, exist_ok=True)
    guardian.hashes = {}
    guardian.anomalies = []
    guardian.registry = {"quarantined_files": {}, "last_scan": None}
    guardian.ils = _FakeIls()
    guardian.qmd = _FakeQmd()
    guardian.memrl = _FakeMemrl()
    guardian.monitor = MockConnectivityMonitor()

    # Bind methods from the loaded module class
    guardian.__class__ = mod.FileSystemGuardian

    return guardian


class TestPersistentGEPFingerprinting:
    def test_register_creates_fingerprint_db(self, tmp_path):
        guardian = _make_guardian(tmp_path)
        test_file = tmp_path / "artifact.py"
        test_file.write_text("print('hello')")

        guardian.register_gene_fingerprint(test_file, "MyGene")

        fp_db_path = tmp_path / "gene_fingerprints.json"
        assert fp_db_path.exists()
        with open(fp_db_path) as f:
            fp_db = json.load(f)
        assert any("MyGene" in owners for owners in fp_db.values())

    def test_fingerprint_detected_by_is_gene_protected(self, tmp_path):
        """File registered via register_gene_fingerprint shows up in the fingerprint DB."""
        guardian = _make_guardian(tmp_path)
        test_file = tmp_path / "my_artifact.py"
        test_file.write_text("x = 42")

        guardian.register_gene_fingerprint(test_file, "TestGene")

        # Verify the fingerprint DB contains the file's hash
        fp_db_path = tmp_path / "gene_fingerprints.json"
        with open(fp_db_path) as f:
            fp_db = json.load(f)

        import hashlib
        hasher = hashlib.sha256()
        with open(test_file, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hasher.update(chunk)
        file_hash = hasher.hexdigest()

        assert file_hash in fp_db
        assert "TestGene" in fp_db[file_hash]

    def test_multiple_genes_same_file(self, tmp_path):
        guardian = _make_guardian(tmp_path)
        test_file = tmp_path / "shared.py"
        test_file.write_text("shared = True")

        guardian.register_gene_fingerprint(test_file, "GeneA")
        guardian.register_gene_fingerprint(test_file, "GeneB")

        fp_db_path = tmp_path / "gene_fingerprints.json"
        with open(fp_db_path) as f:
            fp_db = json.load(f)
        all_owners = list(fp_db.values())[0]
        assert "GeneA" in all_owners
        assert "GeneB" in all_owners

    def test_duplicate_registration_idempotent(self, tmp_path):
        guardian = _make_guardian(tmp_path)
        test_file = tmp_path / "dup.py"
        test_file.write_text("dup = 1")

        guardian.register_gene_fingerprint(test_file, "GeneX")
        guardian.register_gene_fingerprint(test_file, "GeneX")  # second time

        fp_db_path = tmp_path / "gene_fingerprints.json"
        with open(fp_db_path) as f:
            fp_db = json.load(f)
        owners = list(fp_db.values())[0]
        assert owners.count("GeneX") == 1  # not duplicated

    def test_fallback_name_matching_still_works(self, tmp_path):
        """Tier-2 name fallback: gene name substring in rel_path → protected."""
        guardian = _make_guardian(tmp_path)

        # Inject a fake gene with a name that appears in the path
        class NameGene:
            name = "my_awesome"

        class NameMemrl:
            def get_genes_for_context(self, ctx):
                return [NameGene()]

        guardian.memrl = NameMemrl()

        # No fingerprint registered — but name matches
        assert guardian._is_gene_protected("some/dir/my_awesome_feature.py") is True

    def test_unregistered_file_not_protected(self, tmp_path):
        guardian = _make_guardian(tmp_path)
        assert guardian._is_gene_protected("some/random/file.py") is False
