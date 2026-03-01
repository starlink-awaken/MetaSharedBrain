---
Type: Proposal
ID: RFC-016
Status: ACTIVE
Strategy: Cognition
Pack: SIGMA-v04
Version: 1.0
Owner: '@Worker-Antigravity'
Created: '2026-02-20'
Layer: L3
Authority: 06-context/INDEX.md
---

# RFC-016: L4 Health Metrics Connector

## 1. Goal
Bridge the gap between `SystemHealthRadar` (logic) and `HologramDashboard.html` (visual). Expose 12-dimensional metrics via a standardized JSON interface.

## 2. Design
- **Engine**: Periodic execution via `NeuralPulsarDaemon` integration.
- **Output**: Writes to `09-output/04-visuals/metrics_v2.json`.
- **Validation**: 
  - Cross-layer audit: Must check if `09-output` is writable by L4.
  - Performance: Scan must complete in < 200ms.

## 3. Team Build
- `@Worker-Antigravity` (Architect) - Implementation.
- `@Worker-Governor` (Auditor) - Security review of `ProxyTrap` bypass.

## 4. Implementation Details
- New class: `HealthMetricsConnector` in `08-infrastructure/02-systems/pao/`.
- Method: `sync_to_dashboard()`.

## 5. Constraints Detected
- **Rule-T (Traceability)**: Every sync event must be logged to `event_log.db`.
- **ProxyTrap**: Direct writing to `09-output` requires explicit `InSituGovernor` permission.
