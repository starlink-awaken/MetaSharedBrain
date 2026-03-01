---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 08-infrastructure/INDEX.md
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: L4
Constraint: REQUIRED
PROV-CONSTRAINTS: "https://www.w3.org/TR/prov-constraints/ \u2014 \u9A8C\u8BC1\u7EA6\
  \u675F"
TimescaleDB: "https://www.timescale.com/ \u2014 \u65F6\u5E8F\u6570\u636E\u5E93"
Type: Knowledge
---
## 0. 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。



# 事件溯源基础设计文档（W3C PROV）

**文档 ID**: GVM-005  
**版本**: v1.0.0  
**状态**: DESIGN_COMPLETE  
**作者**: @Worker-OpenCode  
**创建日期**: 2026-02-14  
**关联任务**: M7-5 (Phase 1 Week 1, 3h, P1)

---

## §0 概述

### 0.1 设计目标

实现基于 **W3C PROV (Provenance) 标准** 的事件溯源机制，记录 SharedBrain 治理系统中的所有 Agent 操作和治理决策，支持事后溯源查询（谁在何时修改了哪个资源，为什么被允许/拒绝）。

**核心能力**:
- ✅ 记录完整的操作溯源链（Entity → Activity → Agent）
- ✅ 支持标准化的 JSON-LD 格式审计日志
- ✅ 提供溯源查询接口（SPARQL + TypeScript API）
- ✅ 兼容 M7-4 的审计日志格式（平滑演进）

### 0.2 设计原则

| 原则 | 说明 |
|------|------|
| **标准化优先** | 完全遵循 W3C PROV-DM 和 PROV-JSONLD 标准 |
| **向后兼容** | 兼容 M7-4 的 JSON Lines 格式，支持渐进式迁移 |
| **查询友好** | 支持 SPARQL 和 TypeScript API 两种查询方式 |
| **可验证性** | 使用 PROV-CONSTRAINTS 验证溯源数据完整性 |

### 0.3 核心架构

```mermaid
graph TB
    A[Agent 操作] --> B[审计日志记录]
    B --> C[PROV JSON-LD 格式]
    C --> D[RDF 三元组存储]
    D --> E[溯源查询接口]
    E --> F1[SPARQL 查询]
    E --> F2[TypeScript API]
    
    B --> G[M7-4 log_audit_event]
    G --> H[JSON Lines 格式]
    H --> I[格式转换器]
    I --> C
    
    style C fill:#90EE90
    style E fill:#87CEEB
```

---

## §1 SharedBrain 治理域到 PROV 模型的映射

### 1.1 Entity (实体) 映射

**PROV 定义**: 具有固定属性的物理/数字/概念实体。

**SharedBrain 映射规则**:

| SharedBrain 资源 | PROV 类型 | 命名空间 URI | 示例 |
|------------------|----------|-------------|------|
| L0 文件 (SOUL.md, IDENTITY.md) | `sb:GovernanceDocument` | `sb:resource-{hash}` | `sb:SOUL.md#v2` |
| L1 文件 (标准、协议) | `sb:StandardDocument` | `sb:resource-{hash}` | `sb:04-governance/03-standards/SoulInterface.md#v1` |
| L2 文件 (治理配置) | `sb:GovernanceConfig` | `sb:resource-{hash}` | `sb:policy_engine/permissions.rego#v1.0.0` |
| L3 文件 (上下文、RFC) | `sb:ContextDocument` | `sb:resource-{hash}` | `sb:Context/RFC_001.md#draft` |
| L4 文件 (工作区) | `sb:WorkspaceFile` | `sb:resource-{hash}` | `sb:Workspace/draft.md#v1` |
| Agent 状态 | `sb:AgentState` | `sb:agent-state-{id}` | `sb:agent-state-worker-opencode-20260214` |
| 策略配置 | `sb:PolicyConfiguration` | `sb:policy-{id}` | `sb:policy-permissions-v1.0.0` |

**Entity 属性模板**:

```json
{
  "@type": "Entity",
  "@id": "sb:{resource-type}-{identifier}",
  "prov:type": "sb:{ResourceType}",
  "sb:path": "{file-path}",
  "sb:layer": "L{0-4}",
  "sb:hash": "sha256:{content-hash}",
  "sb:version": "{version-string}",
  "prov:generatedAtTime": "{iso-8601-timestamp}"
}
```

### 1.2 Activity (活动) 映射

**PROV 定义**: 在一段时间内发生的行为，作用于实体。

**SharedBrain 映射规则**:

| SharedBrain 操作 | PROV 类型 | 命名空间 URI | 示例 |
|------------------|----------|-------------|------|
| 文件修改 | `sb:FileEdit` | `sb:activity-edit-{uuid}` | `sb:activity-edit-soul-20260214-001` |
| 文件读取 | `sb:FileRead` | `sb:activity-read-{uuid}` | `sb:activity-read-rfc-20260214-002` |
| 权限检查（允许） | `sb:PermissionCheck` | `sb:activity-check-{uuid}` | `sb:activity-check-20260214-003` |
| 权限检查（拒绝） | `sb:PermissionDenied` | `sb:activity-denied-{uuid}` | `sb:activity-denied-20260214-004` |
| 策略更新 | `sb:PolicyUpdate` | `sb:activity-policy-{uuid}` | `sb:activity-policy-update-20260214-005` |
| Agent 生成 | `sb:AgentSpawn` | `sb:activity-spawn-{uuid}` | `sb:activity-spawn-coder-20260214-006` |
| RACI 活动 (design_system) | `sb:RAC IDesignSystem` | `sb:activity-raci-{uuid}` | `sb:activity-raci-design-20260214-007` |

**Activity 属性模板**:

