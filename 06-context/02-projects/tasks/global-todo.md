---
Type: Documentation
Status: ACTIVE
Version: 5.3
Created: 2026-02-20
Updated: 2026-02-28
Layer: L3
Owner: '@Prime'
Authority: 05-actors/INDEX.md
---

# 📝 Global Todo List (V5.3 Active Backlog)

> Updated: 2026-02-27
> Strategic Context: Cold Start Complete + Identity Auto-Detection + Infrastructure Fixes

## 🏗️ Active Strategic Tracks (Conductor)

| Priority | ID | Task Description | Status |
| :--- | :--- | :--- | :--- |
| **P0** | `RFC-030` | **Cross-Terminal Sync**: CRDT-based state alignment across diverse hosts. | 🕐 PLANNED — blocked on multi-node deploy |
| **P1** | `RFC-031` | **Hologram Consensus**: Multi-Agent voting for high-impact architecture changes. | 🕐 PLANNED — blocked on RFC-030+034 |
| **P1** | `RFC-032` | **Visual Gravity v2**: ImmuneSubscriber — threat_overlay.json (CLEAN/WARN/CRITICAL) | ✅ DONE 2026-02-27 |
| **P2** | `RFC-033` | **Subconscious Dreaming**: DreamingSubscriber — dream_reports/ consolidation cycle | ✅ DONE 2026-02-27 |
| **P1** | `RFC-034` | **Agent Economy v1**: EU Staking + Reputation + Resonance Budget (merges RFC-004/005/006) | 🕐 PLANNED — blocked on multi-agent |

## 🔧 Infrastructure Fixes (P1)

| ID | Task Description | Status |
| :--- | :--- | :--- |
| `FIX-001` | **Brain Wrapper**: 自动身份检测 (PAI settings.json) | ✅ DONE |
| `FIX-002` | **EventLog DLQ Fix**: 原子写入 + 空文件保护 | ✅ DONE |
| `FIX-003` | **Hive Memory Fix**: Duplicate column 误报，已关闭 | ✅ CLOSED |

## 📋 RFC 提案分类 (2026-02-27)

> ⚠️ **重要说明**: 系统中有 **~278 个** DRAFT/WIP 文档。此处仅列出核心 RFC 和关键提案。

### ✅ 已完成 (Implemented)

| ID | Description | Status |
| :--- | :--- | :--- |
| RFC-011 | Security Remediation | ✅ Implemented |
| RFC-012 | Core Intelligence Activation | ✅ Implemented |
| RFC-013 | Architecture Cleanup | ✅ Partially-Implemented |

### 🔄 进行中 (ACTIVE) - 核心 RFC

| ID | Description | Status |
| :--- | :--- | :--- |
| RFC-014 | Phase 2 Closure & Infrastructure Hardening | ✅ Implemented |
| RFC-015 | Governance Integrity & Memory Atomicity | ✅ Implemented |
| RFC-016 | Neural Pulsar Daemon | ✅ Implemented |
| RFC-016-B | Synapse-Matrix Wiring + Phase Gate Runtime | ✅ Implemented |
| RFC-017 | Phase 3 Runtime Integration | ✅ Implemented |
| RFC-018 | Economy RL Fusion | ✅ Implemented |
| RFC-019 | Distributed SkillForge (MEMRL→Relay) | ✅ Implemented |

### 📝 Draft/WIP 提案 - 04-governance/01-rfc/drafts/

| ID | Description | Status |
| :--- | :--- | :--- |
| RFC-001 | TraceID Event Bus | ✅ IMPLEMENTED |
| RFC-002 | Hybrid Incubation | ✅ IMPLEMENTED — gene_master.py + residual_extractor.py |
| RFC-003 | ZK-PoA Handshake Mock | ✅ IMPLEMENTED |
| RFC-004 | EU Staking Economy | ✅ SUPERSEDED → RFC-034 |
| RFC-005 | Resonance Budget | ✅ SUPERSEDED → RFC-034 |
| RFC-006 | Logarithmic Reputation | ✅ SUPERSEDED → RFC-034 |
| RFC-007 | Emotional Residuals | ✅ IMPLEMENTED — role_residuals table + on_agent_death() |
| RFC-008 | Visual Metaphors | ✅ IMPLEMENTED |
| RFC-009 | L0 Audit Circuit | ✅ IMPLEMENTED |
| RFC-010 | Unified Persistence | ✅ IMPLEMENTED |

