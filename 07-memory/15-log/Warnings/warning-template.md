---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 07-memory/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L4
Constraint: REQUIRED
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



# 警告记录模板 (WARNING Template)

> **Status**: Template
> **Version**: 1.0
> **Created**: 2026-02-13
> **Created By**: @Worker-VSCode
> **Authority**: `Standards/SessionContinuity.md` §4 (状态快照)

---

## 使用说明

WARNING 记录用于记录**非违规但需要注意**的异常情况，帮助系统识别潜在问题并提前干预。与 Violation Log (违规日志) 不同，WARNING 不触发惩戒机制，仅作提醒和改进参考。

**何时使用**:

- 协议偏离但未造成实际影响
- 潜在风险需要关注
- 资源使用接近阈值
- 流程执行不够高效但可接受

**命名规范**: `Warning_{日期}_{简要描述}.md`，例如 `Warning_20260213_Token_Near_Threshold.md`

---

## 警告记录表 (Warning Log)

| #     | 时间             | 发布者      | 严重度   | 问题描述     | 影响范围          | 建议措施       | 处理状态         | 处理者      |
| :---- | :--------------- | :---------- | :------- | :----------- | :---------------- | :------------- | :--------------- | :---------- |
| W-001 | YYYY-MM-DD HH:MM | @Worker-XXX | L1/L2/L3 | 简短描述问题 | 受影响的系统/角色 | 建议采取的措施 | PENDING/RESOLVED | @Worker-YYY |

**严重度说明**:

- **L1 (轻度)**: 轻微偏离，无需立即处理，记录备查
- **L2 (中度)**: 需要关注，建议在 24 小时内评估
- **L3 (重度)**: 需要尽快处理，可能升级为 Violation

---

## 详细信息 (Details)

### W-001: [警告标题]

**发生时间**: YYYY-MM-DD HH:MM
**发布者**: @Worker-XXX
**严重度**: L1/L2/L3

**问题描述**:

- 详细说明发生了什么
- 在什么环境下发生
- 当前观察到的症状

**影响范围**:

- 影响的系统模块
- 影响的角色或 Worker
- 可能的连锁影响

**建议措施**:

1. 短期应对措施 (立即可执行)
2. 中期改进措施 (需要协调多方)
3. 长期预防措施 (系统性改进)

**参考资料**:

- 相关标准/协议文档
- 类似历史案例
- 相关 RFC 或待办项

**处理记录**:

- YYYY-MM-DD: @Worker-YYY 已确认警告
- YYYY-MM-DD: 采取措施 X，状态更新为 RESOLVED

---

## 统计与趋势 (Statistics & Trends)

> 每月更新一次

| 月份    | 总警告数 | L1  | L2  | L3  | 已解决 | 待处理 | 升级为 Violation |
| :------ | :------: | :-: | :-: | :-: | :----: | :----: | :--------------: |
| 2026-02 |    0     |  0  |  0  |  0  |   0    |   0    |        0         |

**常见警告类型**:

- [ ] Token 使用接近阈值
- [ ] 会话时长超过建议值
- [ ] 协议步骤跳过 (非关键)
- [ ] 文件命名不规范 (可读但不标准)
- [ ] 状态同步延迟

---

_"警告不是惩罚，而是系统的自我保护机制。"_
