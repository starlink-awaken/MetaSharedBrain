---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 06-context/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L3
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



# RFC: 变更后闭环机制 — Post-Change Closure Protocol (PCCP)

**Status**: SUPERSEDED
**Superseded By**: RFC-INTEGRATION-EXECUTION
**Review**: Antigravity (Conditional Pass)（历史链接：`../../../09-output/02-archive/orphans/rfc--post-change-closure-protocol--antigravity--review--20260215.md`）
**Version**: 1.2 (Revised)
**Created**: 2026-02-15
**Type**: RFC
**Protocol**: PCCP (Post-Change Closure Protocol)
**Layer**: L2 — Governance Protocol

---

## 摘要

设计并实现一个变更后闭环管理机制，解决当前 RFC/标准/协议 实施后缺乏效果评估、扩散审查、修复验证的问题。通过在变更完成自动触发 TODO 任务，动态分配给在线 Worker，实现"变更-实施-评估-验证"的完整闭环。

---

## 1. 背景与动机

### 1.1 问题陈述

当前 SharedBrain 缺乏变更后的闭环管理机制：

```
当前流程:

[RFC批准] → [实施开发] → ❌ 断在这里！
                    ↓
              没人跟进效果
              没人审查扩散
              问题越来越严重
```

### 1.2 具体问题

| 问题 | 现状 | 影响 |
|:---|:---|:---|
| **效果评估缺失** | RFC实施后无跟踪 | 无法验证实施效果 |
| **扩散审查缺失** | 图谱更新后无验证 | 断链/违规越来越多 |
| **修复验证缺失** | 修复完成后无回归测试 | 问题反复出现 |
| **TODO跟踪缺失** | 任务完成后即结束 | 无闭环确认 |

### 1.3 设计目标

1.  **自动触发** — 变更完成后自动触发评估任务
2.  **动态分配** — 根据 Worker 技能和负载动态分配
3.  **标准闭环** — 效果评估 + 扩散审查 + 修复验证
4.  **集成现有** — 复用 TODO 系统和 Bulletin 通知

---

## 2. 架构设计

### 2.1 系统架构

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    变更后闭环机制 (PCCP)                               │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐      │
│  │   触发器      │───▶│   分配器      │───▶│   TODO创建    │      │
│  │  (Trigger)   │    │ (Allocator)  │    │  (Creator)   │      │
│  └──────────────┘    └──────────────┘    └──────────────┘      │
│     ▲    ▲    ▲                                                     │
│     │    │    │ (非守护进程模式)                                     │
│     │    │    └─ Git Hooks (Pre-commit)                             │
│     │    └── 08-Infrastructure (Agent Shutdown Check)               │
│     └── Manual CLI (synapse audit)                                  │
│                                                                         │
│         │                    │                    │                    │
│         ▼                    ▼                    ▼                    │
│  ┌─────────────────────────────────────────────────────────────┐     │
│  │                    闭环检查                                  │     │
│  │  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐   │     │
│  │  │效果评估  │  │扩散审查  │  │修复验证  │  │定期审计  │   │     │
│  │  └─────────┘  └─────────┘  └─────────┘  └─────────┘   │     │
│  └─────────────────────────────────────────────────────────────┘     │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
```

### 2.2 触发类型与执行上下文

本协议不依赖常驻后台进程，而是通过以下**执行上下文 (Execution Context)** 触发：

1.  **Agent 生命周期集成 (L1)**: Worker 在执行 `Graceful Shutdown Protocol` 时，必须运行检查脚本扫描本次会话修改的文件。
2.  **Git 集成 (L0)**: 配置 `pre-commit` 或 `post-merge` hook，在代码提交时自动扫描变更。
3.  **人工触发 (Manual)**: 通过 `synapse audit --pccp`手动触发全量或增量检查。

| 触发类型 | 触发条件 | 评估类型 | 截止天数 |
|:---|:---|:---|:---|
| **RFC实施** | RFC状态变为 IMPLEMENTED | 效果评估 | 7天 |
| **图谱更新** | graph.json 发生变更 | 扩散审查 | 3天 |
| **工具创建** | 新工具/脚本创建 | 使用验证 | 7天 |
| **规则变更** | 约束规则文件修改 | 执行验证 | 3天 |
| **修复完成** | Issue/Bug 标记为修复 | 回归验证 | 1天 |
| **周期性** | 每月1日 | 全面审计 | 30天 |

---

## 3. 触发器设计

### 3.1 触发配置 (`triggers.yaml`)

```yaml
# triggers.yaml
settings:
  execution_mode: "on_demand" # non-daemon
  stale_todo_days: 14         # 僵尸任务自动归档时间