### 📝 Draft/WIP 提案 - 06-context/30-areas/rfc/active/

| ID | Description | Status |
| :--- | :--- | :--- |
| rfc-005 | Kernel Trap | 📝 DRAFT |
| rfc-006 | Semantic Signatures | 📝 DRAFT |
| rfc-007 | Grand Unification | 📝 DRAFT |
| rfc-008 | Resource Market | 📝 DRAFT |
| rfc-009 | Wisdom-Driven | 📝 DRAFT |
| rfc-010 | Hologram Consensus | 📝 DRAFT |
| rfc-011 | Aesthetic Economy | 📝 DRAFT |
| rfc-013 | Blocking Spec (Archival/Self-Heal/Physical/Implementation) | 📝 DRAFT |
| rfc-014 | Closed Loop Protocol | 📝 DRAFT |
| rfc-018 | Operations Pillar | 📝 DRAFT |
| rfc-019 | Synapse Matrix Upgrade | 📝 DRAFT |
| rfc-020 | Quantum Bridge V2 | 📝 DRAFT |
| rfc-022 | Sovereign Relay | 📝 DRAFT |
| rfc-025 | Autonomous Cognitive Activation | ✅ CLOSED (merged into RFC-026) |
| rfc-026 | Architecture Deload | ✅ IMPLEMENTED |
| rfc-027 | Semantic Vector Caching | ✅ IMPLEMENTED |

### 📝 Draft/WIP 提案 - 04-governance/02-protocols/

| ID | Description | Status |
| :--- | :--- | :--- |
| context-bus-contract | Context Bus Contract | 📝 DRAFT |
| telemetry-first-protocol | Telemetry First Protocol | 📝 DRAFT |
| ssot-conflict-resolution | SSOT Conflict Resolution | 📝 DRAFT |
| dynamic-squads-contract | Dynamic Squads Contract | 📝 DRAFT |
| finops-protocol | FinOps Protocol | 📝 DRAFT |
| sovereign-handshake | Sovereign Handshake | 📝 WIP |
| nectar-resource-model | Nectar Resource Model | 📝 WIP |
| cognitive-resonance-governor | Cognitive Resonance Governor | 📝 WIP |
| ecu-whitepaper | ECU Whitepaper | 📝 DRAFT |
| unified-thinking-protocol | Unified Thinking Protocol | 📝 DRAFT |

### 📝 Draft/WIP 提案 - 03-vision/02-strategy/

| ID | Description | Status |
| :--- | :--- | :--- |
| phase1-acceptance-metrics | Phase 1 Acceptance Metrics | 📝 DRAFT |
| phase3-symbiosis-blueprint | Phase 3 Symbiosis Blueprint | 📝 DRAFT |

## ✅ Completed Milestones (Epoch Beta)

- [x] **RFC-020**: PDD Engine (propose/pdd-status/close). ← 2026-02-27
- [x] **RFC-025**: ACEA Autonomous Engine Activation. → CLOSED (merged into RFC-026)
- [x] **RFC-026**: Hive Pulse Engine (Decoupled Subscribers).
- [x] **RFC-027**: Initial Vector Cache (fixed use_cache=False bug).
- [x] **RFC-028**: SQLite Structural Memory Migration.
- [x] **RFC-029**: AMP Autopoietic Minimization Protocol.
- [x] **RFC-032**: Visual Gravity v2 — ImmuneSubscriber (Ring 4, threat_overlay.json). ← 2026-02-27
- [x] **RFC-033**: Subconscious Dreaming — DreamingSubscriber (Ring 5, dream_reports/). ← 2026-02-27
- [x] **RFC-015**: Nectar Economic Reward Loop (V2).
- [x] **RFC-016**: 3D Visual Gravity UI (Base Implementation).
- [x] **RFC-002+007**: GeneMaster birth→death→rebirth pipeline (role_residuals).
- [x] **Cold Start**: SOUL.md 握手协议完成 + V5 激活
- [x] **Identity Auto-Detection**: brain wrapper 读取 PAI settings.json

