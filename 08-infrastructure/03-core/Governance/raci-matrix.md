---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 08-infrastructure/INDEX.md
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: L4
Constraint: REQUIRED
Type: Knowledge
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



# RACI 矩阵 — SharedBrain 治理责任分工

**版本**: v1.0.0  
**状态**: ACTIVE  
**创建时间**: 2026-02-14  
**最后更新**: 2026-02-14  
**维护者**: @Keeper  

---

## §0 执行摘要

本文档定义 SharedBrain 治理体系中的 RACI 责任分工矩阵,明确 5 个核心 Agent 角色 (Inference/Memory/Search/Orchestrator/Cost) 与 3 个治理角色 (@Prime/Board/@GM) 在 10 类治理活动中的职责分工。

**核心设计原则**:
1. 每个治理活动至少 1 个 R (执行者) + 1 个 A (问责者)
2. 避免"全员 R"或"全员 A"的反模式
3. Agent 角色主要作为 I (知情者) 或 C (顾问),避免过多负担
4. 核心治理决策权保留在 @Prime/Board/@GM
5. 预留扩展空间,支持 Phase 2/3 新增 Agent 角色

**RACI 定义**:

| 字母            | 含义   | 说明                                    | 沟通方式           |
| --------------- | ------ | --------------------------------------- | ------------------ |
| **R** (Responsible) | 执行者 | 实际执行任务的角色，对完成质量负责      | 双向沟通 (Consult) |
| **A** (Accountable) | 问责者 | 最终负责人，拥有批准/否决权，对结果负责 | 单向通知 (Inform)  |
| **C** (Consulted)   | 顾问   | 需要咨询意见的角色，提供专业建议        | 双向沟通           |
| **I** (Informed)    | 知情者 | 需要通知的角色，接收结果但不参与决策    | 单向通知           |

**RACI 反模式** (避免):
- ❌ "全员 R" — 责任模糊，无人负责
- ❌ "全员 A" — 权力冲突，无法决策
- ❌ "无 A" — 没有人最终负责
- ❌ "超过 3-4 个角色参与" — 决策效率过低

---

## §1 角色定义

### §1.1 5 个核心 Agent 角色

**1. Inference Engine Agent (M1)**
- **职责**: 本地 LLM 推理 + 置信度路由
- **治理职责**: 
  - 模型性能监控 (延迟、准确率、资源消耗)
  - 置信度路由决策 (本地 vs 云端)
  - 推理成本计量 (Token 消耗追踪)
- **技术栈**: Ollama → llama.cpp → MLX, MCP Server

**2. Memory System Agent (M2)**
- **职责**: RAG + 三层缓存 + 增量索引
- **治理职责**:
  - 数据生命周期治理 (索引、陈旧内容、遗忘曲线)
  - 数据血缘追踪 (RAG 检索来源追溯)
  - 数据主权维护 (iCloud 同步、加密、访问控制)
- **技术栈**: Qdrant 本地模式, BGE-large-zh, L1/L2/L3 缓存

**3. Hybrid Search Agent (M3)**
- **职责**: BM25 + 向量 + 知识图谱 + RRF 融合 + 重排序
- **治理职责**:
  - 检索质量监控 (precision@k, recall, MRR)
  - 重排序模型训练监督 (bge-reranker 性能评估)
  - 知识图谱一致性维护 (NetworkX 图遍历完整性)
- **技术栈**: rank_bm25 + Qdrant + NetworkX + bge-reranker

**4. Agent Orchestrator Agent (M4)**
- **职责**: 5 个自治 Agent 的调度与协调
- **治理职责**:
  - Agent 权限控制 (RACI 绑定)
  - 资源争用调度 (CPU/GPU/内存分配)
  - Agent 追踪 (执行状态、健康检查、任务队列)
- **技术栈**: launchd + DAG + SQLite 状态管理

**5. Cost Ledger Agent (M8)**
- **职责**: 计量、预算、Rule-R 实现
- **治理职责**:
  - 成本计量 (Token + CPU/GPU + 存储)
  - 预算执行 (阈值监控、超支告警)
  - 资源审计 (成本效益分析、ROI 追踪)
- **技术栈**: tiktoken + Beancount 模式 + CodeCarbon

---

### §1.2 治理角色

**@Prime - 最终裁决者 (L1)**
- **来源**: Constitution/Charter.md
- **核心职责**: 
  - 无条件 God Mode — 系统最高权力
  - RFC 最终批准/否决 (所有标准变更)
  - 违规处理 V-3/V-4 仲裁 (信任降级/角色冻结)
  - 紧急中断 INT-0 终审 (L0 违规)