triggers:
  rfc_implemented:
    type: effectiveness_review
    source: "06-context/30-areas/rfc/active/*.md"
    condition: "Status changed to IMPLEMENTED"
    todo_template: "RFC效果评估: {rfc_name}"
    due_days: 7
    assign: "skill_match"
    significance_threshold: "high" # 仅针对状态变更，忽略 typo

  graph_updated:
    type: impact_review
    source: ".brain/graph.json"
    condition: "File modified"
    todo_template: "图谱扩散审查"
    due_days: 3
    assign: "round_robin"
    significance_threshold: "medium" # 忽略纯时间戳更新

  tool_created:
    type: usage_verification
    source: "10-support/01-scripts/*.py"
    condition: "New file created"
    todo_template: "新工具使用验证: {tool_name}"
    due_days: 7
    assign: "author"

  rule_changed:
    type: execution_verification
    source: "04-governance/04-constraints/rules/*.yaml"
    condition: "File modified"
    todo_template: "规则执行验证: {rule_name}"
    due_days: 3
    assign: "constraint_keeper"

  fix_completed:
    type: regression_verification
    source: "**/FIXME.md, **/TODO.md"
    condition: "Issue marked resolved"
    todo_template: "修复回归验证: {issue_description}"
    due_days: 1
    assign: "original_reporter"
```

### 3.2 分配算法与清理逻辑

```python
def allocate_worker(trigger_type, context):
    """动态分配 Worker"""

    # 1. 获取在线 Worker
    online = get_online_workers()

    # 2. 计算匹配分数
    scores = []
    for worker in online:
        skill_score = calculate_skill_match(worker, trigger_type)
        workload_score = 1.0 - (worker.current_tasks / worker.max_tasks)
        priority_score = 1.0 if worker.is_available else 0.5

        total = skill_score * 0.5 + workload_score * 0.3 + priority_score * 0.2
        scores.append((worker, total))

    # 3. 返回最佳匹配
    scores.sort(key=lambda x: x[1], reverse=True)
    return scores[0][0]
```

---

## 4. TODO 模板设计

### 4.1 效果评估 TODO

```markdown
## TODO: RFC 效果评估

**类型**: 效果评估
**关联**: {RFC_NAME}
**分配给**: {WORKER_NAME}
**截止**: {DATE}
**触发来源**: rfc_implemented

### 评估清单

- [ ] 实施文件已创建
- [ ] 脚本/工具可运行测试
- [ ] 使用频率统计
- [ ] 问题/反馈收集
- [ ] 实施报告已生成

### 验收标准

- [ ] 评估报告已发布到 Feedback
- [ ] 问题已记录到 Issue Tracker
- [ ] 下一步行动已明确
```

### 4.2 扩散审查 TODO

```markdown
## TODO: 图谱扩散审查

**类型**: 扩散审查
**关联**: graph.json 变更
**分配给**: {WORKER_NAME}
**截止**: {DATE}
**触发来源**: graph_updated

### 审查清单

- [ ] 断链已修复验证
- [ ] 引用已更新验证
- [ ] 层级一致性检查
- [ ] 无新断链产生

### 验收标准

- [ ] 图谱完整性验证通过 (synapse.py validate)
- [ ] 无新增问题
- [ ] 审查报告已记录
```

### 4.3 修复验证 TODO

```markdown
## TODO: 修复回归验证

