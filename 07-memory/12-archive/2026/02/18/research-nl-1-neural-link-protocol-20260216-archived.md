---
Type: Technology Pre-research
Status: WIP
Version: '0.1'
Owner: '@Architect-Kiro'
Authority: 02-heaven/05-fabrication/architecture.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L4
---

## 0. 形式化摘要 ≝

```
Research nl 1 neural link protocol 20260216 archived ≝ { ... }
```



# Pre-research: NL-1 Neural Link Protocol for Device Synchronization

## 0. 形式化摘要

```
NL-1 ≝ NeuralLinkProtocol{
  ContextSync,
  IntentBridge,
  DeviceMesh
}
∀d ∈ Device: synchronized(d) ∧ coherent(context)
```

---

## 1. 研究背景

### 1.1 现有 Neural Link 系统

当前 NL-1 实现了上下文注入和意图预测功能：

| 组件 | 功能 | 状态 |
| :--- | :--- | :--- |
| **Context Injector** | 从文件/手动/错误捕获上下文 | ✅ v1 |
| **Intent Predictor** | 基于规则的意图预测 | ✅ v1 |
| **File Watcher** | 监控文件变化 (占位) | ⏳ v2 |

### 1.2 扩展需求

**任务要求**: 调研设备间知识同步的神经链接协议

这意味着 NL-1 需要从"单设备上下文系统"扩展为"多设备同步网络"。

### 1.3 研究问题

1. **如何实现设备间的上下文同步?**
2. **如何保持多设备间的知识一致性?**
3. **如何处理网络延迟和冲突?**
4. **如何保证隐私和安全?**

---

## 2. 核心技术分析

### 2.1 现有相关协议

#### Synapse Protocol v2 (知识图谱)

```
特点:
- 编译型知识图谱 (无需外部依赖)
- 层级感知检索
- 检索 Profile 匹配

适用场景:
- 单设备知识管理
- 文件间引用维护

局限:
- 无多设备同步机制
- 无实时协作能力
```

#### 神经链接现有架构

```
Context Injector → Intent Predictor → Proactive Suggestions
     ↓                    ↓                  ↓
   单设备              单设备             单设备
```

### 2.2 行业参考方案

| 方案 | 同步机制 | 一致性模型 | 隐私 | 适用场景 |
| :--- | :--- | :--- | :--- | :--- |
| **IPFS** | 内容寻址 | CRDT | 端到端加密 | 去中心化存储 |
| **Git** | 版本控制 | 最终一致 | SSH 密钥 | 代码协作 |
| **Syncthing** | P2P 同步 | 最终一致 | TLS | 文件同步 |
| **Ethereum** | 区块链 | 强一致 | 加密 | 去中心化应用 |
| **Roam Research** | 双向链接 | OT/CRDT | 云端 | 知识管理 |

---

## 3. 协议设计提案

### 3.1 架构设计

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                    NL-1 Neural Link Protocol - Device Mesh                 │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  Device A                          Device B                         Device C │
│  ┌─────────────────┐              ┌─────────────────┐              ┌─────┐│
│  │ Neural Link     │◄────────────►│ Neural Link     │◄───────────►│ NL  ││
│  │ Client         │   Sync       │ Client          │   Sync      │     ││
│  └────────┬────────┘   Protocol   └────────┬────────┘              │     ││
│           │                                │                        │     ││
│           ↓                                ↓                        │     ││
│  ┌─────────────────┐              ┌─────────────────┐              │     ││
│  │ Local Context   │              │ Local Context   │              │     ││
│  │ Store          │              │ Store           │              │     ││
│  └─────────────────┘              └─────────────────┘              │     ││
│                                                                              │
│           │                                │                        │     ││
│           └────────────────┬───────────────┘                        │     ││
│                            ↓                                          │     ││
│              ┌─────────────────────────┐                            │     ││
│              │   Shared Knowledge Mesh │                            │     ││
│              │   (Synapse Graph)        │                            │     ││
│              └─────────────────────────┘                            │     ││
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 3.2 同步协议层级

