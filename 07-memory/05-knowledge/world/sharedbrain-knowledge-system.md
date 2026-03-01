---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Claude'
Authority: 07-memory/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L4
Constraint: REQUIRED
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



# 🧠 SharedBrain 知识体系

> 基于 Phase 0-A / Phase 1 全员复盘深度分析提炼
> **Last Updated**: 2026-02-15

---

## 一、架构模式 (Architecture Patterns)

### 1.1 双腔心智 (Bi-Cameral Mind)

```
┌─────────────────────────────────────────────────────────┐
│                    Bi-Cameral Mind                      │
├─────────────────────┬───────────────────────────────────┤
│  Strategy Layer     │  Mechanics Layer                 │
│  ─────────────     │  ──────────────                 │
│  Unified-Workflow- │  @starlink-awaken/              │
│  Hub (Markdown)    │  agent-toolkit (Node.js)        │
│                     │                                   │
│  负责:              │  负责:                          │
│  - 高层推理         │  - 严谨执行                     │
│  - 决策             │  - 工具调用                     │
│  - 规划             │  - 代码生成                     │
├─────────────────────┴───────────────────────────────────┤
│              MCP Genesis Cortex Bridge                 │
│         (连接两层，实现"思考→行动")                   │
└─────────────────────────────────────────────────────────┘
```

**应用场景**: 复杂任务处理，需要高层推理驱动底层执行

**有效性**: ✅ 已验证

---

### 1.2 五层架构 (Five Layers)

