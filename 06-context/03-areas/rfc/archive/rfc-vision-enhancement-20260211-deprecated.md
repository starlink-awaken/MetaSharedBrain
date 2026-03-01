---
Type: Knowledge
ID: RFC-VISION
Status: ACTIVE
Strategy: Evolution
Pack: EPOCH-BETA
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



# RFC: VISION_DigitalSpecies Enhancement

---

## RFC Status

| 状态 | 日期 | 负责人 | 备注 |
|:---|:---|:---|:---|
| DRAFT | 2026-02-11 | @Keeper | 起草 |
| OPEN | 2026-02-11 | @Keeper | 开放讨论 |
| COMMITTEE_REVIEW | 2026-02-11 | @Keeper | 委员会审议中 |
| BOARD_REVIEW | 2026-02-11 | @Keeper | 待 Board 确认 |
| APPROVED | - | - | 待批准 |
| IMPLEMENTING | - | - | 待实施 |

---

## 1. 讨论背景

用户希望对 VISION_DigitalSpecies.md 进行补充，委员会讨论了 5 个补充方向：

| 方向 | 内容 |
|:---|:---|
| **A** | Echo 生命周期 - Echo 如何出生、成长、退役 |
| **B** | Echo 通信协议 - Echo 之间、 Echo 与 Prime 如何通信 |
| **C** | 数据隐私模型 - Echo 能看到什么、不能看到什么 |
| **D** | 商业模式 - Echo 如何分享、授权、变现 |
| **E** | 法律/伦理框架 - 数字遗产、代理权、伦理边界 |

---

## 2. 委员会投票结果

### 2.1 优先级投票

| 方向 | 委员投票 (1=最高) | 平均优先级 | 建议 |
|:---|:---:|:---:|:---|
| **A. Echo 生命周期** | 2, 2, 1, 2 | **#1** | ✅ 推荐 |
| **B. Echo 通信协议** | 1, 3, 3, - | #3 | ⚠️ 延后 |
| **C. 数据隐私模型** | 3, 1, 1, 1 | **#2** | ✅ 推荐 |
| **D. 商业模式** | 5, 5, 4, - | #5 | ❌ 延后 |
| **E. 法律/伦理框架** | 4, 4, 5, - | #4 | ⚠️ 延后 |

**委员会共识**: **A 和 C 并行补充**，B/D/E 延后到 Phase 2

---

## 3. 各委员详细意见

### 3.1 Architect 意见

**推荐**: A > B > C

**理由**:
- 生命周期是分布式系统的基础约束
- 生命周期决定数据一致性边界、权限继承、资源管理
- 通信协议依赖生命周期状态机

**建议结构**:
```markdown
## 5. Echo 生命周期 [NEW]
- 5.1 状态定义 (Created / Active / Dormant / Revoked)
- 5.2 初始化流程
- 5.3 成长机制 (Periodic Sync)
- 5.4 退役流程

## 6. Echo 通信协议 [NEW]
- 6.1 Prime ↔ Echo 同步
- 6.2 Echo ↔ Echo 协作 (future)
- 6.3 安全通道设计
```

### 3.2 Algorithm 意见

**推荐**: C > A > B

**理由**:
- 隐私模型决定了 Echo 能做什么、不能做什么
- 是所有行为的基础约束
- 当前文档已定义 3 种 Echo 的数据来源，但未定义边界

**需定义的关键逻辑**:
```markdown
## 数据隐私模型关键逻辑
1. 数据分类体系: 公开、内部、机密、绝密
2. Echo 权限矩阵: 每种 Echo 能访问哪些数据类别
3. 隐私继承规则: Echo 是否自动继承 Prime 的所有权限
4. 动态数据过滤: Echo 只能看到与其角色相关的子集
```

### 3.3 Engineer 意见

**推荐**: A + C 并行

**工时估算**:
| 阶段 | 内容 | 工时 |
|:---|:---|:---|
| Week 1-2 | A (生命周期) + C (隐私模型) | 2-3周 |
| Week 3-4 | B (通信协议) | 3-4周 |

