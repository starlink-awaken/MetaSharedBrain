---
Type: RFC
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 06-context/INDEX.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L3
---
## 0. 形式化摘要 ≝

```
Rfc  ten pillar dynamic matrix v1  20260216 ≝ { ... }
```



> Meta-Mechanism Reference: 06-context/30-areas/rfc/active/rfc-discussion-to-protocol-mechanism-20260216.md

# RFC: 十柱动态矩阵 (Ten-Pillar Dynamic Matrix)

## 1. Abstract: 从静态架构到动态可视化

**背景**: 经过架构自审，Genesis Protocol v2.0已具备审批条件。然而，在自审过程中发现一个问题：**如何可视化和追踪从最上层概念到最底层实现之间的完整关系？**

**现状问题**:
- 60个活跃RFC分布在10个层级中
- 组件间的依赖关系复杂（纵向、横向、跨层、循环）
- 变更追溯困难，缺乏统一的视图
- Genesis Protocol的"五位一体"架构需要动态追踪

**提案**: 设计一套**十柱动态矩阵**系统，实现：
1. **可视化**: 一眼看清概念→实现的完整链路
2. **可追溯**: 任何变更可以追溯到源头
3. **可维护**: 依赖关系清晰，修改影响可控
4. **可演化**: 动态追踪层级的变化历史

**与Genesis Protocol的关系**: 十柱动态矩阵不是替代Genesis Protocol，而是**为其提供可视化和管理基础设施**。Genesis is "the organism at runtime", Matrix is "the framework at design time".

---

## 2. 核心概念：矩阵的双重维度

### 2.1 纵向维度：十柱层级

基于AGENTS.md定义的10个层级：

| 层级 | 名称 | 存储内容 | 节点类型 |
| :--- | :--- | :--- | :--- |
| **00** | 起源层 | 元愿景、宣言、身份 | Vision |
| **01** | 哲学层 | 12维度框架、认知模式 | Philosophy |
| **02** | 天道层 | 规则、伦理、法律 (SEALED) | Rule |
| **03** | 愿景层 | 使命、战略、路线图 | Strategy |
| **04** | 治理层 | 宪法、标准、协议 | Governance |
| **05** | 角色层 | Workers、Agents、Roles | Agent |
| **06** | 上下文层 | RFCs、项目、任务 | Context |
| **07** | 记忆层 | 持久化记忆、知识库 | Knowledge |
| **08** | 基础层 | 系统、工具、基础设施 | Infrastructure |
| **09** | 产出层 | 报告、归档、交付物 | Output |

### 2.2 横向维度：五层分解

每柱内部构建**五层子分解**，实现"每柱都可追溯"：

```
Concept (概念)     →  顶层抽象、愿景、定义
    ↓
Spec (规格)       →  协议、标准、设计文档
    ↓
Impl (实现)       →  代码、配置、脚本
    ↓
Runtime (运行时)  →  部署、实例、状态
    ↓
Evolution (演化)  →  变更历史、版本、演进
```

---

## 3. 矩阵与Genesis Protocol的融合

### 3.1 Genesis在十柱矩阵中的位置

```
十柱矩阵视角下的Genesis Protocol:
┌─────────────────────────────────────────────────────────────┐
│ 03-愿景层                                                     │
│   Genesis Protocol (统一演进方案)                            │
│   ↓ 定义了Agent Organism的演化目标                           │
├─────────────────────────────────────────────────────────────┤
│ 04-治理层                                                     │
│   5个补充协议 (Context Injection, Memory Consistency, etc)  │
│   ↓ 为Genesis提供治理基础设施                                │
├─────────────────────────────────────────────────────────────┤
│ 05-角色层                                                     │
│   Dynamic Worker (Body)                                     │
│   ↓ 执行单元                                                 │
├─────────────────────────────────────────────────────────────┤
│ 06-上下文层                                                   │
│   Genesis RFC (本文档)                                      │
│   ↓ 设计和规划                                              │
├─────────────────────────────────────────────────────────────┤
│ 07-记忆层                                                     │
│   Synapse v2 + Git Memory                                  │
│   ↓ 记忆存储                                                │
├─────────────────────────────────────────────────────────────┤
│ 08-基础层                                                     │
│   Hybrid Cortex, Matrix, Pantheon, SkillForge               │
│   ↓ 技术基础                                                │
└─────────────────────────────────────────────────────────────┘
```

### 3.2 Genesis的五位一体在矩阵中的映射

Genesis的"五位一体"架构映射到十柱：