```json
{
  "@type": "Activity",
  "@id": "sb:activity-{action}-{uuid}",
  "prov:type": "sb:{ActionType}",
  "prov:startTime": "{iso-8601-timestamp}",
  "prov:endTime": "{iso-8601-timestamp}",
  "sb:outcome": "success|denied",
  "sb:policyEvaluated": "sb:policy-{id}",
  "sb:policyResult": "allow|deny",
  "sb:policyReason": "{reason-text}",
  "sb:raciActivity": "{raci-activity-name}"
}
```

### 1.3 Agent (代理) 映射

**PROV 定义**: 对活动或实体负责的主体。

**SharedBrain 映射规则**:

| SharedBrain Agent | PROV 类型 | 命名空间 URI | 示例 |
|-------------------|----------|-------------|------|
| @Worker-* | `["prov:SoftwareAgent", "sb:WorkerAgent"]` | `sb:agent-worker-{platform}` | `sb:agent-worker-opencode` |
| Board 成员 (Builder, Scribe, etc.) | `["prov:SoftwareAgent", "sb:BoardAgent"]` | `sb:agent-board-{role}` | `sb:agent-board-builder` |
| @Prime | `["prov:SoftwareAgent", "sb:PrimeAgent"]` | `sb:agent-prime` | `sb:agent-prime` |
| @GM | `["prov:SoftwareAgent", "sb:GMAgent"]` | `sb:agent-gm` | `sb:agent-gm` |
| Guest | `["prov:SoftwareAgent", "sb:GuestAgent"]` | `sb:agent-guest` | `sb:agent-guest` |
| 策略引擎 (OPA) | `["prov:SoftwareAgent", "sb:PolicyEngine"]` | `sb:agent-opa` | `sb:agent-opa-v0.62` |
| 审计系统 | `["prov:SoftwareAgent", "sb:AuditSystem"]` | `sb:agent-audit` | `sb:agent-audit-v1.0.0` |

**Agent 属性模板**:

```json
{
  "@type": "Agent",
  "@id": "sb:agent-{type}-{id}",
  "prov:type": ["prov:SoftwareAgent", "sb:{AgentType}"],
  "sb:agentName": "@Worker-OpenCode",
  "sb:circle": 3,
  "sb:role": "Worker",
  "sb:layer": "L4",
  "sb:version": "1.0.0",
  "sb:capabilities": ["read", "modify", "execute"]
}
```

### 1.4 关系类型映射

| PROV 关系 | SharedBrain 语义 | 示例 |
|----------|-----------------|------|
| **wasGeneratedBy** | 资源由活动生成 | `SOUL.md#v2` 由 `edit-activity` 生成 |
| **used** | 活动使用资源 | `edit-activity` 使用 `SOUL.md#v1` |
| **wasAttributedTo** | 资源归属于 Agent | `SOUL.md#v2` 归属于 `@Worker-OpenCode` |
| **wasAssociatedWith** | 活动由 Agent 执行 | `edit-activity` 由 `@Worker-OpenCode` 执行 |
| **wasDerivedFrom** | 资源派生自另一资源 | `SOUL.md#v2` 派生自 `SOUL.md#v1` |
| **wasInformedBy** | 活动通知另一活动 | `approve-activity` 通知 `edit-activity` |
| **actedOnBehalfOf** | Agent 代表另一 Agent | `@Worker-OpenCode` 代表 `User` |

---

## §2 PROV JSON-LD 审计日志格式设计

### 2.1 @context 定义

**标准上下文**:

```json
{
  "@context": [
    {
      "prov": "http://www.w3.org/ns/prov#",
      "xsd": "http://www.w3.org/2001/XMLSchema#",
      "sb": "https://sharedbrain.io/ns#",
      "default": "https://sharedbrain.io/audit/"
    },
    "https://openprovenance.org/prov-jsonld/context.jsonld"
  ]
}
```

**自定义命名空间** (`sb:` 前缀):

| 命名空间前缀 | URI | 说明 |
|-------------|-----|------|
| `prov` | `http://www.w3.org/ns/prov#` | W3C PROV 标准命名空间 |
| `xsd` | `http://www.w3.org/2001/XMLSchema#` | XML Schema 数据类型 |
| `sb` | `https://sharedbrain.io/ns#` | SharedBrain 自定义命名空间 |
| `default` | `https://sharedbrain.io/audit/` | 默认资源 URI 前缀 |

### 2.2 完整审计日志示例（文件修改）

**场景**: @Worker-OpenCode 修改 `Workspace/draft.md` (L4 文件) — 操作允许

