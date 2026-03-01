---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 04-governance/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L2
---


---


## 0. 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---


# ✍️ Protocol D: Etch (知识刻蚀)
**Protocol ID**: D
**Last Updated**: 2026-02-11
**Related Amendment**: Amendment_02_ShadowInterrogator (Adversarial Extraction)

---

## 1. 目的 (Purpose)

Protocol D (Etch) 是 SharedBrain 的知识沉淀协议，用于：
1. **知识刻蚀**: 将隐性知识转化为显性文档
2. **模式识别**: 识别反复出现的模式
3. **对抗提取**: 通过 Shadow Interrogator 强制显性化隐性知识

## 2. 触发条件 (Triggers)

| 触发类型    | 条件                                | 优先级 |
| :---------- | :---------------------------------- | :----: |
| Shadow 触发 | 用户反馈 "逻辑不对", "太肤浅"       |   P1   |
| 模式识别    | 同一问题出现 3 次以上               |   P2   |
| 手动触发    | 用户输入 `/etch` 或 "沉淀知识"      |   P1   |
| Gap 补全    | 之前记录了 Unresolved Knowledge Gap |   P1   |

## 3. 对抗式提取 (Adversarial Extraction)

根据 Amendment_02_ShadowInterrogator，当触发 Shadow Interrogator 时执行：

### 3.1 Shadow Interrogator 模式

**触发条件**:
- High-Valued Negative Signals (逻辑错误、背景缺失、价值判断)

**行为准则**:
1. **No Apology**: 不说 "Sorry"
2. **Socratic Challenge**: 使用反问句
3. **Root Cause Analysis**: 追问逻辑源头

**示例对话**:
```
Devil: "你说'逻辑不对'，具体是哪个推理步骤有问题？"
User: "第三步的假设不成立"
Devil: "为什么你觉得这个假设不成立？有什么反例吗？"
```

### 3.2 逃生舱 (Escape Hatch)

**触发条件**:
- 用户说 "Just fix it", "Later", "No time", "让我想想"

**冷却期**: 24 小时内不再自动触发 Shadow 模式

### 3.3 升级机制

**触发条件**:
- 用户说 "继续分析", "Deep dive this"

**限制**: 每次升级最多 3 轮追问

## 4. 知识刻蚀模板

### 4.1 标准刻蚀
```markdown
## [主题]

### 核心洞察
[一句话总结]

### 详细论证
1. [论点1]
2. [论点2]
3. [论点3]

### 背景/前提
- [前提1]
- [前提2]

### 适用场景
- [场景1]
- [场景2]

### 潜在风险
- [风险1]
- [风险2]
```

### 4.2 对抗式刻蚀 (Shadow Mode)
```markdown
## [主题] - Shadow Extract

### 用户原始反馈
"太肤浅了" / "逻辑不对"

### 深度追问
1. Q: "具体哪里肤浅？" A: ...
2. Q: "假设不成立的证据？" A: ...
3. Q: "反例是什么？" A: ...

### 显性化结论
[最终提炼出的隐性知识]

### 关联 Pattern
- [Pattern 引用]
```

## 5. 输出产物 (Outputs)

| 类型         | 路径                             | 说明       |
| :----------- | :------------------------------- | :--------- |
| 知识文档     | `Memories/Knowledge/`            | 刻蚀的知识 |
| Pattern 捕获 | `Memories/Learnings/Patterns.md` | 识别的模式 |
| Gap 记录     | `Tasks/Active_Sprint.md`         | 未解决问题 |

## 6. 检查清单 (Checklist)

- [ ] 核心洞察已提炼
- [ ] 背景前提已明确
- [ ] 适用场景已界定
- [ ] 潜在风险已识别
- [ ] 用户确认内容

---

*Protocol D - Etch*
*Managed by @Keeper*
*Shadow Mode: Interrogator*