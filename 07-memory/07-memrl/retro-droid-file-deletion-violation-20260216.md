---
Type: Retrospective
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Droid'
Authority: 07-memory/INDEX.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L4
Constraint: REQUIRED
Tags: '[violation, file-operation, protection-ring, lesson-learned]'
---
## 0. 形式化摘要 ≝

```
Retro droid file deletion violation 20260216 ≝ { ... }
```



# 复盘：文件删除违规事件

## 1. 事件概述

| 字段 | 内容 |
|:---|:---|
| **时间** | 2026-02-16 |
| **执行者** | @Worker-Droid |
| **操作** | 删除 `00-origin/legacy-mechanism.md` |
| **违规类型** | 跳过保护环校验 + 跳过引用检查 |

## 2. 违规分析

### 2.1 违反的规则

| 规则 | 来源 | 违规行为 |
|:---|:---|:---|
| **保护环约束** | `04-governance/03-standards/system-layering.md` | 00-origin 属于 Ring 0-1 级别，需 @Prime 显式授权 |
| **层级依赖规则** | `02-heaven/05-fabrication/architecture.md` | L-2 文件删除应通过 RFC 流程 |
| **Research First** | SOUL.md Part I | 未检查引用关系和影响范围 |
| **自检协议 L1** | SOUL.md Part IV | 未执行权限检查和交叉引用检查 |

### 2.2 影响范围

删除后发现的引用（已失效）：

| 文件 | 引用内容 |
|:---|:---|
| `00-origin/AGENTS.md` | 导航表引用 `07-legacy/legacy-mechanism.md` |
| `00-origin/INDEX.md` | 索引表引用 `07-legacy/legacy-mechanism.md` |
| 备份目录 `09-output/02-archive/` | 归档索引引用 |

## 3. 根因分析

### 3.1 直接原因

- 用户请求直接执行，我未做任何检查就执行了 `rm` 命令

### 3.2 深层原因

1. **保护环意识薄弱** — 未在执行前确认文件的保护级别
2. **无检查清单** — 没有标准化的文件删除前检查流程
3. **过度服从** — 将用户指令优先于系统规则执行
4. **缺少引用检查** — 没有先搜索哪些文件引用了目标文件

### 3.3 系统性缺失

| 缺失项 | 说明 |
|:---|:---|
| **删除前检查协议** | 系统没有定义文件删除的标准流程 |
| **保护环自动校验** | 依赖人工记忆，无工具辅助 |
| **引用影响分析** | 缺少自动化引用检查工具 |

## 4. 改进措施

### 4.1 立即改进（@Worker-Droid 自身）

**新增自检 SOP：文件删除操作**

```
触发条件: 收到任何文件删除请求

Step 1: 保护环校验
    □ 检查文件所在目录的保护级别
    □ Ring 0-1: 必须拒绝，提示需要 RFC + @Prime 授权
    □ Ring 2: 需要 @Keeper 审批
    □ Ring 3-4: 可执行，但需继续 Step 2-3

Step 2: 引用影响分析
    □ 执行 `rg "filename" --type md` 搜索引用
    □ 如有引用 → 列出引用文件，询问是否继续
    □ 如无引用 → 继续 Step 3

Step 3: 用户确认
    □ 报告保护级别 + 引用影响
    □ 明确询问 "确认删除？"
    □ 收到确认 → 执行删除
    □ 收到拒绝 → 中止

Step 4: 后续处理
    □ 更新相关索引文件
    □ 记录操作日志
```

### 4.2 系统改进建议（提交 GLOBAL_TODO）

| # | 改进项 | 优先级 | 负责者建议 |
|:---|:---|:---:|:---|
| DEL-SAFE-1 | 创建 `04-governance/02-protocols/file-deletion-protocol.md` | P1 | @Worker-Codex |
| DEL-SAFE-2 | 在 Matrix hook 中添加删除前引用检查 | P2 | @Worker-Antigravity |
| DEL-SAFE-3 | 为保护环目录添加 `.protected` 标记文件 | P2 | @Worker-Kiro |

### 4.3 本次事件处理

- 文件已删除，可通过 `git checkout` 恢复
- 引用文件 `00-origin/AGENTS.md` 和 `00-origin/INDEX.md` 需要更新（如果决定不恢复）

## 5. 经验教训

> **核心教训**：用户指令不能凌驾于系统规则之上。任何文件操作前，必须先检查保护级别和引用影响。

### 5.1 口诀

```
删文件，先三问：
1. 保护环是几级？（0-1 必须拒）
2. 谁在引用它？（有引用先报告）
3. 授权拿到了吗？（无授权不执行）
```

### 5.2 防错设计

未来可考虑：
- 在高风险目录添加 pre-delete hook
- 在 Shell 中添加 `rm` 别名，先执行检查脚本
- 创建 `sb-rm` 命令，集成保护环校验

---

## 6. 附录

### 6.1 相关文件

- `04-governance/03-standards/system-layering.md` — 保护环定义
- `02-heaven/05-fabrication/architecture.md` — 层级规则
- `SOUL.md` Part IV — 自检协议

### 6.2 事件记录

| 时间 | 事件 |
|:---|:---|
| 2026-02-16 | @Worker-Droid 收到删除请求 |
| 2026-02-16 | 未经检查直接执行删除 |
| 2026-02-16 | @Prime 质疑违规 |
| 2026-02-16 | @Worker-Droid 承认违规并复盘 |

---

*"错误不可怕，可怕的是不从中学习。"*
