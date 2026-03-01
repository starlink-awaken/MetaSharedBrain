---
Type: Protocol
Status: DRAFT
Version: 1.0.0
Owner: "@Builder"
Created: 2026-02-20
Layer: L2
Tags: [dynamic-squads, phase3, symbiosis, orchestration]
Authority: 04-governance/INDEX.md
---

# Dynamic Squads Action Contract

## Preamble

- Purpose: 定义 Phase 3 Symbiosis 中，面向任务目标的 Dynamic Squads 如何动态组建、运行、协作与解散。
- Scope: 约束小队编组、能力匹配、生命周期管理、跨小队协调、调度与遥测。
- Control Plane Reference: `.sisyphus/plans/phase3-control-plane.yaml`（统一 ID、状态机、Gate、RACI 的 SSOT）。
- Actor Hierarchy Reference: `05-actors/`（Board、Workers、会话化无状态 Agent 结构）。
- Boundary: 本协议为治理契约，不定义运行时代码实现；所有 Gate 维持 fail-closed 语义。

## L2 — Governance Layer (Squad Rules & CCI)

### Squad Definition Schema

```yaml
squad:
  squad_id: "SQD-{role_hash}-{seq}"
  intent_id: "INT-{YYYYMMDD}-{seq}"  # links to strategic intent
  name: string
  mandate: string  # what the squad is authorized to do
  capability_requirements: list[capability_id]
  min_members: integer
  max_members: integer
  duration_policy: enum [fixed, elastic, until_complete]
  gate_requirements: list[gate_id]  # which gates must pass
```

### Capability-Competence Index (CCI)

- Capability ID 采用统一格式 `CAP-{layer}-{domain}-{seq}`，与 Control Plane 保持一致。
- 评分区间为 0.0-1.0，`1.0` 表示该能力在当前上下文下可完整承担。
- 小队分配最低阈值为 `0.6`；低于阈值的候选仅可作为观察成员，不可计入最小成员约束。
- CCI 评估结果必须绑定 `event_id` 并入审计链，禁止无记录更新。

### Squad Formation Rules

- 触发条件：RFC 审批通过、任务升级（escalation）、战略指令（strategic directive）。
- 强制角色：每个 squad 至少包含 `squad_lead` 与 1 名 `worker`。
- 跨层限制：凡触达 L0/L1 的跨层 squad，必须由 Board 预先批准后方可转入 active。
- RACI 在 formation 时一次性固化，按 Gate 粒度绑定（对齐 Control Plane 的 Gate-RACI 模式）。
- `task_id`、`squad_id`、`intent_id`、`event_id` 必须全程可追踪并可交叉引用。

### No Silent Override Policy

- 小队成员增删、角色替换、授权边界变更都属于 composition change。
- 所有 composition change 必须具备：变更理由、批准者、对应 `event_id`、生效时间。
- 未形成审计轨迹的变更视为无效变更，并触发 fail-closed（小队进入 paused）。

## L3 — Actor Layer (Task-Capability Match & Lifecycle)

### Squad State Machine

- 统一状态机：`forming -> active -> paused -> dissolved`（终态：`dissolved`）。
- `forming`: 汇聚成员、校验 mandate、校验 capability_requirements 与 gate_requirements。
- `active`: 小队执行任务并持续回传证据到 Gate 评估流程。
- `paused`: 因阻塞、Gate 未满足、资源约束或治理干预而暂停。
- `dissolved`: 目标完成或 mandate 撤销，成员容量释放并归档上下文。

### Task-Capability Matching Algorithm

- Input: 任务需求（`capability_id` + threshold 列表）、优先级、依赖 Gate。
- Output: 候选 Agent 排名（按 CCI 得分、近期负载、Gate 适配度加权）。
- 硬约束：任一 Agent 同时处于 active 的 squad 不得超过 2 个。
- 若无可用匹配，立即升级至 Board 决策（不可静默降级任务标准）。

### Lifecycle Events

