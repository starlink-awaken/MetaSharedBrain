"""
tests/test_lib_bootstrap.py
Tests for lib/bootstrap.py — RFC-014 centralized sys.path bootstrap.

Validates:
  - ensure_paths() is idempotent (no duplicate entries)
  - every _SOURCE_ROOTS entry that exists on disk is on sys.path
  - AGEEngine is importable after bootstrap
"""
from __future__ import annotations

import importlib
import sys
from pathlib import Path

import pytest

import lib.bootstrap  # noqa: F401 — ensure bootstrap runs before tests

# ════════════════════════════════════════════════════════════════════════════
# Idempotency
# ════════════════════════════════════════════════════════════════════════════


class TestIdempotency:
    def test_calling_ensure_paths_twice_no_duplicates(self):
        """ensure_paths() second call is a no-op due to _bootstrapped flag."""
        import lib.bootstrap as bs

        # Temporarily reset to allow a clean second call
        original_flag = bs._bootstrapped
        bs._bootstrapped = False
        try:
            bs.ensure_paths()
            after_first = list(sys.path)

            bs._bootstrapped = False  # reset again for third call
            bs.ensure_paths()
            after_second = list(sys.path)
        finally:
            bs._bootstrapped = original_flag

        # The second call must not have added MORE entries than the first call
        assert len(after_second) == len(after_first), (
            f"sys.path grew from {len(after_first)} to {len(after_second)} on "
            "repeated ensure_paths() call — bootstrapped flag not preventing re-add"
        )

    def test_repeated_calls_stable_path(self):
        """Path length must not grow on repeated calls."""
        from lib.bootstrap import ensure_paths

        ensure_paths()
        length_first = len(sys.path)
        ensure_paths()
        length_second = len(sys.path)

        assert length_second == length_first, (
            f"sys.path grew from {length_first} to {length_second} on second call"
        )

    def test_ensure_paths_returns_none(self):
        from lib.bootstrap import ensure_paths

        result = ensure_paths()
        assert result is None


# ════════════════════════════════════════════════════════════════════════════
# Source roots exist on disk
# ════════════════════════════════════════════════════════════════════════════


class TestSourceRootsExist:
    @pytest.fixture(params=None)
    def _roots(self):
        from lib.bootstrap import _SOURCE_ROOTS
        return _SOURCE_ROOTS

    def test_all_source_roots_are_path_objects(self):
        from lib.bootstrap import _SOURCE_ROOTS

        for root in _SOURCE_ROOTS:
            assert isinstance(root, Path), f"Expected Path, got {type(root)}: {root}"

    def test_existing_source_roots_on_sys_path(self):
        """Every _SOURCE_ROOT that exists on disk must be in sys.path."""
        from lib.bootstrap import _SOURCE_ROOTS

        for root in _SOURCE_ROOTS:
            if root.exists():
                assert str(root) in sys.path, (
                    f"Existing source root not in sys.path: {root}"
                )

    def test_root_dir_resolved_correctly(self):
        """ROOT_DIR must be the SharedBrain repo root (parent of lib/)."""
        from lib.bootstrap import ROOT_DIR

        # lib/bootstrap.py → lib/ → ROOT_DIR
        assert (ROOT_DIR / "lib" / "bootstrap.py").exists(), (
            f"ROOT_DIR {ROOT_DIR} does not look like SharedBrain root"
        )

    def test_infrastructure_systems_in_source_roots(self):
        """The 08-infrastructure/02-systems path must be in _SOURCE_ROOTS."""
        from lib.bootstrap import _SOURCE_ROOTS, ROOT_DIR

        expected = ROOT_DIR / "08-infrastructure" / "02-systems"
        assert expected in _SOURCE_ROOTS, (
            "08-infrastructure/02-systems missing from _SOURCE_ROOTS"
        )

    def test_bridge_dir_in_source_roots(self):
        """10-support/03-bridge must be in _SOURCE_ROOTS (needed by bridge tests)."""
        from lib.bootstrap import _SOURCE_ROOTS, ROOT_DIR

        expected = ROOT_DIR / "10-support" / "03-bridge"
        assert expected in _SOURCE_ROOTS


# ════════════════════════════════════════════════════════════════════════════
# Post-bootstrap importability
# ════════════════════════════════════════════════════════════════════════════


class TestImportability:
    def test_age_engine_importable(self):
        """AGEEngine must be importable via `from age.age_engine import AGEEngine`."""
        # Re-run ensure_paths to be safe (idempotent)
        from lib.bootstrap import ensure_paths
        ensure_paths()

        mod = importlib.import_module("age.age_engine")
        assert hasattr(mod, "AGEEngine"), "age.age_engine.AGEEngine not found"

    def test_age_engine_is_class(self):
        from lib.bootstrap import ensure_paths
        ensure_paths()

        from age.age_engine import AGEEngine  # noqa: PLC0415

        assert isinstance(AGEEngine, type), "AGEEngine should be a class"

    def test_pao_package_importable(self):
        """pao package must be discoverable after bootstrap."""
        from lib.bootstrap import ROOT_DIR

        pao_dir = ROOT_DIR / "08-infrastructure" / "02-systems" / "pao"
        if not pao_dir.exists():
            pytest.skip("pao directory not present")

        # If there's an __init__.py it should be importable; otherwise just
        # verify the directory is on the parent path.
        assert str(pao_dir.parent) in sys.path

    def test_cortex_package_importable(self):
        """cortex package must be importable after bootstrap."""
        from lib.bootstrap import ROOT_DIR

        cortex_dir = ROOT_DIR / "08-infrastructure" / "02-systems" / "cortex"
        if not (cortex_dir / "__init__.py").exists():
            pytest.skip("cortex/__init__.py not present")

        import cortex  # noqa: PLC0415 — dynamic import test

        assert cortex is not None

    def test_bootstrap_module_attribute(self):
        """lib.bootstrap must expose ROOT_DIR and _SOURCE_ROOTS at module level."""
        import lib.bootstrap as bs  # noqa: PLC0415

        assert hasattr(bs, "ROOT_DIR")
        assert hasattr(bs, "_SOURCE_ROOTS")
        assert hasattr(bs, "ensure_paths")
        assert hasattr(bs, "_bootstrapped")
