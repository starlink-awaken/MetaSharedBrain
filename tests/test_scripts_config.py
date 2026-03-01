"""
Tests for 10-support/01-scripts/config.py

Covers ConfigManager file loading, defaults fallback, get(), get_section(),
all_property, the global singleton (get_config), and convenience helpers.
"""
import importlib.util
import sys
import textwrap
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "10-support" / "01-scripts"

_spec = importlib.util.spec_from_file_location("scripts_cfg", SCRIPTS_DIR / "config.py")
_mod = importlib.util.module_from_spec(_spec)
sys.modules.setdefault("scripts_cfg", _mod)
_spec.loader.exec_module(_mod)

ConfigManager = _mod.ConfigManager


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _yaml_file(tmp_path: Path, content: str) -> Path:
    p = tmp_path / "config.yaml"
    p.write_text(textwrap.dedent(content), encoding="utf-8")
    return p


# ---------------------------------------------------------------------------
# Loading behaviour
# ---------------------------------------------------------------------------

class TestConfigManagerLoad:
    def test_loads_valid_yaml(self, tmp_path):
        f = _yaml_file(tmp_path, """
            governance:
              enforcement_date: '2026-01-01'
            search:
              top_k: 5
        """)
        cm = ConfigManager(f)
        assert cm.get("governance.enforcement_date") == "2026-01-01"
        assert cm.get("search.top_k") == 5

    def test_missing_file_returns_defaults(self, tmp_path):
        cm = ConfigManager(tmp_path / "no-such.yaml")
        assert cm.get("search.top_k") == 10
        assert cm.get("memory.archiving_policy") == "LRU"

    def test_empty_yaml_returns_empty_config(self, tmp_path):
        """An empty YAML file returns an empty config (not defaults)."""
        cm = ConfigManager(_yaml_file(tmp_path, ""))
        # Empty file → empty dict; defaults only kick in when file is absent/unparseable
        assert cm.get("nonexistent.key") is None

    def test_invalid_yaml_falls_back_to_defaults(self, tmp_path):
        bad = tmp_path / "bad.yaml"
        bad.write_text("key: {unclosed bracket: [", encoding="utf-8")
        cm = ConfigManager(bad)
        assert cm.get("governance.required_metadata_keys") is not None

    def test_defaults_contain_expected_sections(self, tmp_path):
        cm = ConfigManager(tmp_path / "missing.yaml")
        sections = cm.all
        assert "governance" in sections
        assert "search" in sections
        assert "memory" in sections


# ---------------------------------------------------------------------------
# get() — dot-notation navigation
# ---------------------------------------------------------------------------

class TestConfigManagerGetMethod:
    def test_top_level_key(self, tmp_path):
        cm = ConfigManager(_yaml_file(tmp_path, "version: 3\n"))
        assert cm.get("version") == 3

    def test_nested_two_levels(self, tmp_path):
        cm = ConfigManager(_yaml_file(tmp_path, "a:\n  b: hello\n"))
        assert cm.get("a.b") == "hello"

    def test_nested_three_levels(self, tmp_path):
        cm = ConfigManager(_yaml_file(tmp_path, "x:\n  y:\n    z: deep\n"))
        assert cm.get("x.y.z") == "deep"

    def test_missing_key_default_none(self, tmp_path):
        cm = ConfigManager(tmp_path / "x.yaml")
        assert cm.get("no.such.key") is None

    def test_missing_key_custom_default(self, tmp_path):
        cm = ConfigManager(tmp_path / "x.yaml")
        assert cm.get("no.such.key", "fallback") == "fallback"


# ---------------------------------------------------------------------------
# get_section() and all property
# ---------------------------------------------------------------------------

class TestConfigManagerSections:
    def test_get_section_returns_dict(self, tmp_path):
        cm = ConfigManager(_yaml_file(tmp_path, "search:\n  top_k: 20\n"))
        assert cm.get_section("search") == {"top_k": 20}

    def test_get_section_missing_returns_empty(self, tmp_path):
        cm = ConfigManager(tmp_path / "x.yaml")
        assert cm.get_section("nonexistent") == {}

    def test_all_returns_dict_copy(self, tmp_path):
        cm = ConfigManager(_yaml_file(tmp_path, "z: 1\n"))
        d = cm.all
        assert isinstance(d, dict)
        d["injected"] = True
        assert cm.get("injected") is None  # copy — must not mutate internal state


# ---------------------------------------------------------------------------
# Global singleton helpers
# ---------------------------------------------------------------------------

class TestGetConfigSingleton:
    def _reset(self, monkeypatch, tmp_path, yaml_content: str) -> Path:
        monkeypatch.setattr(_mod, "_config_instance", None)
        f = _yaml_file(tmp_path, yaml_content)
        monkeypatch.setattr(_mod, "CONFIG_FILE", f)
        return f

    def test_returns_config_manager(self, monkeypatch, tmp_path):
        self._reset(monkeypatch, tmp_path, "x: 1\n")
        assert isinstance(_mod.get_config(), ConfigManager)

    def test_singleton_same_object(self, monkeypatch, tmp_path):
        self._reset(monkeypatch, tmp_path, "x: 1\n")
        assert _mod.get_config() is _mod.get_config()

    def test_reload_produces_new_instance(self, monkeypatch, tmp_path):
        self._reset(monkeypatch, tmp_path, "x: 1\n")
        a = _mod.get_config()
        b = _mod.get_config(reload=True)
        assert a is not b

    def test_get_governance_config(self, monkeypatch, tmp_path):
        self._reset(monkeypatch, tmp_path, "governance:\n  required_metadata_keys: [Status]\n")
        result = _mod.get_governance_config()
        assert "required_metadata_keys" in result

    def test_get_search_config(self, monkeypatch, tmp_path):
        self._reset(monkeypatch, tmp_path, "search:\n  top_k: 7\n")
        result = _mod.get_search_config()
        assert result["top_k"] == 7

    def test_get_memory_config(self, monkeypatch, tmp_path):
        self._reset(monkeypatch, tmp_path, "memory:\n  compression_threshold: 500\n")
        result = _mod.get_memory_config()
        assert result["compression_threshold"] == 500


class TestConfigManagerExceptionPath:
    """Covers the catch-all Exception handler in _load_config."""

    def test_io_error_falls_back_to_defaults(self, tmp_path, monkeypatch):
        """When open() raises a non-YAML error, defaults are used."""
        cfg_file = tmp_path / "config.yaml"
        cfg_file.write_text("x: 1\n", encoding="utf-8")

        import builtins
        real_open = builtins.open

        def patched_open(path, *args, **kwargs):
            if str(path) == str(cfg_file):
                raise PermissionError("access denied")
            return real_open(path, *args, **kwargs)

        monkeypatch.setattr(builtins, "open", patched_open)
        cm = ConfigManager(cfg_file)
        # Falls back to defaults
        assert cm.get("search.top_k") == 10
