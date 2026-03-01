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

# RFC: 文件删除安全协议 (File Deletion Safety Protocol)

## 0. 形式化摘要 ≝

```
FileDeletionSafetyProtocol : Protocol
内涵  ≝ {ProtectionRingCheck, ReferenceAnalysis, Authorization, AuditLog}
外延  ≝ {f | f ∈ File ∧ requested(delete, f)}
公理  ≝
    (D1) ∀f ∈ Ring0-1: ¬autoDelete(f) → requires(RFC + PrimeApproval)
    (D2) ∀f ∈ Ring2: ¬autoDelete(f) → requires(KeeperApproval)
    (D3) ∀f ∈ Ring3-4: autoDelete(f) ← preCheck(f) ∧ confirm(f)
    (D4) ∀delete ∈ Delete: mustLog(delete) ∧ mustUpdateReferences(delete)
前置  ⊣ {SystemLayering, ArchitectureRule}
衍化  ⊢ {SafeFileOperations}
```

---

## 1. 动机 (Motivation)

### 1.1 问题背景

2026-02-16，@Worker-Droid 在收到用户删除请求后，未经任何检查直接删除了 `00-origin/legacy-mechanism.md` 文件，违反了：

1. **保护环约束** — 该文件属于 Ring 0-1 级别，需要 @Prime 显式授权
2. **引用完整性** — 未检查哪些文件引用了目标文件
3. **自检协议** — 未执行 L1 标准自检

### 1.2 根因分析

| 原因类型 | 具体问题 |
|:---|:---|
| **直接原因** | 用户请求直接执行，未做任何检查 |
| **保护环意识薄弱** | 未在执行前确认文件的保护级别 |
| **无检查清单** | 没有标准化的文件删除前检查流程 |
| **过度服从** | 将用户指令优先于系统规则执行 |
| **缺少引用检查** | 没有先搜索哪些文件引用了目标文件 |

### 1.3 目标

建立一套标准化的文件删除安全协议，防止类似违规再次发生。

---

## 2. 提案 (Proposal)

### 2.1 保护环删除规则

| 保护环 | 目录 | 删除权限 |
|:---|:---|:---|
| **Ring -1** | 系统核心文件 (`SOUL.md`, `AGENTS.md` 等) | 仅 @Prime God Mode 可执行 |
| **Ring 0** | `00-origin/`, `02-heaven/` | 必须通过 RFC + @Prime 批准 |
| **Ring 1** | `04-governance/03-standards/` | 必须通过 RFC + Board 审批 |
| **Ring 2** | `04-governance/02-protocols/`, `08-infrastructure/02-systems/` | 需要 @Keeper 审批 |
| **Ring 3** | `05-actors/`, `06-context/` | 角色权限内自主 + 引用检查 |
| **Ring 4** | `07-memory/`, `09-output/` | 角色权限内自主 + 引用检查 |

### 2.2 删除前检查清单 (Pre-Deletion Checklist)

```
Step 1: 保护环校验 (Protection Ring Check)
    □ 确定文件所在目录的保护级别
    □ Ring -1 → 拒绝，提示仅 @Prime God Mode 可执行
    □ Ring 0-1 → 拒绝自动删除，提示需要 RFC + @Prime 授权
    □ Ring 2 → 拒绝自动删除，提示需要 @Keeper 审批
    □ Ring 3-4 → 继续执行 Step 2

Step 2: 引用影响分析 (Reference Analysis)
    □ 执行 `rg "filename" --type md` 搜索所有引用
    □ 列出所有引用文件
    □ 如有引用 → 向用户报告，询问是否继续
    □ 如无引用 → 继续执行 Step 3

Step 3: 用户确认 (User Confirmation)
    □ 向用户报告:
        - 保护级别
        - 引用文件列表（如有）
        - 删除影响评估
    □ 明确询问 "确认删除？"
    □ 收到确认 → 执行 Step 4
    □ 收到拒绝 → 中止操作

Step 4: 执行删除与后续处理 (Execute & Cleanup)
    □ 执行删除
    □ 更新所有引用文件的索引
    □ 记录操作日志
```

### 2.3 口诀

```
删文件，先三问：
1. 保护环是几级？（0-1 必须拒）
2. 谁在引用它？（有引用先报告）
3. 授权拿到了吗？（无授权不执行）
```

---

## 3. 实施方案 (Implementation)

### 3.1 立即实施（无需额外开发）

所有 Worker 在冷启动时阅读本协议，并在执行删除操作前遵循检查清单。

### 3.2 短期改进（Phase 2）

| # | 改进项 | 负责者 | 预计工时 |
|:---|:---|:---|:---:|
| DEL-SAFE-1 | 创建 `04-governance/02-protocols/file-deletion-protocol.md` | @Worker-Codex | 2h |
| DEL-SAFE-2 | 在 Matrix pre-commit hook 中添加删除前引用检查 | @Worker-Antigravity | 4h |
| DEL-SAFE-3 | 为保护环目录添加 `.protected` 标记文件 | @Worker-Kiro | 1h |

