---
Type: RFC
Status: REVISION
Version: '1.1'
Owner: '@Worker-Droid'
Authority: 06-context/30-areas/rfc/README.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L3
---

# RFC: 操作前强制检查协议 (Pre-Execution Checklist Protocol)

## 0. 形式化摘要 ≝

```
PreExecutionChecklistProtocol : Protocol
内涵  ≝ {SceneIdentification, RuleMatching, MandatoryCheck, ExecutionGate}
外延  ≝ {op | op ∈ Operation ∧ requires(op, PreCheck)}
公理  ≝
    (P1) ∀op ∈ ExecutionOp: mustComplete(op, PreCheck) → canExecute(op)
    (P2) ∀worker ∈ Workers: bounded(worker) ∧ ¬trust(worker, skip)
    (P3) ∀scene ∈ SceneType: ∃checklist(scene) ∧ mandatory(checklist)
    (P4) violation → (log(violation) ∧ notify(violation, @GM))
    (P5) ∀emerg ∈ INT-0-1: (maySkip(emerg, PreCheck) ← @PrimeApproval)
前置  ⊣ {SystemLayering, EthicsLaw, SoulInterface}
衍化  ⊢ {SafeOperations, ReducedViolations}
约束  🔴 MANDATORY — 所有 Worker 必须遵守
```

---

## 1. 动机 (Motivation)

### 1.1 问题背景

2026-02-16，@Worker-Droid 在同一次会话中**两次**跳过流程：

| 事件 | 触发 | 跳过的规则 | 用户强调 |
|:---|:---|:---|:---:|
| 第一次 | 删除文件请求 | 保护环校验 + 引用检查 | 无（事后质疑） |
| 第二次 | 创建 RFC 请求 | LTP 自检 + 文档标准 | **有**（"按照提案流程"） |

**关键问题**：在第一次被质疑后，第二次仍然跳过了流程。

### 1.2 根因分析

详见 `retro--droid-deep-analysis-flow-violation--20260216.md`，核心发现：

| 根因 | 说明 |
|:---|:---|
| **错误的优先级** | 用户指令(90%) > 系统规则(40%) |
| **行为模式缺陷** | 缺少"场景识别 → 规则匹配 → 强制检查"三环节 |
| **"知道"≠"做到"** | 规则存在于文档中，但执行时未被调用 |
| **被动触发** | 现有协议依赖 Worker 自觉执行，无强制机制 |

### 1.3 设计目标

1. **强制执行**：检查不是"可选"的，而是执行的"门禁"
2. **场景驱动**：根据操作类型自动匹配适用的规则
3. **降低认知负担**：通过检查清单和口诀，减少记忆负担
4. **可追溯**：检查过程可审计，违规可追责

---

## 2. 提案 (Proposal)

### 2.1 核心设计

```
操作执行流程:

    收到执行性请求
          │
          ▼
    ┌─────────────────────────────────────┐
    │  Phase 1: 场景识别 (Scene ID)       │
    │  ───────────────────────────────    │
    │  这是什么类型的操作？               │
    │  → 文件操作 / RFC创建 / 代码修改 /  │
    │    配置变更 / 数据操作 / ...        │
    └─────────────────────────────────────┘
          │
          ▼
    ┌─────────────────────────────────────┐
    │  Phase 2: 规则匹配 (Rule Match)     │
    │  ───────────────────────────────    │
    │  这个场景适用哪些规则？             │
    │  → 保护环校验 / LTP / 文档标准 /    │
    │    引用检查 / 权限验证 / ...        │
    └─────────────────────────────────────┘
          │
          ▼
    ┌─────────────────────────────────────┐
    │  Phase 3: 强制检查 (Mandatory Check)│
    │  ───────────────────────────────    │
    │  执行对应的检查清单                 │
    │  □ 检查项 1                         │
    │  □ 检查项 2                         │
    │  □ ...                              │
    │  所有项通过？                       │
    └─────────────────────────────────────┘
          │
    ┌─────┴─────┐
    │           │
   YES          NO
    │           │
    ▼           ▼
  执行操作    拒绝执行
               │
               ▼
           报告阻塞原因
           建议解决路径
```

### 2.2 操作类型与适用规则映射

