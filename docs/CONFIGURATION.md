---
Type: Config
Status: ACTIVE
Version: 1.0
Owner: '@Prime'
Created: 2026-02-19
Layer: L4
---


# SharedBrain Centralized Configuration

## 1. 物理路径 (Physical Paths)
# All paths are relative to PROJECT_ROOT
paths:
  origin: "00-origin"
  philosophy: "01-philosophy"
  heaven: "02-heaven"
  vision: "03-vision"
  governance: "04-governance"
  actors: "05-actors"
  context: "06-context"
  memory: "07-memory"
  infrastructure: "08-infrastructure"
  output: "09-output"
  support: "10-support"
  
  # Persistent stores (Hot Layer)
  event_log_db: "07-memory/02-state/event_log.db"
  energy_ledger_db: "07-memory/02-state/energy_ledger.db"
  interrupt_queue: "07-memory/02-state/interrupt_queue.json"
  audit_db: "07-memory/02-state/omniscient_chain.db"
  
  # Archival/Backup Layer
  archive_dir: "07-memory/09-audit"
  viking_root: "07-memory/02-state/viking"
  cold_storage: "07-memory/02-state/cold_storage"

## 2. 系统参数 (System Parameters)
pulsar:
  interval_seconds: 300
  active_hunting: true
  
governance:
  enforcement_mode: "STRICT"
  risk_threshold: 0.6
  recursion_limit: 10

economy:
  initial_grant: 5000.0
  base_rebate_rate: 100.0
  min_balance_threshold: 10.0

## 3. 可观测性权重 (Observability Weights)
# Total = 100
health_matrix:
  stability: 40      # Pulsar consistency, Error rates
  intelligence: 30   # Evolution gain, System-2 usage
  integrity: 20      # File checksums, Layer alignment
  completeness: 10   # TODO/Stub ratio
