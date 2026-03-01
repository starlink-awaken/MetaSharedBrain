---
Type: RFC
ID: RFC-TECHNICAL
Status: DRAFT
Strategy: Sovereignty
Pack: GOVERNANCE-v1
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: SOUL.md (L0) + Governance Protocol
Created: '2026-02-17'
Updated: '2026-02-17'
Layer: L3
---


## 0. 形式化摘要 ≝

```
Rfc  technical debt governance  20260217 ≝ { ... }
```



# RFC: 技术债务治理提案 (Technical Debt Governance)

> **ID**: RFC-20260217-TDG
> **Type**: Action (执行方案)
> **Status**: APPROVED
> **Author**: @Worker-Antigravity
> **Priority**: P1
> **Layer**: L1
> **Deadline**: 2026-02-24

## 📋 提案摘要

基于 2026-02-17 审计结果，制定技术债务清理计划。

**问题清单：**
| 类别 | 数量 | 优先级 |
|------|------|--------|
| TODO | 394个 (93个文件) | P0 |
| 类型安全妥协 | 21处 (8个文件) | P0 |
| 测试覆盖不均 | 28个测试文件 | P1 |
| 配置分散 | 6+ requirements.txt | P1 |
| 备份文件 | 大量 .tgz | P2 |

---

## 🎯 目标 (Ideal State Criteria)

1. **ISC-001**: TODO 数量降至 50 以下 (87% 清理)
2. **ISC-002**: 移除所有 `as any` 类型安全妥协
3. **ISC-003**: 关键路径测试覆盖率达 80%+
4. **ISC-004**: 统一依赖管理至单一 requirements.txt
5. **ISC-005**: 归档/清理 99-backup/ 目录

---

## 📋 Phase 1: TODO 清理计划 (Week 1-2)

### 执行状态

| 步骤 | 状态 | 说明 |
|------|------|------|
| 1.1 TODO 扫描 | ✅ 完成 | 扫描脚本已创建 |
| 1.2 分类统计 | ✅ 完成 | 发现 ~500 个 (含误报) |
| 1.3 人工处理 | 🔄 进行中 | P1 清单已创建 |

### 当前进度

- 扫描报告: `todo-scan-report.md`
- 进度追踪: `todo-progress.md`
- P1 待处理: 2 个

### 问题说明

扫描脚本存在误报，将代码中的字符串和函数名识别为 TODO。需要人工审核。

#### Step 1.1: TODO 分类 (2h)
```
[ ]
├── P0-紧急:   影响运行时/功能        → XX 个
├── P1-重要:   逻辑待完善              → XX 个
└── P2-一般:   优化/重构提示           → XX 个
```

#### Step 1.2: 自动批量处理 (4h)
- 脚本扫描 TODO 分类
- 按模块/文件分组
- 生成处理清单

#### Step 1.3: 人工处理 (Week 2)
```
按模块优先级:
├── 08-infrastructure/      (核心系统) → 优先
├── 05-actors/             (执行层)   →
├── 06-context/            (上下文)   →
└── 其他模块                (文档类)   → 最后
```

### 依赖分析
```
TODO分类 ──→ 批量处理脚本 ──→ 人工验证
   │              │                │
   │              ▼                │
   └────────→ 分类统计 ────────────┘
```

---

## 🛠️ Phase 2: 类型安全修复 (Week 2)

### 修复清单

| 文件 | 当前问题 | 修复方案 |
|------|----------|----------|
| governance/agentic/react-loop.py | 6处 `Any` | 定义具体类型 |
| governance/ils_gateway.py | 3处 `Any` | 引入泛型 |
| governance/agentic/coordinator.py | 4处 `Any` | 提取公共类型 |
| governance/agentic/memory.py | 2处 `Any` | 类型约束 |
| governance/agentic/mcp-client.py | 2处 `Any` | 接口定义 |
| config/config_manager.py | 2处 `Any` | 配置模型 |
| cortex/flow-engine.py | 1处 `Any` | 返回类型 |
| argus/sensors/base.py | 1处 `Any` | 传感器基类 |

### 时间线
```
Day 1: react-loop.py (6处) ──────────→ 核心
Day 2: ils_gateway.py (3处) + coordinator.py (4处)
Day 3: memory.py (2处) + mcp-client.py (2处)
Day 4: config + cortex + argus (4处)
Day 5: 验证 + 单元测试
```

---

## 🧪 Phase 3: 测试覆盖提升 (Week 3)

### 当前状态
- 28 个测试文件
- 覆盖: config, governance, cortex, security, cost

### 目标覆盖
```
优先级:
├── governance/           (治理核心)   → 90%
├── cortex/               (Cortex)     → 85%
├── config/               (配置)       → 80%
└── security/            (安全)       → 80%
```

### 行动计划
1. **生成覆盖率报告** (2h)
2. **识别关键路径** (4h)
   - task-dispatch
   - governance-check
   - interrupt-handler