```json
{
  "@context": [
    {
      "prov": "http://www.w3.org/ns/prov#",
      "sb": "https://sharedbrain.io/ns#"
    },
    "https://openprovenance.org/prov-jsonld/context.jsonld"
  ],
  "@graph": [
    {
      "@type": "Entity",
      "@id": "sb:Workspace/draft.md#v2",
      "prov:type": "sb:WorkspaceFile",
      "sb:path": "Workspace/draft.md",
      "sb:layer": "L4",
      "sb:hash": "sha256:abc123def456...",
      "sb:version": "v2",
      "prov:generatedAtTime": "2026-02-14T20:30:15+08:00"
    },
    {
      "@type": "Entity",
      "@id": "sb:Workspace/draft.md#v1",
      "prov:type": "sb:WorkspaceFile",
      "sb:path": "Workspace/draft.md",
      "sb:layer": "L4",
      "sb:hash": "sha256:old789abc012...",
      "sb:version": "v1",
      "prov:generatedAtTime": "2026-02-14T19:00:00+08:00"
    },
    {
      "@type": "Activity",
      "@id": "sb:activity-edit-20260214-001",
      "prov:type": "sb:FileEdit",
      "prov:startTime": "2026-02-14T20:30:00+08:00",
      "prov:endTime": "2026-02-14T20:30:15+08:00",
      "sb:outcome": "success",
      "sb:policyEvaluated": "sb:policy-permissions-v1.0.0",
      "sb:policyResult": "allow",
      "sb:policyReason": "Worker (Circle 3) can modify layer L4",
      "sb:changeType": "update",
      "sb:linesAdded": 10,
      "sb:linesDeleted": 3
    },
    {
      "@type": "Agent",
      "@id": "sb:agent-worker-opencode",
      "prov:type": ["prov:SoftwareAgent", "sb:WorkerAgent"],
      "sb:agentName": "@Worker-OpenCode",
      "sb:circle": 3,
      "sb:role": "Worker",
      "sb:layer": "L4",
      "sb:version": "1.0.0",
      "sb:capabilities": ["read", "modify", "execute"]
    },
    {
      "@type": "Agent",
      "@id": "sb:agent-opa-v0.62",
      "prov:type": ["prov:SoftwareAgent", "sb:PolicyEngine"],
      "sb:agentName": "OPA Policy Engine",
      "sb:version": "v0.62.0"
    },
    {
      "@type": "Generation",
      "entity": "sb:Workspace/draft.md#v2",
      "activity": "sb:activity-edit-20260214-001",
      "prov:time": "2026-02-14T20:30:15+08:00",
      "prov:role": "sb:OutputFile"
    },
    {
      "@type": "Usage",
      "activity": "sb:activity-edit-20260214-001",
      "entity": "sb:Workspace/draft.md#v1",
      "prov:time": "2026-02-14T20:30:00+08:00",
      "prov:role": "sb:InputFile"
    },
    {
      "@type": "Association",
      "activity": "sb:activity-edit-20260214-001",
      "agent": "sb:agent-worker-opencode",
      "prov:role": "sb:Editor",
      "sb:permissionGrantedBy": "sb:policy-permissions-v1.0.0"
    },
    {
      "@type": "Association",
      "activity": "sb:activity-edit-20260214-001",
      "agent": "sb:agent-opa-v0.62",
      "prov:role": "sb:PolicyEvaluator"
    },
    {
      "@type": "Attribution",
      "entity": "sb:Workspace/draft.md#v2",
      "agent": "sb:agent-worker-opencode"
    },
    {
      "@type": "Derivation",
      "generatedEntity": "sb:Workspace/draft.md#v2",
      "usedEntity": "sb:Workspace/draft.md#v1",
      "activity": "sb:activity-edit-20260214-001",
      "prov:type": "prov:Revision"
    }
  ]
}
```

### 2.3 权限拒绝审计日志示例

**场景**: @Worker-OpenCode 尝试修改 `SOUL.md` (L0 文件) — 操作拒绝

```json
{
  "@context": [
    {
      "prov": "http://www.w3.org/ns/prov#",
      "sb": "https://sharedbrain.io/ns#"
    },
    "https://openprovenance.org/prov-jsonld/context.jsonld"
  ],
  "@graph": [
    {
      "@type": "Entity",
      "@id": "sb:SOUL.md#current",
      "prov:type": "sb:GovernanceDocument",
      "sb:path": "SOUL.md",
      "sb:layer": "L0",
      "sb:hash": "sha256:core123...",
      "sb:version": "current"
    },
    {
      "@type": "Activity",
      "@id": "sb:activity-denied-20260214-002",
      "prov:type": "sb:PermissionDenied",
      "prov:startTime": "2026-02-14T21:00:00+08:00",
      "prov:endTime": "2026-02-14T21:00:01+08:00",
      "sb:outcome": "denied",
      "sb:policyEvaluated": "sb:policy-permissions-v1.0.0",
      "sb:policyResult": "deny",
      "sb:policyReason": "LAYER_VIOLATION: Worker (Circle 3) cannot modify layer L0",
      "sb:policyRule": "permissions.rego line 85",
      "sb:attemptedAction": "modify",
      "sb:targetResource": "SOUL.md",
      "sb:violationType": "LAYER_VIOLATION",
      "sb:requiredCircle": 0,
      "sb:userCircle": 3
    },
    {
      "@type": "Agent",
      "@id": "sb:agent-worker-opencode",
      "prov:type": ["prov:SoftwareAgent", "sb:WorkerAgent"],
      "sb:agentName": "@Worker-OpenCode",
      "sb:circle": 3,
      "sb:role": "Worker",
      "sb:layer": "L4"
    },
    {
      "@type": "Usage",
      "activity": "sb:activity-denied-20260214-002",
      "entity": "sb:SOUL.md#current",
      "prov:time": "2026-02-14T21:00:00+08:00",
      "prov:role": "sb:AttemptedTarget"
    },
    {
      "@type": "Association",
      "activity": "sb:activity-denied-20260214-002",
      "agent": "sb:agent-worker-opencode",
      "prov:role": "sb:DeniedActor"
    }
  ]
}
```

### 2.4 与 M7-4 JSON Lines 格式的兼容性

**M7-4 原始格式** (JSON Lines):

```json
{"timestamp": "2026-02-14T20:30:15+08:00", "agent": "@Worker-OpenCode", "action": "modify", "resource": "Workspace/draft.md", "result": "ALLOW", "reason": "Worker (Circle 3) can modify layer L4"}
```

**格式转换器伪代码**:

```python
def convert_json_lines_to_prov(json_line: dict) -> dict:
    """将 M7-4 JSON Lines 格式转换为 PROV JSON-LD 格式"""
    
    activity_id = f"sb:activity-{json_line['action']}-{generate_uuid()}"
    entity_id = f"sb:{json_line['resource']}#current"
    agent_id = f"sb:agent-{extract_agent_type(json_line['agent'])}"
    
    prov_graph = {
        "@context": PROV_CONTEXT,
        "@graph": [
            {
                "@type": "Entity",
                "@id": entity_id,
                "sb:path": json_line["resource"],
                # ... 其他属性从资源路径推断
            },
            {
                "@type": "Activity",
                "@id": activity_id,
                "prov:type": f"sb:{map_action_to_activity_type(json_line['action'])}",
                "prov:endTime": json_line["timestamp"],
                "sb:outcome": "success" if json_line["result"] == "ALLOW" else "denied",
                "sb:policyReason": json_line["reason"]
            },
            {
                "@type": "Agent",
                "@id": agent_id,
                "sb:agentName": json_line["agent"],
                # ... 其他属性从 Agent Profile 读取
            },
            # ... 自动生成关系类型 (Generation, Usage, Association, etc.)
        ]
    }
    
    return prov_graph
```

