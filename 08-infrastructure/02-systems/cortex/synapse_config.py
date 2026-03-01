#!/usr/bin/env python3
"""
synapse_config.py — Configuration, constants, regex patterns, and ANSI colours.

Part of the Synapse v2 modular split (RFC-014 Phase 3-C).
All other synapse_*.py modules import their shared constants from here.
"""

import re
from pathlib import Path

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Directory / file paths
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

ROOT_DIR = Path(__file__).resolve().parent.parent.parent.parent  # SharedBrain/
BRAIN_DIR = ROOT_DIR / ".brain"
LAYERMAP_FILE = ROOT_DIR / ".layermap.yaml"
PROFILES_FILE = BRAIN_DIR / "retrieval-profiles.yaml"
CONFIG_FILE = (
    Path(__file__).resolve().parent.parent.parent.parent
    / "10-support/01-scripts/config.yaml"
)

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Regex patterns
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

LINK_REGEX = re.compile(r"\[([^\]]*)\]\(([^)]+)\)")
ANCHOR_REGEX = re.compile(r'<a\s+id="([^"]+)"\s*>\s*</a>')
CODE_BLOCK_REGEX = re.compile(r"```[\s\S]*?```", re.MULTILINE)
FRONTMATTER_REGEX = re.compile(r"^---\s*\n(.*?)\n---", re.DOTALL)
TITLE_REGEX = re.compile(r"^#\s+(.+)$", re.MULTILINE)

# Matches backtick-wrapped file paths like `path/to/file.md` or `./path/to/file.md`
# Must contain at least one / and end with .md or .yaml or .py or .mermaid
BACKTICK_PATH_REGEX = re.compile(
    r"`(\./)?([a-zA-Z0-9_@.-]+(?:/[a-zA-Z0-9_@.-]+)+\.(?:md|yaml|py|mermaid))`"
)

# Naming patterns for enforcement (Double-Hyphen Semantics)
NAMING_PATTERNS = {
    "rfc": re.compile(r"^rfc--[a-z0-9-]+--[0-9]{8}\.md$"),
    "report": re.compile(r"^report--[a-z0-9-]+--[0-9]{8}\.md$"),
    "prop": re.compile(r"^prop--[a-z0-9-]+--[0-9]{8}\.md$"),
    "feedback": re.compile(r"^feedback--[a-z0-9-]+--[a-z0-9-]+--[0-9]{8}\.md$"),
    "general": re.compile(r"^[a-z0-9@]+(-[a-z0-9]+)*(\.[a-z0-9]+)?$"),
}

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# ANSI colour codes
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

C_RED = "\033[91m"
C_GREEN = "\033[92m"
C_YELLOW = "\033[93m"
C_BLUE = "\033[94m"
C_CYAN = "\033[96m"
C_BOLD = "\033[1m"
C_DIM = "\033[2m"
C_RESET = "\033[0m"

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Directories to ignore during scanning
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

IGNORED_DIRS = {
    ".git",
    ".claude",
    ".obsidian",
    ".vscode",
    ".idea",
    ".pytest_cache",
    ".serena",
    ".spec-workflow",
    ".ruff_cache",
    ".brain",
    ".gemini",
    "node_modules",
    "__pycache__",
    ".beads",
    ".agent",
    ".github",
    ".conductor",
    "conductor",
    ".runtime",
    ".omc",
    ".sisyphus",
    ".smart-env",
    ".synapse",
    "02-archive",
    "09-output/02-archive",
    "07-memory/11-backups",
    "07-memory/12-archive",
    ".venv",
    ".venv_ppt",
    "venv",
    "env",
    # Archive directories - not scanned for links or broken links
    "09-output",
    # Nested git repo with 23k+ files - must be excluded to prevent hangs
    "07-memory/09-audit",
    "09-audit",
}