```
┌─────────────────────────────────────────────────────────────┐
│           NL-1 Protocol Stack                               │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  L4 ┌─────────────────────────────────────────────────┐    │
│      │           Application Layer                    │    │
│      │  - Intent Prediction Sync                       │    │
│      │  - Context Sharing                              │    │
│      │  - Proactive Suggestions                        │    │
│      └─────────────────────────────────────────────────┘    │
│                          ↓                                   │
│  L3 ┌─────────────────────────────────────────────────┐    │
│      │           Sync Layer                            │    │
│      │  - CRDT-based Conflict Resolution              │    │
│      │  - Operation Transformation                     │    │
│      │  - Delta Compression                            │    │
│      └─────────────────────────────────────────────────┘    │
│                          ↓                                   │
│  L2 ┌─────────────────────────────────────────────────┐    │
│      │           Transport Layer                       │    │
│      │  - WebSocket (Real-time)                       │    │
│      │  - HTTP/2 (Batch)                              │    │
│      │  - BLE (Local, Future)                         │    │
│      └─────────────────────────────────────────────────┘    │
│                          ↓                                   │
│  L1 ┌─────────────────────────────────────────────────┐    │
│      │           Security Layer                        │    │
│      │  - End-to-End Encryption                        │    │
│      │  - Device Authentication                        │    │
│      │  - Access Control                               │    │
│      └─────────────────────────────────────────────────┘    │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

### 3.3 核心数据结构

#### Context Schema (扩展版)

```python
class NeuralContext:
    id: str                    # 全局唯一 ID
    device_id: str              # 来源设备 ID
    content: str                # 上下文内容
    context_type: str           # text/code/error/url
    embedding: List[float]      # 向量表示 (可选)
    timestamp: datetime          # 创建时间
    vector_clock: Dict[str, int] # 向量时钟 (用于冲突检测)
    priority: float             # 优先级 (0-1)
    ttl: int                    # 生存时间 (秒)
```

#### Intent Schema

```python
class PredictedIntent:
    id: str
    context_id: str
    intent_type: str            # debug/code_assist/research/etc
    confidence: float
    device_id: str              # 预测来源设备
    vector_clock: Dict[str, int]
    suggestions: List[Action]
```

#### Sync Message Format

```json
{
  "type": "sync",
  "version": "1.0",
  "device_id": "device-uuid",
  "vector_clock": {
    "device-a": 5,
    "device-b": 3
  },
  "operations": [
    {
      "op": "upsert",
      "collection": "contexts",
      "id": "ctx-123",
      "data": { ... }
    }
  ],
  "timestamp": "2026-02-16T12:00:00Z"
}
```

---

## 4. 一致性模型

### 4.1 CRDT 设计

**目标**: 支持多设备离线编辑，最终一致

**数据结构**:
```
┌─────────────────────────────────────────────────────────────┐
│              LWW-Register (Last-Writer-Wins)                 │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  用于: Context, Intent 等可替换数据                          │
│                                                             │
│  merge(a, b) = if a.timestamp > b.timestamp then a else b │
│                                                             │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│              G-Counter (Grow-only Counter)                   │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  用于: 优先级、引用计数                                      │
│                                                             │
│  increment(c, device) = c[device] += 1                     │
│  value(c) = sum(c.values())                                │
│                                                             │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│              LWW-Map (Last-Writer-Wins Map)                 │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  用于: 设备注册、连接状态                                    │
│                                                             │
│  merge(a, b) = for each k in keys(a) ∪ keys(b):            │
│                    merge(a[k], b[k])                        │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

### 4.2 冲突解决策略

| 数据类型 | 策略 | 优先级规则 |
| :--- | :--- | :--- |
| Context | LWW | timestamp 优先 |
| Intent Prediction | LWW | confidence 优先 |
| Device State | LWW | 最新活跃 |
| Knowledge Links | Union | 合并保留 |