- 生命周期事件包含 formation、activation、pause、resume、dissolution。
- 每个事件都必须生成 `event_id`（`EVT-{YYYYMMDD}-{seq}`）并写入可追踪日志。
- 事件必须包含发起角色、目标 `squad_id`、关联 `task_id`/`intent_id`、结果状态。

### Cross-Squad Coordination

- 小队间协作通过 Context Bus 频道 `squad.*` 路由，消息语义继承 Hive 协议的可追踪要求。
- 共享上下文通过 Knowledge Graph 发布引用，不复制源事实。
- 资源冲突、优先级冲突、授权冲突统一升级至 Board 仲裁。

## L4 — Infrastructure Layer (Scheduler & Telemetry)

### Squad Scheduler

- 调度优先级由 `intent_id` 紧急度与 Gate 依赖拓扑共同决定。
- 抢占规则：仅允许更高优先级 intent 抢占，且需 Board 批准与审计记录。
- 资源分配：按 Agent capacity 实时核算，禁止超配造成隐性欠债。
- 调度器输出必须可映射到统一 ID（至少含 `squad_id`、`task_id`、`event_id`）。

### Telemetry & Monitoring

- Squad formation time（目标 `< 5 minutes`）。
- Squad task completion rate（按小队、按 intent 维度）。
- CCI utilization efficiency（能力匹配命中率与有效使用率）。
- Cross-squad coordination overhead（跨队协调额外时延与事件数量）。

### Persistence

- 小队状态与生命周期事件持久化至 `07-memory/`。
- 热路径存储：SQLite（查询与调度）；审计路径：Git（不可抵赖变更记录）。

### Audit Trail

- 所有状态迁移、调度决策、成员变更必须写入带 `event_id` 的审计日志。
- 缺失关键字段（override_justification/board_approval/audit_event_id）时，自动判定违规并 fail-closed。

## Gate Evidence Requirements

- Dynamic Squads 在 Gate 评估中提供 machine-verifiable 证据，不接受口头声明。
- G2 (Runtime Ready):

| G2 Evidence | Metric | Type | Operator | Threshold | Source | Owner | TTL |
|---|---|---|---|---|---|---|---|
| test_coverage | test_coverage.value | float (0.0-1.0) | >= | 0.80 | ci_test_report_parser | worker | 3600s |
| dependency_check | dependency_check.pass | float (0.0-1.0, pass score) | >= | 0.95 | dependency_lock_audit | architect | 3600s |

- G3 (Cross-Layer Ready):

| G3 Evidence | Metric | Type | Operator | Threshold | Source | Owner | TTL |
|---|---|---|---|---|---|---|---|
| layer_matrix_coverage | layer_matrix_coverage.value | float (0.0-1.0) | == | 1.00 | ten_layer_mapping_validation | architect | 3600s |
| integration_check | integration_check.pass | float (0.0-1.0, pass score) | >= | 0.95 | cross_layer_integration_test | squad_lead | 3600s |
- Metric suffix `.pass` in these evidence tables is a numeric pass score in the range `0.0-1.0`, not a boolean flag.
- Gate 失败默认闭锁（fail-closed），仅可按 Control Plane waiver 规则经 Board 批准例外。

## KPI Metrics

- Primary: squad task completion rate -> `Prime_Satisfaction`。
- Secondary: CCI match accuracy -> `Capability_Growth`。
- Tertiary: availability、response_latency_seconds、error_rate -> `System_Health`。

## Cross-References

- Unified IDs: 采用 Control Plane 中的 `squad_id`、`capability_id`、`task_id`、`event_id`、`intent_id` 规范。
- Squad State Machine: 对齐 Control Plane `forming -> active -> paused -> dissolved`。
- RACI Matrix: 采用 Control Plane 角色集合 `prime/governor/board/architect/squad_lead/worker` 与升级矩阵。
- Gates: 本契约显式依赖 G2 与 G3 的证据门禁，不绕过治理层批准流程。

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