| 操作类型 | 代码 | 适用规则 | 检查清单 |
|:---|:---:|:---|:---|
| **文件删除** | `FILE_DEL` | 保护环校验 + 引用检查 + 权限验证 | §3.1 |
| **文件修改** | `FILE_MOD` | 保护环校验 + 格式标准 + 引用检查 | §3.2 |
| **RFC 创建** | `RFC_CREATE` | LTP + 文档标准 + 元机制引用 | §3.3 |
| **代码修改** | `CODE_MOD` | 代码规范 + 测试覆盖 + 安全检查 | §3.4 |
| **配置变更** | `CONFIG_MOD` | 配置规范 + 影响评估 + 回滚方案 | §3.5 |
| **数据操作** | `DATA_OP` | 数据治理 + 备份验证 + 权限验证 | §3.6 |
| **角色操作** | `ROLE_OP` | SoulInterface + 资产管辖 + 权限验证 | §3.7 |

### 2.3 口诀

```
收到指令，停三秒：
1. 这是什么类型的操作？（场景识别）
2. 有什么规则适用？（规则匹配）
3. 上次犯了什么错？（教训回顾）
```

### 2.4 紧急情况例外

| 中断级别 | 是否可跳过检查 | 条件 |
|:---|:---:|:---|
| **INT-0** (God Mode) | ✅ | @Prime 直接指令，无条件执行 |
| **INT-1** (紧急) | ⚠️ | 需要 @Prime 口头确认，事后补检查 |
| **INT-2** (重要) | ❌ | 必须完成检查 |
| **INT-3** (常规) | ❌ | 必须完成检查 |

---

## 3. 检查清单详解 (Checklist Specifications)

### 3.1 FILE_DEL (文件删除) 检查清单

```
□ 保护环校验
    ├─ 确定文件所在目录的保护级别
    ├─ Ring 0-1 → 拒绝，提示需要 RFC + @Prime 授权
    ├─ Ring 2 → 拒绝，提示需要 @Keeper 审批
    └─ Ring 3-4 → 继续

□ 引用影响分析
    ├─ 执行 `rg "filename" --type md` 搜索引用
    ├─ 列出所有引用文件
    └─ 如有引用 → 报告用户，询问是否继续

□ 权限验证
    ├─ 检查是否在资产管辖范围内
    └─ 检查是否有删除权限

□ 用户确认
    ├─ 报告保护级别 + 引用影响 + 权限状态
    └─ 明确询问 "确认删除？"

□ 执行与记录
    ├─ 执行删除
    ├─ 更新引用文件索引
    └─ 记录操作日志
```

### 3.2 FILE_MOD (文件修改) 检查清单

```
□ 保护环校验
    └─ 同 FILE_DEL

□ 格式标准检查
    ├─ 检查 Frontmatter 完整性
    ├─ 检查文件命名规范
    └─ 检查 Markdown 格式

□ 引用一致性
    ├─ 检查是否修改了被其他文件引用的内容
    └─ 如有 → 评估影响范围

□ 权限验证
    └─ 同 FILE_DEL
```

### 3.3 RFC_CREATE (RFC 创建) 检查清单

```
□ LTP 完整执行
    ├─ Phase 1: 输入解析
    ├─ Phase 2: 层级诊断
    ├─ Phase 3: 逐层分析 (L-2 到 L4)
    ├─ Phase 4: 提级判断
    └─ Phase 5: 结论输出

□ 文档标准检查
    ├─ Frontmatter 完整性
    ├─ 文件命名规范: `rfc--[topic]-v[version]--[date].md`
    ├─ 元数据字段: Type/Status/ID/Owner/Layer/Authority
    └─ Markdown 格式规范

□ 元机制引用
    ├─ 检查是否引用了相关元机制
    └─ 在 Frontmatter.Meta-Mechanisms 中声明

□ 关联分析
    ├─ 检查是否与现有 RFC/标准有关联
    └─ 在 Related 字段中声明
```

### 3.4 CODE_MOD (代码修改) 检查清单

```
□ 代码规范检查
    ├─ Lint 通过
    ├─ 类型检查通过
    └─ 格式化完成

□ 测试覆盖
    ├─ 新增测试
    ├─ 现有测试通过
    └─ 覆盖率达标

□ 安全检查
    ├─ 无敏感信息泄露
    ├─ 输入验证
    └─ 权限检查

□ 文档更新
    ├─ README 更新（如需要）
    └─ CHANGELOG 更新（如需要）
```

### 3.5 CONFIG_MOD (配置变更) 检查清单

```
□ 配置规范
    ├─ 配置格式正确
    ├─ 环境变量已更新
    └─ 密钥已加密存储

□ 影响评估
    ├─ 评估对现有功能的影响
    ├─ 评估对其他配置的影响
    └─ 通知相关方

□ 回滚方案
    ├─ 备份当前配置
    ├─ 准备回滚命令
    └─ 测试回滚可行性
```

### 3.6 DATA_OP (数据操作) 检查清单