### 4.3 向量时钟

```python
class VectorClock:
    def __init__(self):
        self.clock = {}  # device_id -> counter

    def increment(self, device_id: str):
        self.clock[device_id] = self.clock.get(device_id, 0) + 1

    def happens_before(self, other: 'VectorClock') -> bool:
        # 返回 self 是否在 other 之前
        return all(
            self.clock.get(d, 0) <= other.clock.get(d, 0)
            for d in set(self.clock.keys()) | set(other.clock.keys())
        ) and any(
            self.clock.get(d, 0) < other.clock.get(d, 0)
            for d in set(self.clock.keys()) & set(other.clock.keys())
        )
```

---

## 5. 安全设计

### 5.1 端到端加密

```
┌─────────────────────────────────────────────────────────────┐
│              E2E Encryption Flow                             │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  Device A                    Device B                      │
│     │                            │                          │
│     │───── Handshake ──────────▶│                          │
│     │  (Exchange Public Keys)   │                          │
│     │◀────── Shared Secret ─────│                          │
│     │                            │                          │
│     │───── Encrypt(Data) ──────▶│                          │
│     │     (AES-256-GCM)         │                          │
│     │◀───── Decrypt(Data) ──────│                          │
│     │                            │                          │
└─────────────────────────────────────────────────────────────┘
```

### 5.2 设备认证

- **Device Identity**: 基于公钥密码学的设备身份
- **Pairing Protocol**: QR 码扫描或手动密钥确认
- **Revocation**: 支持设备注销和密钥轮换

---

## 6. 与现有系统集成

### 6.1 与 Neural Link v1 的关系

```
现有架构:
┌─────────────────┐
│ Context Injector│
└────────┬────────┘
         │
         ↓
┌─────────────────┐
│ Intent Predictor│
└────────┬────────┘
         │
         ↓
┌─────────────────┐
│  Local Storage  │
└─────────────────┘

扩展后架构:
┌─────────────────┐      ┌─────────────────┐
│ Context Injector│ ←──→│ Sync Protocol  │
└────────┬────────┘      └────────┬────────┘
         │                       │
         ↓                       ↓
┌─────────────────┐      ┌─────────────────┐
│ Intent Predictor│ ←──→│ Device Mesh     │
└────────┬────────┘      └────────┬────────┘
         │                       │
         ↓                       ↓
┌─────────────────┐      ┌─────────────────┐
│  Local Storage  │ ←──→│ Cloud/Local Sync│
└─────────────────┘      └─────────────────┘
```

### 6.2 与 Synapse v2 的集成

- **知识图谱同步**: 使用 Synapse 的图谱结构作为共享知识库
- **检索能力复用**: 利用 Synapse 的检索协议做跨设备查询
- **层级感知**: 保持 L0-L4 的层级约束

### 6.3 与 HC-1 的协同