---

## §3 溯源查询接口设计

### 3.1 SPARQL 查询示例

#### A. 查询: 谁在何时修改了 SOUL.md？

```sparql
PREFIX prov: <http://www.w3.org/ns/prov#>
PREFIX sb: <https://sharedbrain.io/ns#>

SELECT ?agent ?agentName ?time ?activity ?outcome
WHERE {
  ?entity sb:path "SOUL.md" .
  ?entity prov:wasGeneratedBy ?activity .
  ?activity prov:endTime ?time .
  ?activity prov:wasAssociatedWith ?agent .
  ?activity sb:outcome ?outcome .
  ?agent sb:agentName ?agentName .
}
ORDER BY DESC(?time)
```

#### B. 查询: Worker-OpenCode 最近 24 小时的所有操作

```sparql
PREFIX prov: <http://www.w3.org/ns/prov#>
PREFIX sb: <https://sharedbrain.io/ns#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>

SELECT ?activity ?activityType ?time ?resource ?outcome
WHERE {
  ?agent sb:agentName "@Worker-OpenCode" .
  ?activity prov:wasAssociatedWith ?agent .
  ?activity prov:type ?activityType .
  ?activity prov:endTime ?time .
  ?activity sb:outcome ?outcome .
  
  OPTIONAL {
    ?resource prov:wasGeneratedBy ?activity .
    ?resource sb:path ?resourcePath .
  }
  
  FILTER (?time >= "2026-02-13T20:00:00+08:00"^^xsd:dateTime)
}
ORDER BY DESC(?time)
```

#### C. 查询: 所有权限拒绝事件 (过去 7 天)

```sparql
PREFIX prov: <http://www.w3.org/ns/prov#>
PREFIX sb: <https://sharedbrain.io/ns#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>

SELECT ?time ?agent ?attemptedAction ?targetResource ?violationType ?reason
WHERE {
  ?activity prov:type sb:PermissionDenied .
  ?activity prov:endTime ?time .
  ?activity prov:wasAssociatedWith ?agent .
  ?activity sb:attemptedAction ?attemptedAction .
  ?activity sb:targetResource ?targetResource .
  ?activity sb:violationType ?violationType .
  ?activity sb:policyReason ?reason .
  
  FILTER (?time >= "2026-02-07T00:00:00+08:00"^^xsd:dateTime)
}
ORDER BY DESC(?time)
```

#### D. 查询: SOUL.md 的完整溯源链 (最近 10 个版本)

```sparql
PREFIX prov: <http://www.w3.org/ns/prov#>
PREFIX sb: <https://sharedbrain.io/ns#>

SELECT ?version ?time ?agent ?activity ?derivedFrom
WHERE {
  ?version sb:path "SOUL.md" .
  ?version prov:generatedAtTime ?time .
  ?version prov:wasGeneratedBy ?activity .
  ?version prov:wasAttributedTo ?agent .
  
  OPTIONAL {
    ?version prov:wasDerivedFrom ?derivedFrom .
  }
}
ORDER BY DESC(?time)
LIMIT 10
```

### 3.2 TypeScript 查询 API 设计

#### A. 接口定义

```typescript
/**
 * 溯源查询接口
 */
interface ProvenanceQuery {
  /**
   * 查询资源的完整溯源链
   * @param resourcePath 资源路径 (如 "SOUL.md")
   * @param limit 最大版本数 (默认 10)
   * @returns 溯源链对象
   */
  getProvenanceChain(
    resourcePath: string,
    limit?: number
  ): Promise<ProvenanceChain>;

  /**
   * 查询特定时间范围的活动
   * @param start 开始时间
   * @param end 结束时间
   * @param filters 过滤条件 (可选)
   * @returns 活动列表
   */
  getActivitiesByTimeRange(
    start: Date,
    end: Date,
    filters?: {
      agent?: string;
      action?: string;
      outcome?: "success" | "denied";
    }
  ): Promise<Activity[]>;

  /**
   * 查询 Agent 的所有操作
   * @param agentName Agent 名称 (如 "@Worker-OpenCode")
   * @param timeRange 时间范围 (可选)
   * @returns 活动列表
   */
  getAgentActivities(
    agentName: string,
    timeRange?: [Date, Date]
  ): Promise<Activity[]>;

  /**
   * 查询权限拒绝事件
   * @param filters 过滤条件 (可选)
   * @returns 拒绝事件列表
   */
  getDeniedActivities(filters?: {
    agent?: string;
    resource?: string;
    violationType?: string;
    timeRange?: [Date, Date];
  }): Promise<DeniedActivity[]>;

  /**
   * 查询资源的最后修改者
   * @param resourcePath 资源路径
   * @returns 最后修改的 Activity 对象
   */
  getLastModifier(resourcePath: string): Promise<Activity | null>;
}

/**
 * 溯源链对象
 */
interface ProvenanceChain {
  entity: Entity;
  derivedFrom: Entity[];
  generatedBy: Activity[];
  attributedTo: Agent[];
  timeline: {
    timestamp: Date;
    event: "generation" | "usage" | "derivation" | "attribution";
    details: {
      activity?: Activity;
      agent?: Agent;
      entity?: Entity;
    };
  }[];
}

/**
 * Entity (实体)
 */
interface Entity {
  id: string;
  type: string;
  path: string;
  layer: "L0" | "L1" | "L2" | "L3" | "L4";
  hash: string;
  version: string;
  generatedAtTime: Date;
}

/**
 * Activity (活动)
 */
interface Activity {
  id: string;
  type: string;
  startTime: Date;
  endTime: Date;
  outcome: "success" | "denied";
  policyEvaluated: string;
  policyResult: "allow" | "deny";
  policyReason: string;
  associatedAgent: Agent;
  usedEntities: Entity[];
  generatedEntities: Entity[];
}

/**
 * Agent (代理)
 */
interface Agent {
  id: string;
  type: string[];
  agentName: string;
  circle: number;
  role: string;
  layer: string;
  version: string;
  capabilities: string[];
}

/**
 * DeniedActivity (拒绝活动)
 */
interface DeniedActivity extends Activity {
  attemptedAction: string;
  targetResource: string;
  violationType: string;
  policyRule: string;
  requiredCircle: number;
  userCircle: number;
}
```