| Genesis维度 | 对应十柱 | 矩阵层级 | 说明 |
| :--- | :--- | :--- | :--- |
| **Body** | 05-角色层 | Impl→Runtime | Dynamic Worker作为执行体 |
| **Mind** | 08-基础层 | Spec→Impl | Hybrid Cortex作为推理引擎 |
| **Memory** | 07-记忆层 | Spec→Runtime | Synapse + Git Memory作为记忆系统 |
| **World** | 08-基础层 | Spec | Three Realms作为环境约束 |
| **Expression** | 08-基础层 | Impl | Visual Prism作为表达层 |

### 3.3 矩阵为Genesis提供的能力

| 能力 | 矩阵支持 | Genesis受益 |
| :--- | :--- | :--- |
| **可视化** | Genesis的完整链路图 | 一眼看清5个维度的关系 |
| **可追溯** | 纵向+横向关系追踪 | 任何变更追溯到源头 |
| **可维护** | 依赖关系图谱 | 修改影响可控 |
| **可演化** | 变更历史追踪 | 演化过程可视化 |

---

## 4. 矩阵架构设计

### 4.1 节点类型 definition

```python
class MatrixNode:
    """矩阵节点基类"""
    id: str              # 唯一标识 (e.g., "05-DynamicWorker")
    pillar: int          # 所属层级 (0-9)
    layer: int           # 分解层级 (0-4, Concept-Evolution)
    name: str            # 显示名称
    type: NodeType       # 节点类型
    status: Status       # 状态
    
class NodeType(Enum):
    VISION      # 愿景/概念
    PHILOSOPHY  # 哲学/原则
    RULE        # 规则/约束
    STRATEGY    # 战略/规划
    GOVERNANCE  # 治理/协议
    AGENT       # 角色/Worker
    CONTEXT     # 上下文/RFC
    KNOWLEDGE   # 记忆/知识
    INFRA       # 基础设施/系统
    OUTPUT      # 产出/交付
    
class Status(Enum):
    DRAFT       # 起草中
    ACTIVE      # 活跃
    DEPRECATED  # 已废弃
    ARCHIVED    # 已归档
```

### 4.2 关系类型 definition

```python
class MatrixRelation:
    """矩阵关系类"""
    source: str          # 源节点ID
    target: str          # 目标节点ID
    relation_type: RelationType
    strength: float      # 0.0-1.0, 依赖强度
    
class RelationType(Enum):
    DEFINES          # 定义关系 (概念→规格)
    IMPLEMENTS       # 实现关系 (规格→实现)
    DEPENDS_ON       # 依赖关系 (实现→实现)
    EVOLVES_FROM     # 演化关系 (旧版本→新版本)
    CONSTRANS        # 约束关系 (规则→实现)
    REFERENCES       # 引用关系 (文档→文档)
    COMPOSES         # 组成关系 (组件→系统)
```

### 4.3 矩阵查询API

```python
class MatrixQuery:
    """矩阵查询接口"""
    
    # 1. 纵向查询：从概念到实现
    def trace_down(self, node_id: str) -> List[MatrixNode]:
        """追踪一个节点的所有下游实现"""
        
    # 2. 横向查询：同层依赖
    def find_peers(self, node_id: str) -> List[MatrixNode]:
        """查找同一层级的相关节点"""
        
    # 3. 逆向查询：从实现到概念
    def trace_up(self, node_id: str) -> List[MatrixNode]:
        """追踪一个节点的所有上游概念"""
        
    # 4. 路径查询：两节点间的完整路径
    def find_path(self, source: str, target: str) -> List[str]:
        """查找两节点间的所有路径"""
        
    # 5. 影响分析：变更影响范围
    def analyze_impact(self, node_id: str) -> ImpactReport:
        """分析变更对其他节点的影响"""
        
    # 6. 演化历史：版本变更追踪
    def get_evolution(self, node_id: str) -> EvolutionHistory:
        """获取节点的演化历史"""
```

### 4.4 Genesis Protocol的矩阵视图示例

```mermaid
graph TD
    subgraph "03-愿景层"
        Genesis[Genesis Protocol v2.0]
    end
    
    subgraph "04-治理层"
        CIS[Context Injection Protocol]
        MCP[Memory Consistency Protocol]
        CPIP[Capability-Permission Protocol]
        GDP[Graceful Degradation Protocol]
        WAP[Worker Autonomy Protocol]
    end
    
    subgraph "05-角色层"
        DW[Dynamic Worker]
        SE[Skill Auto-Activation Router]
        EE[Evolution Engine]
    end
    
    subgraph "06-上下文层"
        RFC1[RFC: Genesis Protocol]
        RFC2[RFC: Component Integration]
    end
    
    subgraph "07-记忆层"
        Syn[Synapse v2]
        Git[Git Memory]
        Vec[Vector DB]
    end
    
    subgraph "08-基础层"
        HC[Hybrid Cortex]
        MTX[Matrix]
        PTN[Pantheon]
        SF[SkillForge]
    end
    
    Genesis --> CIS
    Genesis --> MCP
    Genesis --> CPIP
    Genesis --> GDP
    Genesis --> WAP
    
    CIS --> DW
    MCP --> Syn
    CPIP --> SE
    GDP --> EE
    WAP --> DW
    
    DW --> HC
    DW --> MTX
    Syn --> Git
    Syn --> Vec
    
    style Genesis fill:#f9f,stroke:#333,stroke-width:2px
```

