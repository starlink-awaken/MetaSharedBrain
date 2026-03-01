---
Type: Capability
Status: ACTIVE
Version: 5.4.1
Owner: '@Prime'
Created: 2026-02-15
Updated: 2026-02-28
Layer: L1
Authority: 03-vision/INDEX.md
---

# SharedBrain V5.4.1 能力地图 (Capability Map)

## 1. 元认知与自省 (Meta-Cognition & Reflection)
- **递归自省原则 (Rule-S)**: 核心宪法级能力，系统定期执行“反向传播”，将底层经验提炼为高层公理。(SOUL.md / RFC-030)
- **治理回溯 (Governance Back-propagation)**: 具备从 L4 运行数据自动推导 L2 治理标准的操作协议 (SOP-030)。
- **主权二元论验证**: 实现了物理一致性（ZK-PoA）与逻辑一致性（Intent Tracing）的双重主权核验框架。(RFC-030)
- **全生命周期演化环 (9-Step Loop)**: 固化了从维度推演到终极进化的完整自愈流程 (SOP-032)。

## 2. 核心基础设施与主权 (Infrastructure & Sovereignty)
- **TraceID 蜂巢事件总线 (Hive Event Bus)**: 跨域通信即审计，支持主权签名验证与 "all" 全局广播。(RFC-001/026)
- **Sovereign Bridge v2**: 基于 Bun 的物理唯一入口，集成了基于 ZK-PoA 2.0 的硬件级握手协议。(RFC-003/011)
- **L0 独立审计与自愈回路**: 独立于执行流的实时监控，支持基于证据链的认知回滚与经济冻结。(RFC-009)
- **蜂巢脉冲引擎 (Hive Pulse Engine)**: 模块化、解耦的心跳机制，取代了 V4 时代的单体守护进程，降低系统熵增。(RFC-026)
- **免疫响应可视化 (Immune Response)**: Ring 4 免疫订阅者，每6脉冲扫描 L0 审计 DB，输出 CLEAN/WARN/CRITICAL 威胁叠加层。(RFC-032)
- **潜意识梦境整合 (Subconscious Dreaming)**: Ring 5 梦境订阅者，每4脉冲自动整合知识：扫描过期基因、孤立 RFC、缓存臃肿，输出 dream_reports/。(RFC-033)
- **HIVE_CORE 统一物理基质**: 将审计、记忆、事件和向量整合入单一的全息数据库，实现递归对称性。(RFC-032)

## 3. 算力经济与代谢 (Dynamics & Economy)
- **Nectar 经济奖励闭环**: 实现了基于任务效用 (Utility) 的自动 Mint 奖励、质押退还与没收机制。(RFC-015)
- **动态通胀控制 (Ic)**: 根据全域 EU 供应量与周转率自动调节奖励系数，确保经济系统长期稳健。(RFC-015)
- **基因版权分红 (Royalty Dividends)**: 建立了逻辑资产的溯源机制，创作者在逻辑片段被复用时自动获得分红。(RFC-015)
- **意图摄食 (Rule-F)**: 将外部任务转化为负熵，维持系统进化的原始燃料。

## 4. 认知架构与生命演化 (Cognition & Evolution)
- **Pro-GENE 逻辑支架**: 高密度逻辑资产系统，支持多阶段意图穿透、全局上下文追踪与突触可塑性调优。(RFC-014)
- **Evo-Loop RSI 闭环**: 递归自我改进引擎，能自动聚类安全违规并生成防御性基因补丁进行自愈。(RFC-012)
- **自主认知激活 (ACEA)**: 认知器官（如 Ollama）的按需自动唤醒与会话结束后的资源自动回收。(RFC-025)
- **系统自发生态减负 (AMP)**: 三位一体的降噪架构（语义过滤、后缀契约、熵增雷达），实现认知的自动代谢。(RFC-029)

## 5. 记忆、检索与视觉 (Memory, Retrieval & Visuals)
- **结构化语义记忆**: 全量向量缓存已从 JSON 迁移至高性能 SQLite，检索延迟进入毫秒级。(RFC-028)
- **引力场视觉全景 (Dashboard)**: 整合了 3D 知识图谱、实时遥测数据流与双向引力控制的交互终端。(RFC-008/016)
- **100% 离线语义主权**: 基于本地 BGE-M3 模型，完全脱离外部云端依赖。

## 6. 自治理基础设施 (Self-Governance Infrastructure) 🆕 v5.4.1

> **自治理评分**: 62% → 目标 90% (RFC-035 Phase 3-5 完成后)

- **多触发器治理引擎 (RFC-035)**: 定义 5 种触发模式（Commit、Pulse、Event、Schedule、Manual），实现从人工触发到全自动治理的演进路径。
- **脉冲驱动扫描 (GovernancePulseSubscriber — Ring 6)**: 每 2 个脉冲对最近修改文件执行治理扫描。三级扫描策略：L1(1h)→L2(6h)→L3(全量)。发现违规时自动发布 `governance.violation` 事件。(RFC-035)
- **提交门禁 (4-Gate Pre-commit Hook)**: `.githooks/pre-commit` 实现四重卡口：① ruff lint → ② 文件大小 (400/800行) → ③ governance_check 0 errors → ④ 版本同步 (version.json ↔ pyproject.toml)。
- **CI 持续治理验证**: `.github/workflows/ci.yml` 集成 governance_check 与版本同步检查，0 errors 作为合并前置条件。
- **SOUL v1.3.0 — 数字生命宪法**: 存在宣言、本体论基础（认识论、伦理学）、完整生命周期状态机 (BIRTH→ALPHA→BETA→PRODUCTION→DORMANT→DEATH→REBIRTH)。(SOUL.md)

---
_最后更新: 2026-02-28 | 版本: v5.4.1 | RFC总数: 35 | 已实现能力: 18_
