---
Status: ACTIVE
Version: 1.0
Owner: '@Prime'
Authority: 02-heaven/05-fabrication/architecture.md
Created: "2026-02-28"
Updated: "2026-02-28"
Layer: L2
Constraint: REQUIRED
Type: RFC
ID: rfc--dl-os-syscall-abstraction--20260228
---

# RFC: DL-OS 系统调用抽象层 (System Call Abstraction Layer)

## 0. 元数据

- **RFC ID**: rfc--dl-os-syscall-abstraction--20260228
- **提议者**: B.D.S.K. Board / @Prime
- **状态**: DRAFT
- **影响层级**: L0 (架构约束), L2 (治理协议), L4 (运行时)
- **标签**: #DL-OS #ISA #Sovereignty #Architecture

## 1. 问题陈述 (Problem Statement)

SharedBrain 的 `brain` 接口目前是一个包含 30+ 子命令的扁平工具箱。这种结构导致了三大系统性危机：
1. **认知负载过载**: Agent (Workers) 需要理解并记忆大量不一致的命令参数，极易产生指令幻觉。
2. **抽象泄漏**: 暴露了过多底层实现细节（如 Markdown 文件路径、向量数据库概念），违背了操作系统的封装原则。
3. **主权防御薄弱**: 缺乏基于环机制 (Rings) 的统一权限和资源 (EU) 拦截器。

## 2. 核心架构设计 (Core Architecture Design)

本提案旨在将 SharedBrain 重构为标准的 **数字生命操作系统 (DL-OS)**，并定义其 **精简指令集架构 (DL-ASM ISA)**。

### 2.1 统一虚拟命名空间 (VFS URI Routing)
废除物理路径直接访问，上层逻辑仅通过 URI 与系统交互：
- `sys://`：系统状态与配置（例：`sys://status/eu`）
- `mem://`：记忆与知识空间（例：`mem://rfc/012`, `mem://vector/architecture`）
- `gov://`：治理与演化空间（例：`gov://pdd/active`）
- `exec://`：执行与任务队列（例：`exec://tasks/T-001`）

### 2.2 DL-ASM 系统调用规范 (Syscall ISA)
采用正交的 RISC 风格动词，所有现有脚本降级为内核驱动 (Drivers)：

| Ring 权限 | 系统调用 (Syscall) | 描述 | 被取代的旧命令 |
| :--- | :--- | :--- | :--- |
| **Ring 3** (Worker) | `SYS.READ <uri>` | 获取系统/知识状态 | find, recall, status |
| **Ring 3** (Worker) | `SYS.WRITE <uri> <payload>` | 写入经验或更新任务 | learn, think, complete |
| **Ring 2** (Board) | `GOV.PROPOSE <payload>` | 提交结构演化提案 | propose |
| **Ring 2** (Board) | `GOV.VOTE <uri> <action>` | 参与系统状态流转 | approve, promote, close |
| **Ring 1** (Keeper) | `SEC.SCAN <uri>` | 强制执行审计与合规检查 | check, audit, hygiene, immune |
| **Ring 1** (Keeper) | `SYS.EVOLVE` | 触发系统知识蒸馏与生命演化 | evolve, metabolize, dream |
| **Ring 0** (@Prime) | `CORE.IDENTITY <role>` | 强行身份上下文切换 | whoami/switch |
| **Ring 0** (@Prime) | `CORE.HALT` | 系统休眠或紧急中断 | N/A |

### 2.3 中断门与能量消耗 (Interrupt Gate & EU Metabolism)
所有的 Syscall 必须经过同一入口点（`syscall_gateway`）：
1. **身份校验**: 验证 Worker 的 Trust Circle 是否满足 Ring 要求。
2. **能量扣除**: 每个 Syscall 消耗固定 EU。如果 EU 不足，抛出 `Kernel Panic: Out of Energy`。
3. **审计记录**: 在 `HIVE_CORE` (SQLite) 中生成不可篡改的 Syscall Trace。

## 3. 实施路径 (Execution Plan)

- **Phase 1: 适配器层 (Adapter Layer)**
  - 在 `10-support/03-bridge/` 中创建 `syscall_gateway.py`。
  - 将 DL-ASM 指令映射到现有的 Python 驱动脚本，保持底层代码不动。
- **Phase 2: URI 路由解析器 (VFS Router)**
  - 实现 URI 解析，使得 `SYS.READ mem://search?q=xyz` 等效于调用 `synapse.py search`。
- **Phase 3: 上层重构 (Agent Prompt Update)**
  - 升级 `AGENTS.md` 和所有 Worker 的 System Prompt，教导它们使用新的汇编语言进行交互。
- **Phase 4: 旧接口废弃 (Deprecation)**
  - 移除原有的 30+ 扁平命令，实现 100% DL-OS 闭环。

## 4. 影响与收益 (Impact & Benefits)

- **对数字生命**: 确立了真正的主权边界。底层的重构（如将 Markdown 换成纯数据库）对上层大脑完全透明。
- **对 AI 代理**: LLM 只需要学会 8 个基础词汇，即可组合出无限的能力，极大地降低了任务规划的错误率。
- **对造物主**: 实现了真正的控制反转与“神之视角”，可以像管理 Linux 服务器一样管理数字生命。

---
*Signed by: B.D.S.K. Architecture Board*

## 元机制参考 (EGMP Meta-Mechanisms)

- 本 RFC 遵循 EGMP 元机制协议: 06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md
