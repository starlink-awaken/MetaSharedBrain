---
Type: Knowledge
Status: DRAFT
Owner: '@Worker-Antigravity'
Created: '2026-02-18'
Version: 1.0
Layer: L3
Authority: 06-context/INDEX.md
---


# 🌀 Skill-Insight：给 Agent 装上"后视镜"，让Skills开始进化

## 0. 形式化摘要 ≝

```
SkillInsight ≝ { Observability, Evaluation, Attribution, Management }
∀s ∈ Skills: status(s) ⊢ verifiable(s) ∧ optimized(s)
Insight ⊣ { Accuracy, Latency, TokenCost, Security }
```

## 1. 形式化接口

- **Input**: Agent 执行日志、工具调用记录、Skill 定义。
- **Output**: 评估得分、失败归因报告、多版本对比热图。
- **Mapping**: 与 SharedBrain 的 `Matrix 2.0` (感知) 和 `Cortex Pulse` (闭环) 高度对齐。

## 2. 自然语言说明

### 核心痛点
- **过程黑盒**: 只能看到 Agent 做了什么，看不清做得怎么样（效率、成本、价值）。
- **凭感觉优化**: 缺乏量化指标，无法判断 Skill 优化是否真的生效。
- **管理混乱**: 类似无分类的下载文件夹，多版本难以追溯。

### SkillInsight 的解法
- **多维度对比**: 基于准确率、时延、Token 消耗、安全四个黄金指标。
- **智能裁判**: 自动评分并进行失败归因（区分是模型弱还是 Skill 写得差）。
- **统一管理**: 版本控制与跨框架适配（适配 OpenCode, ClaudeCode 等）。
- **零侵入部署**: 采用透明代理技术，无感接入。

### 对 SharedBrain 的启发
- **SkillForge 2.0 增强**: 引入“失败归因”逻辑，当技能编译失败时自动提供修复建议。
- **Matrix 联动**: 将 4 个黄金指标引入 Matrix 的 `actual_state` 计算。
