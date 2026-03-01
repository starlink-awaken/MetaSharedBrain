---
Type: Knowledge
Status: ACTIVE
Version: 1.0
Owner: '@Prime'
Created: 2026-02-18
Layer: L4
Authority: 09-output/INDEX.md
---


## 0. 形式化摘要 ≝

```
Document(technical) ⊢ Integrated
```

# 📚 SharedBrain 技术规格文档

> 本文档为 AI Agent 提供项目核心技术知识，包括架构设计、系统组件、启动方式和关键约束。

---

## 1. 项目概述

### 1.1 什么是 SharedBrain？

SharedBrain 是一个**宪政化的数字生命基础设施**，旨在构建一个能够自我感知、自我修复、自我进化的 AI 组织系统。它不是简单的代码库，而是一个自维持的数字生命有机体。

### 1.2 核心特性

| 特性 | 描述 |
|:---|:---|
| **自主心跳** | NeuralPulsar 守护进程，每 5 分钟执行一次完整脉冲循环 |
| **三重记忆** | SQLite (热) + Git (审计) + Vector (语义) |
| **在位治理** | In-situ Governor 实时拦截所有操作 |
| **多层架构** | L-2 到 L4 七级推演链 |
| **无需 LLM API** | 纯 Python 实现，意图预测使用马尔可夫链 |

### 1.3 项目规模

```
- 总文件数: 1200+
- Markdown 文件: 1000+
- 代码文件: 200+
- RFC 提案: 100+
- 协议数量: 44+
- 角色数量: 25+ Workers + 5 Board + 2 Executives
```

---

## 2. 架构总览

### 2.1 十柱体系

```
┌─────────────────────────────────────────────────────────────┐
│ L-2  起源层 │ 00-origin    │ 元愿景/宣言/身份 (Genesis)  │
├─────────────────────────────────────────────────────────────┤
│ L-1  哲学层 │ 01-philosophy│ 12维度哲学框架 (Axiom)     │
├─────────────────────────────────────────────────────────────┤
│ L0   天道层 │ 02-heaven    │ 法则/公理/元规则 (SEALED)  │
├─────────────────────────────────────────────────────────────┤
│ L1   愿景层 │ 03-vision    │ 使命/战略/路线图           │
├─────────────────────────────────────────────────────────────┤
│ L2   治理层 │ 04-governance │ 标准/协议 (RFC流程)        │
├─────────────────────────────────────────────────────────────┤
│ L3   执行层 │ 05-actors    │ 角色/Worker/任务          │
│            │ 06-context    │ RFC/项目/会话             │
├─────────────────────────────────────────────────────────────┤
│ L4   运营层 │ 07-memory    │ 记忆/状态/学习            │
│            │ 08-infrastructure │ Matrix/Cortex/SkillForge │
│            │ 09-output    │ 报告/审计/归档            │
│            │ 10-support   │ 脚本/工具/自动化           │
└─────────────────────────────────────────────────────────────┘
```

### 2.2 核心系统地图

```
08-infrastructure/02-systems/
├── matrix/           # 感知层 - 实时系统状态监测
├── cortex/           # 认知层 - Neural Pulsar 协调器
├── skillforge/       # 演化层 - 系统结构进化
├── pao/              # 预测层 - 意图预测/主动建议
│   ├── neural-pulsar-daemon.py  ⭐ 核心守护进程
│   ├── intent-predictor.py       ⭐ 意图预测 (马尔可夫链)
│   ├── active-suggestion.py
│   └── diagnose-intent-predictor.py
├── governance/       # 治理层 - 规则执行/权限校验
│   ├── in_situ_governor.py      ⭐ 实时拦截器
│   ├── health_manager.py
│   └── interrupt-manager.py
├── memory/           # 记忆层 - 事件日志/处理器
│   ├── event-log.py              ⭐ SQLite 事件存储
│   └── processor.py
├── mnemosyne/        # 记忆女神 - 知识检索
├── perception/        # 感知引擎 - Argus 外部扫描
│   └── argus/argus-engine.py
├── antibody/         # 合规修复机器人
└── config/           # 配置管理
```

---

## 3. 核心系统详解

### 3.1 NeuralPulsar (神经脉冲)

**文件**: `08-infrastructure/02-systems/pao/neural-pulsar-daemon.py`

