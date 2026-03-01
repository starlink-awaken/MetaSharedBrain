---
Type: System
Status: ACTIVE
Version: '1.0'
Owner: '@Worker'
Created: '2026-02-20'
Layer: L4
Authority: 08-infrastructure/INDEX.md
---
# 3PC-Pulsar 架构关系文档

## 概述

本文档明确 Neural Pulsar 心跳系统与 3PC 内存持久化机制的架构关系，解释Council指出的张力来源，并定义数据流和失败处理机制。

---

## 1. 核心组件

### 1.1 Neural Pulsar (neural-pulsar-daemon.py)

- **角色**: 系统心跳守护进程
- **触发间隔**: 默认 300 秒 (5分钟)
- **核心职责**:
  - 周期性环境感知
  - 意图预测
  - 内存同步触发 (P3阶段)
  - 系统演化

### 1.2 HybridMemoryProcessor (processor.py)

- **角色**: 3PC 内存持久化处理器
- **核心职责**:
  - 处理待处理事件 (pending events)
  - 验证完整性 (6层检查)
  - 同步到 Git
  - 同步到向量存储

---

## 2. 数据流关系

### 2.1 同步触发流程

```
Neural Pulsar 心跳周期 (300s)
    │
    ├─[P1] 环境感知
    │       └─> context_load 计算
    │
    ├─[P2] Governance 拦截
    │       └─> ActionStatus 检查
    │
    ├─[P3] 内存同步 ◄── 关键触发点
    │       │
    │       └─> IF degraded_mode == False:
    │               └─> processor.process_pending()
    │               │
    │               ├─> 获取 pending 事件
    │               ├─> 验证完整性 (6层检查)
    │               ├─> 同步到 Git (状态 → "synced")
    │               └─> 同步到向量存储
    │       │
    │       └─> ELSE:
    │               └─> 记录 memory_sync_skipped
    │
    ├─[P4] 上下文反馈
    ├─[P5] 系统演化
    └─[P6] 梦境状态
```

### 2.2 触发条件

| 条件 | 行为 |
|------|------|
| `degraded_mode == False` | 执行 `processor.process_pending()` |
| `degraded_mode == True` | 跳过同步，记录事件 |

**degraded_mode 条件**:
```python
degraded_mode = degradation_level >= 2 OR status == ActionStatus.DEGRADED
```

其中 `degradation_level` 基于:
- 待处理事件比率 (45%)
- 数据库大小比率 (35%)
- 低成熟度节点比率 (20%)

---

## 3. 张力分析

### 3.1 Council 指出的张力

**核心矛盾**: Neural Pulsar 实时心跳需求 vs 3PC 内存持久化完整性

| 维度 | Neural Pulsar 需求 | 3PC 持久化需求 |
|------|-------------------|----------------|
| **实时性** | 高频率心跳 (300s) | 完整验证需要时间 |
| **资源** | 最小化占用 | CPU/IO 密集型 |
| **失败处理** | 快速恢复 | 确保不丢失 |

### 3.2 当前实现的权衡

1. **降级模式跳过同步**:
   - 系统负载高时，跳过同步以保护核心功能
   - 代价: 待处理事件积累

2. **固定重试间隔**:
   - 失败事件必须等待下次心跳重试 (最长 300s)
   - 无法即时重试

3. **无优先级队列**:
   - 所有待处理事件同等对待
   - 无法优先处理关键事件

---

## 4. 失败处理机制

### 4.1 当前实现

```python
# processor.py - _sync_to_git
def _sync_to_git(self, event) -> bool:
    try:
        # 1. 写入事件文件
        # 2. git add
        # 3. git commit
        return True
    except Exception as e:
        print(f"[GitSync] Error: {e}")
        return False  # 静默失败，返回状态
```

### 4.2 失败流程

```
同步失败
    │
    └─> 返回 False
        │
        └─> 事件状态保持 "pending"
            │
            └─> 等待下次心跳重试
                │
                └─> 最多延迟 300 秒
```

### 4.3 缺失的机制

1. **重试计数器**: 失败事件无重试次数限制
2. **死信队列**: 多次失败事件无隔离
3. **告警机制**: 同步持续失败无告警

---

## 5. 架构原则建议

### 5.1 原则: 分离关注点

| 原则 | 说明 |
|------|------|
| **心跳归心跳** | Neural Pulsar 负责感知和决策 |
| **持久化归持久化** | Processor 负责可靠同步 |
| **健康检查分离** | 降级判断应考虑同步队列长度 |

### 5.2 改进建议

1. **动态调整同步频率**:
   - 队列积压时缩短间隔
   - 低负载时保持长间隔

2. **分层同步策略**:
   - 关键事件: 立即同步
   - 普通事件: 批量同步
   - 非关键事件: 延迟同步

3. **失败告警集成**:
   - 连续 N 次失败触发中断
   - 中断可触发 Council 干预

---

## 6. 关键代码位置

| 功能 | 文件 | 行号 |
|------|------|------|
| 心跳循环 | `neural-pulsar-daemon.py` | 141-149 |
| P3 同步触发 | `neural-pulsar-daemon.py` | 301-311 |
| degraded_mode 判断 | `neural-pulsar-daemon.py` | 299 |
| 完整性验证 | `processor.py` | 38-47 |
| Git 同步 | `processor.py` | 74-99 |
| 向量同步 | `processor.py` | 101-108 |

---

## 7. 总结

**当前架构**:
- Neural Pulsar 是驱动者，周期性触发 3PC 同步
- 同步是 "尽力而为"，失败不阻塞心跳
- 降级模式优先保护核心功能，牺牲持久化实时性

**张力本质**:
- 这是 CAP 定理在系统层面的体现
- 实时性 (心跳) 与一致性 (持久化) 之间的权衡

**改进方向**:
- 引入动态同步间隔
- 增加失败告警机制
- 考虑事件优先级队列

---

*文档版本: 1.0*
*最后更新: 2026-02-20*
