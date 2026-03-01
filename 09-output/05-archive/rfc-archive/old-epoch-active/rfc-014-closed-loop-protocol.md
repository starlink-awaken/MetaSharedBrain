---
Type: RFC
Status: DRAFT
Strategy: Sovereignty
Pack: CORE-PRIMITIVES
Version: 1.0
Owner: '@Worker-Antigravity'
Created: 2026-02-19
ID: RFC-014
Layer: L3
Authority: 06-context/INDEX.md
---


# RFC-014: Mandatory Closed-Loop Execution & Meta-Review Protocol

## 1. 摘要 (Summary)
本 RFC 旨在建立 SharedBrain 的“终极闭环执行”与“第三方元评价”机制。任何任务的开启与结束都必须脱离单一角色设定，通过多维视角评估与愿景的对齐度。同时，强制执行 7 阶段项目生命周期流程。

## 2. 七阶段强制流程 (The 7-Stage Mandatory Flow)
所有任务（不论来源）必须严格遵守以下物理路径，严禁跳步：
1. **立项调研 (Research)**: 评估必要性、可行性及与 S3 熵减公理的关联。
2. **正式提案 (Proposal)**: 提交 RFC 或任务书，通过 `ConsensusEngine` 初审。
3. **构建项目组 (Team Building)**: 由 `WorkerAllocator` 基于 CCI 与 EU 余额动态指派。
4. **任务执行 (Execution)**: 受 `ProxyTrap` 与 `Micro-Governor` 全程审计。
5. **验收与归档 (Acceptance & Archiving)**: 3PC 最终提交，物理合入主干并进入 cold_storage。
6. **复盘与考核 (Retro & Evaluation)**: 触发 `HiveMetrics` 更新 CCI 指标。
7. **机制迭代 (Mechanism Evolution)**: 提取本次执行的“教训签名”，更新 L2 规范。

## 3. 第三方元评价机制 (Meta-Review Protocol)
### 3.1. 执行前自审 (Pre-Action)
Worker 在 `open_trap` 触发前，必须生成一份 `intent_alignment_report`：
- **视角**: 站在架构师、安全官、审计师视角。
- **判断**: 偏离度 > 20% 时，强制将任务挂起并回退给发布者 review。

### 3.2. 执行后复盘 (Post-Action)
任务完成后，Worker 必须生成 `result_impact_analysis`，对比“预期收益”与“实际增益（Coherence Gain）”。

## 4. 实施策略
- **Middleware**: 在 `ils-core.py` 中强制注入 `meta_review_guard`。
- **Profile Hardening**: 在所有 `@worker-*.md` 中增加“流程合规性”硬约束。

## 5. 验收标准
- [ ] 任何跳过“立项调研”直接进入“代码编写”的尝试均被 `Governor` 阻断。
- [ ] 任务结束后未进行“复盘考核”的 Agent 将无法领取下一个任务（EU 冻结）。

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
