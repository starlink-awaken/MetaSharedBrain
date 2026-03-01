---
Status: ACTIVE
Strategy: Cognition
Pack: ARGUS-v1
Version: 1.0
Owner: '@Worker-Carrier'
Authority: .conductor/tracks/visual_gravity_3d_20260226/spec.md
Created: "2026-02-26"
Updated: "2026-02-26"
Layer: L3
Constraint: RECOMMENDED
Type: RFC
ID: RFC--VISUAL
---

# RFC: 视觉重力架构与实时遥测映射 (Visual Gravity & Real-time Telemetry UX)

## 0. 元数据

- **RFC ID**: rfc--visual-gravity-telemetry-mapping--20260226
- **提议者**: @Worker-Carrier
- **状态**: APPROVED
- **影响层级**: L4 (产出层 - 视觉与展示)

## 1. 问题陈述

随着 SharedBrain 核心层级和文件的指数级增长，单一的文本 Dashboard 已无法满足对系统全局健康度的感知：
- **感知滞后**: 仅靠 `./brain dashboard` 的数值很难直观发现异常的“热点区域”。
- **层级模糊**: 不同层级文件（L0 vs L4）在逻辑展示上缺乏视觉区分度。
- **孤岛可见性**: 难以快速定位那些缺乏入链的“孤岛文件”。

## 2. 提议方案

### 2.1 视觉重力 (Visual Gravity) 架构
- **质量 (Mass)**: 根据文件重要性（层级、入链数、更新频率）赋予每个节点“视觉质量”。
- **重力 (Gravity)**: 高质量节点（如 L0 核心、Active Tracks）产生强大的引力，自动吸引关联的 L1-L4 文件聚拢。
- **排斥力**: 互不相关的逻辑模块之间产生排斥，形成清晰的视觉分群。

### 2.2 遥测 3D 映射
- **热图叠加**: 将系统负载、报错率、熵值等遥测指标动态映射为节点颜色（红/蓝偏移）。
- **时序轨迹**: 记录文件的演化路径，展示系统知识生长的“年轮”。
- **直接交互**: 允许用户在 3D 图谱中直接点击节点，触发相应的 `./brain context` 命令。

## 3. 备选方案

- **仅 2D 拓扑**: 虽开发容易，但在处理 >1000 节点时会发生严重的视觉重叠。
- **静态文档图**: 无法反映系统运行时的实时波动。

## 4. 影响分析

- **认知负荷**: 显著降低理解复杂逻辑链条的难度。
- **性能**: 3D 渲染可能对资源受限环境不友好（建议提供降级版 2D 视图）。
- **交互**: 极大地提升了“导航/找回”的效率。

## 5. 实施计划

1. **核心渲染引擎选型**: 评估 Three.js 或 D3-Force 3D 方案。
2. **遥测数据总线建立**: 将 `./brain health` 的输出标准化为图谱格式。
3. **原型开发**: 在 `09-output/` 中实现基础图谱展示。

## 6. 战略董事会分析 (B.D.S.K.)

*   **Sage (战略)**: 对齐 Rule-A（审美法则）。这不仅是 UI 改进，而是将系统的“内在秩序”以“外在美学”的形式呈现，实现高对称性的数字化身。
*   **Builder (技术)**: 必须引入“异步渲染”和“计算分离”。MVP 应明确为“静态 SVG 引力图生成器”，并在 09-output/ 验证。
*   **Devil (风险)**: 防止“信息过载”。仅对当前焦点路径 (Focus Path) 执行实时模拟，背景节点采用静态布局并引入“视口裁剪”。
*   **Keeper (运维)**: 引入“视觉重力常数 (G_const)”，允许 @Prime 调节图谱紧凑度。图谱节点 ID 必须与 UUID 强对齐，支持演化历史回溯。

---

*Link: [.conductor/tracks/visual_gravity_3d_20260226/index.md](../../../../.conductor/tracks/visual_gravity_3d_20260226/index.md)*

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
