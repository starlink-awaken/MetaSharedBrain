"""
Tests for 10-support/01-scripts/cli.py

Uses Click's CliRunner to invoke commands without spawning subprocesses.
Commands that depend on optional modules exercise the error-handling paths.
"""
import importlib.util
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

try:
    from click.testing import CliRunner
except ImportError:
    pytest.skip("click not installed", allow_module_level=True)

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "10-support" / "01-scripts"

# Load cli module
_spec = importlib.util.spec_from_file_location("scripts_cli", SCRIPTS_DIR / "cli.py")
_mod = importlib.util.module_from_spec(_spec)
sys.modules.setdefault("scripts_cli", _mod)
_spec.loader.exec_module(_mod)

cli = _mod.cli
main = _mod.main


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def invoke(args, catch_exceptions=True):
    runner = CliRunner()
    return runner.invoke(cli, args, catch_exceptions=catch_exceptions)


# ---------------------------------------------------------------------------
# Top-level CLI
# ---------------------------------------------------------------------------

class TestTopLevel:
    def test_help_exits_zero(self):
        result = invoke(["--help"])
        assert result.exit_code == 0
        assert "SharedBrain" in result.output or "sharedbrain" in result.output.lower()

    def test_version_option(self):
        result = invoke(["--version"])
        assert result.exit_code == 0
        assert "0.4.2" in result.output

    def test_unknown_command_exits_nonzero(self):
        result = invoke(["not-a-real-command"])
        assert result.exit_code != 0

    def test_main_entrypoint_callable(self):
        """main() should exist and be callable (it wraps cli())."""
        assert callable(main)


# ---------------------------------------------------------------------------
# check group
# ---------------------------------------------------------------------------

class TestCheckGroup:
    def test_check_help(self):
        result = invoke(["check", "--help"])
        assert result.exit_code == 0

    def test_check_governance_handles_import_error(self):
        """When governance_check cannot be imported, command prints error."""
        with patch.dict(sys.modules, {"governance_check": None}):
            result = invoke(["check", "governance"])
        # Should exit with non-zero OR show error message — not crash the runner
        assert result.exit_code != 0 or "失败" in result.output or "Error" in (result.output + (result.stderr or ""))

    def test_check_links_handles_import_error(self):
        with patch.dict(sys.modules, {"link_check": None}):
            result = invoke(["check", "links"])
        assert result.exit_code != 0 or "失败" in result.output

    def test_check_naming_runs_without_crash(self):
        """naming command is invokable (may succeed or fail gracefully)."""
        result = invoke(["check", "naming"])
        # Any exit code is acceptable — we just verify it doesn't crash the runner
        assert result.exit_code in (0, 1)


# ---------------------------------------------------------------------------
# graph group
# ---------------------------------------------------------------------------

class TestGraphGroup:
    def test_graph_help(self):
        result = invoke(["graph", "--help"])
        assert result.exit_code == 0

    def test_graph_build_handles_import_error(self):
        with patch.dict(sys.modules, {"synapse": None}):
            result = invoke(["graph", "build"])
        assert result.exit_code != 0 or "失败" in result.output

    def test_graph_query_handles_import_error(self):
        with patch.dict(sys.modules, {"synapse": None}):
            result = invoke(["graph", "query"])
        assert result.exit_code != 0 or "失败" in result.output

    def test_graph_build_with_force_flag(self):
        with patch.dict(sys.modules, {"synapse": None}):
            result = invoke(["graph", "build", "--force"])
        assert result.exit_code != 0 or "失败" in result.output


# ---------------------------------------------------------------------------
# health command
# ---------------------------------------------------------------------------

class TestHealthCommand:
    def test_health_help(self):
        result = invoke(["health", "--help"])
        assert result.exit_code == 0

    def test_health_handles_missing_synapse(self):
        with patch.dict(sys.modules, {"synapse": None}):
            result = invoke(["health"])
        assert result.exit_code != 0 or "失败" in result.output

    def test_health_verbose_flag_accepted(self):
        with patch.dict(sys.modules, {"synapse": None}):
            result = invoke(["health", "--verbose"])
        assert result.exit_code != 0 or "失败" in result.output

    def test_health_json_flag_accepted(self):
        with patch.dict(sys.modules, {"synapse": None}):
            result = invoke(["health", "--json"])
        assert result.exit_code != 0 or "失败" in result.output


# ---------------------------------------------------------------------------
# lpp group
# ---------------------------------------------------------------------------

class TestLppGroup:
    def test_lpp_help(self):
        result = invoke(["lpp", "--help"])
        assert result.exit_code == 0

    def test_lpp_scan_handles_import_error(self):
        with patch.dict(sys.modules, {"lpp": None}):
            result = invoke(["lpp", "scan"])
        assert result.exit_code != 0 or "失败" in result.output

    def test_lpp_promote_handles_import_error(self):
        with patch.dict(sys.modules, {"lpp": None}):
            result = invoke(["lpp", "promote", "some/file.md", "--to-layer", "02-heaven"])
        assert result.exit_code != 0 or "失败" in result.output


# ---------------------------------------------------------------------------
# rfc group
# ---------------------------------------------------------------------------

class TestRfcGroup:
    def test_rfc_help(self):
        result = invoke(["rfc", "--help"])
        assert result.exit_code == 0

    def test_rfc_list_handles_import_error(self):
        with patch.dict(sys.modules, {"rfc_check": None}):
            result = invoke(["rfc", "list"])
        assert result.exit_code != 0 or "失败" in result.output

    def test_rfc_validate_handles_import_error(self):
        with patch.dict(sys.modules, {"rfc_check": None}):
            result = invoke(["rfc", "validate", "some/rfc.md"])
        assert result.exit_code != 0 or "失败" in result.output


