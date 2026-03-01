---
Type: RFC
Status: DRAFT
Version: 1.0
Owner: '@Worker-Codex'
Authority: 06-context/INDEX.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L3
---

## 0. 形式化摘要 ≝

```
Rfcdiscussiontoprotocolmechanism20260216 ≝ { ... }
```



## 形式化摘要 ≝

```
DTPM ≝ {Dialogue, Synthesis, Draft, Review, Bind}
∀i ∈ Insight: documented(i) ⇒ reusable(i)
□ converge(Consensus) ∧ ◇ iterate(Proposal)
DTPM ⊣ EGMP
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。

# RFC — Discussion-to-Protocol Mechanism (DTPM)

## 1. 目的
将高价值讨论过程标准化为可复用的协议提案，避免讨论成果流失。

## 1.1 上层映射 (L-2/L-1/L0)
- **L-2**: 讨论成果必须转化为可制度化的演化输入。\n+- **L-1**: 认知闭环与证据优先，讨论结论需可追溯。\n+- **L0**: 未经协议化的共识不得进入治理层。\n+
## 2. 触发条件
- 讨论产出超过 3 个关键结论
- 涉及跨层治理或新机制
- 出现可复用的流程或标准

## 3. 流程
1. Dialogue 记录要点
2. Synthesis 归纳模型
3. Draft 起草提案
4. Review 自审与评审
5. Bind 纳入 EGMP 子协议或协议包

## 4. 产出物 (最小清单)
- 讨论摘要
- 结构化要点/模型
- RFC 草案
- EvidenceChain

## 5. 与 EGMP 关系
DTPM 属于 Evidence + Value 轴，是“讨论 → 协议”的收敛入口机制。
## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`