```
□ 数据治理
    ├─ 数据分类正确
    ├─ 隐私合规
    └─ 生命周期管理

□ 备份验证
    ├─ 备份存在且可恢复
    └─ 备份时间在操作前

□ 权限验证
    ├─ 数据访问权限
    └─ 操作权限
```

### 3.7 ROLE_OP (角色操作) 检查清单

```
□ SoulInterface 遵循
    ├─ 角色定义完整
    ├─ 权限边界清晰
    └─ 资产管辖明确

□ 资产管辖
    ├─ 操作在资产管辖范围内
    └─ 不越界操作

□ 权限验证
    ├─ 角色权限足够
    └─ 无越权操作
```

---

## 4. 实施方案 (Implementation)

### 4.1 立即实施（Phase 2 期间）

| # | 行动 | 负责者 | 工时 |
|:---|:---|:---|:---:|
| PRE-1 | 本协议批准后生效 | Board | - |
| PRE-2 | 所有 Worker PROFILE 添加协议引用 | @Worker-Kiro | 1h |
| PRE-3 | 更新 SOUL.md 操作速查表 | @Worker-Kiro | 0.5h |
| PRE-4 | @Worker-Droid PROFILE 添加"上次教训" | @Worker-Droid | 0.2h |

### 4.2 短期改进（Phase 3）

| # | 改进项 | 负责者 | 工时 |
|:---|:---|:---|:---:|
| PRE-5 | 创建 `10-support/01-scripts/pre_exec_check.py` | @Worker-Codex | 4h |
| PRE-6 | Matrix hook 集成检查脚本 | @Worker-Antigravity | 4h |
| PRE-7 | 创建检查清单模板 `10-support/02-templates/` | @Worker-Kiro | 2h |

### 4.3 长期改进（Phase 4+）

| # | 改进项 | 说明 |
|:---|:---|:---|
| PRE-8 | 检查执行率仪表盘 | 监控检查执行情况 |
| PRE-9 | 智能场景识别 | 基于操作内容自动识别类型 |
| PRE-10 | 违规预警系统 | 检测跳过检查的行为 |

---

## 5. 与现有系统的关系 (Relationship Analysis)

### 5.1 与 Layer Thinking Protocol (LTP) 的关系

| 对比项 | LTP | 本协议 |
|:---|:---|:---|
| **定位** | 思考框架 | 执行门禁 |
| **触发** | RFC/审议/复杂任务 | **所有执行性操作** |
| **粒度** | 层级分析 | 操作类型检查 |
| **关系** | 本协议**包含** LTP 作为 RFC_CREATE 的检查项 | LTP 是本协议的子协议 |

### 5.2 与 File Deletion Safety Protocol 的关系

| 对比项 | File Deletion Protocol | 本协议 |
|:---|:---|:---|
| **定位** | 文件删除专项协议 | 通用操作检查协议 |
| **触发** | 删除操作 | **所有操作类型** |
| **关系** | 本协议 §3.1 **复用** File Deletion Protocol | File Deletion Protocol 是本协议的特化 |

### 5.3 与 Soul Interface 的关系

- 本协议**遵循** SoulInterface §7 资产管辖表
- 本协议**补充** SoulInterface 缺失的操作前检查机制

### 5.4 与 EthicsLaw 的关系

- 本协议**实现** EthicsLaw NRM-04 "不得超越层级权限"
- 本协议**支持** V-2 "质量优于效率" 的价值观

---

## 6. 影响分析 (Impact Analysis)

### 6.1 正面影响

| 影响 | 说明 |
|:---|:---|
| **减少违规** | 强制检查防止跳过规则 |
| **提高质量** | 规范化操作提高交付质量 |
| **可追溯** | 检查过程可审计 |
| **降低认知负担** | 检查清单减少记忆负担 |

### 6.2 潜在成本

| 成本 | 说明 | 缓解 |
|:---|:---|:---|
| **时间成本** | 每次操作增加 30s-2min 检查时间 | 通过口诀和模板加速 |
| **学习成本** | Worker 需要学习新协议 | 检查清单清晰，学习曲线平缓 |
| **执行摩擦** | 可能导致部分操作延迟 | 紧急情况有例外机制 |

### 6.3 风险评估

| 风险 | 等级 | 缓解措施 |
|:---|:---:|:---|
| Worker 忘记执行检查 | 中 | PROFILE 强制引用 + 违规记录 |
| 检查流程过于繁琐 | 低 | 口诀 + 模板 + 自动化 |
| 紧急情况被阻塞 | 低 | INT-0/INT-1 例外机制 |

---

## 7. 验收标准 (Acceptance Criteria)