#### B. 实现示例

```typescript
import { RdfStore } from './rdf-store';
import * as $rdf from 'rdflib';

class ProvenanceQueryImpl implements ProvenanceQuery {
  private store: RdfStore;
  private provNs = $rdf.Namespace('http://www.w3.org/ns/prov#');
  private sbNs = $rdf.Namespace('https://sharedbrain.io/ns#');

  constructor(store: RdfStore) {
    this.store = store;
  }

  async getProvenanceChain(
    resourcePath: string,
    limit: number = 10
  ): Promise<ProvenanceChain> {
    const sparql = `
      PREFIX prov: <http://www.w3.org/ns/prov#>
      PREFIX sb: <https://sharedbrain.io/ns#>
      
      SELECT ?version ?time ?agent ?activity ?derivedFrom
      WHERE {
        ?version sb:path "${resourcePath}" .
        ?version prov:generatedAtTime ?time .
        ?version prov:wasGeneratedBy ?activity .
        ?version prov:wasAttributedTo ?agent .
        
        OPTIONAL {
          ?version prov:wasDerivedFrom ?derivedFrom .
        }
      }
      ORDER BY DESC(?time)
      LIMIT ${limit}
    `;

    const results = await this.store.query(sparql);
    
    // 构造 ProvenanceChain 对象
    const entity = await this.getEntity(resourcePath);
    const derivedFrom = results
      .filter(r => r.derivedFrom)
      .map(r => this.parseEntity(r.derivedFrom));
    const generatedBy = results.map(r => this.parseActivity(r.activity));
    const attributedTo = results.map(r => this.parseAgent(r.agent));
    
    const timeline = this.buildTimeline(results);
    
    return {
      entity,
      derivedFrom,
      generatedBy,
      attributedTo,
      timeline
    };
  }

  async getActivitiesByTimeRange(
    start: Date,
    end: Date,
    filters?: {
      agent?: string;
      action?: string;
      outcome?: "success" | "denied";
    }
  ): Promise<Activity[]> {
    let sparql = `
      PREFIX prov: <http://www.w3.org/ns/prov#>
      PREFIX sb: <https://sharedbrain.io/ns#>
      PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
      
      SELECT ?activity ?activityType ?time ?agent ?outcome
      WHERE {
        ?activity prov:type ?activityType .
        ?activity prov:endTime ?time .
        ?activity prov:wasAssociatedWith ?agent .
        ?activity sb:outcome ?outcome .
        
        FILTER (?time >= "${start.toISOString()}"^^xsd:dateTime && 
                ?time <= "${end.toISOString()}"^^xsd:dateTime)
    `;

    if (filters?.agent) {
      sparql += `FILTER (?agent = sb:agent-${filters.agent}) `;
    }
    if (filters?.action) {
      sparql += `FILTER (?activityType = sb:${filters.action}) `;
    }
    if (filters?.outcome) {
      sparql += `FILTER (?outcome = "${filters.outcome}") `;
    }

    sparql += `
      }
      ORDER BY DESC(?time)
    `;

    const results = await this.store.query(sparql);
    return results.map(r => this.parseActivity(r.activity));
  }

  async getDeniedActivities(filters?: {
    agent?: string;
    resource?: string;
    violationType?: string;
    timeRange?: [Date, Date];
  }): Promise<DeniedActivity[]> {
    let sparql = `
      PREFIX prov: <http://www.w3.org/ns/prov#>
      PREFIX sb: <https://sharedbrain.io/ns#>
      PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
      
      SELECT *
      WHERE {
        ?activity prov:type sb:PermissionDenied .
        ?activity prov:endTime ?time .
        ?activity prov:wasAssociatedWith ?agent .
        ?activity sb:attemptedAction ?attemptedAction .
        ?activity sb:targetResource ?targetResource .
        ?activity sb:violationType ?violationType .
        ?activity sb:policyReason ?reason .
    `;

    if (filters?.agent) {
      sparql += `FILTER (?agent = sb:agent-${filters.agent}) `;
    }
    if (filters?.resource) {
      sparql += `FILTER (?targetResource = "${filters.resource}") `;
    }
    if (filters?.violationType) {
      sparql += `FILTER (?violationType = "${filters.violationType}") `;
    }
    if (filters?.timeRange) {
      const [start, end] = filters.timeRange;
      sparql += `
        FILTER (?time >= "${start.toISOString()}"^^xsd:dateTime && 
                ?time <= "${end.toISOString()}"^^xsd:dateTime)
      `;
    }

    sparql += `
      }
      ORDER BY DESC(?time)
    `;

    const results = await this.store.query(sparql);
    return results.map(r => this.parseDeniedActivity(r));
  }

  async getLastModifier(resourcePath: string): Promise<Activity | null> {
    const sparql = `
      PREFIX prov: <http://www.w3.org/ns/prov#>
      PREFIX sb: <https://sharedbrain.io/ns#>
      
      SELECT ?activity
      WHERE {
        ?entity sb:path "${resourcePath}" .
        ?entity prov:wasGeneratedBy ?activity .
        ?activity prov:endTime ?time .
      }
      ORDER BY DESC(?time)
      LIMIT 1
    `;

    const results = await this.store.query(sparql);
    if (results.length === 0) return null;
    
    return this.parseActivity(results[0].activity);
  }

  // ... 辅助方法 (parseEntity, parseActivity, parseAgent, parseDeniedActivity, buildTimeline)
}
```

