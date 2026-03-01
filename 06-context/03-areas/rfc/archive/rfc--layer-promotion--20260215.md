---
Type: RFC
ID: RFC--LAYER
Status: CANCELLED
Version: '1.0'
Owner: '@Worker-Antigravity'
Pack: CROSS-ARCH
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



# RFC: 层级归纳协议 (Layer Promotion Protocol)


---

## 摘要

定义一个将低层级资产归纳到高层级资产的标准流程，包括：
- 触发条件
- 归纳标准
- 评审流程
- 归档机制

---

## 1. 背景与动机

### 1.1 问题陈述

当前系统缺少将**具体经验/模式/知识**归纳为**抽象原则/标准/协议**的正式机制。

### 1.2 典型场景

| 从 | 到 | 例子 |
|:---|:---|:---|
| L4 (Memory) | L2 (Governance) | 多次复盘 → 提炼标准流程 |
| L3 (Actors) | L2 (Governance) | 多个任务 → 通用工作流Pattern |
| L2 (Protocols) | L1 (Philosophy) | 多个协议 → 抽象原则 |
| L-1 (Philosophy) | L-2 (Origin) | 12维度 → 跨领域元概念 |

---

## 2. 协议定义

### 2.1 归纳类型

| 类型 | 描述 | 源层级 | 目标层级 | 复杂度 |
|:---|:---|:---|:---|:---|
| **M-Extract** | 从记忆提取洞见 | L4 | L3 | 低 |
| **P-Promote** | 从模式晋升为Pattern | L3 | L2 | 中 |
| **S-Promote** | 从标准晋升为Principle | L2 | L1 | 高 |
| **L-Promote** | 跨层级跃迁 | L1/L2 | L-1/L-2 | 极高 |

### 2.2 触发条件

```
M-Extract:
  - 任何 Memory/Feedback 积累 ≥ 5 条同类内容
  - 复盘会议标记"需提炼"

P-Promote:
  - 相同/类似 Protocol 被调用 ≥ 3 次
  - Task 出现可复用的工作流模式

S-Promote:
  - 多个 Standard 存在共同模式
  - RFC 投票通过"抽象化"提案
```

### 2.3 流程

```
[源资产] → [提取申请] → [评审] → [归纳转换] → [目标层级] → [归档]
              ↓
         检查触发条件
              ↓
         准备归纳文档
              ↓
         形式化验证
```

---

## 3. 归纳标准

### 3.1 形式化要求

所有归纳产物必须满足：

1. **可验证**：可测试/可证伪
2. **可追溯**：使用 Synapse 绝对路径引用源资产（如 `synapse://07-memory/01-feedback/xxx.md`）
3. **可回溯**：保留降级机制
4. **版本化**：遵守语义版本规范
5. **脱敏**：移除特定会话的敏感上下文（个人偏好、私密数据、内部信息）

### 3.2 文档格式

```markdown
# [归纳产物名称]


---

## 源资产

- synapse://07-memory/01-feedback/源1.md
- synapse://07-memory/01-feedback/源2.md

## 抽象化内容

[归纳后的内容]

## 验证标准

[如何验证此归纳是正确的]

## 回溯机制

[如果归纳错误，如何回退]
```

> **注**：使用 Synapse 协议绝对路径引用，确保 `synapse.py query` 可双向回溯。

---

## 4. 评审流程

| 归纳类型 | 审批者 | 投票权重 |
|:---|:---|:---|
| M-Extract | @Keeper | 1/2 |
| P-Promote | @Keeper + 1 Worker | 2/3 |
| S-Promote | Board | 3/5 |
| L-Promote | @Prime + Board | 协商一致 |

> **注**：L-Promote 采用"协商一致"而非"全票"，避免决策僵化。

---

## 5. 归档机制

### 5.1 源资产处理

- **标记**: 源资产标记为 `Promoted`
- **迁移**: 移至 `Archive/Promoted/` 目录
- **引用**: 新资产引用源资产

### 5.2 失败处理

- **拒绝**: 源资产恢复原状
- **延期**: 补充材料后重审

---

## 6. 示例

### 6.1 M-Extract 示例

```
源: 5个 delivery--xxx.md (任务交付)
↓
归纳: delivery-standard.md (交付标准)
```

### 6.2 P-Promote 示例

```
源: 3个具体的工作流脚本
↓
归纳: workflow-pattern.md (通用工作流模式)
```

---

## 7. 后续工作

- [x] 实现 `extract` 工具支持自动提取 → `10-support/01-scripts/lpp.py`
- [x] 定义 M-Extract 触发器 → 扫描器已实现
- [x] 与现有 governance 集成 → `system-layering.md` + `retrospective.md`

---

## 8. 审议反馈 (Review Feedback)

- **@Worker-Antigravity**: APPROVED (2026-02-15)（历史链接：`./reviews/layer-promotion/antigravity--review-v2--20260215.md`）
- **@Worker-Antigravity**: APPROVE_WITH_CONDITIONS (2026-02-15)（历史链接：`./reviews/layer-promotion/antigravity--review--20260215.md`）

> **v0.2 修订内容**：
> - ✅ 术语统一：Ring → L-N
> - ✅ 增加脱敏要求：形式化要求第5条
> - ✅ 调整L-Promote投票：全票 → 协商一致
> - ✅ Synapse路径追踪：文档格式中使用synapse://协议引用

---

*参考:*
- `04-governance/03-standards/system-layering.md` — 系统分层标准
- `04-governance/03-standards/retrospective.md` — 复盘标准
- `04-governance/03-standards/soul-interface.md` — 灵魂接口标准
- `10-support/05-capabilities/Patterns/extract-wisdom.md` — 智慧提取模式

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
