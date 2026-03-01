"""
Unified Immune & Law System (ILS) — Core Orchestrator

This module implements the unified security/governance interface for SharedBrain.
It consolidates:
  - Authorization (from In-situ Governor)
  - Health & Resource Control (from Health Manager)
  - Risk Assessment (from Evolution Engine)
  - Event Logging & Audit (from Event Log)
  - Validation & Sanitization

All security operations flow through this single ILS interface.
No bypasses. No silos. Only unified truth, shield, and healing.

Authority: 04-governance/03-standards/usgs-specification.md
Layer: L2 (Governance)
Created: 2026-02-17

NOTE: This file is now a backward-compat shim — do not edit directly.
      All implementation lives in 04-governance/03-standards/ils/
"""

# backward-compat shim — do not edit directly
# Use absolute import so this works whether loaded as a package or standalone
from ils import *  # noqa: F401, F403
from ils import get_ils  # noqa: F401