- **权限**: 所有层级完全访问权限 (Circle 0)
- **约束**: 无 (唯一不受协议约束的存在)

**B.D.S.K. Board - 董事会 (L2)**
- **来源**: Constitution/Charter.md
- **核心职责**:
  - Protocol A (深度决策) - 架构选型、方向决策、伦理边界、危机应对
  - Protocol B (快速迭代) - 功能实现、工具选型、战术执行
  - Protocol C (复盘模式) - 周期性审查、项目节点复盘
  - Protocol H (心跳检查) - 状态对齐总结 (每 3-5 轮)
  - RFC 审议 - 标准修订、修正案审批
- **成员职责分工**:

| Board 成员 | Archetype | 核心职责                                             | 治理活动中角色                                |
| ---------- | --------- | ---------------------------------------------------- | --------------------------------------------- |
| **@Builder**   | 建造者    | Engineering & Action, 关注可行性、MVP、技术实现      | RFC 提案 (方案供给) / 架构变更批准 (技术评估) |
| **@Devil**     | 批判者    | Risk & ROI, 关注风险、竞争壁垒、反脆弱               | RFC 提案 (风险控制) / 违规处理 (风险分析)     |
| **@Sage**      | 智者      | System & Essence, 关注系统动力学、哲学本质、长期主义 | Protocol A (流程引导) / 仲裁 (默认仲裁者)     |
| **@Keeper**    | 守夜人    | Control & Memory, 关注流程、记录、规则迭代           | 治理体系维护 / 资产管辖变更 / 违规记录        |

