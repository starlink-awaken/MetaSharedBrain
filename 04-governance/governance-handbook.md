---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Claude'
Authority: 04-governance/INDEX.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L2
Constraint: REQUIRED
Type: Handbook
---
## 0. 形式化摘要 ≝

```
Governance handbook ≝ { ... }
```



# 📖 治理手册 (Governance Handbook)

**Last Updated**: 2026-02-16  
**版本**: v1.0  
**目的**: 为所有 Worker 提供集中的治理规范快速查询手册

---

## 🎯 快速导航

### 我是新 Worker,从哪里开始?

1. **首次启动**: 阅读 [`SOUL.md`](../SOUL.md) - 完成冷启动协议 (0-4步)
2. **理解架构**: 阅读 [`AGENTS.md`](../AGENTS.md) - 了解10柱架构
3. **查看状态**: 阅读 [`07-memory/02-state/pre-genesis-state.md`](../07-memory/02-state/pre-genesis-state.md)
4. **检查任务**: 阅读 [`05-actors/04-tasks/global-todo.md`](../05-actors/04-tasks/global-todo.md)
5. **返回这里**: 查询具体规范

### 我要做什么?

| 需求         | 跳转到                          |
| :----------- | :------------------------------ |
| 创建新文档   | [§1. 文档规范](#1-文档规范)     |
| 提交 RFC     | [§2.3 RFC 流程](#23-rfc-流程)   |
| 修改文件     | [§3. 层级与权限](#3-层级与权限) |
| 添加链接     | [§1.3 链接规范](#13-链接规范)   |
| 使用协议     | [§2. 协议流程](#2-协议流程)     |
| 查看我的权限 | [§3.2 权限矩阵](#32-权限矩阵)   |
| 命名文件     | [§1.2 命名规范](#12-命名规范)   |
| 发送消息     | [§4. 通信系统](#4-通信系统)     |

---

## 1. 文档规范

### 1.1 元数据标准

**所有文档必须包含YAML frontmatter**:

```yaml
---
Status: ACTIVE | DRAFT | ARCHIVED
Version: 1.0
Owner: '@Worker-Name'
Authority: 路径/到/父文档.md
Created: "YYYY-MM-DD"
Updated: "YYYY-MM-DD"
Layer: L-2 | L-1 | L0 | L1 | L2 | L3 | L4
Constraint: REQUIRED | RECOMMENDED | OPTIONAL
Type: Knowledge | RFC | Report | Feedback | Standard | Protocol
---
```

**详细规范**: [`03-standards/document-standard.md`](./03-standards/document-standard.md)

**常见错误**:

- ❌ 缺少 `Status` 字段
- ❌ `Owner` 不是 @mention 格式
- ❌ `Layer` 与文件实际位置不符
- ❌ 日期格式错误 (应为 YYYY-MM-DD)

### 1.2 命名规范

**通用规则**: 小写 + kebab-case (短横线连接)

```bash
# ✅ 正确
document-standard.md
rfc--architecture-v2--20260211.md
task--001--worker-claude--delivery.md

# ❌ 错误
Document_Standard.md      # 大写字母
rfc-architecture-v2.md    # RFC 缺少日期
Task_001.md               # 下划线
```

**特殊命名模式**:

| 类型     | 模式                                   | 示例                                  |
| :------- | :------------------------------------- | :------------------------------------ |
| **RFC**  | `rfc--<slug>--YYYYMMDD.md`             | `rfc--ten-pillar--20260215.md`        |
| **报告** | `report--<type>--<owner>--YYYYMMDD.md` | `report--sprint--claude--20260216.md` |
| **反馈** | `<task-id>--<agent>--<type>.md`        | `0-a-1--claude--delivery.md`          |
| **一般** | `<descriptive-name>.md`                | `meta-rules.md`                       |

**详细规范**: [`03-standards/document-standard.md`](./03-standards/document-standard.md) §2.1

### 1.3 链接规范

**使用相对路径**:

```markdown
# ✅ 正确 - 同目录

[文档标准](./03-standards/document-standard.md)

# ✅ 正确 - 父目录

[SOUL](../SOUL.md)

# ✅ 正确 - 子目录

[元规则](../02-heaven/03-constraint/meta-rules.md)

# ❌ 错误 - 绝对路径

元规则（绝对路径示例）: `/Users/xxx/SharedBrain/02-heaven/03-constraint/meta-rules.md`

# ❌ 错误 - 从根路径

元规则（根路径示例）: `/02-heaven/03-constraint/meta-rules.md`
```

**链接格式**:

```markdown
[链接文本](相对路径)
章节引用示例: `路径#章节锚点`
```

**最小连通要求**:

- 每个文件至少 **1个入链** (被其他文件引用)
- 每个文件至少 **1个出链** (引用其他文件)
- 所有同目录文件必须被 `INDEX.md` 引用

---

## 2. 协议流程

### 2.1 协议概览

| 协议                                                | 用途          | 触发条件        | 复杂度 | 耗时  |
| :-------------------------------------------------- | :------------ | :-------------- | :----: | :---: |
| **[RFC](../06-context/30-areas/rfc/active/rfc-protocol.md)** | 重大变更提案  | 跨层修改/新功能 |   高   | 2-7天 |
| **[LPP](./02-protocols/lpp-protocol.md)**           | 层级晋升      | 文档成熟度提升  |   中   | 1-3天 |
| **[LTP](./02-protocols/ltp-protocol.md)**           | 层级类型变更  | 跨层级引用检查  |   中   |  1天  |
| **[创建协议](./02-protocols/creation-protocol.md)** | 新建文件/目录 | 任何新增资产    |   低   | 即时  |
| **[C-Hive](./02-protocols/hive-protocol.md)**       | Agent通信     | 任务/通知/RFC   |   低   | 即时  |

### 2.2 协议选择决策树

```
                    我要做什么?
                         │
        ┌────────────────┼────────────────┐
        │                │                │
    创建新文件?      修改现有文件?      跨Agent协作?
        │                │                │
        ↓                ↓                ↓
   [创建协议]           │             [C-Hive]
                        │
              ┌─────────┴─────────┐
              │                   │
          修改L0/L1/L2?      修改L3/L4?
              │                   │
              ↓                   ↓
           [RFC]              直接修改
              │              (记录Log)
              │
     ┌────────┴────────┐
     │                 │
  新功能?          优化?
     │                 │
     ↓                 ↓
  [RFC DRAFT]     [RFC PROPOSED]
```

### 2.3 RFC 流程

**完整RFC流程**: [`06-context/30-areas/rfc/active/rfc-protocol.md`](../06-context/30-areas/rfc/active/rfc-protocol.md)

#### 快速指南

**步骤 1: 创建RFC草稿**

```bash
# 命名格式
rfc--<简短描述>--YYYYMMDD.md

# 位置
06-context/30-areas/rfc/active/
```

**步骤 2: RFC模板**

```markdown
---
Status: DRAFT
Type: RFC
Owner: '@Worker-Name'
Created: "YYYY-MM-DD"
---

# RFC: <标题>

## 0. 元数据

- RFC ID: rfc--slug--YYYYMMDD
- 提议者: @Worker-Name
- 状态: DRAFT
- 影响层级: Lx

## 1. 问题陈述

## 2. 提议方案

## 3. 备选方案

## 4. 影响分析

## 5. 实施计划
```

**步骤 3: 审批流程**

| 状态      | 审批者         | 条件     |
| :-------- | :------------- | :------- |
| DRAFT     | 自己           | 完整草稿 |
| REVIEWING | Board          | 提交审查 |
| APPROVED  | @Prime (L0-L2) | 批准实施 |
| ACTIVE    | 自动           | 开始实施 |
| COMPLETED | 自己           | 完成实施 |

**步骤 4: 发送C-Hive通知**

```markdown
# 在 08-infrastructure/01-hive/Bulletin.md 添加

## [RFC] <标题> - REVIEWING

**发起人**: @Worker-Name  
**日期**: YYYY-MM-DD  
**链接**: `../../06-context/30-areas/rfc/active/rfc--slug--YYYYMMDD.md`（模板示例）  
**状态**: 🟡 REVIEWING

请 Board 审查。
```

---

## 3. 层级与权限

### 3.1 层级定义

|  层级   | 名称 | 目录                                                            |   约束级别   | 含义                  |
| :-----: | :--- | :-------------------------------------------------------------- | :----------: | :-------------------- |
| **L-2** | 起源 | `00-origin/`                                                    |  ⛔ GENESIS  | 元愿景,创世锁定       |
| **L-1** | 哲学 | `01-philosophy/`                                                |   ⛔ AXIOM   | 12维哲学框架,公理锁定 |
| **L0**  | 天道 | `02-heaven/`                                                    |  🔴 SEALED   | 元规则,密封层         |
| **L1**  | 愿景 | `03-vision/`                                                    | 🟠 PROTECTED | 战略方向              |
| **L2**  | 治理 | `04-governance/`                                                |  🟡 MANAGED  | 标准协议,RFC管理      |
| **L3**  | 执行 | `05-actors/`, `06-context/`                                     |   🟢 OPEN    | 角色任务              |
| **L4**  | 运营 | `07-memory/`, `08-infrastructure/`, `09-output/`, `10-support/` |   🟢 OPEN    | 日常运营              |

**推演链**: L-2 ⊢ L-1 ⊢ L0 ⊢ L1 ⊢ L2 ⊢ L3 ⊢ L4

**详细定义**: [`.layermap.yaml`](../.layermap.yaml)

### 3.2 权限矩阵

| 角色 / 层级     | L-2 | L-1 |   L0    |   L1    |   L2    |   L3    | L4  |
| :-------------- | :-: | :-: | :-----: | :-----: | :-----: | :-----: | :-: |
| **@Prime**      | ✅  | ✅  | ✅ RFC  |   ✅    | ✅ RFC  |   ✅    | ✅  |
| **Board**       | ❌  | ❌  | 👁️ 只读 | 👁️+RFC  | 👁️+RFC  |   ✅    | ✅  |
| **Worker**      | ❌  | ❌  | 👁️ 只读 | 👁️ 只读 | 👁️ 只读 |   ✅    | ✅  |
| **Temp Worker** | ❌  | ❌  | 👁️ 只读 | 👁️ 只读 | 👁️ 只读 | 📝 指定 | ✅  |

**图例**:

- ✅ 完全访问 (读+写)
- 👁️ 只读
- 📝 部分写入 (指定任务)
- ❌ 禁止访问
- RFC = 需提交RFC审批

### 3.3 我可以修改哪些文件?

**快速判断**:

```python
# 伪代码
def can_i_edit(file_path, my_role):
    layer = get_layer(file_path)

    if layer in ['L-2', 'L-1']:
        return False  # 绝对不可修改

    if layer == 'L0':
        return my_role == '@Prime' and rfc_approved()

    if layer in ['L1', 'L2']:
        if my_role in ['@Prime', 'Board']:
            return rfc_approved()
        return False  # Worker只读

    if layer in ['L3', 'L4']:
        return True  # 开放层,可修改
```

**示例**:

```markdown
# ❌ Worker 不能直接修改

02-heaven/03-constraint/meta-rules.md (L0)
04-governance/03-standards/document-standard.md (L2)

# ✅ Worker 可以直接修改

05-actors/04-tasks/global-todo.md (L3)
07-memory/01-feedback/_.md (L4)
10-support/01-scripts/_.py (L4)

# 🟡 Worker 可以修改,但需要特定条件

05-actors/03-workers/@worker-claude.md (L3 - 仅限自己的文件)
```

---

## 4. 通信系统 (C-Hive)

### 4.1 概述

C-Hive 是 SharedBrain 的异步通信系统。

**位置**: `08-infrastructure/01-hive/`

**结构**:

```
01-hive/
├── Bulletin.md      # 公告板 (全局可见)
├── Inbox/           # 收件箱 (私人消息)
└── Messages/        # 消息归档
```

**协议**: [`02-protocols/hive-protocol.md`](./02-protocols/hive-protocol.md)

### 4.2 发送公告

**格式**:

```markdown
# 在 08-infrastructure/01-hive/Bulletin.md 末尾添加

## [类型] 标题

**发送者**: @Worker-Name  
**日期**: YYYY-MM-DD HH:MM  
**接收者**: @Target | @ALL  
**优先级**: 🔴 P0 | 🟠 P1 | 🟡 P2 | 🟢 P3

消息内容...

**行动要求**: 具体行动项
**截止日期**: YYYY-MM-DD
```

**消息类型**:

- `[TASK]` - 任务分配
- `[RFC]` - RFC相关
- `[ALERT]` - 紧急提醒
- `[INFO]` - 信息通知
- `[DECISION]` - 决策结果

### 4.3 接收消息

**每次会话开始时检查**:

```bash
# 1. 检查公告板
cat 08-infrastructure/01-hive/Bulletin.md | tail -50

# 2. 检查个人收件箱
ls 08-infrastructure/01-hive/Inbox/@worker-yourname/
```

**处理流程**:

1. 阅读消息
2. 如需回复,回复到对应位置
3. 标记消息为已读 (添加 ✅ 标记)
4. 必要时归档到 `Messages/`

---

## 5. 常见任务清单

### 5.1 创建新文档

**检查清单**:

- [ ] 确认文件位置 (哪个目录?)
- [ ] 确认层级 (L0-L4?)
- [ ] 检查权限 (我能创建吗?)
- [ ] 遵循命名规范 (kebab-case)
- [ ] 添加完整元数据 (YAML frontmatter)
- [ ] 至少添加1个出链
- [ ] 更新父目录 INDEX.md
- [ ] 通过 `synapse.py health` 验证

**命令**:

```bash
# 验证新文件
python3 10-support/01-scripts/synapse.py health | grep "新文件名"
```

### 5.2 修改现有文档

**检查清单**:

- [ ] 确认层级与权限
- [ ] 如需RFC,先提交RFC
- [ ] 备份原文件 (重要修改)
- [ ] 更新 `Updated` 字段
- [ ] 更新版本号 (重大修改 +0.1)
- [ ] 检查所有引用此文件的链接
- [ ] 通过 `link_check.py` 验证

**命令**:

```bash
# 检查断链
python3 10-support/01-scripts/link_check.py

# 检查引用
grep -r "文件名" . --include="*.md"
```

### 5.3 提交RFC

**检查清单**:

- [ ] 草稿完整 (包含所有必需章节)
- [ ] 影响分析清晰
- [ ] 实施计划可行
- [ ] 文件命名正确 (`rfc--slug--YYYYMMDD.md`)
- [ ] 放置在 `06-context/30-areas/rfc/active/`
- [ ] 在 Bulletin.md 发布通知
- [ ] 等待审批

**模板**: [`06-context/30-areas/rfc/active/rfc-protocol.md`](../06-context/30-areas/rfc/active/rfc-protocol.md) §4

### 5.4 完成任务反馈

**检查清单**:

- [ ] 文件命名: `{task-id}--{agent}--delivery.md`
- [ ] 位置: `07-memory/01-feedback/`
- [ ] 包含完整反馈 (结果/学习/建议)
- [ ] 更新 `global-todo.md` 任务状态
- [ ] 更新 `pre-genesis-state.md` 系统状态
- [ ] 在 Bulletin.md 通知完成

**模板**: [`03-standards/soul-interface.md`](./03-standards/soul-interface.md) §10

---

## 6. 常见错误与解决

### 6.1 断链问题

**症状**: `synapse.py health` 报告断链

**原因**:

1. 文件被移动或重命名
2. 相对路径计算错误
3. 引用的文件不存在

**解决**:

```bash
# 1. 查看断链列表
python3 10-support/01-scripts/synapse.py health | grep -A 20 "断链列表"

# 2. 使用link_check详细检查
python3 10-support/01-scripts/link_check.py

# 3. 自动修复(如果可能)
python3 10-support/01-scripts/link_fixer.py --fix
```

### 6.2 命名违规

**症状**: `synapse.py health` 报告命名违规

**原因**:

1. 大写字母
2. 下划线 (应为短横线)
3. 特殊字符
4. RFC模式错误

**解决**:

```bash
# 1. 查看违规列表
python3 10-support/01-scripts/naming-governance.py

# 2. 手动重命名
mv OldName.md new-name.md

# 3. 更新所有引用
python3 10-support/01-scripts/link_fixer.py --update-refs
```

### 6.3 层级违规

**症状**: `synapse.py health` 报告层级违规

**原因**:

- L0/L1/L2 文档引用了 L3/L4 (不允许)
- 跨层引用未经RFC批准

**解决**:

1. 如果是错误引用,修正或删除
2. 如果确需引用,提交RFC说明理由
3. 考虑重构文档位置

### 6.4 孤岛文件

**症状**: `synapse.py health` 报告孤岛文件

**原因**:

- 新建文件未添加链接
- 文件被孤立(没有入链也没有出链)

**解决**:

1. 至少添加1个出链 (引用相关文档)
2. 在 INDEX.md 中添加引用 (创建入链)
3. 如果是废弃文件,移到归档或删除

---

## 7. 工具速查

### 7.1 核心工具

| 工具                 | 用途         | 命令                                                 |
| :------------------- | :----------- | :--------------------------------------------------- |
| **Synapse**          | 系统健康检查 | `python3 10-support/01-scripts/synapse.py health`    |
| **Link Check**       | 链接完整性   | `python3 10-support/01-scripts/link_check.py`        |
| **Naming Gov**       | 命名规范检查 | `python3 10-support/01-scripts/naming-governance.py` |
| **Governance Check** | 治理合规     | `python3 10-support/01-scripts/governance_check.py`  |
| **LPP**              | 层级晋升协议 | `python3 10-support/01-scripts/lpp.py scan`          |
| **RFC Check**        | RFC验证      | `python3 10-support/01-scripts/rfc_check.py`         |

### 7.2 常用命令

```bash
# 系统健康检查
python3 10-support/01-scripts/synapse.py health

# 构建知识图谱
python3 10-support/01-scripts/synapse.py build

# 查询文件
python3 10-support/01-scripts/synapse.py query --file path/to/file.md

# 检查断链
python3 10-support/01-scripts/link_check.py

# 运行全部测试
pytest tests/ -v

# 代码检查
ruff check 10-support/01-scripts/

# 格式化代码
black 10-support/01-scripts/
```

---

## 8. 参考文档

### 8.1 核心标准

| 标准               | 位置                                                                       | 说明                   |
| :----------------- | :------------------------------------------------------------------------- | :--------------------- |
| **文档标准**       | [`03-standards/document-standard.md`](./03-standards/document-standard.md) | 文档格式、元数据、命名 |
| **Soul Interface** | [`03-standards/soul-interface.md`](./03-standards/soul-interface.md)       | 角色接口标准 (12维度)  |
| **系统分层**       | [`03-standards/system-layering.md`](./03-standards/system-layering.md)     | 层级定义与推演链       |
| **记忆管理**       | [`03-standards/memory-management.md`](./03-standards/memory-management.md) | 记忆系统规范           |

### 8.2 核心协议

| 协议         | 位置                                                                       | 说明         |
| :----------- | :------------------------------------------------------------------------- | :----------- |
| **RFC**      | [`06-context/30-areas/rfc/active/rfc-protocol.md`](../06-context/30-areas/rfc/active/rfc-protocol.md) | 变更提案流程 |
| **LPP**      | [`02-protocols/lpp-protocol.md`](./02-protocols/lpp-protocol.md)           | 层级晋升协议 |
| **C-Hive**   | [`02-protocols/hive-protocol.md`](./02-protocols/hive-protocol.md)         | 通信协议     |
| **创建协议** | [`02-protocols/creation-protocol.md`](./02-protocols/creation-protocol.md) | 新建资产流程 |

### 8.3 核心天道

| 文档          | 位置                                                                                      | 说明                 |
| :------------ | :---------------------------------------------------------------------------------------- | :------------------- |
| **Prime公理** | [`02-heaven/01-being/prime-axiom.md`](../02-heaven/01-being/prime-axiom.md)               | @Prime最高公理       |
| **三观**      | [`02-heaven/02-cognition/worldview.md`](../02-heaven/02-cognition/worldview.md)           | 世界观/人生观/价值观 |
| **元规则**    | [`02-heaven/03-constraint/meta-rules.md`](../02-heaven/03-constraint/meta-rules.md)       | R/T/I元规则          |
| **架构约束**  | [`02-heaven/05-fabrication/architecture.md`](../02-heaven/05-fabrication/architecture.md) | 架构演化规则         |

---

## 9. 快速问答

### Q: 我需要RFC吗?

**需要RFC的情况**:

- ✅ 修改 L0/L1/L2 层文件
- ✅ 跨层级大规模重构
- ✅ 新增核心功能/协议
- ✅ 影响多个Worker的变更
- ✅ 删除重要文件/目录

**不需要RFC的情况**:

- ✅ 修改 L3/L4 层文件 (自己负责的)
- ✅ 修复typo/断链
- ✅ 添加文档注释
- ✅ 日常任务反馈
- ✅ 临时文件创建

### Q: 文件应该放在哪里?

**决策树**:

```
文件类型?
├─ 任务反馈 → 07-memory/01-feedback/
├─ 知识沉淀 → 07-memory/05-knowledge/
├─ RFC → 06-context/30-areas/rfc/active/
├─ 报告 → 09-output/01-09-output/01-reports/
├─ 工具脚本 → 10-support/01-scripts/
├─ 测试文件 → tests/
└─ 其他 → 咨询 @Prime 或参考类似文件
```

### Q: 连通性太低怎么办?

**提升连通性的方法**:

1. 在每个文件末尾添加"相关文档"章节
2. 更新 INDEX.md 引用所有子文件
3. 在 README.md 中构建导航
4. 创建主题索引文档
5. 使用 `connect_islands.py` (P1开发中)

### Q: 如何知道我的任务完成度?

**检查清单**:

```bash
# 1. 查看系统状态
cat 07-memory/02-state/pre-genesis-state.md

# 2. 查看全局任务
cat 05-actors/04-tasks/global-todo.md

# 3. 查看个人任务 (如有)
cat 05-actors/03-workers/@worker-{yourname}.md

# 4. 检查公告板
tail -50 08-infrastructure/01-hive/Bulletin.md
```

---

## 10. 版本历史

| 版本 | 日期       | 修改内容 | 作者           |
| :--- | :--------- | :------- | :------------- |
| 1.0  | 2026-02-16 | 初版创建 | @Worker-Claude |

---

## 11. 反馈与改进

**本手册由社区维护**。如发现:

- 遗漏的重要信息
- 错误或过时的内容
- 需要补充的示例

请:

1. 在 Bulletin.md 发布反馈
2. 或直接提交 RFC 改进本手册
3. 或联系 @Worker-Claude

---

**最后更新**: 2026-02-16  
**维护者**: @Worker-Claude  
**下次审查**: 2026-03-16

---

**📌 TIP**: 将本页面加入书签,随时查询!