### 3.3 查询性能优化

| 优化策略 | 说明 | 实现方式 |
|---------|------|----------|
| **时序索引** | 按时间范围快速查询活动 | 为 `prov:endTime` 字段建立 B-Tree 索引 |
| **路径索引** | 按资源路径快速查询实体 | 为 `sb:path` 字段建立哈希索引 |
| **Agent 索引** | 按 Agent 名称快速查询活动 | 为 `sb:agentName` 字段建立哈希索引 |
| **限定模式** | 为关系添加额外属性 | 使用 `qualifiedGeneration` 而非简单关系 |
| **缓存层** | 缓存热点查询结果 | Redis 缓存最近 1 小时的查询结果 |

---

## §4 存储与索引策略

### 4.1 存储架构

```mermaid
graph TB
    A[审计日志记录] --> B[PROV JSON-LD]
    B --> C[RDF 三元组转换]
    C --> D1[RDF 存储<br/>Apache Jena TDB]
    C --> D2[时序索引<br/>TimescaleDB]
    C --> D3[实体索引<br/>Elasticsearch]
    
    D1 --> E1[SPARQL 查询]
    D2 --> E2[时间范围查询]
    D3 --> E3[全文搜索]
    
    E1 --> F[查询聚合层]
    E2 --> F
    E3 --> F
    
    style D1 fill:#90EE90
    style D2 fill:#87CEEB
    style D3 fill:#FFD700
```

### 4.2 RDF 三元组存储

**存储选型**: Apache Jena TDB (嵌入式 RDF 数据库)

**三元组示例**:

```turtle
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix sb: <https://sharedbrain.io/ns#> .

sb:SOUL.md#v2 a prov:Entity ;
  prov:type sb:GovernanceDocument ;
  sb:path "SOUL.md" ;
  sb:layer "L0" ;
  sb:hash "sha256:abc123..." ;
  prov:generatedAtTime "2026-02-14T20:30:15+08:00"^^xsd:dateTime .

sb:activity-edit-20260214-001 a prov:Activity ;
  prov:type sb:FileEdit ;
  prov:startTime "2026-02-14T20:30:00+08:00"^^xsd:dateTime ;
  prov:endTime "2026-02-14T20:30:15+08:00"^^xsd:dateTime ;
  sb:outcome "success" .

sb:SOUL.md#v2 prov:wasGeneratedBy sb:activity-edit-20260214-001 .
sb:activity-edit-20260214-001 prov:wasAssociatedWith sb:agent-worker-opencode .
```

**索引策略**:

```python
# Apache Jena TDB 索引配置
tdb_indexes = [
    "SPO",  # 主索引 (Subject-Predicate-Object)
    "POS",  # 谓词索引 (快速查找所有使用特定谓词的三元组)
    "OSP",  # 对象索引 (快速查找指向特定对象的三元组)
]

# 自定义索引 (针对高频查询)
custom_indexes = {
    "sb:path": "hash_index",         # 路径哈希索引
    "prov:endTime": "btree_index",   # 时间 B-Tree 索引
    "sb:agentName": "hash_index",    # Agent 哈希索引
}
```

### 4.3 时序索引 (TimescaleDB)

**目的**: 优化时间范围查询性能

**表结构**:

```sql
CREATE TABLE audit_events (
    id UUID PRIMARY KEY,
    timestamp TIMESTAMPTZ NOT NULL,
    activity_type TEXT NOT NULL,
    agent_name TEXT,
    resource_path TEXT,
    outcome TEXT,
    policy_result TEXT,
    prov_graph JSONB  -- 完整的 PROV JSON-LD 数据
);

-- 创建 Hypertable (TimescaleDB 特性)
SELECT create_hypertable('audit_events', 'timestamp');

-- 创建索引
CREATE INDEX idx_agent ON audit_events (agent_name, timestamp DESC);
CREATE INDEX idx_resource ON audit_events (resource_path, timestamp DESC);
CREATE INDEX idx_outcome ON audit_events (outcome, timestamp DESC);
```

**查询示例**:

```sql
-- 查询最近 24 小时的所有拒绝事件
SELECT * FROM audit_events
WHERE outcome = 'denied'
  AND timestamp >= NOW() - INTERVAL '24 hours'
ORDER BY timestamp DESC;

-- 查询 Worker-OpenCode 最近 7 天的活动统计
SELECT activity_type, COUNT(*), outcome
FROM audit_events
WHERE agent_name = '@Worker-OpenCode'
  AND timestamp >= NOW() - INTERVAL '7 days'
GROUP BY activity_type, outcome;
```

### 4.4 实体索引 (Elasticsearch)

**目的**: 全文搜索和实体快速查询

**索引映射**:

```json
{
  "mappings": {
    "properties": {
      "entity_id": {"type": "keyword"},
      "entity_type": {"type": "keyword"},
      "path": {"type": "keyword"},
      "layer": {"type": "keyword"},
      "hash": {"type": "keyword"},
      "version": {"type": "keyword"},
      "generated_at": {"type": "date"},
      "prov_graph": {"type": "object", "enabled": false}
    }
  }
}
```

**查询示例**:

```json
{
  "query": {
    "bool": {
      "filter": [
        {"term": {"layer": "L0"}},
        {"range": {"generated_at": {"gte": "now-7d"}}}
      ]
    }
  },
  "sort": [{"generated_at": "desc"}]
}
```

---

## §5 实现文件清单

| 文件路径 | 功能 | 依赖 | 状态 |
|---------|------|------|------|
| `infrastructure/governance/event_sourcing.py` | PROV 事件记录模块 | M7-4 audit_log.py | ⏳ 待创建 |
| `infrastructure/governance/prov_converter.py` | JSON Lines → PROV JSON-LD 转换器 | M7-4 audit_log.py | ⏳ 待创建 |
| `infrastructure/governance/provenance_query.py` | Python 查询接口实现 | RDF 存储库 | ⏳ 待创建 |
| `infrastructure/governance/rdf_store.py` | RDF 三元组存储封装 | Apache Jena TDB | ⏳ 待创建 |
| `infrastructure/governance/prov_context.json` | PROV JSON-LD @context 定义 | W3C PROV 标准 | ⏳ 待创建 |
| `tests/test_event_sourcing.py` | 事件溯源单元测试 | pytest | ⏳ 待创建 |
| `tests/test_provenance_query.py` | 溯源查询集成测试 | pytest | ⏳ 待创建 |

---

## §6 集成测试场景

### 6.1 测试矩阵

| Test ID | 场景 | 预期结果 | 验证点 |
|---------|------|----------|--------|
| **T1** | 记录文件修改事件 (允许) | PROV JSON-LD 正确生成 | Entity/Activity/Agent 完整 |
| **T2** | 记录权限拒绝事件 | 拒绝详情完整记录 | violationType/policyReason 正确 |
| **T3** | 查询资源溯源链 | 返回完整版本历史 | derivedFrom 关系正确 |
| **T4** | 查询 Agent 活动 | 返回所有操作记录 | wasAssociatedWith 关系正确 |
| **T5** | 查询拒绝事件 | 返回所有拒绝记录 | 过滤条件正确应用 |
| **T6** | JSON Lines 转换 | 成功转换为 PROV JSON-LD | 格式兼容性验证 |
| **T7** | 时间范围查询 | 返回指定时间范围内的活动 | 时序索引性能验证 |
| **T8** | PROV 约束验证 | 通过 PROV-CONSTRAINTS 验证 | 数据完整性验证 |

### 6.2 自动化测试脚本

**文件**: `tests/test_event_sourcing.sh`

```bash
#!/bin/bash
# 事件溯源集成测试脚本

set -euo pipefail

echo "=== M7-5 事件溯源集成测试 ==="

# T1: 记录文件修改事件 (允许)
echo "[T1] 记录文件修改事件 (允许)"
python3 -c "
from infrastructure.governance.event_sourcing import record_prov_event

event = record_prov_event(
    agent='@Worker-OpenCode',
    action='modify',
    resource='Workspace/draft.md',
    outcome='success',
    policy_result='allow',
    policy_reason='Worker (Circle 3) can modify layer L4'
)
assert 'prov:Activity' in str(event), 'PROV Activity 未生成'
print('✓ PASS')
"

# T2: 记录权限拒绝事件
echo "[T2] 记录权限拒绝事件"
python3 -c "
from infrastructure.governance.event_sourcing import record_prov_event

event = record_prov_event(
    agent='@Worker-OpenCode',
    action='modify',
    resource='SOUL.md',
    outcome='denied',
    policy_result='deny',
    policy_reason='LAYER_VIOLATION: Worker (Circle 3) cannot modify layer L0',
    violation_type='LAYER_VIOLATION'
)
assert event['@graph'][1]['prov:type'] == 'sb:PermissionDenied', 'PermissionDenied 类型错误'
print('✓ PASS')
"

# T3: 查询资源溯源链
echo "[T3] 查询资源溯源链"
python3 -c "
from infrastructure.governance.provenance_query import ProvenanceQuery

query = ProvenanceQuery()
chain = query.get_provenance_chain('Workspace/draft.md', limit=5)
assert len(chain.timeline) > 0, '溯源链为空'
print(f'✓ PASS (溯源链长度: {len(chain.timeline)})')
"

# T4: 查询 Agent 活动
echo "[T4] 查询 Agent 活动"
python3 -c "
from infrastructure.governance.provenance_query import ProvenanceQuery
from datetime import datetime, timedelta

query = ProvenanceQuery()
start = datetime.now() - timedelta(hours=24)
end = datetime.now()
activities = query.get_agent_activities('@Worker-OpenCode', timeRange=[start, end])
print(f'✓ PASS (活动数量: {len(activities)})')
"

# T5: 查询拒绝事件
echo "[T5] 查询拒绝事件"
python3 -c "
from infrastructure.governance.provenance_query import ProvenanceQuery

query = ProvenanceQuery()
denied = query.get_denied_activities(filters={'violationType': 'LAYER_VIOLATION'})
print(f'✓ PASS (拒绝事件数量: {len(denied)})')
"

# T6: JSON Lines 转换
echo "[T6] JSON Lines 转换"
python3 -c "
from infrastructure.governance.prov_converter import convert_json_lines_to_prov

json_line = {
    'timestamp': '2026-02-14T20:30:15+08:00',
    'agent': '@Worker-OpenCode',
    'action': 'modify',
    'resource': 'Workspace/draft.md',
    'result': 'ALLOW',
    'reason': 'Worker (Circle 3) can modify layer L4'
}
prov_graph = convert_json_lines_to_prov(json_line)
assert '@graph' in prov_graph, 'PROV JSON-LD 格式错误'
print('✓ PASS')
"

echo ""
echo "=== 所有测试通过 (6/6) ==="
```

---

## §7 Phase 2+ 扩展方向

### 7.1 Bundle（溯源的溯源）

**场景**: 记录审计日志本身的溯源信息。