```
HC-1 (推理) + NL-1 (同步) = 分布式认知系统

┌─────────────────────────────────────────────────────────────┐
│                    Distributed Cognitive System              │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  Device A                                                    │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ HC-1: Hybrid Cortex                                 │   │
│  │  ├── L0: Model Adapter                              │   │
│  │  ├── L1: Router                                     │   │
│  │  ├── L2: Memory Integration                         │   │
│  │  ├── L3: Adaptive Reasoning                         │   │
│  │  └── L4: Context Pipeline                          │   │
│  └─────────────────────────────────────────────────────┘   │
│                           ↓                                  │
│  NL-1: Neural Link Sync                                     │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  • Context Broadcast                                 │   │
│  │  • Intent Synchronization                           │   │
│  │  • Knowledge Graph Merge                            │   │
│  └─────────────────────────────────────────────────────┘   │
│                           ↓                                  │
│                    Device Mesh                               │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

---

## 7. 技术选型

### 7.1 推荐技术栈

| 层 | 技术 | 理由 |
| :--- | :--- | :--- |
| **传输** | WebSocket + HTTP/2 | 实时+批量 |
| **序列化** | Protocol Buffers | 高效、版本兼容 |
| **CRDT** | Automerge | 成熟的 JS/Python 库 |
| **加密** | libsodium (PyNaCl) | 现代、可靠 |
| **存储** | SQLite + P2P | 本地优先、跨设备可选 |

### 7.2 备选方案

| 方案 | 优点 | 缺点 |
| :--- | :--- | :--- |
| **IPFS** | 去中心化成熟 | 延迟高 |
| **gun.io** | 实时 P2P | 生态较小 |
| **Yjs** | CRDT 完善 | 主要 JS |
| **简单 HTTP** | 易于实现 | 无实时性 |

---

## 8. 实现路线图

### Phase 1: 本地增强 (Week 1-2)

- [ ] 扩展 Context Schema 支持向量时钟
- [ ] 实现基础 CRDT 操作
- [ ] 添加设备 ID 生成

### Phase 2: 同步协议 (Week 3-4)

- [ ] 实现 WebSocket 服务器
- [ ] 实现设备配对协议
- [ ] 实现消息队列和重试

### Phase 3: 云同步 (Week 5-6)

- [ ] 实现可选的云中继 (可选)
- [ ] 实现端到端加密
- [ ] 实现冲突解决 UI

### Phase 4: 高级功能 (Week 7-8)

- [ ] 实现跨设备意图预测
- [ ] 实现知识图谱合并
- [ ] 实现离线优先模式

---

## 9. 风险评估

| 风险 | 概率 | 影响 | 缓解 |
| :--- | :--- | :--- | :--- |
| 同步冲突丢失数据 | 中 | 高 | CRDT + 审计日志 |
| 设备安全泄露 | 低 | 高 | 端到端加密 |
| 网络分区导致不一致 | 中 | 中 | 最终一致 + 手动合并 |
| 性能瓶颈 | 中 | 中 | 本地优先 + 增量同步 |

---

## 10. 结论与建议

### 10.1 核心结论

1. **可行性**: 基于 CRDT 和现代 P2P 技术，多设备知识同步在技术上可行
2. **复杂性**: 比单设备系统复杂但可控，需分阶段实现
3. **隐私**: 端到端加密是关键设计目标
4. **集成**: 与 HC-1 和 Synapse v2 有良好协同

### 10.2 建议行动

| 优先级 | 行动 |
| :--- | :--- |
| **P0** | 定义扩展后的 Context Schema |
| **P0** | 实现基础 CRDT 操作 |
| **P1** | 设计设备配对协议 |
| **P1** | 实现简单的 WebSocket 同步 |
| **P2** | 添加端到端加密 |
| **P2** | 实现冲突解决 UI |

### 10.3 后续工作

- 产出一份详细的协议规范文档 (RFC)
- 设计 REST API 接口
- 实现原型代码

---

## 11. 附录

### 11.1 参考资料

- [Automerge - A CRDT library](https://github.com/automerge/automerge)
- [IPFS - Distributed Web](https://ipfs.io/)
- [Yjs - CRDT for JavaScript](https://github.com/yjs/yjs)
- [Syncthing - P2P File Sync](https://syncthing.net/)

### 11.2 相关文件

- `08-infrastructure/02-systems/neural_link/injector.py`
- `08-infrastructure/02-systems/neural_link/predictor.py`
- `06-context/30-areas/rfc/active/rfc--synapse-v2--20260215.md`

---

*NL-1 Research — 设备同步，神经链接，共生智能。*

_— @Architect-Kiro, 2026-02-16_

---

## 🗂️ Consolidation Record

**Archived:** 2026-02-18T12:49:09.192719
**Insights Extracted:** 10
**L0 Rules Applied:** 7

### Rules Applied
- coherence_principle
- hierarchy_law
- parsimony_law
- L0_ethics-law
- L0_coverage-law
- L0_meta-rules
- L0_governance-law
