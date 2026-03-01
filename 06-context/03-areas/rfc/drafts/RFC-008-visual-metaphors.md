---
Type: RFC Draft
Status: IMPLEMENTED
Version: 1.0.0
Owner: '@Prime'
Created: 2026-02-23
Updated: 2026-02-23
Layer: L2
Maturity: 10
Authority: 04-governance/INDEX.md
Implementation-Note: "ui-1/web/src/components/3DCoherenceGraph.tsx"
---

# RFC-008: Gravitational Field Visual Metaphors (Coherence Graph)

## 1. Meta
- **RFC ID**: RFC-008
- **Title**: Gravitational Field Visual Metaphors for System State
- **Author**: Sisyphus
- **Status**: Draft
- **Target Layer**: L4 (Output/UI)
- **Target Realm**: User Realm

## 2. Context & Motivation
- **Current State**: System state (agent activity, conflicts, resource usage) is currently only visible through text logs or standard CLI output.
- **Problem**: Text logs are high-entropy and difficult to parse quickly. As the Beehive scales to multiple concurrent agents, understanding the "health" and "focus" of the system becomes impossible without a visual abstraction.
- **Proposed Solution**: Implement a "Coherence Graph" using a Gravitational Field metaphor. Instead of dashboards with charts, represent the system as a dynamic physics simulation where tasks are celestial bodies and agents are orbiting entities.

## 3. Architecture & Design
- **Mechanism Design**:
  - **Nodes (Mass)**: Active tasks or goals are represented as central nodes. The "mass" (size/gravity) of the node is proportional to its Priority and the EU staked on it.
  - **Orbiters**: Active agents are represented as smaller nodes orbiting the tasks they are working on.
  - **Gravity/Tension**: The distance between an agent and a task represents progress. If two agents are working on conflicting tasks, a visual "tension line" (redshift) appears between them.
  - **Resonance (Blueshift)**: When agents successfully collaborate or a task completes smoothly, the area pulses with a "blueshift" (calm, resonant colors).
- **Data Flow**:
  1. `AgenticWorkflowEngine` and `EconomyLedger` emit state changes to the `EventBus` (RFC-001).
  2. A new `TelemetryAggregator` subscribes to these events and calculates the physics vectors (Mass, Velocity, Tension).
  3. The Aggregator exposes a WebSocket or Server-Sent Events (SSE) endpoint.
  4. A frontend client (e.g., a React/Three.js app) consumes the stream and renders the gravitational field.
- **Security / Sovereignty Impact**: Provides immediate, intuitive "Presence Awareness" (存在感知) without exposing raw, sensitive logs to the UI layer.

## 4. Implementation Plan
- [ ] Step 1: Create `08-infrastructure/02-systems/hive/telemetry.py`.
- [ ] Step 2: Implement `TelemetryAggregator` to listen to `EventBus` and calculate physics state.
- [ ] Step 3: Define the JSON payload schema for the physics state (Nodes, Edges, Mass, Tension).
- [ ] Step 4: Expose the state via a simple HTTP/SSE endpoint in `sharedbrain-interface.py`.
- *Note: The actual frontend rendering is out of scope for this RFC, but the API must be fully functional.*

## 5. Verification & Metrics
- **Acceptance Criteria**: 
  - The SSE endpoint broadcasts state updates at least once per second when the system is active.
  - Creating a high-priority task immediately increases the "mass" value of that task node in the JSON payload.
- **Metrics Impact**: 
  - **Metabolic Activity**: Neutral (this is an observability tool, but it makes activity visible).

## 6. Rollback Strategy
- **Trigger Condition**: The telemetry aggregation consumes too much CPU, slowing down actual agent execution.
- **Rollback Steps**: Disable the `TelemetryAggregator` subscriber. The system falls back to standard text logging.

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