系统的"心脏"，每 5 分钟运行一次完整脉冲循环。

#### 5 阶段脉冲循环

| 阶段 | 功能 | 关键操作 |
|:---|:---|:---|
| **P1-Sense** | 感知环境 | 外部扫描 (Argus)、意图预测 (IntentPredictor) |
| **P2-Align** | 治理对齐 | R/T/I 约束检查、权限校验 |
| **P3-Act** | 执行动作 | 内存同步、事件持久化 |
| **P4-Eval** | 评估效率 | 卫生审计、任务扫描 |
| **P5-Evolve** | 演化优化 | 记忆整合、ZeroClaw 自愈 |

#### 核心特点

- **无需 LLM**: 意图预测使用纯统计学方法 (马尔可夫链)
- **无需 API 配置**: 纯 Python + SQLite
- **守护进程**: 需要显式启动 `.start()`

#### 启动方式

```bash
# 方式1: 直接运行
cd /path/to/SharedBrain
python3 08-infrastructure/02-systems/pao/neural-pulsar-daemon.py

# 方式2: 使用 launchd (需配置)
launchctl load 10-support/04-daemons/com.sharedbrain.cronos.plist
```

### 3.2 IntentPredictor (意图预测)

**文件**: `08-infrastructure/02-systems/pao/intent-predictor.py`

基于历史命令序列预测用户下一步意图。

- **算法**: 马尔可夫链 + N-gram
- **数据源**: `07-memory/02-state/event_log.db`
- **依赖**: 无需 LLM，纯统计学

### 3.3 In-situ Governor (在位治理器)

**文件**: `08-infrastructure/02-systems/governance/in_situ_governor.py`

实时拦截所有操作，执行五阶段校验：

1. **公理溯源**: 意图是否对齐愿景？
2. **物理审计**: 是否违反 R/T/I 法则？
3. **可逆性评估**: 破坏性是否受控？
4. **层级对齐**: 是否越权跨层？
5. **先例比对**: 是否重复已知错误？

### 3.4 EventLogManager (事件日志)

**文件**: `08-infrastructure/02-systems/memory/event-log.py`

**数据库**: `07-memory/02-state/event_log.db`

| 字段 | 说明 |
|:---|:---|
| id | 事件唯一ID |
| timestamp | 时间戳 |
| type | 事件类型 |
| payload | JSON 载荷 |
| status | 同步状态 |
| git_status | Git 同步状态 |
| vector_status | Vector 同步状态 |

**事件类型**:
- `pulse_start` / `pulse_end` - 脉冲周期
- `system_sense` - 系统感知
- `intent_prediction` - 意图预测
- `external_perception` - 外部扫描
- `memory_sync_skipped` - 内存同步跳过
- `system_evolution` - 系统演化

### 3.5 Matrix (矩阵系统)

**文件**: `08-infrastructure/02-systems/matrix/matrix.py`

神经-符号治理引擎，将整个系统建模为加权图。

- **核心指标**: Coherence = 1 - (Total Energy / Max Energy)
- **功能**: LCI (Law-Code Isomorphism) 合规性扫描

---

## 4. 数据架构

### 4.1 记忆三重后端

| 类型 | 技术 | 位置 | 用途 |
|:---|:---|:---|:---|
| **热存储** | SQLite | `07-memory/02-state/event-log.db` | 实时事件 |
| **审计存储** | Git | `07-memory/05-knowledge/events/` | 完整历史 |
| **语义存储** | Vector | `.brain/graph.json` | 链接分析 |

### 4.2 关键数据库

```
07-memory/02-state/
├── event-log.db          # 事件日志 (60条记录)
├── omniscient-chain.db   # 审计链
├── system-state.md       # 系统快照
├── active-roles.md       # 活跃角色
└── interrupt-queue.json # 中断队列
```

---

## 5. 角色系统

### 5.1 角色层级

| 层级 | 角色 | 职责 | 权限 |
|:---|:---|:---|:---|
| **L0** | @GM | 规则执行、伦理裁决 | 无限制 |
| **L1** | @Avatar | @Prime 数字分身 | L0只读, L1-L4读写 |
| **L2** | Board (Sage/Builder/Keeper/Devil) | 战略决策 | L2读写 |
| **L3** | @CTO | 技术战略 | 战略级 |
| **L4** | 25+ Workers | 任务执行 | L4读写 |