---

## 5. 实施路线图

### Phase 1: 基础设施搭建 (1周)

- [ ] 定义节点和关系的JSON Schema
- [ ] 创建Matrix数据库（SQLite + JSON）
- [ ] 实现基础的CRUD API

### Phase 2: Genesis Protocol映射 (1周)

- [ ] 将Genesis Protocol的所有组件导入矩阵
- [ ] 建立60个活跃RFC的初始关系图
- [ ] 验证纵向追溯功能

### Phase 3: 可视化输出 (1周)

- [ ] 实现Mermaid图生成
- [ ] 实现HTML交互式视图
- [ ] 实现影响分析报告

### Phase 4: 动态演化 (1周)

- [ ] 实现Git hooks自动更新矩阵
- [ ] 实现RFC状态变更自动追踪
- [ ] 实现演化历史可视化

**总计**: 4周

---

## 6. 与Genesis Protocol的协同

### 6.1 协同工作流

```
Genesis Protocol实施时:
1. RFC创建 → 自动添加到矩阵 (06-上下文层)
2. 组件开发 → 映射到对应层级 (05/08)
3. 协议定义 → 添加治理关系 (04)
4. 部署运行 → 更新运行时状态 (Runtime)
5. 变更发生 → 记录演化历史 (Evolution)
```

### 6.2 矩阵为Genesis带来的价值

| Genesis阶段 | 矩阵支持 | 具体价值 |
| :--- | :--- | :--- |
| **设计时** | 架构可视化 | 看清5个维度的关系 and 依赖 |
| **实施时** | 影响分析 | 修改某个组件前，评估影响范围 |
| **运行时** | 状态追踪 | 实时了解各组件的部署状态 |
| **演化时** | 历史追溯 | 记录和分析每次变更 |

### 6.3 共享基础设施

| 组件 | Genesis使用 | 矩阵使用 | 共享方式 |
| :--- | :--- | :--- | :--- |
| **Git** | 版本化记忆 | 变更历史 | 共用同一仓库 |
| **Synapse** | 上下文检索 | 关系查询 | 复用检索API |
| **Matrix** | 环境约束 | 节点存储 | Genesis依赖Matrix |
| **RFC格式** | 协议定义 | 节点元数据 | 统一Schema |

---

## 7. 关键技术决策

### 7.1 存储方案

**方案A: 纯JSON文件** (推荐)
- 优点: 简单、与Git兼容、可版本控制
- 缺点: 查询性能有限
- 适用: 节点数量 < 1000

**方案B: SQLite + JSON**
- 优点: 查询性能好、支持索引
- 缺点: 需要额外存储
- 适用: 节点数量 > 1000

**决策**: 初期使用方案A（JSON文件），后期根据需要迁移

### 7.2 粒度控制

**原则**:
- RFC级: 每个RFC一个节点
- 组件级: 每个"可独立部署"的组件一个节点
- 禁止为单个函数/类创建节点

**具体规则**:
- Genesis Protocol = 1个顶层节点
- 5个补充协议 = 5个节点
- Dynamic Worker = 1个节点（不区分具体Worker类型）

### 7.3 更新策略

**自动更新** (通过Git hooks):
- RFC状态变更时自动更新
- 文件移动/重命名时自动更新

**手动更新** (通过CLI):
- 复杂关系手动维护
- 批量操作

---

## 8. 风险与缓解

| 风险 | 级别 | 缓解措施 |
| :--- | :--- | :--- |
| 矩阵维护成本高 | 高 | 自动化为主，手动为辅 |
| 关系过于复杂 | 中 | 限制粒度，避免过度建模 |
| 与现有流程冲突 | 低 | 作为辅助工具，不强制使用 |
| 性能瓶颈 | 中 | 分层查询，先粗后细 |

---

## 9. 结论

**提案**: 建立十柱动态矩阵系统，为包括Genesis Protocol在内的整个SharedBrain提供可视化和管理基础设施。

