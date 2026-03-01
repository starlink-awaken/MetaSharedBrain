---
Type: Knowledge
Status: DRAFT
Version: 1.0
Owner: '@Worker-Antigravity'
Created: 2026-02-19
Layer: L3
Quality-Assessment: High
Authority: 06-context/INDEX.md
---

# Knowledge: System 2 Reasoning in LLMs

## L0: Formal Logic
System 2 Reasoning 的核心逻辑在于从“概率预测（System 1）”向“逻辑验证（System 2）”的转变。其形式化表达为：$Reasoning(Goal) = \sum_{i=1}^{n} (Generate(Step_i) \times Verify(Step_i))$。它通过长周期的链式思考与自我博弈（Self-Play）减少幻觉并提升决策的确定性。

## L1: Interface & Implementation
- **Reasoning Chain**: 支持多步推导与回溯（Backtracking）。
- **Verification Loop**: 每一个生成步骤都由独立的评估器（Verifier）进行一致性校验。
- **Cognitive Load**: 通过异步并行推理降低主进程的延迟感知。

## L2: Narrative & Cortex Evolution
### Deliberative Thinking
在 SharedBrain 中，这一模式直接增强了 **Cortex** 处理复杂重构任务的能力。系统不再仅仅给出首选答案，而是进入“深度搜索模式”，权衡多种架构选项。
- **Self-Correction**: 识别并修正逻辑推理中的早期偏差。
- **Strategic Planning**: 为 Phase 20 的模拟退火优化提供稳定的逻辑支点。
