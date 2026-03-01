"""
Tests for CapabilityMarketplace — plugin discovery and management.
"""

from __future__ import annotations

import textwrap
from pathlib import Path
from unittest.mock import MagicMock

import pytest
from age.capability_marketplace import CapabilityMarketplace, CapabilityPlugin

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_plugin(
    name: str = "test_cap",
    installed: bool = False,
    class_name: str = "TestCap",
    module_path: str = "test_module",
) -> CapabilityPlugin:
    return CapabilityPlugin(
        name=name,
        version="1.0.0",
        description="A test capability",
        author="tester",
        tags=["test"],
        module_path=module_path,
        class_name=class_name,
        installed=installed,
    )


def _write_capability_module(directory: Path, module_name: str) -> Path:
    """Write a minimal Capability subclass to *directory/module_name.py*."""
    code = textwrap.dedent(f"""\
        from pathlib import Path
        import sys
        # Ensure age package is importable from the AGE systems root
        _age_root = str(Path(__file__).resolve().parent.parent.parent.parent.parent
                        / "08-infrastructure" / "02-systems")
        if _age_root not in sys.path:
            sys.path.insert(0, _age_root)

        from age.capability import Capability
        from age.models import CapabilityMetadata, ExecutionContext, ExecutionResult

        class FakeCapability(Capability):
            def __init__(self, root_dir=None):
                pass
            def execute(self, context: ExecutionContext) -> ExecutionResult:
                return ExecutionResult(success=True)
            def validate(self, config: dict) -> bool:
                return True
            def get_metadata(self) -> CapabilityMetadata:
                return CapabilityMetadata(
                    name="{module_name}",
                    version="0.1.0",
                    description="Fake {module_name}",
                    author="test",
                )
            def health_check(self) -> bool:
                return True
    """)
    file_path = directory / f"{module_name}.py"
    file_path.write_text(code)
    return file_path


def _make_marketplace(engine: MagicMock | None = None) -> CapabilityMarketplace:
    """Create a marketplace with no real engine dependency."""
    return CapabilityMarketplace(engine=engine)


# ---------------------------------------------------------------------------
# Tests: CapabilityPlugin dataclass
# ---------------------------------------------------------------------------


class TestCapabilityPlugin:
    def test_defaults(self):
        p = CapabilityPlugin(
            name="foo",
            version="1.0",
            description="desc",
            author="author",
        )
        assert p.installed is False
        assert p.tags == []
        assert p.health_status == "unknown"

    def test_installed_flag(self):
        p = _make_plugin(installed=True)
        assert p.installed is True


# ---------------------------------------------------------------------------
# Tests: discover_builtin
# ---------------------------------------------------------------------------


class TestDiscoverBuiltin:
    def test_discovers_at_least_one_builtin(self):
        """The capabilities/ directory ships with at least one capability."""
        mp = _make_marketplace()
        plugins = mp.discover_builtin()
        assert len(plugins) >= 1

    def test_discovered_plugins_have_required_fields(self):
        mp = _make_marketplace()
        plugins = mp.discover_builtin()
        for p in plugins:
            assert p.name
            assert p.version
            assert p.class_name
            assert not p.installed  # discovered but not yet installed

    def test_discovered_plugins_are_in_catalog(self):
        mp = _make_marketplace()
        plugins = mp.discover_builtin()
        for p in plugins:
            assert p.name in mp._catalog


# ---------------------------------------------------------------------------
# Tests: discover_external
# ---------------------------------------------------------------------------


class TestDiscoverExternal:
    def test_discovers_capability_in_external_dir(self, tmp_path):
        _write_capability_module(tmp_path, "external_cap")
        mp = _make_marketplace()
        plugins = mp.discover_external(tmp_path)
        names = [p.name for p in plugins]
        assert "external_cap" in names

    def test_nonexistent_dir_returns_empty(self, tmp_path):
        mp = _make_marketplace()
        plugins = mp.discover_external(tmp_path / "nonexistent")
        assert plugins == []

    def test_external_plugins_added_to_catalog(self, tmp_path):
        _write_capability_module(tmp_path, "ext_cap2")
        mp = _make_marketplace()
        mp.discover_external(tmp_path)
        assert "ext_cap2" in mp._catalog