**与Genesis的关系**: 
- Genesis Protocol是"运行时的自演化系统"
- 十柱动态矩阵是"设计时的可视化框架"
- 两者互补，Genesis可作为矩阵的第一个完整用例

**下一步**: 
1. 批准后，Phase 1开始搭建基础设施
2. 同时将Genesis Protocol的所有组件导入矩阵进行验证
3. 4周内完成MVP版本

---

## 附录: Genesis Protocol的完整矩阵定义

```json
{
  "nodes": [
    {"id": "03-Genesis", "pillar": 3, "layer": 0, "name": "Genesis Protocol v2.0", "type": "STRATEGY"},
    {"id": "04-CIS", "pillar": 4, "layer": 1, "name": "Context Injection Protocol", "type": "GOVERNANCE"},
    {"id": "04-MCP", "pillar": 4, "layer": 1, "name": "Memory Consistency Protocol", "type": "GOVERNANCE"},
    {"id": "04-CPIP", "pillar": 4, "layer": 1, "name": "Capability-Permission Protocol", "type": "GOVERNANCE"},
    {"id": "04-GDP", "pillar": 4, "layer": 1, "name": "Graceful Degradation Protocol", "type": "GOVERNANCE"},
    {"id": "04-WAP", "pillar": 4, "layer": 1, "name": "Worker Autonomy Protocol", "type": "GOVERNANCE"},
    {"id": "05-DW", "pillar": 5, "layer": 2, "name": "Dynamic Worker System", "type": "AGENT"},
    {"id": "05-SE", "pillar": 5, "layer": 2, "name": "Skill Auto-Activation Router", "type": "AGENT"},
    {"id": "05-EE", "pillar": 5, "layer": 2, "name": "Evolution Engine", "type": "AGENT"},
    {"id": "06-RFC-G", "pillar": 6, "layer": 1, "name": "RFC: Genesis Protocol", "type": "CONTEXT"},
    {"id": "06-RFC-CI", "pillar": 6, "layer": 1, "name": "RFC: Component Integration", "type": "CONTEXT"},
    {"id": "07-Syn", "pillar": 7, "layer": 2, "name": "Synapse v2", "type": "KNOWLEDGE"},
    {"id": "07-GitM", "pillar": 7, "layer": 2, "name": "Git Memory", "type": "KNOWLEDGE"},
    {"id": "07-Vec", "pillar": 7, "layer": 2, "name": "Vector DB", "type": "KNOWLEDGE"},
    {"id": "08-HC", "pillar": 8, "layer": 2, "name": "Hybrid Cortex", "type": "INFRA"},
    {"id": "08-MTX", "pillar": 8, "layer": 2, "name": "Matrix", "type": "INFRA"},
    {"id": "08-PTN", "pillar": 8, "layer": 2, "name": "Pantheon", "type": "INFRA"},
    {"id": "08-SF", "pillar": 8, "layer": 2, "name": "SkillForge", "type": "INFRA"},
    {"id": "08-VP", "pillar": 8, "layer": 2, "name": "Visual Prism", "type": "INFRA"}
  ],
  "relations": [
    {"source": "03-Genesis", "target": "04-CIS", "type": "DEFINES"},
    {"source": "03-Genesis", "target": "04-MCP", "type": "DEFINES"},
    {"source": "03-Genesis", "target": "04-CPIP", "type": "DEFINES"},
    {"source": "03-Genesis", "target": "04-GDP", "type": "DEFINES"},
    {"source": "03-Genesis", "target": "04-WAP", "type": "DEFINES"},
    {"source": "04-CIS", "target": "05-DW", "type": "CONSTRANS"},
    {"source": "04-MCP", "target": "07-Syn", "type": "CONSTRANS"},
    {"source": "04-CPIP", "target": "05-SE", "type": "CONSTRANS"},
    {"source": "04-GDP", "target": "05-EE", "type": "CONSTRANS"},
    {"source": "04-WAP", "target": "05-DW", "type": "CONSTRANS"},
    {"source": "05-DW", "target": "08-HC", "type": "DEPENDS_ON"},
    {"source": "05-DW", "target": "08-MTX", "type": "DEPENDS_ON"},
    {"source": "05-SE", "target": "08-SF", "type": "IMPLEMENTS"},
    {"source": "05-EE", "target": "07-GitM", "type": "DEPENDS_ON"},
    {"source": "07-Syn", "target": "07-GitM", "type": "COMPOSES"},
    {"source": "07-Syn", "target": "07-Vec", "type": "COMPOSES"},
    {"source": "08-VP", "target": "05-DW", "type": "REFERENCES"}
  ]
}
```

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