## � P0 系统健康修复 (2026-02-28 评估)

| ID | Task Description | Priority | Status |
| :--- | :--- | :--- | :--- |
| `HEALTH-001` | **Events 表清理**: 归档/删除 35.6万条事件，DB 从 220MB 瘦身 | P0 | 🔄 IN PROGRESS |
| `HEALTH-002` | **统一 RFC 双表**: 合并 `rfc_records`/`rfcs` 为单一真实信源 | P0 | ⏳ PENDING |
| `HEALTH-003` | **SGMS/Evolution 测试隔离**: Mock 脉冲引擎后台线程 | P1 | ⏳ PENDING |
| `HEALTH-004` | **免疫系统白名单**: 减少 51 个 High 级误报 | P1 | ⏳ PENDING |
| `HEALTH-005` | **56 个层级违规修复**: frontmatter Layer 与目录层级对齐 | P1 | ⏳ PENDING |
| `HEALTH-006` | **RFC 状态收敛**: 批量关闭/归档停滞 DRAFT/WIP RFC | P1 | ⏳ PENDING |
| `HEALTH-007` | **文件连通性提升**: 补充 INDEX 引用，消除 916 个孤岛 | P2 | ⏳ PENDING |
| `HEALTH-008` | **danger_signal 去重限流**: 消除事件自循环 | P2 | ⏳ PENDING |
| `HEALTH-009` | **DLQ 恢复逻辑修正**: 消除虚假 "Recovering N events" 提示 | P2 | ⏳ PENDING |

## 🛠️ Immediate Operational Chores

- [ ] Audit all archived track folders for naming consistency (kebab-case).
- [ ] Migrate `07-memory/04-sqlite/memory.db` to use the unified `HiveMemory` wrapper.
- [ ] Update `SOUL.md` section 5 to reflect the "Visual dashboard" requirement.
- [x] 实施 RFC-XXX EventLog DLQ 修复方案 ✅ 已修复
- [x] 实施 RFC-XXX Hive Memory 修复方案 ✅ 误报，已关闭
- [x] 提案治理：修复 04-governance/01-rfc/ 中 3 个缺失 frontmatter 的 RFC 文件 ✅
- [x] 建立 RFC-REGISTRY.md SSOT 注册表 ✅
- [x] 创建 rfc_audit.py 自动化审计脚本 (23 tests green) ✅
- [x] 集成到 governance_check.py + Makefile `make audit-proposals` ✅

## 📊 统计摘要

| 分类 | 数量 |
|------|------|
| 总 DRAFT/WIP 文档 | ~278 |
| 核心 RFC (04-governance/01-rfc/) | 11 |
| Active RFC (06-context/30-areas/rfc/active/) | 16+ |
| Protocols (04-governance/02-protocols/) | 10+ |
| Vision/Strategy (03-vision/) | 2+ |

## 🛡️ 提案治理机制 (2026-02-27 建立)

| 工具 | 路径 | 用途 |
|------|------|------|
| RFC Registry | `04-governance/01-rfc/RFC-REGISTRY.md` | 所有已实施 RFC 的 SSOT 索引 |
| RFC Lifecycle | `04-governance/01-rfc/RFC-LIFECYCLE.md` | 有效 Status 值与状态机定义 |
| RFC Audit Script | `10-support/01-scripts/rfc_audit.py` | 自动检测 frontmatter 缺失、过期 DRAFT、ID 冲突 |
| Governance Check | `10-support/01-scripts/governance_check.py` | 集成 RFC 审计（每次 `make check` 触发） |
| Makefile target | `make audit-proposals` | 扫描含工作区的完整提案审计 |

**审计规则：**
- `FM-001`: 缺少 YAML frontmatter → ERROR
- `FM-002`: frontmatter 中无 Status 字段 → ERROR  
- `FM-003`: Status 值不在允许集合中 → ERROR
- `FM-004`: 缺少 Authority 字段 → WARN
- `ST-001`: DRAFT/WIP 状态超过 90 天未更新 → WARN
- `ID-001`: 同一目录下 RFC ID 重复 → ERROR

---
*End of V5.4 Backlog. Proposal governance mechanism active.*