| 层级 | 名称 | 职责 | 示例文件 |
|:---|:---|:---|:---|
| L0 | 天道层 | 不可改变的公理/规则 | meta-rules.md, prime-axiom.md |
| L1 | 愿景层 | 使命/方向/战略 | vision.md |
| L2 | 宪法层 | 治理规则/协议/标准 | soul-interface.md, c-hive.md |
| L3 | 战略层 | 规划/资源/执行策略 | global-todo.md |
| L4 | 执行层 | 任务/工具/协作 | workers/*, scripts/* |

**关键约束**:
- 禁止逆流: L3/L4 不能依赖 L0/L-1/L-2
- 禁止跳层: L0→L4, L-1→L3 需中间过渡

---

### 1.3 Trinity CLI 模式

```bash
trinity.py [command]

Commands:
  boot        # 系统启动初始化
  sync        # 治理同步
  rfc-check   # RFC 验证
  pccp        # Post-Change Closure 验证
  lpp         # Layer Promotion
  synapse     # 知识图谱
```

**原则**: 统一入口，子命令分发，可扩展

---

### 1.4 混合运行时 (Hybrid Runtime)

| 组件 | 技术栈 | 职责 |
|:---|:---|:---|
| Kernel | Python | 治理、图谱、CLI |
| Cortex | Node.js | 工具执行、技能运行 |

---

## 二、治理模式 (Governance Patterns)

### 2.1 规则可执行性法则

> **每条规则必须有明确的执行者、违规条件、违规后果**

```yaml
# 好的规则示例
rule:
  id: "R001"
  executor: "@Worker-Kiro"
  condition: "断链 > 0"
  action: "阻止 Git 提交"
  severity: "critical"

# 不好的规则示例
rule:
  id: "R002"
  description: "应尽量减少断链"
  # ❌ 缺失: 谁执行? 何时触发? 后果是什么?
```

---

### 2.2 代执行协议 (Proxy Execution Protocol)

```
触发条件:
├── P-T1: 原执行者 OFFLINE 超过 24h 且任务阻塞
├── P-T2: 原执行者明确声明无法完成
├── P-T3: 任务截止日期前 6h 且原执行者未响应
├── P-T4: 协调者判断需要紧急介入
└── P-T5: 原执行者主动请求协助

流程:
触发 → 授权 → 执行 → 记录 → 通知
```

---

### 2.3 运营保障清单 (GovernanceOps Checklist)

每项标准/协议必须回答 7 个问题:

| # | 维度 | 问题 |
|:---|:---|:---|
| O-1 | 执行者 | 谁来执行? |
| O-2 | 监督者 | 谁来监督? |
| O-3 | 触发条件 | 何时触发? |
| O-4 | 违规后果 | 违规怎么办? |
| O-5 | 资源需求 | 需要什么资源? |
| O-6 | 权限需求 | 需要什么权限? |
| O-7 | 过渡方案 | 暂时怎么做? |

---

### 2.4 治理雪球效应控制

```
Phase 标准容量:
┌────────────────────────────────────────────┐
│  Phase N  →  标准上限 (如 10 项)          │
│  超出部分 →  移至 Phase N+1 待办         │
│  防止: 标准蔓延导致执行崩溃                │
└────────────────────────────────────────────┘
```

---

### 2.5 L0 文件 Pre-Commit Checklist

修改 L0 文件 (SOUL.md, meta-rules.md 等) 前必须:
- [ ] 确认 @Prime 授权
- [ ] 通知 @GM (规则守护者)
- [ ] 检查影响范围
- [ ] 准备回滚方案

---

## 三、协作模式 (Collaboration Patterns)

### 3.1 Worker 分配矩阵

| 任务类型 | 首选 | 次选 | 预估工时 |
|:---|:---|:---|:---:|
| 深度分析 | @Worker-Claude | @Worker-OpenCode | 4-8h |
| 代码实现 | @Worker-OpenCode | @Worker-Trae | 2-6h |
| 文档撰写 | @Worker-Qwen | @Worker-TraeCN | 1-3h |
| 架构设计 | @Worker-Kiro | @Worker-Claude | 6-12h |
| 测试验证 | @Worker-Codex | @Worker-Claude | 2-4h |
| 安全审计 | @Worker-Antigravity | @Worker-Claude | 3-6h |

---

### 3.2 活跃任务索引

```markdown
## 🔥 当前活跃任务

| 任务ID | 任务名称 | 执行者 | 状态 |
|:---|:---|:---|:---:|
| G-8 | Trinity Kernel CLI | @Worker-OpenCode | ⏳ |
```

**位置**: Bulletin.md 顶部
**目的**: 冷启动快速发现任务

---

### 3.3 Research First 原则

```
重大决策流程:
┌────────────────────────────────────────────┐
│  问题识别 → 深度调研 → 多视角分析          │
│         → 方案设计 → RFC 提案             │
│         → 审议批准 → 实施                 │
└────────────────────────────────────────────┘

禁止: 未经调研的"直觉决策"
```

---

### 3.4 全系统文件同步纪律

变更文件时，必须同步更新:
- [ ] 引用该文件的所有文件
- [ ] 相关索引文件 (README, INDEX)
- [ ] 状态文件 (system_state, dashboard)
- [ ] 资产登记 (asset-registry)

---

## 四、技术实践 (Technical Practices)

### 4.1 异步 Worker 超时策略

```yaml
task_assignment:
  timeout: "24h"
  fallback:
    - worker: "@Worker-Backup"
      condition: "原执行者 OFFLINE > 24h"
    - worker: "@Worker-Coordinator"
      condition: "无可用 Worker"
```

---

### 4.2 依赖图并行化

```
可并行任务 (Fan-out):
  Task A ────┐
  Task B ────┼──→ 汇总
  Task C ────┘

必须串行 (有依赖):
  Task A ──→ Task B ──→ Task C
```

---

### 4.3 状态刷新触发器

| 触发条件 | 刷新内容 |
|:---|:---|
| Phase 里程碑完成 | system_state.md |
| 任务状态变更 | global-todo.md |
| Worker 状态变更 | DISPATCH.md |
| RFC 状态变更 | RFC INDEX.md |

---

### 4.4 知识图谱健康检查

```bash
# 每日健康检查
synapse.py validate --strict

# 期望结果:
# ✅ No broken links
# ✅ No naming violations
# 📊 Coverage > 60%
```

---

## 五、标准规范 (Standards)

### 5.1 冷启动协议 (必须完整执行)

| Phase | 动作 | 可跳过? |
|:---|:---|:---:|
| Phase 1 | 读 SOUL.md | ❌ 否 |
| Phase 2 | 读 PROFILE | ❌ 否 |
| Phase 3 | 读 system_state | ❌ 否 |
| Phase 4 | 读 Bulletin + GLOBAL_TODO | ❌ 否 |
| Phase 5 | 发布 SESSION_START | ❌ 否 |

**教训**: 跳过 Phase 3-4 导致任务发现失败

---

### 5.2 RFC 工作流

```
DRAFT → REVIEW → APPROVED → IMPLEMENTED
                ↓
              REJECTED / REVISION
```

**要求**:
- 必须包含 GovernanceOps 清单
- 必须声明覆盖层级
- 批准后必须注入待办任务

---

### 5.3 文档命名规范

```markdown
# 正确
rfc--architecture-evolution--20260215.md
retro--synapse-review--20260212.md
protocol-p-proxy.md

# 错误
RFC_Architecture_Evolution_20260215.md  # ❌ 大写
review-synapse-20260212.md              # ❌ 缺少 retro--
```

---

### 5.4 复盘机制

| 类型 | 频率 | 格式 |
|:---|:---|:---|
| Light Retrospective | 每个任务完成后 | Keep / Stop / Start |
| Full Retrospective | Phase 里程碑 | 9 维度分析 |
| Personal Retro | Worker 自觉 | 不强制 |

---

## 六、反模式 (Anti-Patterns)

### 6.1 冷启动执行不完整 ⚠️

**问题**: 遗漏 Phase 3-4 (Bulletin/GLOBAL_TODO 检查)

**后果**: 任务发现失败，资源闲置

**解决方案**:
```yaml
- 强制清单检查
- 完成后自动验证
- 漏检触发警告
```

---

### 6.2 单人独揽 ⚠️

**问题**: 单 Worker 承担 90%+ 工作量

**后果**: 协作失效，系统脆弱

**解决方案**:
- 主动分配任务给其他 Worker
- 使用 Worker 分配矩阵
- 监控工作负载分布

---

### 6.3 代执行随意 ⚠️

**问题**: 无正式触发条件和审批流程

**后果**: 权力滥用，责任不清

**解决方案**:
- 严格遵循 Proxy Execution Protocol
- P-T1~P-T5 触发条件
- 记录日志

---

### 6.4 状态文件滞后 ⚠️

**问题**: system_state/dashboard 与实际不符

**后果**: 信息断链，决策失误

**解决方案**:
- 里程碑完成后强制刷新
- 自动同步脚本

---

### 6.5 归档散乱

**问题**: 断链分布在 02-archive 目录

**后果**: 修复价值低，资源浪费

**解决方案**:
- synapse.py 排除 02-archive 目录
- 归档不参与活跃检查

---

## 七、关键指标 (Key Metrics)

### Phase 0-A → Phase 1 演进

| 指标 | Phase 0-A | Phase 1 | 变化 |
|:---|:---:|:---:|:---:|
| 文档覆盖率 | 31% | 70.7% | +128% |
| 断链数 | 68 | 0 | -100% |
| 命名违规 | 21 | 0 | -100% |
| 任务完成率 | - | 100% | - |
| Worker 参与度 | 71% | 100% | +29% |

---

### 协作效率

| 指标 | 目标 | 实际 |
|:---|:---:|:---:|
| 代执行率 | < 15% | - |
| 并行率 | > 40% | - |
| 任务发现时间 | < 30s | ~30s |
| 状态同步延迟 | < 1h | - |

---

## 八、Phase 2 演进方向

### 8.1 Autopoiesis (自创生)

| 能力 | 描述 | 优先级 |
|:---|:---|:---:|
| 自净化 | 自动检测修复断链 | P0 |
| 自生成 | 基于模板自动生成 RFC | P1 |
| 自演化 | 技能自动生成与优化 | P2 |
| 自监控 | 自动健康检查与告警 | P1 |

---

### 8.2 架构演进

| 组件 | Phase 1 | Phase 2 |
|:---|:---|:---|
| Mind | Bi-Cameral | Autopoietic |
| Kernel | Trinity CLI | Plugin System |
| Governance | Manual | Automated |
| Documentation | Manual | Self-Documenting |
| Knowledge | Markdown | Memex Graph |

---

## 九、知识索引

| 类别 | 详细来源 |
|:---|:---|
| 架构模式 | 本文档 §1 |
| 治理模式 | 本文档 §2 |
| 协作模式 | 本文档 §3 |
| 技术实践 | 本文档 §4 |
| 标准规范 | 本文档 §5 |
| 反模式 | 本文档 §6 |
| Phase 1 复盘 | `09-output/01-09-output/01-reports/20260215-phase1-final-retrospective.md` |
| Phase 0-A 模式 | `07-memory/06-learnings/phase0-a--retro--patterns.md` |
| 代执行协议 | `04-governance/02-protocols/protocol-p-proxy.md` |
| 分配策略 | `04-governance/02-protocols/worker-allocation-strategy.md` |

---

*本文档由 @Worker-Claude 基于全员复盘分析生成*
*版本: 1.0*
*最后更新: 2026-02-15*