3. **补充测试用例** (Week 3)
4. **CI 集成** (Week 3 end)

---

## ⚙️ Phase 4: 配置集中化 (Week 3-4)

### 问题
```
当前分布:
├── requirements.txt                    (根目录)
├── 08-infrastructure/03-core/Observability/requirements.txt
├── 08-infrastructure/02-systems/neural_link/requirements.txt
├── 08-infrastructure/02-systems/ui-1/api/requirements.txt
├── 08-infrastructure/02-systems/hybrid-cortex/requirements.txt
└── 08-infrastructure/02-systems/ui-1/requirements.txt
```

### 解决方案
```
Option A: 单一 requirements.txt
├── 优点: 统一管理，简单
└── 缺点: 依赖可能冗余

Option B: 分层 requirements
├── requirements/
│   ├── base.txt      (核心依赖)
│   ├── dev.txt       (开发)
│   ├── cortex.txt    (Cortex 系统)
│   ├── ui.txt        (UI 系统)
│   └── observability.txt (监控)
├── 优点: 按需安装，清晰
└── 缺点: 维护成本高

推荐: Option A (保持简单，KISS 原则)
```

### 执行
1. 合并所有依赖至根目录 requirements.txt
2. 更新安装脚本
3. 文档说明

---

## 🗑️ Phase 5: 备份文件清理 (Week 4)

### 当前状态
```
99-backup/ 目录包含:
├── 大量 .tgz 备份文件
├── audit-remediation-* 子目录
└── 总大小: 估计 XX MB
```

### 清理策略
```
保留策略:
├── 30天内: 全部保留
├── 30-90天: 压缩归档
└── 90天外: 删除验证后清理

操作:
1. 列出所有备份
2. 分类: 来源/日期/大小
3. 保留最近2个完整备份
4. 其余归档至外部存储
5. 删除目录中文件
```

### 执行
```bash
# 1. 扫描
du -sh 99-backup/

# 2. 列出
find 99-backup/ -name "*.tgz" -ls

# 3. 保留策略
#    - 保留: origin, philosophy, heaven 最终版
#    - 删除: 中间过程备份
```

---

## 📅 总体时间线

```
Week 1:  TODO 分类 + 批量处理
Week 2:  TODO 清理收尾 + 类型安全修复
Week 3:  测试覆盖 + 配置集中化
Week 4:  备份清理 + 验证 + 报告

总计: 4 周
```

```
Week 1: ████████░░░░░░░░░░░░░░░░
Week 2: ░░░░░░░███████░░░░░░░░░
Week 3: ░░░░░░░░░░░░░███████░░░░
Week 4: ░░░░░░░░░░░░░░░░░░░████
```

---

## 📊 资源需求

| 角色 | 周工时 | 总计 |
|------|--------|------|
| 开发者 | 20h | 80h |
| 审核 | 4h | 16h |
| 总计 | 24h/周 | 96h |

---

## ⚠️ 风险与应对

| 风险 | 影响 | 概率 | 应对 |
|------|------|------|------|
| TODO 清理破坏功能 | 进度+1周 | 中 | 保留分支，逐文件验证 |
| 依赖冲突 | 部署失败 | 低 | 测试环境先验证 |
| 备份误删 | 数据丢失 | 极低 | 外部存储备份 |
| 时间不足 | 计划延迟 | 高 | 分阶段交付 |

---

## ✅ 验收标准

| ISC | 验收条件 | 验证方法 |
|-----|----------|----------|
| ISC-001 | TODO < 50 | `grep -r "TODO" \| wc -l` |
| ISC-002 | 无 `as any` | `grep -r "as any" \| wc -l` |
| ISC-003 | 覆盖率 > 80% | pytest --cov |
| ISC-004 | 单一 requirements.txt | 文件检查 |
| ISC-005 | 99-backup 清理 | 目录大小 < 10MB |

---

## 📎 附录

### A. TODO 分布详情
(见审计报告)

### B. 类型安全问题清单
(见审计报告)

### C. 测试文件清单
(见审计报告)

---

_提案状态: 待审批_
_审批人: @Prime_

---

## 📝 自审记录 (Self-Review Log)

| 日期 | 审核人 | 状态 | 备注 |
|------|--------|------|------|
| 2026-02-17 | @Worker-Antigravity | DRAFT | 初始版本 |
| 2026-02-17 | @Worker-Antigravity | ✅ | 格式补全，完成 RFC 标准对齐 |

### 自审问题清单

| # | 问题 | 修复状态 |
|---|------|----------|
| 1 | 缺少 RFC ID | ✅ 已修复 |
| 2 | 缺少 Priority | ✅ 已修复 |
| 3 | 缺少 Deadline | ✅ 已修复 |
| 4 | Status 格式不标准 | ✅ 已修复 |

---## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
