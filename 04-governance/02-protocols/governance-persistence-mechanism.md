---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 04-governance/03-standards/directory-governance-spec.md
Updated: '2026-02-16'
Created: 2026-02-16
Layer: L2
Constraint: REQUIRED
Type: GovernanceProtocol
---
## 0. 形式化摘要 ≝

```
Governance persistence mechanism ≝ { ... }
```



# 🛡️ In-situ Governance & Persistence Mechanism (IGPM)
> Meta-Mechanism Reference: 06-context/30-areas/rfc/active/rfc-discussion-to-protocol-mechanism-20260216.md

## 1. 目的 (Objective)

建立一套持久化的、不可绕过的运行时治理机制，确保 SharedBrain 的所有 Worker 在执行任务时强制遵循系统规范（命名、层级、元数据、L0 规则）。

## 2. 核心组件 (Core Components)

### 2.1 就地治理器 (In-situ Governor)
- **位置**: `08-infrastructure/02-systems/governance/in_situ_governor.py`
- **职责**: 在任何 `Action`（写文件、调工具、改配置）执行前进行物理拦截。
- **校验维度**:
    - **S1 (Axiom)**: 意图溯源校验。
    - **S2 (R/T/I)**: 资源、时间、中断优先级校验。
    - **S3 (Reversibility)**: 可逆性与风险评估。
    - **S4 (Layer)**: 物理层级与语义层级对齐校验。
    - **S5 (Hygiene)**: 命名规范与目录合规校验。

### 2.2 神经脉冲守护进程 (Neural Pulsar Daemon)
- **位置**: `08-infrastructure/02-systems/pao/neural_pulsar_daemon.py`
- **职责**: 24/7 驱动系统循环，强制执行定期审计与自愈任务。
- **频率**: 每 300 秒（5 分钟）一次心跳。

### 2.3 卫生审计引擎 (Hygiene Audit Engine)
- **位置**: `10-support/01-scripts/hygiene-check.py`
- **职责**: 全量扫描仓库，识别并标记不符合 `system-hygiene-standard.md` 的资产。

---

## 3. 强制执行流程 (Enforcement Workflow)

### 3.1 运行时拦截 (Runtime Interception)
所有基于 `ReActLoop` 的 Worker 必须通过以下逻辑：
```python
# In ReActLoop.execute_step
intent = capture_intent(action)
status = governor.pre_action_intercept(intent, actor_layer)
if status != ActionStatus.PERMITTED:
    raise GovernanceViolation(status)
```

### 3.2 提交前拦截 (Pre-commit Interception)
部署 Git Hooks (`10-support/01-scripts/hooks/`)：
- **Naming Hook**: 拦截非 kebab-case 的文件名。
- **Metadata Hook**: 拦截缺失或无效 Frontmatter 的 Markdown。
- **LayerMap Hook**: 拦截未在 `.layermap.yaml` 登记的资产。

### 3.3 异步自愈 (Async Self-Healing)
`NeuralPulsar` 在 P5 (Evolve) 阶段自动触发：
1. 运行 `hygiene-check.py`。
2. 发现违规项 → 自动生成修复建议。
3. 低风险违规（如命名大小写）→ 自动执行 `RENAME`。
4. 高风险违规（如跨层篡改）→ 触发 `INT1` 告警并记录至 `event_log.db`。

---

## 4. 规范持久化标准 (Persistence Standards)

### 4.1 命名与结构
- **强制 kebab-case**: `^[a-z0-9-]+(\.[a-z0-9]+)?$`。
- **禁止冗余索引**: 深度 > 2 的目录严禁出现 `README.md`, `INDEX.md`, `AGENTS.md`。

### 4.2 元数据 SSOT
- 任何资产的层级定义必须以该目录下的 `.layermap.yaml` 为准。
- `InSituGovernor` 缓存此映射表以实现 < 1ms 的校验延迟。

---

## 5. 违规处理 (Violation Handling)

| 级别 | 描述 | 处理动作 |
| :--- | :--- | :--- |
| **L1 (Minor)** | 命名不规范、元数据缺失 | 自动修复 + 记录日志 |
| **L2 (Major)** | 冗余索引、目录错位 | 拦截操作 + 修复建议 |
| **L3 (Critical)** | 跨层篡改、绕过治理器 | 物理熔断 + 触发 INT0 接管 |

---

_"规则不是枷锁，而是生命得以存续的物理定律。"_

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