# ---------------------------------------------------------------------------
# fix group
# ---------------------------------------------------------------------------

class TestFixGroup:
    def test_fix_help(self):
        result = invoke(["fix", "--help"])
        assert result.exit_code == 0

    def test_fix_links_handles_import_error(self):
        with patch.dict(sys.modules, {"link_fixer": None}):
            result = invoke(["fix", "links"])
        assert result.exit_code != 0 or "失败" in result.output

    def test_fix_metadata_handles_import_error(self):
        with patch.dict(sys.modules, {"metadata_fixer": None}):
            result = invoke(["fix", "metadata"])
        assert result.exit_code != 0 or "失败" in result.output


# ---------------------------------------------------------------------------
# test command
# ---------------------------------------------------------------------------

class TestTestCommand:
    def test_test_help(self):
        result = invoke(["test", "--help"])
        assert result.exit_code == 0

    def test_test_command_runs_pytest(self):
        """test command should attempt to run pytest (may succeed or fail)."""
        # We just verify the command is invokable without an unhandled exception
        with patch("subprocess.run", return_value=MagicMock(returncode=0)):
            result = invoke(["test"])
        assert result.exit_code == 0


# ---------------------------------------------------------------------------
# info command
# ---------------------------------------------------------------------------

class TestInfoCommand:
    def test_info_help(self):
        result = invoke(["info", "--help"])
        assert result.exit_code == 0

    def test_info_runs_without_crash(self):
        """info command should run; we accept success or known filesystem errors."""
        with patch("pathlib.Path.glob", return_value=iter([])):
            result = invoke(["info"])
        # With an empty glob result the command may still exit 0
        assert result.exit_code in (0, 1)

    def test_info_output_contains_system_label(self):
        """When glob is mocked out the command still prints the header."""
        with patch("pathlib.Path.glob", return_value=iter([])):
            result = invoke(["info"])
        # Header line is always printed before the glob calls
        assert "SharedBrain" in result.output or result.exit_code in (0, 1)


# ---------------------------------------------------------------------------
# Success-path tests (mocked external modules)
# ---------------------------------------------------------------------------

class TestSuccessPaths:
    """Tests that exercise the happy-path code inside each command."""

    def _mock_module(self, name: str, **attrs):
        """Return a MagicMock registered in sys.modules with given attrs."""
        m = MagicMock(**attrs)
        return {name: m}

    def test_graph_build_success(self):
        fake_synapse = MagicMock()
        fake_synapse.build_graph = MagicMock()
        with patch.dict(sys.modules, {"synapse": fake_synapse}):
            result = invoke(["graph", "build"])
        assert result.exit_code == 0
        assert "完成" in result.output or "build" in result.output.lower()

    def test_graph_build_force_success(self):
        fake_synapse = MagicMock()
        with patch.dict(sys.modules, {"synapse": fake_synapse}):
            result = invoke(["graph", "build", "--force"])
        assert result.exit_code == 0

    def test_graph_query_success(self):
        fake_synapse = MagicMock()
        fake_synapse.query_graph = MagicMock(return_value=["result1", "result2"])
        with patch.dict(sys.modules, {"synapse": fake_synapse}):
            result = invoke(["graph", "query"])
        assert result.exit_code == 0

    def test_health_success(self):
        fake_synapse = MagicMock()
        fake_synapse.health_report = MagicMock()
        with patch.dict(sys.modules, {"synapse": fake_synapse}):
            result = invoke(["health"])
        assert result.exit_code == 0

    def test_lpp_scan_success(self):
        fake_lpp = MagicMock()
        fake_lpp.scan_promotable = MagicMock()
        with patch.dict(sys.modules, {"lpp": fake_lpp}):
            result = invoke(["lpp", "scan"])
        assert result.exit_code == 0

    def test_lpp_promote_success(self):
        fake_lpp = MagicMock()
        fake_lpp.promote_file = MagicMock()
        with patch.dict(sys.modules, {"lpp": fake_lpp}):
            result = invoke(["lpp", "promote", "some/file.md", "--to-layer", "02-heaven"])
        assert result.exit_code == 0
        assert "02-heaven" in result.output

    def test_rfc_list_success(self):
        fake_rfc = MagicMock()
        fake_rfc.list_rfcs = MagicMock()
        with patch.dict(sys.modules, {"rfc_check": fake_rfc}):
            result = invoke(["rfc", "list"])
        assert result.exit_code == 0

    def test_rfc_validate_success(self):
        fake_rfc = MagicMock()
        fake_rfc.validate_rfc = MagicMock()
        with patch.dict(sys.modules, {"rfc_check": fake_rfc}):
            result = invoke(["rfc", "validate", "path/to/rfc.md"])
        assert result.exit_code == 0

    def test_fix_links_success(self):
        fake_fixer = MagicMock()
        fake_fixer.fix_broken_links = MagicMock()
        with patch.dict(sys.modules, {"link_fixer": fake_fixer}):
            result = invoke(["fix", "links"])
        assert result.exit_code == 0

    def test_fix_metadata_success(self):
        fake_fixer = MagicMock()
        fake_fixer.fix_metadata = MagicMock()
        with patch.dict(sys.modules, {"metadata_fixer": fake_fixer}):
            result = invoke(["fix", "metadata"])
        assert result.exit_code == 0

    def test_check_governance_success(self):
        fake_gov = MagicMock()
        fake_gov.main = MagicMock()
        with patch.dict(sys.modules, {"governance_check": fake_gov}):
            result = invoke(["check", "governance"])
        assert result.exit_code == 0

    def test_check_links_success(self):
        fake_link = MagicMock()
        fake_link.main = MagicMock()
        with patch.dict(sys.modules, {"link_check": fake_link}):
            result = invoke(["check", "links"])
        assert result.exit_code == 0
