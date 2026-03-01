---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Prime'
Authority: 04-governance/INDEX.md
Created: '2026-02-28'
Layer: L4
---

# 复盘：目录架构清理 + 内存路径修复

## 一、工作范围

本次工作跨越多个会话，完成了三大方向：
1. **目录架构清理**：03→10 柱 + tests/lib/docs 全面重构
2. **测试体系整合**：age/tests/ 迁移至根 tests/，修复 sys.path 污染 bug
3. **内存路径修复**：清除 13 个文件中的旧路径引用

---

## 二、完成工作汇总

### 2.1 目录架构（目录即架构 · 命名即索引）

| 变更 | 描述 |
|------|------|
| `07-memory/06-qmd/` 永久删除 | root cause：QMDStore default path 指向此目录，会在启动时 mkdir —— 已将默认路径改为 `11-qmd` |
| `07-memory/06-feedback/` 规范化 | 原 `01-feedback` → `06-feedback`（前缀序号对齐） |
| `07-memory/07-memrl/` 规范化 | 原 `06-learnings`+`06-memrl` 合并 → `07-memrl` |
| `08-infrastructure` 子目录治理 | age/tests/ 移出，目录名统一 kebab-case |
| `09-output/05-archive/` 修复 | guard `ALLOWED_OUTPUT_ROOT` 原来错误登记为 `02-archive` |
| `task_plan.md` 归档 | root → `09-output/05-archive/task-plan-pillars-20260228.md` |

### 2.2 测试体系整合

| 变更 | 影响 |
|------|------|
| `age/tests/` 20 个文件 → `tests/` | 统一根测试目录 |
| 5 个重名文件加 `test_age_` 前缀 | 避免覆盖现有测试 |
| `test_neural_pulsar.py` sys.path 污染修复 | 消除 `event_bus` 模块遮蔽 bug（当 hive/ 在 sys.path 上时，`event_bus.py` 单文件模块遮蔽了 `event_bus→phase3` 符号链接包） |

### 2.3 守护约束系统

| 变更 | 描述 |
|------|------|
| `directory_guard.py` Gate 5 | 修复 `ALLOWED_OUTPUT_ROOT`、`UNDERSCORE_EXEMPT_PARENTS` |
| AGENTS.md 规范补充 | 新增目录命名规则 + 自动治理说明 |
| pre-commit hook 5 gates | ruff → file-size → governance → version-sync → directory-guard 全部通过 |

### 2.4 内存路径批量修复（本次会话）

13 个文件，3 类路径映射修复：

```
07-memory/01-feedback  → 07-memory/06-feedback
07-memory/06-learnings → 07-memory/07-memrl
07-memory/06-memrl     → 07-memory/07-memrl
```

受影响文件：
- `meta-reasoning/meta-reasoning.py`
- `mnemosyne/refinery.py`
- `evolution/evolution-engine.py`, `dreaming-mode.py`, `memrl_engine.py`
- `perception/argus/reporter.py`
- `07-memory/07-memrl/skillforge_distiller.py`
- `04-governance/03-standards/ils_core.py`
- `10-support/03-bridge/brain_memory_mixin.py`
- `10-support/03-bridge/commands/tasks.py`, `tasks_helpers.py`
- `10-support/01-scripts/path_self_heal.py`, `naming-governance.py`

---

## 三、根因分析

### 3.1 06-qmd 反复重建

**根因**：`QMDStore.__init__` 调用 `mkdir(parents=True, exist_ok=True)`，只删磁盘文件无法阻止。  
**修复**：同时更新代码中的 default path。此规律适用于所有有 `mkdir` 调用的默认路径。

### 3.2 event_bus 模块污染

**根因**：`test_neural_pulsar.py` 将 `hive/` 注入 `sys.path[0]`，`hive/event_bus.py` 单文件覆盖了包符号链接。  
**修复**：删除死代码路径注入。

### 3.3 目录编号失序

**根因**：多 Agent 并发写入时无中央注册机制，各自选编号导致冲突。  
**现状**：通过 `directory_guard.py` Gate 5 约束，pre-commit 阶段拦截。

---

## 四、质量指标

| 指标 | 结果 |
|------|------|
| directory_guard violations | 0（1 warning） |
| ruff errors | 0 |
| governance errors | 0 |
| test pass（关键批次） | 178/178 ✅ |
| stale memory path refs | 0（13 文件全部修复） |

---

## 五、遗留工作（登记至全局 Todo）

以下工作记录在 `HIVE_CORE.db` todos 表：

### Phase 2.5（基础收尾）
| ID | 任务 | 优先级 |
|----|------|--------|
| p25-A | `pyproject.toml` 可编辑安装，消除 338 处 `sys.path.insert` | P0 |
| p25-B | DB 去重（neural_bus.db × 2, system_state.db × 2, hive_memory.db symlink 验证） | P0 |
| p25-C | 修复 `brain_analysis_mixin.py` ask() 阻塞 `input()` | P0 |
| p25-D | EventBus 迁移：6 个调用者 → phase3/bus（保留 event_bus.py shim） | P1 |
| p25-E | 归档 genesis-cortex/ + hybrid-cortex/ | P1 |
| p25-F | Bridge Mixins 基础测试 | P1 |

### Phase 3（治理完整性）
| ID | 任务 | 优先级 |
|----|------|--------|
| p3-A | Governor 真实实现（替换 _StubHealthManager） | P0 |
| p3-B | 3PC 原子提交（死信队列 + 重试限制） | P1 |
| p3-C | synapse.py 拆分（1974 行 → 5 模块 + re-export shim） | P1 |

### Phase 4（Neural Pulsar）
| ID | 任务 | 前提 | 优先级 |
|----|------|------|--------|
| p4-A | neural-pulsar-daemon.py 实现（SOFT_MODE first） | p3-A | P0 |
| p4-B | Synapse-Matrix 接线（GeneMaster default synapse） | — | P1 |

### Phase 5-7（中长期）
参见 plan.md §四 Phase 5/6/7 完整列表。

---

## 六、架构守护建议

> **解决"Agent 乱写"的根本方案**：在编写时（而非事后治理）约束。

1. **Gate 5 directory_guard 已覆盖**：pre-commit 阶段检查目录规范
2. **待补充**：文件路径硬编码检测（可加入 Gate 5 — 扫描代码中 `07-memory/0[0-9]-` 引用，若目录不存在则阻断提交）
3. **待补充**：`DIRECTORY_MAP.md` — 规范化每个子目录的 canonical path 表，Agent 写代码时参考
4. **建议**：主要 Python 模块中的目录路径改为从配置文件读取，避免散落的字符串常量

---

*复盘生成时间: 2026-02-28 | 工作历时：多会话 | 状态：基础修复完成，Phase 2.5 待启动*