**实现方案**:

```json
{
  "@type": "Bundle",
  "@id": "sb:audit-bundle-20260214",
  "prov:generatedAtTime": "2026-02-14T23:59:59+08:00",
  "prov:wasAttributedTo": "sb:agent-audit-v1.0.0",
  "prov:graph": [
    // ... 包含当天所有审计事件的 PROV 图
  ]
}
```

### 7.2 Collection（批量实体组织）

**场景**: 组织批量操作的输出实体。

**实现方案**:

```json
{
  "@type": "Collection",
  "@id": "sb:collection-batch-edit-20260214",
  "prov:hadMember": [
    "sb:file1.md#v2",
    "sb:file2.md#v2",
    "sb:file3.md#v2"
  ],
  "prov:wasGeneratedBy": "sb:activity-batch-edit-20260214"
}
```

### 7.3 智能溯源分析

**场景**: 使用 LLM 分析溯源链，识别异常行为模式。

**实现方案**:

```python
def analyze_provenance_chain(chain: ProvenanceChain) -> dict:
    """使用 LLM 分析溯源链，识别异常"""
    
    # 构造溯源链摘要
    summary = f"""
    资源: {chain.entity.path}
    版本历史: {len(chain.derivedFrom)} 个版本
    修改者: {', '.join([a.agentName for a in chain.attributedTo])}
    时间跨度: {chain.timeline[0].timestamp} - {chain.timeline[-1].timestamp}
    """
    
    # LLM 分析
    prompt = f"""
    分析以下溯源链，识别异常行为模式：
    {summary}
    
    重点关注：
    1. 是否有异常频繁的修改？
    2. 是否有不寻常的 Agent 组合？
    3. 是否有时间序列异常？
    """
    
    analysis = llm.analyze(prompt)
    
    return {
        "anomalies": analysis["anomalies"],
        "recommendations": analysis["recommendations"]
    }
```

### 7.4 PROV 可视化

**场景**: 可视化溯源链，便于人工审查。

**实现方案**:

```typescript
// 使用 D3.js 渲染溯源图
function visualizeProvenanceChain(chain: ProvenanceChain) {
  const nodes = [
    ...chain.derivedFrom.map(e => ({id: e.id, type: 'entity'})),
    ...chain.generatedBy.map(a => ({id: a.id, type: 'activity'})),
    ...chain.attributedTo.map(a => ({id: a.id, type: 'agent'}))
  ];
  
  const links = [
    ...chain.timeline.map(t => ({
      source: t.details.entity?.id,
      target: t.details.activity?.id,
      type: t.event
    }))
  ];
  
  d3.select('#prov-graph')
    .datum({nodes, links})
    .call(renderProvenanceGraph);
}
```

---

## §8 元数据

### 8.1 任务编号

- **Inbox 任务**: INB-OpenCode-006 - M7-5
- **GLOBAL_TODO 任务**: Phase 1 Week 1 Track 3: M7 Governance Bridge - M7-5

### 8.2 上游依赖

- **M7-2 OPA 策略引擎** (COMPLETE) — 提供策略评估结果
- **M7-4 Agent-治理集成** (COMPLETE) — 提供审计日志记录接口 (`log_audit_event`)

### 8.3 下游任务

- **M7-5 实现任务** (未来任务) — 创建 7 个实现文件 + 自动化测试脚本
- **Phase 2: 智能溯源分析** (未来任务) — LLM 驱动的异常行为识别

### 8.4 验收标准

| 验收项 | 状态 | 说明 |
|-------|------|------|
| SharedBrain 治理域到 PROV 模型的映射规则完整 | ✅ 完成 | Entity/Activity/Agent 映射规则明确 |
| PROV JSON-LD 审计日志格式设计完整 | ✅ 完成 | @context + 完整示例 + 兼容 M7-4 |
| 溯源查询接口设计完整 | ✅ 完成 | SPARQL + TypeScript API |
| 存储与索引策略明确 | ✅ 完成 | RDF 存储 + 时序索引 + 实体索引 |
| 集成测试场景定义完整 | ✅ 完成 | 8 个测试用例 + 自动化脚本 |
| Phase 2+ 扩展方向明确 | ✅ 完成 | Bundle, Collection, 智能分析, 可视化 |

---

## §9 参考资源

### 9.1 W3C PROV 标准

- **PROV-DM (Data Model)**: https://www.w3.org/TR/prov-dm/ — 核心概念定义
- **PROV-JSONLD (2024)**: https://www.w3.org/submissions/prov-jsonld/ — JSON-LD 序列化标准
- **PROV-CONSTRAINTS**: https://www.w3.org/TR/prov-constraints/ — 验证约束

### 9.2 实现参考

- **RDFLib PROV 命名空间**: https://github.com/RDFLib/rdflib/blob/main/rdflib/namespace/_PROV.py
- **PyNIDM 溯源查询**: https://github.com/incf-nidash/PyNIDM/blob/master/src/nidm/experiment/Query.py
- **Nipype 工作流溯源**: https://github.com/nipy/nipype/blob/master/nipype/utils/provenance.py

### 9.3 工具

- **PROV-JSONLD Context**: https://openprovenance.org/prov-jsonld/context.jsonld — 标准上下文定义
- **Apache Jena TDB**: https://jena.apache.org/documentation/tdb/ — RDF 存储引擎
- **TimescaleDB**: https://www.timescale.com/ — 时序数据库

---

**文档状态**: ✅ DESIGN_COMPLETE (设计完成, 实现待后续)  
**Phase 1 Week 1 M7 进度**: 5/5 (100%, M7-5 设计完成)  
**关键成就**: 基于 W3C PROV 标准设计完整的事件溯源机制，为 SharedBrain 治理系统提供标准化的溯源能力  
**下一步**: @Prime 审阅 → Phase 1 Week 1 M7 完成验收
