---
Type: RFC
Status: DRAFT
Version: '1.0'
Owner: '@Worker-Droid'
Authority: 06-context/30-areas/rfc/README.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L3
---

> Meta-Mechanism Reference: 06-context/30-areas/rfc/active/rfc-discussion-to-protocol-mechanism-20260216.md

# RFC: 操作检查执行率仪表盘 (Pre-Execution Dashboard Protocol)

## 0. 形式化摘要 ≝

```
PreExecutionDashboard : Protocol
内涵  ≝ {MetricsCollection, RealTimeDisplay, AlertTrigger, TrendAnalysis}
外延  ≝ {d | d ∈ Dashboard ∧ monitors(PreExecutionChecklist)}
公理  ≝
    (D1) ∀metric ∈ Metrics: collect(metric) → store(TimeSeriesDB)
    (D2) thresholdBreach(alert) → notify(@GM) ∧ notify(@Keeper)
    (D3) trendDecline(team) → recommend(improvement)
前置  ⊣ {SIGMA M6, AuditFramework}
衍化  ⊢ {ImprovedCompliance, DataDrivenGovernance}
约束  📊 RECOMMENDED — 建议实现
```

---

## 1. 动机 (Motivation)

### 1.1 问题背景

Pre-Execution Checklist Protocol 和 File Deletion Safety Protocol 都需要监控执行情况，但目前缺乏统一的监控仪表盘。

### 1.2 设计目标

1. **可视化监控**：实时展示检查执行情况
2. **趋势分析**：识别执行率下降趋势
3. **告警机制**：触发阈值自动告警
4. **数据驱动**：为治理改进提供数据支撑

---

## 2. 提案 (Proposal)

### 2.1 仪表盘架构

```
┌─────────────────────────────────────────────────────────────────┐
│                  Pre-Execution Dashboard                        │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────┐ │
│  │ 执行率仪表       │  │ 违规统计         │  │ 趋势图        │ │
│  │ ████████████ 95%│  │ 警告: 3         │  │ ┌──┐         │ │
│  │ 目标: 95%       │  │ 违规: 0         │  │ │╱ ╲        │ │
│  └──────────────────┘  └──────────────────┘  │ │  ╲╱       │ │
│                                             │ └──┘         │ │
│  ┌──────────────────┐  ┌──────────────────┐  └──────────────┘ │
│  │ Worker排名       │  │ 操作类型分布     │                   │
│  │ @Worker-A: 98%  │  │ FILE_DEL: 45    │                   │
│  │ @Worker-B: 96%  │  │ FILE_MOD: 32    │                   │
│  │ @Worker-C: 92%  │  │ RFC_CREATE: 18  │                   │
│  └──────────────────┘  └──────────────────┘                   │
│                                                                  │
│  最后更新: 2026-02-16 14:30:00                               │
└─────────────────────────────────────────────────────────────────┘
```

### 2.2 核心指标

| 指标 | 描述 | 目标值 | 告警阈值 |
|:---|:---|:---:|:---:|
| **执行率** | 完成检查的次数/总操作数 | ≥95% | <90% |
| **通过率** | 检查通过的次数/执行总数 | ≥90% | <85% |
| **违规率** | 跳过检查的次数/总操作数 | ≤5% | >10% |
| **平均检查时间** | 每次检查的平均耗时 | ≤60s | >120s |

### 2.3 数据采集

```python
# 伪代码：数据采集
class ExecutionCollector:
    def record(self, operation_type: str, worker: str,
               check_completed: bool, duration: float):
        # 记录到时序数据库
        metrics.record(
            timestamp=now(),
            operation=operation_type,
            worker=worker,
            completed=check_completed,
            duration=duration
        )

    def calculate_metrics(self) -> DashboardMetrics:
        # 计算各项指标
        return DashboardMetrics(
            execution_rate=self.calc_rate("completed"),
            pass_rate=self.calc_rate("passed"),
            violation_rate=self.calc_rate("violated"),
            avg_duration=self.calc_avg("duration")
        )
```

### 2.4 告警规则

| 规则 | 条件 | 动作 |
|:---|:---|:---|
| **执行率低** | execution_rate < 90% | 通知@GM，标记团队 |
| **违规操作** | any violation | 记录并通知@Keeper |
| **检查超时** | avg_duration > 120s | 建议优化检查流程 |
| **Worker异常** | worker_rate < 80% | 个人辅导建议 |

### 2.5 页面设计