# ---------------------------------------------------------------------------
# Tests: install / uninstall
# ---------------------------------------------------------------------------


class TestInstallUninstall:
    def test_install_marks_plugin_installed(self, tmp_path):
        _write_capability_module(tmp_path, "install_cap")
        mp = _make_marketplace()
        plugins = mp.discover_external(tmp_path)
        cap_plugin = next(p for p in plugins if p.name == "install_cap")

        result = mp.install(cap_plugin)
        assert result is True
        assert cap_plugin.installed is True

    def test_install_adds_to_internal_registry(self, tmp_path):
        _write_capability_module(tmp_path, "registry_cap")
        mp = _make_marketplace()
        plugins = mp.discover_external(tmp_path)
        cap_plugin = next(p for p in plugins if p.name == "registry_cap")

        mp.install(cap_plugin)
        assert "registry_cap" in mp._registry

    def test_uninstall_removes_from_registry(self, tmp_path):
        _write_capability_module(tmp_path, "uninstall_cap")
        mp = _make_marketplace()
        plugins = mp.discover_external(tmp_path)
        cap_plugin = next(p for p in plugins if p.name == "uninstall_cap")

        mp.install(cap_plugin)
        result = mp.uninstall("uninstall_cap")
        assert result is True
        assert "uninstall_cap" not in mp._registry

    def test_uninstall_unknown_returns_false(self):
        mp = _make_marketplace()
        assert mp.uninstall("does_not_exist") is False

    def test_uninstall_marks_plugin_not_installed(self, tmp_path):
        _write_capability_module(tmp_path, "mark_cap")
        mp = _make_marketplace()
        plugins = mp.discover_external(tmp_path)
        cap_plugin = next(p for p in plugins if p.name == "mark_cap")

        mp.install(cap_plugin)
        mp.uninstall("mark_cap")
        assert not mp._catalog["mark_cap"].installed

    def test_install_registers_with_engine_capability_manager(self, tmp_path):
        _write_capability_module(tmp_path, "eng_cap")
        engine = MagicMock()
        engine.capability_manager.capabilities = {}
        mp = CapabilityMarketplace(engine=engine)
        plugins = mp.discover_external(tmp_path)
        cap_plugin = next(p for p in plugins if p.name == "eng_cap")

        mp.install(cap_plugin)
        assert "eng_cap" in engine.capability_manager.capabilities


# ---------------------------------------------------------------------------
# Tests: list_available / list_installed / get_capability_info
# ---------------------------------------------------------------------------


class TestQueries:
    def test_list_available_returns_all_catalog_entries(self):
        mp = _make_marketplace()
        mp.discover_builtin()
        available = mp.list_available()
        assert len(available) == len(mp._catalog)

    def test_list_installed_returns_only_installed(self, tmp_path):
        _write_capability_module(tmp_path, "query_cap")
        mp = _make_marketplace()
        plugins = mp.discover_external(tmp_path)
        cap_plugin = next(p for p in plugins if p.name == "query_cap")

        mp.install(cap_plugin)
        installed = mp.list_installed()
        names = [d["name"] for d in installed]
        assert "query_cap" in names

    def test_get_capability_info_returns_none_for_unknown(self):
        mp = _make_marketplace()
        assert mp.get_capability_info("no_such_cap") is None

    def test_get_capability_info_has_all_expected_keys(self):
        mp = _make_marketplace()
        plugins = mp.discover_builtin()
        if not plugins:
            pytest.skip("No built-in capabilities discovered")
        info = mp.get_capability_info(plugins[0].name)
        assert info is not None
        for key in ("name", "version", "description", "author", "installed", "health_status"):
            assert key in info
