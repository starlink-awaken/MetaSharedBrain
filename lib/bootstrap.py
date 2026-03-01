"""
lib/bootstrap.py — RFC-014: Centralized sys.path bootstrap for SharedBrain.

Why this exists:
    SharedBrain's modules live under hyphenated directories (e.g., 08-infrastructure)
    which Python cannot discover automatically via setuptools. This module adds the
    canonical source roots to sys.path so that `import phase3`, `import cortex`,
    `import hive`, etc. work without per-file sys.path.insert() calls.

Usage:
    # At the top of any entry point, before other SharedBrain imports:
    import lib.bootstrap  # noqa: F401

    # Or more explicitly:
    from lib.bootstrap import ensure_paths
    ensure_paths()

Migration:
    This module is the single replacement for the ~338 scattered sys.path.insert()
    calls across the codebase (RFC-014). Over time, individual sys.path hacks can
    be removed once callers import lib.bootstrap at their entry point.
"""
from __future__ import annotations

import sys
from pathlib import Path

# ── Root detection ────────────────────────────────────────────────────────────
# lib/bootstrap.py → lib/ → SharedBrain/
ROOT_DIR: Path = Path(__file__).resolve().parent.parent

# ── Source roots that need to be on sys.path ─────────────────────────────────
_SOURCE_ROOTS: list[Path] = [
    ROOT_DIR,                                              # lib/, conftest
    ROOT_DIR / "08-infrastructure" / "02-systems",        # phase3, cortex, hive, memory, etc.
    ROOT_DIR / "08-infrastructure" / "02-systems" / "core",
    ROOT_DIR / "08-infrastructure" / "02-systems" / "governance",  # l0_auditor, in_situ_governor, etc.
    ROOT_DIR / "08-infrastructure" / "02-systems" / "config",      # config_manager
    ROOT_DIR / "08-infrastructure" / "03-core",
    ROOT_DIR / "10-support" / "01-scripts",
    ROOT_DIR / "10-support" / "02-tools",
    ROOT_DIR / "10-support" / "03-bridge",
]

_bootstrapped: bool = False


def ensure_paths() -> None:
    """Add all SharedBrain source roots to sys.path (idempotent)."""
    global _bootstrapped  # noqa: PLW0603
    if _bootstrapped:
        return
    for root in _SOURCE_ROOTS:
        root_str = str(root)
        if root.exists() and root_str not in sys.path:
            sys.path.insert(0, root_str)
    _bootstrapped = True


# Auto-bootstrap on import
ensure_paths()