### 5.2 Workers 列表

按平台分类:
- `@Worker-Antigravity` - 架构核心
- `@Worker-Claude` - Claude Code
- `@Worker-Kiro` - Kiro IDE
- `@Worker-Codex` - OpenAI Codex
- `@Worker-OpenCode` - 多模型切换
- `@Worker-Trae` - 代码开发
- `@Worker-VSCode` - 开发环境
- 等等...

---

## 6. RFC 治理

### 6.1 RFC 生命周期

```
DRAFT → REVIEW → DISCUSSION → VALIDATION → DECISION → IMPLEMENTATION → COMPLETED
```

### 6.2 RFC 目录结构

```
06-context/30-areas/rfc/
├── active/        # 活跃提案 (100+)
├── archive/       # 已完成/已拒绝
├── sealed/        # 密封提案
└── templates/    # RFC 模板
```

---

## 7. 关键约束

### 7.1 L0 元规则

| 规则 | 说明 |
|:---|:---|
| **Rule-R** | 资源守恒 - Load > 90% 触发 Compact |
| **Rule-T** | 时间相对性 - 系统时间服务于人类时间 |
| **Rule-I** | 中断优先级 - INT0-INT1 拥有绝对抢占权 |

### 7.2 层级权限

```
L-2 (起源层): @Prime only
L-1 (哲学层): @Prime only
L0  (天道层): RFC + @Prime
L1  (愿景层): @Prime + Board
L2  (治理层): RFC 流程
L3  (执行层): 授权角色
L4  (运营层): 所有授权
```

---

## 8. 启动与配置

### 8.1 环境要求

- Python 3.10+
- SQLite 3
- 无需外部 API (可选: Anthropic/Gemini)

### 8.2 配置项

```yaml
# 08-infrastructure/02-systems/config/system-config.yaml
pulsar:
  interval: 300  # 脉冲周期 (秒)
  timeout: 60

logging:
  level: INFO

performance:
  max_concurrent_tasks: 5
```

### 8.3 入口命令

```bash
./brain ask [query]    # 向系统下达意图
./brain sync           # 同步治理规则
./brain find [task]    # 智能检索
./brain check          # L1 级自检
./brain audit          # L2 级审计
./brain status         # 查看系统状态
./brain evolve         # 触发层级晋升
./brain visualize      # 生成架构图
./brain health         # 健康诊断
```

---

## 9. 故障排查

### 9.1 NeuralPulsar 未运行

**症状**: 事件日志无新记录超过 5 分钟

**检查**:
```bash
# 检查进程
ps aux | grep neural-pulsar

# 检查事件
sqlite3 07-memory/02-state/event-log.db "SELECT * FROM events ORDER BY timestamp DESC LIMIT 5;"
```

**解决**: 手动启动
```bash
python3 08-infrastructure/02-systems/pao/neural-pulsar-daemon.py
```

### 9.2 导入错误

**症状**: `ModuleNotFoundError`

**解决**: 确保在项目根目录运行，或设置 PYTHONPATH:
```bash
export PYTHONPATH="${PYTHONPATH}:/path/to/SharedBrain"
```

---

## 10. 快速索引

### 10.1 必读文件

| 文件 | 用途 |
|:---|:---|
| `SOUL.md` | 系统宪法 |
| `METAX.md` | 认知架构 |
| `.layermap.yaml` | 层级映射规则 |
| `command-standard.md` | 命令矩阵 |
| `operational-protocols.md` | 运行协议 |

### 10.2 核心代码

| 系统 | 路径 |
|:---|:---|
| NeuralPulsar | `08-infrastructure/02-systems/pao/neural-pulsar-daemon.py` |
| IntentPredictor | `08-infrastructure/02-systems/pao/intent-predictor.py` |
| InSituGovernor | `08-infrastructure/02-systems/governance/in_situ_governor.py` |
| EventLogManager | `08-infrastructure/02-systems/memory/event-log.py` |
| Matrix | `08-infrastructure/02-systems/matrix/matrix.py` |

---

_本文档由 @Prime 授权，用于 AI Agent 快速理解 SharedBrain 项目架构。_

**最后更新**: 2026-02-18