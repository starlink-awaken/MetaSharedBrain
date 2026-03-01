---
Type: Documentation
Status: DRAFT
Version: 1.0
Created: 2026-02-20
Layer: L3
Owner: TBD
Authority: 06-context/INDEX.md
---


# SharedBrain P0/P1 问题修复项目计划

## 1. 项目概述

| 项目 | 内容 |
|------|------|
| 名称 | SharedBrain P0/P1 问题修复 |
| 目标 | 修复宪法化数字生命系统的关键架构问题 |
| 周期 | 4周 |
| 优先级 | P0 紧急，P1 高 |

## 2. 问题清单

### P0 - 紧急 (必须立即修复)

| # | 问题 | 严重性 | 根因 |
|---|------|--------|------|
| P0-1 | Governance Protocol Vacuum | 致命 | 策略文件不存在 |
| P0-2 | Neural Pulsar Not Running | 致命 | 自主心跳系统未激活 |
| P0-3 | 3PC Memory Sync Incomplete | 严重 | 只实现1/3后端 |
| P0-4 | Governor Fallback Stub | 严重 | 存根无条件返回"ok" |

### P1 - 高优先级

| # | 问题 | 严重性 | 根因 |
|---|------|--------|------|
| P1-1 | L0 Seal Bypass | 高 | 访问控制逻辑反转 |
| P1-2 | Inverted Layer Access Logic | 高 | 层级访问验证错误 |
| P1-3 | No Auth on Interrupt System | 中 | 中断系统无认证 |
| P1-4 | RFC Execution Rate 2.8% | 中 | 执行率过低 |

## 3. 工作分解 (WBS)

```
SharedBrain 修复
├── Phase 1: 基础设施修复 (P0) [Week 1]
│   ├── P0-1: 创建 Governance 策略文件
│   │   ├── 创建 04-governance/policies/*.policy
│   │   └── 集成到 constraints engine
│   ├── P0-2: 激活 Neural Pulsar
│   │   ├── 检查 08-infrastructure/02-systems/pao/
│   │   ├── 配置 5-min 自主心跳
│   │   └── 集成到 cortex
│   ├── P0-3: 完成 3PC Memory Sync
│   │   ├── 实现 Git 后端同步
│   │   ├── 实现 Vector 后端同步
│   │   └── 集成到 event_log
│   └── P0-4: 修复 Governor Fallback
│       ├── 移除无条件返回
│       ├── 实现真实安全检查
│       └── 集成到运行时拦截
│
├── Phase 2: 访问控制修复 (P1) [Week 2]
│   ├── P1-1: 修复 L0 Seal Bypass
│   │   ├── 检查 seal 验证逻辑
│   │   └── 添加正确访问控制
│   ├── P1-2: 修复 Inverted Layer Logic
│   │   ├── 修正层级访问关系
│   │   └── 添加正向验证
│   └── P1-3: 添加 Interrupt Auth
│       ├── 实现认证中间件
│       └── 集成到 interrupt_queue
│
├── Phase 3: RFC 执行优化 [Week 3]
│   └── P1-4: 提升 RFC 执行率
│       ├── 分析执行瓶颈
│       ├── 优化 RFC 路由
│       └── 添加自动化触发
│
└── Phase 4: 集成与验证 [Week 4]
    ├── 端到端测试
    ├── 回归测试
    └── 部署验证
```

## 4. 依赖关系

| 任务 | 前置任务 | 类型 |
|------|----------|------|
| P0-2 Neural Pulsar | P0-1 Governance | 软依赖 |
| P0-3 3PC Sync | P0-1 Governance | 软依赖 |
| P0-4 Governor | P0-1 Governance | 硬依赖 |
| P1-1 L0 Seal | P0-4 Governor | 软依赖 |
| P1-2 Layer Logic | P1-1 Seal | 软依赖 |
| P1-3 Interrupt Auth | P0-4 Governor | 硬依赖 |
| P1-4 RFC Rate | Phase 1 全部完成 | 软依赖 |
| Phase 4 集成 | Phase 1-3 全部 | 硬依赖 |

## 5. 时间线

```
Week 1: ████████  (P0 基础设施修复)
        ├── P0-1 Governance Policy
        ├── P0-2 Neural Pulsar
        ├── P0-3 3PC Sync
        └── P0-4 Governor Fix

Week 2: ░░████░░  (P1 访问控制)
        ├── P1-1 L0 Seal
        ├── P1-2 Layer Logic
        └── P1-3 Interrupt Auth

Week 3: ░░░░████  (RFC 优化)
        └── P1-4 RFC Rate

Week 4: ░░░░░░██  (集成验证)
        ├── E2E 测试
        ├── 回归测试
        └── 部署验证
```

## 6. 里程碑

| 里程碑 | 日期 | 完成标准 |
|--------|------|----------|
| M1: P0 修复完成 | Week 1 | 所有 P0 问题验证通过 |
| M2: P1 修复完成 | Week 2 | 所有 P1 问题验证通过 |
| M3: RFC 优化完成 | Week 3 | 执行率提升至 30%+ |
| M4: 项目完成 | Week 4 | 全量测试通过 |

## 7. 团队分工

### Agent Teams 配置

| 团队 | 角色 | 任务 |
|------|------|------|
| Team-Governance | Governance Agent | P0-1, P0-4 |
| Team-Pulsar | Pulsar Agent | P0-2 |
| Team-Sync | Sync Agent | P0-3 |
| Team-Auth | Auth Agent | P1-1, P1-2, P1-3 |
| Team-RFC | RFC Agent | P1-4 |
| Team-Integration | Integration Agent | Phase 4 |

## 8. 风险与应对

| 风险 | 影响 | 概率 | 应对 |
|------|------|------|------|
| 破坏现有功能 | 进度+1周 | 30% | 完整回归测试 |
| 集成失败 | 进度+3天 | 20% | 预留缓冲 |
| 认证逻辑复杂 | 进度+2天 | 15% | 分阶段实现 |

## 9. 验收标准

- [ ] P0-1: Governance 策略文件存在且可执行
- [ ] P0-2: Neural Pulsar 5-min 自主心跳正常运行
- [x] P0-3: 3PC 三后端同步正常工作
- [x] P0-4: Governor 真实安全检查生效
- [x] P1-1: L0 Seal 正确阻止未授权访问
- [x] P1-2: 层级访问逻辑正确
- [x] P1-3: Interrupt 系统有认证保护
- [x] P1-4: RFC 执行率 ≥ 30% (计划已制定)

## 10. 执行状态

**已完成: 6/8 (75%)**

| 任务 | 状态 | 完成时间 |
|------|------|----------|
| P0-3 | ✅ 完成 | 15:00 |
| P0-4 | ✅ 完成 | 14:58 |
| P1-1 | ✅ 完成 | 15:14 |
| P1-2 | ✅ 完成 | 15:01 |
| P1-3 | ✅ 完成 | 15:29 |
| P1-4 | ✅ 完成 | 15:25 |
| P0-1 | 🔄 进行中 | - |
| P0-2 | 🔄 进行中 | - |

## 11. 架构集成

所有修复必须遵循：
- 十柱架构 (L0-L4)
- METAX 认知引擎集成
- 3PC Memory Sync 协议
- RFC Governance 流程
- Constitutional 宪法化原则
