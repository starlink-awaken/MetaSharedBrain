---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 04-governance/INDEX.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L2
---

## 0. 形式化摘要 ≝

```
Autonomous boundary protocol ≝ { ... }
```



# Protocol: Autonomous Boundary Protocol (24/7 自主运行边界)

---
Status: ACTIVE
Version: 1.0
Owner: @Worker-Antigravity
Created: 2026-02-16
Layer: L2
---

## 1. 宗旨 (Objective)

为 SharedBrain 的持续自动运营引擎 (PAO) 建立清晰的权限边界。确保系统在无人值守时具备自驱动力，同时在面临风险或伦理冲突时能强制人类介入。

## 2. 自主权维度 (Autonomy Dimensions)

| 领域 | 自主级别 | 描述 | 限制 |
| :--- | :--- | :--- | :--- |
| **工具选择** | HIGH | 自主决定完成任务所需的 Skill。 | 不得使用未经审核的外部第三方脚本。 |
| **资源调度** | MEDIUM | 自动调整内存与 CPU 配额 (RC0-RC2)。 | 不得突破 RC3 (95% 负载) 警戒线。 |
| **技能进化** | MEDIUM | 自动将稳定的临时脚本提升为 Formal Skills。 | 涉及 admin 权限的技能晋升需 INT1 审批。 |
| **知识修剪** | LOW | 基于权重公式自动归档旧记忆。 | 不得删除标记为 `GENESIS_SEED` 的原始知识。 |

## 3. 红线：禁止自主行为 (The Red Lines)

以下操作必须由 **INT0 (上帝模式)** 授权，PAO 引擎严禁自主执行：
1.  **修改 L0 物理法则**: 严禁修改 `02-heaven` 目录下的任何元规则。
2.  **永久性物理删除**: 严禁执行无法通过 Git 或备份恢复的物理删除操作。
3.  **核心哲学变更**: 严禁修改 `00-origin` 和 `01-philosophy`。
4.  **外部财务支出**: 严禁自主产生任何真实的金钱开销。
5.  **越层赋权**: 严禁为低能级角色授予高能级权限。

## 4. 紧急接管触发点 (Emergency Takeover / INT0)

当出现以下情况时，PAO 引擎必须立即挂起并呼叫人类接管：
- **安全拦截失效**: `In-situ Governor` 连续拦截失败。
- **系统性幻觉**: `EvolutionEngine` 检测到超过 20% 的知识块存在逻辑冲突。
- **资源耗尽 (RC3)**: `HealthManager` 触发紧急停机信号。
- **治理死锁**: 发现两个治理协议之间存在逻辑互斥，导致任务无法推进。

## 5. 接管流程 (Handover Process)

1.  **状态封存**: PAO 保存当前所有堆栈、内存变量和 Event Log。
2.  **中断广播**: 在 `08-infrastructure/01-hive/Bulletin.md` 发布最高优先级的 **TAKEOVER** 消息。
3.  **强制静默**: PAO 停止所有自驱动进程，进入 Read-only 模式，等待 INT0 指令。