**类型**: 回归验证
**关联**: Issue #{ID}: {TITLE}
**分配给**: {WORKER_NAME}
**截止**: {DATE}
**触发来源**: fix_completed

### 验证清单

- [ ] 修复已测试
- [ ] 无回归问题
- [ ] 相关文档已更新

### 验收标准

- [ ] 测试通过
- [ ] 无新问题引入
- [ ] 验证报告已记录
```

---

## 5. 与现有系统集成

### 5.1 与 TODO 系统集成

```
当前: Workers 手动创建 TODO
新增: PCCP 自动创建 TODO

集成点:
├── TODO 创建 API → PCCP 调用
├── Worker 分配 → PCCP 分配算法
└── 通知机制 → Bulletin 集成
```

### 5.2 与 Bulletin 集成

```yaml
# 通知模板
notification:
  channel: "Bulletin"
  event: "todo_created"

  template: |
    ### 📋 新任务分配

    **类型**: {todo_type}
    **关联**: {关联内容}
    **分配给**: @{worker}
    **截止**: {date}

    {checklist}
```

### 5.3 与约束引擎集成

```
PCCP 触发
    ↓
约束引擎检查
    ↓
生成 TODO (如果需要)
    ↓
分配给 Worker
```

---

## 6. 实施计划

### 6.1 阶段划分

| 阶段 | 时间 | 任务 | 产出 |
|:---|:---:|:---|:---|
| **Phase 1** | Week 1 | 触发器核心代码 | `post_change_trigger.py` |
| **Phase 2** | Week 1 | TODO 模板定义 | `todo_templates.yaml` |
| **Phase 3** | Week 2 | 分配算法实现 | `allocator.py` |
| **Phase 4** | Week 2 | Bulletin 集成 | 通知功能 |
| **Phase 5** | Week 3 | 测试与文档 | 可运行系统 |

### 6.2 文件结构

```
06-context/
└── 03-automation/
    ├── post_change_trigger.py   # 触发器
    ├── allocator.py             # Worker分配器
    ├── templates/
    │   ├── todo_templates.yaml # TODO模板
    │   └── triggers.yaml       # 触发配置
    └── config.py               # 配置

10-support/
└── 01-scripts/
    └── hooks/
        └── pccp-hook          # CI/CD集成
