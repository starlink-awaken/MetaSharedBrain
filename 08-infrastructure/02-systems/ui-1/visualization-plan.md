---
Type: Document
Status: ACTIVE
Version: 1.0
Owner: '@System'
Created: 2026-02-20
Layer: L4
Authority: 08-infrastructure/INDEX.md
---

# SharedBrain 全景可视化平台实施计划

## 概述

将现有Dashboard扩展为全景神经指挥中心，实现SharedBrain所有核心系统的实时可视化。

## 当前状态

- ✅ 基础Dashboard已运行 (localhost:3002)
- ✅ Tailwind CSS问题已修复
- ✅ 后端API正常工作
- ❌ 仅显示4个组件状态

## 目标状态

完整的全景可视化平台，包含8大模块：
1. 系统健康总览
2. 事件流监控
3. Matrix关系图谱
4. Phase3质量门禁
5. Skill技能矩阵
6. 记忆同步状态
7. 治理合规面板
8. 审计日志流

---

## 实施计划

### Phase 1: 扩展后端API

**新增API端点：**

| 端点 | 功能 | 数据源 |
|------|------|--------|
| `/api/phase3/gates` | Phase3门禁状态 | phase3/gate/models.py |
| `/api/skills` | 技能矩阵 | skillforge/registry/ |
| `/api/memory/sync` | 记忆同步状态 | memory/sync_manager.py |
| `/api/events/stream` | 事件流数据 | event_log.db |
| `/api/governance/compliance` | 治理合规 | governance/health_manager.py |
| `/api/pulse/history` | 脉冲历史 | event_log.db |

### Phase 2: 新增前端组件

```
src/
├── components/
│   ├── dashboard/
│   │   ├── HealthOverview.tsx      # 整体健康度
│   │   ├── PulseCard.tsx          # 神经脉冲
│   │   ├── MatrixCard.tsx         # Matrix一致性
│   │   ├── GovernanceCard.tsx    # 治理合规
│   │   ├── EventStream.tsx       # 事件流监控
│   │   ├── Phase3Gates.tsx       # 质量门禁
│   │   ├── SkillMatrix.tsx       # 技能矩阵
│   │   ├── MemorySync.tsx        # 记忆同步
│   │   ├── AuditLog.tsx          # 审计日志
│   │   └── Navigation.tsx        # 侧边导航
│   └── graph/
│       └── FullMatrixGraph.tsx    # 全局关系图谱
```

### Phase 3: 页面布局

采用侧边栏 + 主内容区布局：

```
┌──────────────────────────────────────────────────────────────┐
│  Header (60px)                                              │
├────────┬───────────────────────────────────────────────────┤
│        │                                                    │
│ Side   │  Main Content Area                                │
│ Nav    │  ┌─────────────────────────────────────────────┐  │
│ (200px)│  │ Dynamic Content Based on Selection          │  │
│        │  │ - Overview (current)                       │  │
│ - 总览 │  │ - Matrix Graph                             │  │
│ - Matrix│  │ - Events                                  │  │
│ - 事件 │  │ - Phase3                                  │  │
│ - Phase3│  │ - Skills                                  │  │
│ - 技能 │  │ - Memory                                  │  │
│ - 记忆 │  │ - Governance                              │  │
│ - 治理 │  │ - Audit                                   │  │
│        │  └─────────────────────────────────────────────┘  │
└────────┴───────────────────────────────────────────────────┘
```

### Phase 4: 实时更新

使用React Query或SWR实现：
- 5秒轮询更新关键指标
- 事件流实时推送
- WebSocket连接（可选）

---

## 优先级排序

| 优先级 | 模块 | 工作量 | 价值 |
|--------|------|--------|------|
| P0 | 扩展后端API | 2h | 高 |
| P0 | 事件流监控 | 3h | 高 |
| P0 | Phase3门禁 | 2h | 高 |
| P1 | 技能矩阵 | 2h | 中 |
| P1 | 记忆同步 | 1h | 中 |
| P1 | 治理合规 | 2h | 中 |
| P2 | 审计日志 | 1h | 低 |
| P2 | 全局图谱扩展 | 4h | 高 |

---

## 验收标准

1. Dashboard显示所有8个模块
2. 数据实时从真实数据源获取
3. 页面加载时间 < 2s
4. 响应式布局支持移动端
5. 深色主题正确显示
