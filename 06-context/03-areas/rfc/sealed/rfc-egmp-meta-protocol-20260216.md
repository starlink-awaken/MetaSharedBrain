---
Type: RFC
ID: RFC-EGMP
Status: DRAFT
Strategy: Sovereignty
Pack: GOVERNANCE-v1
Version: 1.0
Owner: '@Worker-Codex'
Authority: 06-context/INDEX.md
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L3
---


## 0. 形式化摘要 ≝

```
Rfcegmpmetaprotocol20260216 ≝ { ... }
```



## 形式化摘要 ≝

```
EGMP ≝ {Flow, Evidence, Authority, Value}
∀c ∈ Change: traceable(c) ∧ reviewable(c) ∧ reversible(c)
∃e: Evidence(e) ∧ binds(e, c)
□(authority_chain(c) ∧ boundary_respected(c))
◇(evolve(System) ∧ improve(Governance))
EGMP ⊢ {ELP, Incubation, Review, Closure}
EGMP ⊣ {L-2 MetaVision, L-1 Philosophy, L0 MetaRules}
EGMP ⊢ ResponsibilityChain
EGMP ⊕ {UnboundedChange, UnverifiableDecision}
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。

# RFC — Evolution Governance Meta-Protocol (EGMP)

## 0. 摘要 (Abstract)
EGMP 是 SharedBrain 的演化治理元协议，定义系统从“变化需求”走向“可控演化”的**最高层抽象**。它提供四大治理轴（变更流、证据流、权限边界、价值责任），并向上锚定 L-2/L-1/L0 的元规则，向下派生四类子机制：**演化闭环协议（ELP）**、**提案孵化机制（Incubation）**、**评审升级机制（Review）**、**落地闭环机制（Closure）**。

---

## 1. 背景与动机
- 现有治理协议分散，缺少统一的上层抽象。
- 各流程机制未形成共享的“演化逻辑骨架”。
- 缺少系统级的证据链与权力边界的统一约束。

EGMP 旨在提供统一框架，使所有演化机制具备一致的逻辑起点与约束。

---

## 2. 上层映射 (L-2 / L-1 / L0)

### 2.1 L-2（元愿景/元存在）
- **演化必然性**：变化不可避免，必须治理。
- **系统自我演化**：系统必须具备自我校验与自我优化能力。

### 2.2 L-1（哲学框架）
- **闭环认知**：所有行动必须闭环。
- **可验证性优先**：证据链高于直觉与权威。

### 2.3 L0（天道/约束层）
- **权力边界**：跨层变更必须有授权链。
- **审计不等于修改**：跨层审计≠跨层修改。
- **回滚约束**：任何变更必须可回退。

### 2.4 责任传导 (Responsibility Chain)
```
L0 原则 → L2 标准 → L3 机制 → L4 执行
责任必须自上而下明确传导，任何执行偏差必须可追溯到对应标准条款。
```

### 2.5 上层锚定引用 (Anchors)
- L-2: `00-origin/INDEX.md`
- L-1: `01-philosophy/INDEX.md`
- L0: `02-heaven/03-constraint/meta-rules.md`

---

## 3. 元协议四轴 (Meta-Axes)

### 3.1 变更流轴 (Change Flow)
定义变化从发现到复盘的全链路路径：
```
Discover → Frame → Propose → Review → Implement → Verify → Feedback → Retrospect
```

### 3.2 证据流轴 (Evidence Flow)
- 每一阶段必须生成**输入证据 / 决策证据 / 输出证据**。
- 证据必须可追溯、可引用、可审计。

### 3.3 权限边界轴 (Authority & Boundary)
- Authority 必须指向当前层级的 INDEX。
- 任何跨层变更需明确授权链。
- 违反边界的提案必须进入 “例外审议”。

### 3.4 价值责任轴 (Value & Accountability)
- 每次变更必须包含**价值假设**与**责任归属**。
- 执行与复盘必须进入评价体系，形成权重反馈。

---

## 4. 下推映射 (子协议体系)

EGMP 作为总纲，下推四个核心子协议：

| 子协议 | 作用 | 覆盖轴 |
|:---|:---|:---|
| **ELP** 演化闭环协议 | 从问题到复盘的主链路 | Change Flow |
| **Incubation** 孵化机制 | 提案前缓冲与价值验证 | Evidence + Value |
| **Review Upgrade** 评审升级 | 自审门槛 + RedTeam + 技能包 | Authority + Evidence |
| **Closure** 落地闭环 | 执行、验收、反馈、复盘 | Change + Value |

强绑定引用（子协议必须反向引用 EGMP）：
- `06-context/30-areas/rfc/active/rfc-evolution-loop-protocol-20260216.md`
- `06-context/30-areas/rfc/active/rfc-proposal-incubation-20260216.md`
- `06-context/30-areas/rfc/active/rfc--review-process-upgrade--20260216.md`
- `06-context/30-areas/rfc/active/rfc-implementation-closure-20260216.md`
- `06-context/30-areas/rfc/active/rfc--audit-governance-protocol--20260216.md`
- `06-context/30-areas/rfc/active/pack--egmp-protocol-suite--20260216/subprotocols/rfc--file-protection-governance--20260216.md`
- `06-context/30-areas/rfc/active/pack--egmp-protocol-suite--20260216/subprotocols/rfc--backup-restore--20260216.md`
- `06-context/30-areas/rfc/active/pack--egmp-protocol-suite--20260216/subprotocols/rfc--retention-trash--20260216.md`
- `06-context/30-areas/rfc/active/pack--egmp-protocol-suite--20260216/subprotocols/rfc--audit-log-integrity--20260216.md`
- `06-context/30-areas/rfc/active/pack--egmp-protocol-suite--20260216/subprotocols/rfc--access-control--20260216.md`
- `06-context/30-areas/rfc/active/pack--egmp-protocol-suite--20260216/subprotocols/rfc--deletion-approval--20260216.md`
- `06-context/30-areas/rfc/active/pack--egmp-protocol-suite--20260216/subprotocols/rfc--file-allowlist-blocklist--20260216.md`
- `06-context/30-areas/rfc/active/pack--egmp-protocol-suite--20260216/subprotocols/rfc--freeze-sensitive-linkage--20260216.md`
- `06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/subprotocols/rfc--cognitive-alignment--20260216.md`
- `06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/subprotocols/rfc--concept-lexicon--20260216.md`
- `06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/subprotocols/rfc--value-drift-detection--20260216.md`
- `06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/subprotocols/rfc--knowledge-reuse--20260216.md`
- `06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/subprotocols/rfc--decision-transparency--20260216.md`
- `06-context/30-areas/rfc/active/rfc-discussion-to-protocol-mechanism-20260216.md`
- `06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`

---

## 5. 统一流程推演 (全链路闭环)

### 5.1 主流程
1. 发现问题 → 证据记录
2. 提出问题 → 形成问题陈述
3. 总结想法 → 初步方案
4. 提案孵化 → 价值与可行性
5. 起草提案 → RFC Draft
6. 自审通过 → 修订闭环
7. 正式评审 → 多视角审议
8. 执行实施 → 任务化交付
9. 验收反馈 → 验证与交付
10. 复盘回流 → 产生新问题

### 5.2 分支与异常
- **Lite 分支**：低风险变更允许简化流程。
- **紧急分支**：允许先执行后补审计。
- **争议分支**：进入多轮 REVISION + RedTeam。

---

## 6. 评审批流裁剪 (按类型)

| 类型 | 审批严格度 | 必须视角 | 可裁剪项 |
|:---|:---|:---|:---|
| Governance/Protocol | 高 | RedTeam + 系统视角 | 无 |
| Architecture | 高 | 系统视角 + 可行性 | Lite 不可用 |
| Tooling/Automation | 中 | 可行性 + 维护性 | RedTeam 可选 |
| Documentation/Output | 低 | 基础合规 | Lite 可用 |

---

## 7. 价值评价与权重反馈
- **问题贡献值**：高质量问题数量与影响力
- **执行质量值**：交付稳定性与返工率
- **闭环完整度**：是否完成反馈与复盘
- **协作影响值**：是否降低协作成本

低质量执行或反馈缺失将触发权重下降与强制 Review Gate。

---

## 8. 证据与产出标准
- **证据链**必须具备“来源、决策、输出”三类记录。
- 产出归档统一存放于 `09-output/01-09-output/01-reports/` 与 `06-context/30-areas/rfc/active/reviews/`。

### 8.1 最小证据字段集
- Source (来源证据)
- Decision (决策证据)
- Output (输出证据)
- Authority (授权依据)
- Timestamp (时间戳)

### 8.2 证据链最小结构 (Evidence Chain Schema)
```
EvidenceChain := {
  Source,
  Decision,
  Output,
  Authority,
  Timestamp
}
```

---

## 9. 风险与对策
- **风险**: 过度流程化导致响应变慢。
- **对策**: 允许 Lite 模式与紧急分支；但必须补审计链。

### 9.1 紧急分支补审计窗口
- 紧急分支必须在 72h 内补齐审计链与证据记录。

### 9.2 Lite 分支最低合规
- 仍需完成自审与至少 1 份 Reviewer 反馈。

---

## 10. 决策请求
批准 EGMP 作为演化治理的元协议，并允许四个子协议作为其下位扩展。

---

## 11. 附录 (References)
- L-2: `00-origin/INDEX.md`
- L-1: `01-philosophy/INDEX.md`
- L0: `02-heaven/03-constraint/meta-rules.md`
- L2: `04-governance/03-standards/document-standard.md`
- RFC Protocol: `04-governance/02-protocols/rfc-protocol.md`