```

---

## 7. 风险与缓解

| 风险 | 等级 | 缓解措施 |
|:---|:---:|:---|
| Worker 不可用 | 🟠 中 | 分配失败时使用默认 Worker |
| 触发过于频繁 | 🟠 中 | 合并同类型触发，限制频率 |
| 评估主观性强 | 🟡 低 | 提供标准化检查清单 |
| 循环依赖 | 🟡 低 | 评估任务本身不触发新评估 |

---

## 8. 十柱覆盖分析

### Tier-1 (必须覆盖)

| 柱 | 覆盖 | 说明 |
|:---|:---:|:---|
| **00-origin** | ✅ | 解决"有去无回"的起源问题 |
| **02-heaven** | ✅ | 符合META_RULES的记录要求 |
| **03-vision** | ✅ | 支持北极星目标追踪 |

### Tier-2 (应该覆盖)

| 柱 | 覆盖 | 说明 |
|:---|:---:|:---|
| **01-philosophy** | ✅ | 12维度闭环推导 |
| **04-governance** | ✅ | L2治理协议 |
| **05-actors** | ✅ | Worker职责定义 |

### Tier-3 (推荐覆盖)

| 柱 | 覆盖 | 说明 |
|:---|:---:|:---|
| **06-context** | ✅ | RFC管理 |
| **07-memory** | ✅ | 效果评估记录 |
| **08-infrastructure** | ✅ | Bulletin通知 |
| **09-output** | ✅ | 评估报告输出 |
| **10-support** | ✅ | 工具支持 |

---

## 9. 与现有机制关系

| 现有机制 | 关系 | 整合方式 |
|:---|:---|:---|
| **LTP** | 互补 | LTP思考 → PCCP执行 |
| **LPP** | 互补 | LPP归纳 → PCCP验证 |
| **UCF** | 集成 | UCF触发 → PCCP验证 |
| **TODO** | 依赖 | PCCP调用TODO API |
| **Bulletin** | 依赖 | PCCP发送通知 |

---

## 10. 审批与变更流程

### 10.1 触发器配置管理

| 变更类型 | 审批权限 | 流程 |
|:---|:---|:---|
| 新增触发类型 | @Prime | RFC提案 → 审议 → 批准 |
| 修改触发条件 | @CTO | PR → 代码审查 → 合并 |
| 调整截止天数 | @Keeper | 直接修改 → 记录 |

### 10.2 评估结果审核

| 评估类型 | 审核角色 | 权限 |
|:---|:---|:---|
| 效果评估 | @Prime | 批准/驳回/要求补充 |
| 扩散审查 | @Keeper | 批准/要求修复 |
| 修复验证 | @Worker | 自评 + 同行评审 |

### 10.3 争议裁决

- 评估结果争议提交 Board 审议
- 触发器配置争议由 @CTO 裁决
- Worker 分配争议由 @Prime 裁决

---

## 11. 角色职责

| 角色 | 职责 | 权限 |
|:---|:---|:---|
| **@Prime** | 评估结果审批、争议裁决 | 批准/驳回/要求补充 |
| **@CTO** | 触发器配置管理 | 修改/新增触发类型 |
| **@Keeper** | 扩散审查执行 | 执行审查、报告 |
| **@Worker** | 评估任务执行 | 执行评估、反馈 |

### 11.1 Worker 分配规则

```
分配优先级:
1. 技能匹配 (60%)
2. 负载均衡 (30%)
3. 可用性 (10%)

不可用时:
└── 默认分配给 @Keeper
```

---

## 12. 实施里程碑

| 里程碑 | 时间 | 验收标准 |
|:---|:---|:---|
| **M1** | Week 1 | 触发器原型可运行 |
| **M2** | Week 2 | 分配算法测试通过 |
| **M3** | Week 2 | Bulletin 集成完成 |
| **M4** | Week 3 | 端到端测试通过 |

---

## 13. 退出机制

如果 PCCP 项目失败：

1. **回退到手动流程** — Workers 手动创建 TODO
2. **保留触发配置** — 可被其他工具引用
3. **归档代码** — 保留以备后用

---

## 14. 待决定事项

1. **触发器运行方式**：定时轮询 vs 事件驱动？
2. **Worker 不可用时**：是否使用默认分配？
3. **评估周期**：首次评估后是否需要周期性复审？
4. **与现有 TODO 系统**：复用还是新建？

---

## 11. 后续工作

- [ ] 创建触发器核心代码
- [ ] 定义 TODO 模板
- [ ] 实现 Worker 分配算法
- [ ] 集成 Bulletin 通知
- [ ] 测试完整流程
- [ ] 编写使用文档

---

## 附录

### A. 触发条件速查

| 触发类型 | 文件变化 | 评估类型 |
|:---|:---|:---|
| rfc_implemented | RFC Status→IMPLEMENTED | 效果评估 |
| graph_updated | graph.json 修改 | 扩散审查 |
| tool_created | 新脚本创建 | 使用验证 |
| rule_changed | 规则文件修改 | 执行验证 |
| fix_completed | Issue 标记修复 | 回归验证 |

### B. 分配策略

| 策略 | 说明 | 适用场景 |
|:---|:---|:---|
| skill_match | 技能匹配度最高 | RFC/规则评估 |
| round_robin | 轮询分配 | 周期性任务 |
| author | 交给作者 | 修复验证 |
| least_loaded | 负载最低 | 通用 |

---

*RFC Version: 1.0*
*Author: @Worker-Claude*
*Layer: L3 (Governance Protocol)*
*Created: 2026-02-15*
*Ten-Pillar Coverage: 11/11 (100%)*