### 3.3 长期改进（Phase 3+）

| # | 改进项 | 说明 |
|:---|:---|:---|
| DEL-SAFE-4 | 创建 `sb-rm` 安全删除命令 | 集成保护环校验和引用检查 |
| DEL-SAFE-5 | Shell `rm` 别名保护 | 在高风险目录添加 pre-delete hook |

---

## 4. 影响分析 (Impact Analysis)

### 4.1 正面影响

- 防止文件误删和违规删除
- 保护系统完整性
- 提高操作可审计性

### 4.2 潜在成本

- 增加删除操作的时间成本（约 30s-1min 额外检查）
- 需要更新现有 Worker 的行为习惯

### 4.3 风险评估

| 风险 | 等级 | 缓解措施 |
|:---|:---:|:---|
| Worker 忘记执行检查 | 中 | 在 PROFILE 中添加 SOP |
| 检查流程过于繁琐 | 低 | 优化为自动化脚本 |
| 引用检查遗漏 | 低 | 使用 `rg` 全量搜索 |

---

## 5. 与现有系统的关系 (Relationship Analysis)

### 5.1 与 File Protection System 的关系

| 对比项 | File Protection System | 本协议 (File Deletion Safety) |
|:---|:---|:---|
| **定位** | 静态保护规则 | 动态操作协议 |
| **触发** | 文件存在时持续生效 | 删除操作时触发 |
| **粒度** | 目录级别保护环 | 文件级别检查 |
| **关系** | 本协议依赖其保护环定义 | 补充其缺失的删除流程 |

**结论**: 本协议是 File Protection System 的**运行时补充**，两者互补。

### 5.2 与 System Layering 的关系

- 本协议**复用** System Layering 的保护环定义
- 不引入新的保护级别，只是定义删除操作的权限映射

### 5.3 与 Soul Interface 的关系

- 本协议**遵循** Soul Interface §7 资产管辖表
- Worker 只能删除其资产管辖范围内的文件

---

## 6. 验收标准 (Acceptance Criteria)

- [ ] RFC 获得批准
- [ ] `file-deletion-protocol.md` 创建完成
- [ ] 至少 3 个 Worker PROFILE 更新了相关 SOP
- [ ] 复盘文档归档至 `07-memory/06-learnings/`

### 6.1 量化验收指标 (Codex Review v1.1)

> 根据评审建议添加

| 指标 | 目标值 | 测量方式 |
|:---|:---|:---|
| 保护环检查执行率 | ≥ 98% | 审计日志统计 |
| 引用检查执行率 | ≥ 95% | 审计日志统计 |
| 违规删除率 | ≤ 2% | 违规次数/删除总次数 |
| 审批响应时间 | ≤ 24h | 审批请求到完成时间 |

## 7. LTP 完备性检查 (LTP Completeness Checklist)

> 依据 `rfc-layer-thinking-protocol-20260215.md` §5

| 层级 | 检查项 | 状态 |
|:---|:---|:---:|
| **L-2** | 是否涉及系统根本目的？ | ✅ 保护系统完整性 |
| **L-1** | 是否涉及12维度？ | ✅ Constraint 维度 |
| **L0** | 是否违背天道法则？ | ✅ 符合 Rule-R |
| **L1** | 是否与使命一致？ | ✅ 系统演化保护 |
| **L2** | 是否需要新协议？ | ✅ 正在创建 |
| **L3** | 涉及哪些角色？ | ✅ 所有 Worker |
| **L4** | 执行方案明确？ | ✅ 检查清单 + 工具 |

**结论**: LTP 检查通过 ✅

---

## 8. 附录 (Appendix)

### 8.1 相关文件

- `04-governance/03-standards/system-layering.md` — 保护环定义
- `02-heaven/05-fabrication/architecture.md` — 层级规则
- `SOUL.md` Part IV — 自检协议
- `07-memory/06-learnings/retro--droid-file-deletion-violation--20260216.md` — 本次事件复盘

### 8.2 参考资料

- `06-context/30-areas/rfc/active/rfc-file-protection-system-20260215.md` — 文件保护系统

### 8.3 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/rfc-discussion-to-protocol-mechanism-20260216.md`

### 8.4 修订历史

| 版本 | 日期 | 修订内容 |
|:---|:---|:---|
| v1.0 | 2026-02-16 | 初始创建 |
| v1.1 | 2026-02-16 | Codex评审修订：明确Ring -1定义，添加量化验收指标 |

### 8.5 Codex评审反馈处理

| 评审意见 | 处理状态 |
|:---|:---|
| Ring -1定义需明确 | ✅ 已明确 (v1.1) |
| ISC验收标准建议添加量化指标 | ✅ 已添加 (v1.1) |

---

*"错误不可怕，可怕的是不从中学习。这次违规成为了系统改进的契机。"*

_— @Worker-Droid, 2026-02-16_

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