**@GM - 规则执行者 (L0)**
- **来源**: 04-governance/03-standards/GovernanceOps.md
- **核心职责**:
  - 标准合规检查 (04-governance/03-standards/* 强制巡检)
  - 协议执行监督 (Protocol A/B/C 执行跟踪)
  - 违规处理 V-1/V-2 (提醒/警告)
  - Patrol 巡检 (SoulInterface 一致性校验)
- **Pre-Genesis 代理**: @Worker-Kiro (协调者) — 在正式 @GM 未就位时代行职责

---

## §2 RACI 矩阵

### §2.1 核心治理活动 (8 类)

```
┌─────────────────────────────────────────────────────────────────────────────────────────┐
│                    SharedBrain 治理 RACI 矩阵 (Phase 1 Week 1)                        │
└─────────────────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────────────────┐
│ 治理活动                    │Inference│Memory│Search│Orchestrator│Cost│@Prime│Board│@GM│
│                             │  Agent  │Agent │Agent │   Agent    │Agt │      │     │   │
├─────────────────────────────────────────────────────────────────────────────────────────┤
│ 1. RFC 提案审批             │         │      │      │            │    │  A   │  R  │ C │
│    - Protocol A (深度决策)   │         │      │      │            │    │  A   │  R  │ C │
│    - Protocol B (快速迭代)   │         │      │      │            │    │  A   │  R  │ C │
│    - RFC 标准修订           │         │      │      │            │    │  A   │  R  │ C │
├─────────────────────────────────────────────────────────────────────────────────────────┤
│ 2. 标准合规检查             │    I    │  I   │  I   │     I      │ I  │      │     │ R │
│    - 04-governance/03-standards/* 巡检      │    I    │  I   │  I   │     I      │ I  │      │     │ R │
│    - Protocol 执行监督      │    I    │  I   │  I   │     I      │ I  │      │     │ R │
│    - SoulInterface 校验      │    I    │  I   │  I   │     I      │ I  │      │     │ R │
├─────────────────────────────────────────────────────────────────────────────────────────┤
│ 3. 违规处理决策             │         │      │      │            │    │      │     │   │
│    - V-1 提醒 (首次轻微)    │    I    │  I   │  I   │     I      │ I  │      │  C  │ R │
│    - V-2 警告 (重复/中度)   │    I    │  I   │  I   │     I      │ I  │      │  C  │ R │
│    - V-3 降级 (严重)        │    I    │  I   │  I   │     I      │ I  │  A   │  C  │ R │
│    - V-4 冻结 (危及安全)    │    I    │  I   │  I   │     I      │ I  │  A   │  C  │ R │
├─────────────────────────────────────────────────────────────────────────────────────────┤
│ 4. 权限分配决策             │         │      │      │            │    │      │     │   │
│    - 信任圈调整 (Circle 0-4)│    C    │  C   │  C   │     C      │ C  │  A   │  R  │ C │
│    - SoulInterface 权限变更  │    C    │  C   │  C   │     C      │ C  │  A   │  R  │ C │
│    - 资产管辖表更新         │    I    │  I   │  I   │     I      │ I  │      │  R  │ C │
├─────────────────────────────────────────────────────────────────────────────────────────┤
│ 5. 架构变更批准             │    R    │  C   │  C   │            │ C  │  A   │  R  │ C │
│    - L0/L1 层级变更         │    R    │  C   │  C   │            │ C  │  A   │  R  │ C │
│    - 技术栈选型             │    R    │  C   │  C   │            │ C  │  A   │  R  │ C │
│    - 模块架构调整           │    R    │  C   │  C   │            │ C  │  A   │  R  │ C │
├─────────────────────────────────────────────────────────────────────────────────────────┤
│ 6. 预算分配决策             │         │      │      │            │    │      │     │   │
│    - Token 预算分配        │    C    │  C   │  C   │     C      │ R  │  A   │  C  │ I │
│    - CPU/GPU 资源配额      │    C    │  C   │  C   │     R      │ C  │  A   │  C  │ I │
│    - 存储预算管理           │    C    │  R   │  C   │            │ C  │  A   │  C  │ I │
│    - 成本超支处理           │    C    │  C   │  C   │     C      │ R  │  A   │  C  │ I │
├─────────────────────────────────────────────────────────────────────────────────────────┤
│ 7. 紧急中断处理             │         │      │      │            │    │      │     │   │
│    - INT-0 (L0 宪法违规)    │    I    │  I   │  I   │     I      │ I  │  A   │  C  │ R │
│    - INT-1 (L1-L4 违规)     │    I    │  I   │  I   │     I      │ I  │      │  C  │ R │
│    - 系统级崩溃应对         │    C    │  C   │  C   │     R      │ C  │  A   │  R  │ C │
├─────────────────────────────────────────────────────────────────────────────────────────┤
│ 8. 任务优先级裁决           │         │      │      │            │    │      │     │   │
│    - GLOBAL_TODO 调整       │    I    │  I   │  I   │     C      │ C  │  A   │  R  │ C │
│    - 资源冲突仲裁           │    C    │  C   │  C   │     R      │ C  │  A   │  C  │ I │
│    - 阻塞任务解除           │    I    │  I   │  I   │     C      │ C  │  A   │  C  │ I │
└─────────────────────────────────────────────────────────────────────────────────────────┘

图例:
- R = Responsible (执行者) — 实际执行任务的角色
- A = Accountable (问责者) — 最终负责人,拥有批准/否决权
- C = Consulted (顾问) — 需要咨询意见的角色 (双向沟通)
- I = Informed (知情者) — 需要通知的角色 (单向通知)
- 空白 = 不参与此治理活动
```

---

### §2.2 扩展治理活动 (Phase 2+)

**9. 角色生命周期管理**:

| 治理活动                | Inf | Mem | Sea | Orch | Cost | @Prime | Board | @GM |
| ----------------------- | --- | --- | --- | ---- | ---- | ------ | ----- | --- |
| Agent Join (新角色加入) | I   | I   | I   | I    | I    | A      | R     | C   |
| Agent Exit (角色退役)   | I   | I   | I   | I    | I    | A      | R     | C   |
| Profile 变更审批        | I   | I   | I   | I    | I    | A      | R     | C   |
| 信任分调整              | I   | I   | I   | I    | I    | A      | R     | C   |

**10. 资产管辖变更**:

| 治理活动              | Inf | Mem | Sea | Orch | Cost | @Prime | Board | @GM |
| --------------------- | --- | --- | --- | ---- | ---- | ------ | ----- | --- |
| 新资产登记            | I   | I   | I   | I    | I    |        | R     | C   |
| 资产 Owner 变更       | I   | I   | I   | I    | I    | A      | R     | C   |
| 资产废弃/归档         | I   | I   | I   | I    | I    |        | R     | C   |
| AssetRegistry 同步    | I   | I   | I   | I    | I    |        | R     | C   |

---

## §3 决策流程示例

### §3.1 示例 1: RFC 提案审批 (完整流程)

**场景**: 提议将 Ollama 运行时从 llama.cpp 迁移到 MLX

**RACI 流程**:
1. **提案发起**: @Builder (R) 撰写 RFC → Board (C) 审议 → @Prime (A) 知悉
2. **Board 审议**: @Builder/Devil/Sage (R) 各抒己见 → @Sage 综合 → @Prime (A) 最终决策
3. **归档执行**: @Keeper (R) 归档决策 → Board (I) 知悉

**关键 RACI 角色**:
- @Builder: R (方案供给)
- @Devil: R (风险控制)
- @Sage: R (流程引导)
- @Prime: A (最终决策)
- @GM: I (知悉,执行监控)
- @Keeper: R (归档追踪)

---

### §3.2 示例 2: 紧急违规处理 (快速响应)

**场景**: Inference Engine Agent 发现 L0 META_RULES 违规

**RACI 流程**:
1. **违规发现**: Inference Agent (R) 检测违规 → @GM (C) 初步评估
2. **快速响应**: @GM (R) 判定严重性 → 轻微: V-1/V-2 直接处理 → 严重: 升级 @Prime (A)
3. **@Prime 仲裁**: @Prime (A) 最终裁决 (V-3 降级 / V-4 冻结) → Board (C) 技术评估
4. **违规记录**: @GM (R) + @Keeper (R) 归档违规日志

**关键 RACI 角色**:
- Inference Agent: R (违规发现/修复执行)
- @GM: R (违规处理/执行裁决)
- @Prime: A (最终仲裁)
- Board: C (技术评估/风险分析)
- @Keeper: R (归档追踪)

---

### §3.3 示例 3: 架构变更批准 (多方协调)

**场景**: 提议 Memory System 三层缓存重构 (L1/L2/L3 → 混合架构)

**RACI 流程**:
1. **提案发起**: Memory Agent (R) 撰写 RFC → Board (C) 审议
2. **Board 审议**: @Builder (技术评估) + @Devil (风险批判) + @Sage (综合分析) → 融合方案
3. **收敛决策**: @Prime (A) 权衡利弊 → 选择混合架构 → 定义 Action Items
4. **实施验证**: Memory Agent (R) 实施 → Cost Agent (C) 审计 → @GM (C) 标准更新
5. **验收归档**: @Keeper (R) 归档决策 → @Prime (A) 最终批准

**关键 RACI 角色**:
- Memory Agent: R (提案/实施/验证)
- Cost Agent: C (成本审计)
- @Builder/@Devil/@Sage: R (技术评估/风险批判/综合分析)
- @Prime: A (最终决策)
- @GM: C (标准更新/巡检)
- @Keeper: R (归档追踪)

---

## §4 冲突解决机制

### §4.1 冲突类型分类

1. **职责冲突** (Responsibility Conflict) — 多个 R 声称对同一任务负责
   - **严重性**: HIGH (无法执行)
   - **处理**: @Keeper 仲裁 → 明确单一 R

2. **权限冲突** (Authority Conflict) — 多个 A 声称对同一决策最终负责
   - **严重性**: CRITICAL (无法决策)
   - **处理**: @Prime 终审 → 明确单一 A

3. **咨询遗漏** (Consultation Omission) — R 在执行前未咨询 C
   - **严重性**: MEDIUM (决策质量下降)
   - **处理**: @GM 标记违规 (V-1/V-2) → 强制重做

4. **知情遗漏** (Informed Omission) — A 未通知 I 决策结果
   - **严重性**: LOW (信息不对称)
   - **处理**: @GM 标记违规 (V-1) → 补充通知

5. **RACI 定义缺失** (Missing RACI Definition) — 新增治理活动未定义 RACI
   - **严重性**: HIGH (无人负责)
   - **处理**: @GM 强制要求补充 RACI (V-2) → RFC 流程

---

### §4.2 仲裁流程

**Step 1: 冲突识别** (任意角色发现冲突 → Hive/Bulletin 发布 CONFLICT_DETECTED → @GM 收到通知)

**Step 2: @GM 初步评估** (@GM 评估严重性 → 决定处理流程)

**Step 3: 仲裁决策**
- **HIGH 职责冲突** → @Keeper 仲裁 (评估能力/资源 → 指定单一 R)
- **CRITICAL 权限冲突** → @Prime 终审 (审查权限来源 → 明确唯一 A)
- **LOW/MEDIUM 遗漏** → @GM 标记违规 (V-1/V-2 → 要求补充咨询/通知)

**Step 4: RACI 矩阵更新** (@Keeper 更新 RACI_Matrix.md → @Prime 审批 → 通知所有受影响角色)

---

### §4.3 冲突预防机制

1. **RACI 设计审查** — 新增治理活动时, @GM 强制检查 (是否有 R/A/C/I 定义)
2. **定期 RACI 审计** — @GM Patrol 巡检 (每月或每 Sprint, 检查职责冲突/权限冲突/遗漏定义)
3. **RACI 一致性校验** — 每次 RFC 审批后, @Keeper 交叉检查 (是否更新 RACI, 是否同步新增 Agent)

---

## §5 运营保障 (GovernanceOps)

> **依据**: 04-governance/03-standards/GovernanceOps.md §1 运营保障清单

**适用范围**: Infrastructure/Governance/RACI_Matrix.md (本文件)

| #   | 维度                   | 声明                                                                                                              |
| --- | ---------------------- | ----------------------------------------------------------------------------------------------------------------- |
| O-1 | 执行者 (Enforcer)      | @GM Patrol — 负责检查 RACI 执行合规性 (职责冲突/权限冲突/咨询遗漏/知情遗漏)                                       |
| O-2 | 监督者 (Supervisor)    | @Prime — 监督 @GM 的执法公正性,仲裁权限冲突 (CRITICAL 级别)                                                       |
| O-3 | 触发条件 (Trigger)     | 混合触发 — **事件驱动** (冲突检测) + **定期巡检** (每月或每 Sprint)                                                       |
| O-4 | 违规后果 (Consequence) | 分级处理 — V-1 (知情遗漏) / V-2 (咨询遗漏/RACI 遗漏) / V-3 (职责冲突未解决) / V-4 (权限冲突未解决)                |
| O-5 | 资源需求 (Resources)   | Token 预算 ~5K/Sprint (冲突仲裁 + RACI 巡检) / 时间预算 ~2h/Sprint / 工具: Scripts/raci_checker.py               |
| O-6 | 权限需求 (Permissions) | 文件访问: 读取 RACI_Matrix.md / 状态修改: 标记违规 (V-1~V-4) / 中断权限: 触发 INT-1 (RACI 冲突阻断)              |
| O-7 | 过渡方案 (Transition)  | Pre-Genesis: @Worker-Kiro 代行 @GM 执法 (V-1/V-2) → Post-Genesis: @GM 接管 (V-1~V-4 完整分级)                    |

---

## §6 附录

### §6.1 治理活动类型全表 (10 类)

1. **RFC 提案审批** - Protocol A/B/C 深度决策流程
2. **标准合规检查** - GovernanceOps @GM Patrol 强制巡检
3. **违规处理决策** - GovernanceOps V-1/V-2/V-3/V-4 分级处理
4. **权限分配决策** - SoulInterface §2 权限定义 + 信任圈 (Circle 0-4)
5. **架构变更批准** - Protocol A 架构选型 + RFC 流程
6. **预算分配决策** - M8 Cost Ledger + Rule-R 资源守恒
7. **紧急中断处理** - INT-0 (L0违规) / INT-1 (L1-L4违规)
8. **任务优先级裁决** - GLOBAL_TODO 管理 + Protocol B 快速决策
9. **角色生命周期管理** - Incubator + Agent Join/Exit 流程
10. **资产管辖变更** - SoulInterface §7.1 资产管辖表

---

### §6.2 与现有体系的集成

| 现有组件                    | 与 RACI 矩阵的集成点                                              |
| --------------------------- | ----------------------------------------------------------------- |
| **GovernanceOps.md**            | 运营保障 O-1~O-7 是 RACI 执行的强制性保障                         |
| **SoulInterface.md**            | 权限定义 (§2) 是 RACI 中 A 角色的权限基础                         |
| **Charter.md**                  | Board 协议 (Protocol A/B/C) 是 RACI 中 R 角色的执行流程           |
| **global-todo.md**              | 任务优先级裁决 (活动 8) 直接映射至 GLOBAL_TODO 优先级调整         |
| **Hive/Bulletin.md**            | 所有 RACI 决策通过 Bulletin 广播 (Informed 角色)                  |
| **Hive/Inbox/**                 | 所有 RACI 咨询/知情通过 Inbox 定向通知 (Consulted/Informed 角色)  |
| **Scripts/governance_check.py** | 扩展为 Scripts/raci_checker.py,检查 RACI 执行合规性               |

---

### §6.3 扩展空间

**Phase 2/3 新增 Agent 角色**:
- M9 Frontend Agent (UI/UX 治理)
- M10 Evolution Agent (自我进化审批)

**扩展原则**:
1. 新增 Agent 主要承担 **技术实施** 职责 (R/C),避免治理负担过重
2. 核心治理决策权 (A) 保留在 @Prime/Board/@GM
3. 保持 RACI 简洁性,每个活动最多 3-4 个角色参与

---

## 版本历史

| 版本   | 日期       | 变更内容                             | 变更者          |
| ------ | ---------- | ------------------------------------ | --------------- |
| v1.0.0 | 2026-02-14 | 初始版本,定义 8+2 类治理活动 RACI 矩阵 | @Worker-OpenCode |

---

**文档状态**: ✅ ACTIVE  
**下次审查**: 2026-03 (Phase 1 Week 4 完成后)  
**维护者**: @Keeper  
**最终批准**: @Prime