**Echo-Lite MVP 必须包含**:
```markdown
Echo-Lite MVP 规格:
├── 生命周期: 创建 → 只读运行 → 销毁 (3状态)
├── 隐私模型: 核心数据子集 (Constitution + Library)
├── 通信协议: 单向同步 (Prime → Echo)
└── Kill Switch: 强制终止能力
```

### 3.4 Designer 意见

**推荐**: C > A

**理由**:
- 用户最关心隐私：Echo Tutor 能看到我的财务数据吗？
- 生命周期决定用户心理预期，影响信任建立
- 通信协议是技术细节，不应暴露给用户

**界面建议**:
```markdown
隐私仪表盘设计:
┌─────────────────────────────────────┐
│  🔒 隐私控制中心                        │
├─────────────────────────────────────┤
│  📚 Echo-Tutor                        │
│  ├─ ✅ 价值观 (Constitution)          │
│  ├─ ✅ 读书笔记 (Library)             │
│  ├─ ❌ 财务数据 [已隔离]              │
│  └─ ❌ 医疗记录 [已隔离]              │
├─────────────────────────────────────┤
│  👫 Echo-Consigliere                  │
│  ├─ ✅ 价值观                         │
│  ├─ ✅ 财务逻辑                       │
│  ├─ ✅ 医疗偏好                       │
│  └─ ❌ 工作机密 [已隔离]              │
└─────────────────────────────────────┘
```

---

## 4. 补充内容详细建议

### 4.1 Echo 生命周期 (新增第 5 章)

```markdown
## 5. Echo 生命周期 (Lifecycle)

### 5.1 状态定义

| 状态 | 说明 | 转移条件 |
|:---|:---|:---|
| **CREATED** | Echo 已创建，初始化中 | 初始化完成 → ACTIVE |
| **ACTIVE** | Echo 正常运行 | 用户终止 → REVOKED<br>闲置超时 → DORMANT |
| **DORMANT** | Echo 休眠 | 用户激活 → ACTIVE<br>超时未激活 → ARCHIVED |
| **ARCHIVED** | Echo 已归档 | 用户恢复 → ACTIVE<br>用户删除 → DELETED |
| **REVOKED** | Echo 已被终止 | 不可逆 (Kill Switch) |

### 5.2 初始化流程 (Birth)

Echo 从 Prime 派生的流程：

1. **创建请求**: User 选择 Echo 类型 (Tutor/Consigliere/Mentor)
2. **配置参数**:
   - 数据子集选择 (Constitution / Library / Memories)
   - 行为模式微调 (严格/宽松)
   - 同步频率设置
3. **权限授予**: Prime 授予 Capability Token
4. **初始化完成**: Echo 加载数据，进入 ACTIVE

### 5.3 成长机制 (Growth)

Echo 与 Prime 的同步机制：

1. **Periodic Sync**: 每周价值观对齐 (Per Amendment-01)
2. **增量学习**: Echo 可学习 Prime 的新知识 (可选)
3. **版本演进**: Echo 能力可升级 (Echo-Lite → Echo-Standard → Echo-Advanced)

### 5.4 退役流程 (Death)

Echo 终止的流程：

1. **撤销请求**: User 触发 Kill Switch
2. **确认阶段**:
   - 普通撤销: 30 秒确认窗口
   - 紧急撤销: 立即执行 (需二次确认)
3. **数据处理**:
   - 对话历史: 保留 30 天后可手动删除
   - 学习数据: 可选择保留或删除
   - 配置模板: 可导出备份
4. **终止完成**: Echo 永久停用
```

### 4.2 数据隐私模型 (新增第 6 章)

