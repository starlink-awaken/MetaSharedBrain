"""
Tests for 10-support/01-scripts/synapse_extractor.py

Covers extract_synapses() return structure.
"""
import importlib.util
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "10-support" / "01-scripts"

_spec = importlib.util.spec_from_file_location(
    "synapse_extractor_mod", SCRIPTS_DIR / "synapse_extractor.py"
)
_mod = importlib.util.module_from_spec(_spec)
sys.modules.setdefault("synapse_extractor_mod", _mod)
_spec.loader.exec_module(_mod)

extract_synapses = _mod.extract_synapses


class TestExtractSynapses:
    def test_returns_list(self):
        result = extract_synapses("some/path/event_log.json")
        assert isinstance(result, list)

    def test_list_not_empty(self):
        result = extract_synapses("path/log.json")
        assert len(result) >= 1

    def test_first_element_has_synapse_id(self):
        result = extract_synapses("path")
        assert "synapse_id" in result[0]

    def test_first_element_has_confidence_score(self):
        result = extract_synapses("path")
        assert "confidence_score" in result[0]
        assert isinstance(result[0]["confidence_score"], float)

    def test_first_element_has_last_activated(self):
        result = extract_synapses("path")
        assert "last_activated" in result[0]

    def test_accepts_any_path_string(self):
        # Must not raise regardless of path existence
        result = extract_synapses("/nonexistent/path/file.json")
        assert isinstance(result, list)