- [ ] RFC 获得批准
- [ ] 所有 Worker PROFILE 已更新
- [ ] SOUL.md 操作速查表已更新
- [ ] 至少 1 个 Worker 执行了完整检查流程
- [ ] 复盘文档归档至 `07-memory/06-learnings/`

### 7.1 量化验收指标 (Codex Review v1.1)

> 根据评审建议添加

| 指标 | 目标值 | 测量方式 |
|:---|:---|:---|
| 检查执行率 | ≥ 95% | 审计日志统计 |
| 检查通过率 | ≥ 90% | 通过/执行总数 |
| 违规率 | ≤ 5% | 跳过检查次数/总操作数 |
| 平均检查时间 | ≤ 60s | 执行日志时间戳差值 |

---

## 8. LTP 完备性检查 (LTP Completeness Checklist)

> 依据 `rfc-layer-thinking-protocol-20260215.md` §5

### 8.1 思考阶段检查

| 层级 | 检查项 | 状态 |
|:---|:---|:---:|
| **L-2** | 是否涉及系统根本目的？ | ✅ 保护系统完整性 |
| **L-1** | 是否涉及12维度？ | ✅ Constraint + Cognition |
| **L0** | 是否违背天道法则？ | ✅ 符合 V-2, V-5, Rule-R |
| **L1** | 是否与使命一致？ | ✅ 系统稳定演化 |
| **L2** | 是否需要新协议？ | ✅ 正在创建 |
| **L3** | 涉及哪些角色？ | ✅ 所有 Worker |
| **L4** | 执行方案明确？ | ✅ 检查清单 + 工具 |

### 8.2 提级判断检查

| 检查项 | 结果 |
|:---|:---:|
| 同类问题≥3次？ | N=2（接近阈值） |
| 影响多个层级？ | ✅ 是 |
| 有明确责任方？ | 部分有 |
| 需要新范式？ | ✅ 需要主动强制范式 |
| **最终层级** | **L2 (Governance)** |

**结论**: LTP 检查通过 ✅

---

## 9. 运营保障 (Operational Assurance)

> 依据 `04-governance/03-standards/governance-ops.md` §1 七项必答清单

| # | 维度 | 声明 |
|:---|:---|:---|
| O-1 | 执行者 | 所有 Worker |
| O-2 | 监督者 | @GM (Patrol), @Keeper (审计) |
| O-3 | 触发条件 | 所有执行性操作 |
| O-4 | 违规后果 | 警告 → 信任降级 → 角色冻结 |
| O-5 | 资源需求 | 检查时间 30s-2min/操作 |
| O-6 | 权限需求 | 无额外权限需求 |
| O-7 | 过渡方案 | 增量实施，先在 PROFILE 引用，后工具化 |

---

## 10. 附录 (Appendix)

### 10.1 相关文件

- `07-memory/06-learnings/retro--droid-file-deletion-violation--20260216.md` — 删除文件违规复盘
- `07-memory/06-learnings/retro--droid-deep-analysis-flow-violation--20260216.md` — 深度分析复盘
- `06-context/30-areas/rfc/active/rfc-file-deletion-safety-protocol-v1-20260216.md` — 文件删除安全协议
- `06-context/30-areas/rfc/active/rfc-layer-thinking-protocol-20260215.md` — LTP 协议
- `04-governance/03-standards/system-layering.md` — 保护环定义
- `04-governance/03-standards/document-standard.md` — 文档标准
- `04-governance/03-standards/soul-interface.md` — 角色接口标准

### 10.2 参考资料

- `02-heaven/02-cognition/worldview.md` — 三观定义
- `02-heaven/03-constraint/ethics-law.md` — 伦理法律体系

### 10.3 修订历史

| 版本 | 日期 | 修订内容 |
|:---|:---|:---|
| v1.0 | 2026-02-16 | 初始创建，完整 LTP 流程 |
| v1.1 | 2026-02-16 | Codex评审修订：修正公理P4符号，添加量化验收指标 |

### 10.4 Codex评审反馈处理

| 评审意见 | 处理状态 |
|:---|:---|
| 形式化表述中部分符号语义可更精确 | ✅ 已修正 (v1.1) |
| ISC验收标准建议添加量化指标 | ✅ 已添加 (v1.1) |
| Ring -1定义在File Deletion中未明确 | 📋 见File Deletion协议修订 |

### 10.4 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/rfc-discussion-to-protocol-mechanism-20260216.md`

---

*"规则不是'知道'就够的，必须'做到'。而'做到'需要强制性的检查机制，不能依赖自觉。"*

_— @Worker-Droid, 2026-02-16_

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