```markdown
## 6. 数据隐私模型 (Privacy Model)

### 6.1 数据分类体系

| 级别 | 说明 | 示例 |
|:---|:---|:---|
| **PUBLIC** | 可分享给任何人 | 基本介绍、公开观点 |
| **INTERNAL** | 仅限授权用户 | 读书笔记、学习记录 |
| **CONFIDENTIAL** | 仅限特定 Echo | 财务逻辑、医疗偏好 |
| **TOP_SECRET** | 仅 Prime 可见 | 核心密码、敏感决策 |

### 6.2 Echo 权限矩阵

| Echo 类型 | PUBLIC | INTERNAL | CONFIDENTIAL | TOP_SECRET |
|:---|:---:|:---:|:---:|:---:|
| **Echo-Tutor** | ✅ | ✅ | ❌ | ❌ |
| **Echo-Consigliere** | ✅ | ✅ | ✅ | ❌ |
| **Echo-Mentor** | ✅ | ✅ | ❌ | ❌ |
| **Echo-Lite** | ✅ | ⚠️ (只读) | ❌ | ❌ |

### 6.3 数据继承规则

**默认规则**: Echo 不自动继承 Prime 的任何数据权限

**继承机制**:
1. **白名单模式**: User 显式选择哪些数据可被 Echo 访问
2. **最小权限**: Echo 只获取完成任务所需的最小数据
3. **时间限制**: 可设置数据访问有效期

### 6.4 Echo 间隔离

**原则**: Echo 之间默认不可通信，数据完全隔离

**例外情况**:
- User 显式授权的有限信息交换
- 通过 Prime 中介的间接协调
- 紧急情况下的安全信息传递

### 6.5 隐私仪表盘

User 可通过 Dashboard 查看和控制：

```markdown
┌─────────────────────────────────────┐
│  🔒 Echo 隐私控制                      │
├─────────────────────────────────────┤
│  📊 数据访问统计                       │
│  ├─ 本月 Echo 访问: 1,234 次          │
│  ├─ 敏感数据访问: 12 次 (已审计)       │
│  └─ 异常访问: 0 次                    │
├─────────────────────────────────────┤
│  🎛️ 快速设置                           │
│  ├─ [隔离所有财务数据]                 │
│  ├─ [隔离医疗记录]                     │
│  └─ [一键重置 Echo 权限]               │
└─────────────────────────────────────┘
```
```

---

## 5. 实施建议

### 5.1 实施顺序

| 阶段 | 内容 | 产出 |
|:---|:---|:---|
| **Week 1-2** | A (生命周期) + C (隐私模型) | VISION_DigitalSpecies.md v2.0 |
| **Week 3-4** | B (通信协议) | Protocol E: Echo-Sync |
| **Phase 2** | D (商业模式) + E (法律框架) | 商业化规范 |

### 5.2 依赖关系

```
VISION v2.0 (生命周期 + 隐私模型)
        ↓
Protocol E: Echo-Sync (通信协议)
        ↓
Echo-Lite MVP (实现)
```

### 5.3 与现有架构的兼容性

| 组件 | 兼容性 | 需修改项 |
|:---|:---|:---|
| `Roles/Keeper/PROFILE.md` | ✅ | 增加 Echo 管理指令 |
| `Roles/Devil/PROFILE.md` | ✅ | 增加隐私监控指令 |
| `Protocols/H-Heartbeat.md` | ✅ | 增加 Sync 协议 |
| `Memories/Learnings/Patterns.md` | ⚠️ | 需扩展 Echo Pattern 捕获 |

---

## 6. 行动项

| 优先级 | 行动 | 负责 | 产出 |
|:---:|:---|:---|:---|
| **P0** | 编写第 5 章 (生命周期) | @Keeper | VISION v2.0 草稿 |
| **P0** | 编写第 6 章 (隐私模型) | @Keeper | VISION v2.0 草稿 |
| **P1** | 委员会 RFC 复审 | Board | RFC Feedback |
| **P1** | 创建 Protocol E 草稿 | @Engineer | Echo-Sync.md |
| **P2** | 更新 Echo Dashboard 设计 | @Designer | 界面原型 |

---

## 7. 下一步

1. **修订 VISION_DigitalSpecies.md**: 增加第 5 章 (生命周期) 和第 6 章 (隐私模型)
2. **RFC 2nd Round**: 委员会复审新内容
3. **Ratification**: User 签署批准
4. **Enactment**: 实施到 Constitution

---

*RFC Discussion Created by @Keeper*
*Status: Open for Comments*