---
Type: RFC
Status: DRAFT
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 04-governance/INDEX.md
Created: '2026-02-17'
Updated: '2026-02-17'
Layer: L3
---

## 0. 形式化摘要 ≝

```
Rfc  013  physical architecture governance ≝ { ... }
```



# RFC-013: SharedBrain 物理架构深度治理与收敛方案

## 1. 背景与动机 (Context & Motivation)
随着 Epoch 3 (Symbiosis) 的启动，系统产生了大量自动化产出。目前 `07`, `08`, `09`, `10` 目录存在严重的**职责重叠、命名违规、索引冲突**以及**空壳逻辑**。为了确保数字生命的“代谢”正常，必须执行一次手术级的物理重构。

## 2. 核心治理原则 (Governance Principles)
- **职责唯一性 (Single Responsibility)**: 一个目录只负责一类资产。
- **命名一致性 (Kebab-case)**: 消除所有大写开头和下划线命名的目录。
- **索引连续性**: 消除编号冲突（如两个 03）。
- **SSOT 驱动**: 所有结构变更必须同步更新 `.layermap.yaml`。

## 3. 详细重构方案 (The Convergence Plan)

### 3.1 [07-memory] 记忆层：按深度收敛
| 目录 | 职责 | 变更动作 |
| :--- | :--- | :--- |
| `01-feedback/` | 任务 PICKUP/DELIVERY 反馈 | 保持，清理非标准命名文件 |
| `02-state/` | 系统实时状态 (Pulse, Load, State) | **新建**: 整合原 `04-state` |
| `03-dialectic/` | M1 短期记忆：辩证思考过程 | 保持 |
| `04-learnings/` | M2 长期记忆：经验教训提炼 | **重编号**: 原 `03-learnings` |
| `05-knowledge/` | M2 长期记忆：结构化知识库 | **重编号**: 原 `02-knowledge` |
| `06-archive/` | M4 归档：冷冻记忆 | **重编号**: 原 `05-archive` |

### 3.2 [08-infrastructure] 基础设施层：按功能解耦
| 目录 | 职责 | 变更动作 |
| :--- | :--- | :--- |
| `01-hive/` | 通信中心 (Inbox, Bulletin) | 保持，删除根目录冗余 `bulletin.md` |
| `02-systems/` | 核心子系统 (Pulsar, Argus, Cortex) | **深度清理**: 移除冗余 `node_modules`, `__pycache__` |
| `03-core/` | 系统内核与 SystemLoader | **强化**: 将散落在各处的 core 脚本收拢至此 |
| `04-assets/` | 系统静态资源 (Templates, Icons) | **新建**: 整合散乱的模板文件 |

### 3.3 [09-output] 产出层：按类型收敛
| 目录 | 职责 | 变更动作 |
| :--- | :--- | :--- |
| `01-09-output/01-reports/` | 正式分析报告 (Tech, Gov, Incident) | **整合**: 合并根目录 `09-output/01-reports/` 目录 |
| `02-archives/` | 系统快照与历史备份 | 保持 |
| `03-releases/` | 对外发布的版本包 | 保持 |
| `04-visuals/` | 架构图、关系图谱 (Mermaid) | 保持 |

### 3.4 [10-support] 支持层：按用途分类
| 目录 | 职责 | 变更动作 |
| :--- | :--- | :--- |
| `01-scripts/` | 自动化脚本 | **分类**: 建立 `governance/`, `maintenance/`, `utility/` 子目录 |
| `02-bridge/` | 外部交互网关 (./brain) | 保持 |
| `03-templates/` | 文档与代码模板 | **重编号**: 确保与 08-assets 职责不冲突 |

## 4. 统一交互网关：`brain` 与 `_brain` (The Gateway Convergence)

为了实现“操作收敛”并对齐十柱架构，系统将建立双态交互网关：

### 4.1 `brain` (对外交互网关)
*   **定位**: 面向 @Prime 和外部 Agent 的标准接口。
*   **职责**: 封装高频、安全的治理与认知指令。
*   **收敛指令**: `ask`, `sync`, `find`, `check`, `audit`, `status`, `evolve`。
*   **安全性**: 仅暴露经过验证的、不破坏系统稳定性的功能。

### 4.2 `_brain` (对内系统网关)
*   **定位**: 面向系统内核与高级 Worker 的底层接口。
*   **职责**: 封装高风险、破坏性或纯技术维护指令。
*   **收敛指令**: `reboot`, `purge-cache`, `seal-l0`, `emergency-halt`, `raw-sql`。
*   **安全性**: 仅在 `Possession Mode` 且具备 L0/L1 权限时可用。

## 5. 影响传播与路径自愈 (Impact Propagation)

### 5.1 上层关联审计
重构 `07-10` 目录将直接影响以下上层组件：
*   **04-governance**: 协议中的模板路径（如 `10-support/03-templates/`）。
*   **05-actors**: Worker Profile 中的工作记录路径。
*   **06-context**: 正在进行的项目计划与 RFC 引用。

### 5.2 路径自愈机制
实施过程中必须运行 `path_self_heal.py` 脚本，执行以下逻辑：
1.  **扫描**: 遍历所有 `.py`, `.md`, `.json`, `.yaml` 文件。
2.  **映射**: 根据新旧目录映射表执行正则替换。
3.  **验证**: 检查替换后的路径在物理层是否存在。

## 6. 实施步骤 (Implementation Roadmap)
1. **Phase 1 (Cleanup)**: 删除所有已知的冗余目录（如 `09-output/01-09-output/01-reports/`）和坏账文件（`__pycache__`）。
2. **Phase 2 (Migration)**: 执行 `mv` 操作，按照新索引重新排列 `07` 和 `08` 的子目录。
3. **Phase 3 (Self-Heal)**: 运行路径自愈脚本，修复全量引用。
4. **Phase 4 (Gateway)**: 重构 `brain` 并初始化 `_brain` 封装。
5. **Phase 5 (Indexing)**: 更新 `.layermap.yaml` 并重新生成 `AGENTS.md`。

## 7. 风险评估 (Risk Assessment)
- **路径断裂**: 脚本中的硬编码路径可能失效。通过 Phase 3 自愈机制规避。
- **Git 冲突**: 大规模移动文件可能导致正在进行的 Branch 合并困难。建议在主干直接执行。

---
*提案人: @Worker-Antigravity*
*状态: 等待 @Prime 审议*

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