```
┌──────────────────────────────────────────────────────────────┐
│  🖥️ Pre-Execution Dashboard                    [刷新] [设置] │
├──────────────────────────────────────────────────────────────┤
│                                                              │
│  📊 核心指标 (KPI Cards)                                    │
│  ╔═══════════╦═══════════╦═══════════╦═══════════════╗  │
│  ║ 执行率    ║ 通过率     ║ 违规率     ║ 平均时间      ║  │
│  ║ 95.2% 🟢║ 92.1% 🟢 ║ 2.3% 🟢  ║ 45s 🟢        ║  │
│  ╚═══════════╩═══════════╩═══════════╩═══════════════╝  │
│                                                              │
│  📈 趋势图 (7天)                                            │
│  ┌────────────────────────────────────────────────────────┐  │
│  │ 100% ┤                        ╭──╮                  │  │
│  │  95% ┤              ╭───────╯  ╰──╮               │  │
│  │  90% ┤        ╭────╯               ╰──╮            │  │
│  │  85% ┤   ╭────╯                       ╰──╮         │  │
│  │  80% ┤───╯                                    ╰──╮   │  │
│  │       └────────────────────────────────────────→    │  │
│  │         2/10   2/12   2/14   2/16                 │  │
│  └────────────────────────────────────────────────────────┘  │
│                                                              │
│  📋 Worker 排行榜                                            │
│  ┌────────────────────────────────────────────────────────┐  │
│  │ # │ Worker      │ 执行率 │ 违规 │ 排名变化           │  │
│  │ 1 │ @Worker-A   │ 98%    │ 0    │ →                 │  │
│  │ 2 │ @Worker-B   │ 96%    │ 1    │ ↑                 │  │
│  │ 3 │ @Worker-C   │ 92%    │ 2    │ ↓                 │  │
│  │ 4 │ @Worker-D   │ 88% ⚠️ │ 3    │ ↓↓                │  │
│  └────────────────────────────────────────────────────────┘  │
│                                                              │
│  📊 操作类型分布                                            │
│  ┌───────────────┬─────────────┬─────────────────────────┐  │
│  │ FILE_DEL ████│ 45 (30%)    │ ████████████          │  │
│  │ FILE_MOD ███ │ 32 (21%)    │ █████████             │  │
│  │ RFC_CREATE██ │ 18 (12%)    │ ██████                │  │
│  │ CODE_MOD  ██ │ 25 (17%)    │ ███████              │  │
│  │ OTHER     ██ │ 30 (20%)    │ ████████             │  │
│  └───────────────┴─────────────┴─────────────────────────┘  │
│                                                              │
│  ⚠️ 最近告警                                                │
│  │ 14:30 @Worker-D 执行率 88% < 90% 阈值                  │
│  │ 14:15 FILE_DEL 引用检查未执行 → 已纠正                  │
│  │ 13:50 @Worker-C 检查超时 135s                          │
│                                                              │
└──────────────────────────────────────────────────────────────┘
```

---

## 3. 实施方案 (Implementation)

### 3.1 技术选型

| 组件 | 推荐方案 | 备选 |
|:---|:---|:---|
| **前端** | React + Recharts | Vue + ECharts |
| **后端** | FastAPI | Flask |
| **数据库** | SQLite (轻量) | InfluxDB (时序) |
| **部署** | 静态页面 + API | Docker |

### 3.2 文件结构

```
08-infrastructure/02-systems/dashboard/
├── README.md
├── api/
│   ├── main.py           # FastAPI 应用
│   └── metrics.py        # 指标计算
├── frontend/
│   ├── src/
│   │   ├── App.tsx       # 主应用
│   │   ├── components/   # 组件
│   │   └── pages/        # 页面
│   └── package.json
└── data/
    └── metrics.db        # SQLite 数据库
```

### 3.3 实施计划

| 阶段 | 任务 | 工时 |
|:---|:---|:---|
| **Phase 1** | 基础架构搭建 (API + DB) | 2h |
| **Phase 2** | 前端仪表盘界面 | 3h |
| **Phase 3** | 数据采集集成 | 2h |
| **Phase 4** | 告警机制 | 1h |
| **Phase 5** | 测试与部署 | 1h |

---

## 4. 与现有系统的关系 (Relationship Analysis)

### 4.1 与 Pre-Execution Checklist Protocol 的关系

| 对比项 | Pre-Execution Checklist | 本协议 |
|:---|:---|:---|
| **定位** | 操作门禁 | 监控仪表盘 |
| **关系** | 本协议提供数据采集对象 | 本协议提供执行可视化 |

### 4.2 与 SIGMA M6 的关系

- 本协议**实现** SIGMA M6 (Observability) 的指标采集
- 复用 Audit Framework 的日志结构

### 4.3 与 Soul Interface 的关系

- 仪表盘**展示**各 Worker 的执行情况
- **不涉及**权限变更，仅作监控

---

## 5. 验收标准 (Acceptance Criteria)

- [ ] Dashboard 页面可访问
- [ ] 实时展示执行率、通过率、违规率
- [ ] Worker 排行榜功能正常
- [ ] 趋势图显示 7 天数据
- [ ] 告警阈值触发通知
- [ ] 与 Pre-Execution Checklist 集成

### 5.1 量化指标

| 指标 | 目标值 |
|:---|:---|
| 页面加载时间 | ≤ 2s |
| 数据更新延迟 | ≤ 5s |
| 告警响应时间 | ≤ 10s |

---

## 6. 成本与收益分析

### 6.1 成本

| 成本项 | 估算 |
|:---|:---|
| 开发工时 | 8-10h |
| 维护成本 | 低 (轻量方案) |
| 基础设施 | 无额外成本 (本地运行) |

### 6.2 收益

| 收益项 | 说明 |
|:---|:---|
| **提高合规性** | 可视化监控提高执行率 |
| **快速发现问题** | 实时告警快速响应 |
| **数据驱动改进** | 趋势分析指导改进方向 |
| **团队激励** | 排行榜促进良性竞争 |

---

## 7. 附录 (Appendix)

### 7.1 参考资料

- `rfc-pre-execution-checklist-protocol-v1-20260216.md` — 操作检查协议
- `rfc-file-deletion-safety-protocol-v1-20260216.md` — 文件删除安全协议
- `rfc--audit-framework--20260216.md` — 审计框架
- `rfc--sigma-framework--m5-m8-integration--20260216.md` — SIGMA 框架

### 7.2 扩展计划

| 阶段 | 功能 |
|:---|:---|
| **v1.1** | 多维度分析 (按操作类型/时间/Worker) |
| **v1.2** | 自定义告警规则 |
| **v2.0** | 集成到 Web UI |

---

*"看不见的数据是沉睡的资产，让仪表盘唤醒它。"*

_— @Worker-Droid, 2026-02-16_

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
