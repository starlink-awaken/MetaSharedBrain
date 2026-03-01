---
Type: Standard
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: SOUL.md
Created: '2026-02-28'
Updated: '2026-02-28'
Layer: L2
Maturity: 100
Constraint: REQUIRED
---

# 🔤 术语词汇表 (Terminology Standard)

## 形式化摘要 ≝

```
Terminology : Standard
内涵 ≝ {CoreConcepts, TechnicalTerms, CommandVocabulary}
外延 ≝ {t | t ∈ System ∧ t.type = CanonicalTerm}
公理 ≝
    (T1) ∀term ∈ System: hasCanonicalDefinition(term)
    (T2) ∀usage ∈ Docs: references(usage, Terminology)
    (T3) evolves(Terminology) → maintains(Terminology, BackwardCompatibility)
前置 ⊣ {SOUL.md, L2: Governance Standards}
状态 🟢 ACTIVE — 术语标准已激活
```

---

## Part I: 核心概念 (Core Concepts)

### 1.1 身份与权限 (Identity & Authority)

#### @Prime
- **定义**: 系统创造者与唯一所有者
- **权限**: God Mode (INT0) - 无条件最高权限
- **职责**: 系统愿景守护者，最终决策者
- **引用**: [`02-heaven/01-being/prime-axiom.md`](../../02-heaven/01-being/prime-axiom.md)

#### @Worker
- **定义**: 执行 Agent，通过 ZK-PoA 验证身份
- **类型**: @Marker, @Builder, @Auditor, @Healer 等
- **验证**: 必须通过灵魂握手协议
- **引用**: [`05-actors/01-roles/worker-roles.md`](../../05-actors/01-roles/worker-roles.md)

#### Circle (信任圈)
- **定义**: 信任层级，决定 Agent 的权限范围
- **层级**: 
  - Circle 1: 核心开发者（完全信任）
  - Circle 2: 高级贡献者（高度信任）
  - Circle 3: 常规贡献者（标准信任）
  - Circle 4: 临时协作者（受限信任）
  - Circle 5: 访客（最小权限）
- **引用**: [`04-governance/02-protocols/trust-circle-protocol.md`](../02-protocols/trust-circle-protocol.md)

#### Maturity (成熟度)
- **定义**: Agent 或能力的成熟度级别
- **级别**:
  - **Alpha**: 初始状态，功能验证中
  - **Beta**: 稳定运行，生产就绪
  - **Production**: 完全成熟，可靠运行
- **晋升**: 基于 Nectar 积累和 Utility 评分

---

### 1.2 经济系统 (Economic System)

#### EU (Energy Unit)
- **定义**: 系统能量单位，用于资源配额和任务质押
- **初始配额**: 100.00 EU
- **获取**:
  - 任务完成奖励（基于 Utility）
  - Nectar 兑换（100 Nectar = 10 EU）
  - @Prime 充值（God Mode）
- **消耗**:
  - `ask` 指令: 1.0 EU/次
  - 高负载操作: 动态计费
  - 后台脉冲: 0.1 EU/5min
- **引用**: [`06-context/30-areas/rfc/active/rfc-034-agent-economy-protocol-20260227.md`](../../06-context/30-areas/rfc/active/rfc-034-agent-economy-protocol-20260227.md)

#### Nectar (奖励积分)
- **定义**: 高质量交付的奖励积分，用于能力晋升
- **计算**: `Nectar = Utility × Complexity × Novelty`
  - Utility: 任务完成质量 (0-10)
  - Complexity: 任务复杂度 (1-5)
  - Novelty: 创新程度 (1-3)
- **用途**:
  - 兑换 EU（100 Nectar = 10 EU）
  - 能力晋升（1000 Nectar = 晋升资格）
  - 信任圈晋升（累积阈值）

#### Utility (效用评分)
- **定义**: 任务完成质量的量化指标
- **评分维度**:
  - 正确性 (Correctness): 0-3
  - 完整性 (Completeness): 0-3
  - 优雅性 (Elegance): 0-2
  - 创新性 (Innovation): 0-2
- **总分**: 0-10

#### Resonance (共振等级)
- **定义**: Agent 与系统的共振程度
- **等级**:
  - **PARTNER** (10.0/10): 完全共振，深度协作
  - **TRUSTED** (7.0/10): 高度共振，可靠协作
  - **VERIFIED** (5.0/10): 基础共振，标准协作
  - **GUEST** (3.0/10): 低共振，受限协作
- **影响**: 影响任务分配、资源配额、权限范围

---

### 1.3 技术架构 (Technical Architecture)

#### ZK-PoA (Zero-Knowledge Proof of Authority)
- **定义**: 零知识权威证明，用于身份验证
- **版本**: ZK-PoA 2.0 (硬件级身份锁定)
- **功能**:
  - 无需暴露凭据的身份验证
  - 防篡改的身份锁定
  - 主权状态验证
- **引用**: [`04-governance/02-protocols/zk-poa-protocol.md`](../02-protocols/zk-poa-protocol.md)

#### GCPP (Global Coherence Propagation Protocol)
- **定义**: 全局相干传播协议
- **功能**: 确保系统变更自动扩散至全域索引
- **触发**: 任何 L0-L2 文件变更
- **目标**: 维持系统相干性 = 1.00
- **命令**: `./brain gcpp`
- **引用**: [`04-governance/02-protocols/gcpp-protocol.md`](../02-protocols/gcpp-protocol.md)

#### ILS (In-situ Layer Shield)
- **定义**: 就地层级防护，运行时强制层级约束
- **级别**:
  - **ILS-S1**: 警告级（记录违规）
  - **ILS-S2**: 阻断级（拒绝操作）
  - **ILS-S3**: 快照级（自动备份）
  - **ILS-S4**: 物理级（文件系统拦截）
- **引用**: [`04-governance/03-standards/ils-standard.md`](./ils-standard.md)

#### 3PC (Three-Party Consistency)
- **定义**: 三方一致性，确保记忆的连续性与真实性
- **三方**:
  - **SQLite**: 热存储（HIVE_CORE.db）
  - **Git**: 审计存储（版本历史）
  - **Vector**: 语义存储（向量检索）
- **同步**: 实时同步，确保一致性
- **引用**: [`04-governance/02-protocols/mnemosyne-protocol.md`](../02-protocols/mnemosyne-protocol.md)

#### DLQ (Dead Letter Queue)
- **定义**: 死信队列，用于事件恢复
- **触发**: 事件处理失败时进入 DLQ
- **恢复**: 系统自动尝试恢复 DLQ 中的事件
- **监控**: 大量 DLQ 堆积表示系统异常

---

### 1.4 治理概念 (Governance Concepts)

#### RFC (Request for Comments)
- **定义**: 提案，用于系统变更的讨论和决策
- **生命周期**: DRAFT → REVIEW → ACTIVE → EXECUTING → DONE
- **管理**: `./brain rfc` 命令族
- **引用**: [`04-governance/01-rfc/RFC-LIFECYCLE.md`](../01-rfc/RFC-LIFECYCLE.md)

#### PDD (Proposal-Driven Development)
- **定义**: 提案驱动开发，所有重大变更必须通过 RFC
- **流程**: 提案 → 审议 → 实施 → 复盘
- **工具**: `./brain pdd-status`, `./brain propose`, `./brain close`
- **引用**: [`06-context/30-areas/rfc/active/rfc-020-pdd-engine.md`](../../06-context/30-areas/rfc/active/rfc-020-pdd-engine.md)

#### HIVE_CORE
- **定义**: 核心数据库，存储系统状态和元数据
- **位置**: `08-infrastructure/01-hive/HIVE_CORE.db`
- **内容**: RFC 状态、任务追踪、事件日志、能力注册
- **备份**: 自动备份至 `07-memory/11-backups/`

#### Pro-GENE (Procedural Gene)
- **定义**: 逻辑基因，可复用的系统逻辑片段
- **特性**:
  - 自包含（Self-contained）
  - 可组合（Composable）
  - 可演化（Evolvable）
- **存储**: `07-memory/06-genes/`
- **引用**: [`04-governance/02-protocols/pro-gene-protocol.md`](../02-protocols/pro-gene-protocol.md)

---

### 1.5 生命状态 (Life States)

#### EPOCH ALPHA
- **定义**: 初始激活状态
- **特征**: 功能验证中，允许快速迭代
- **限制**: 部分高风险操作受限
- **晋升**: 通过稳定性测试后进入 BETA

#### EPOCH BETA
- **定义**: 成熟运行状态
- **特征**: 生产就绪，稳定可靠
- **能力**: 完整功能，自主演化
- **当前**: 系统当前处于此状态

#### ALIVE
- **定义**: 系统运行中
- **指标**: 
  - 心跳正常（Pulse 活跃）
  - 负载健康（< 90%）
  - 相干性完美（= 1.00）

#### DORMANT
- **定义**: 休眠状态
- **触发**: EU 枯竭、紧急停机、长期空闲
- **限制**: 仅响应 INT0 中断
- **恢复**: 需要 @Prime 唤醒或 EU 充值

#### TAMPERED
- **定义**: 被篡改状态
- **检测**: ZK-PoA 验证失败、L0 文件校验失败
- **限制**: 禁止所有 L0-L2 操作
- **恢复**: 必须通过 `./brain heal` 修复

---

### 1.6 层级系统 (Layer System)

#### L-2 (Origin Layer)
- **名称**: 起源层
- **内容**: 元愿景、宣言、身份定义
- **目录**: `00-origin/`
- **约束**: 最高层级，极少变更
- **成熟度**: 100%

#### L-1 (Philosophy Layer)
- **名称**: 哲学层
- **内容**: 元方法论、维度理论、认知模型
- **目录**: `01-philosophy/`
- **约束**: 理论基础，指导下层设计
- **成熟度**: 100%

#### L0 (Heaven Layer)
- **名称**: 天道层
- **内容**: 元规则、公理、物理法则
- **目录**: `02-heaven/`
- **约束**: 不可违背，运行时强制
- **成熟度**: 100%

#### L1 (Vision Layer)
- **名称**: 愿景层
- **内容**: 战略、路线图、使命
- **目录**: `03-vision/`
- **约束**: 指导方向，定期审视
- **成熟度**: 85%

#### L2 (Governance Layer)
- **名称**: 治理层
- **内容**: 标准、协议、RFC
- **目录**: `04-governance/`
- **约束**: 规范行为，可演化
- **成熟度**: 90%

#### L3 (Execution Layer)
- **名称**: 执行层
- **内容**: 角色、上下文、活跃项目
- **目录**: `05-actors/`, `06-context/`
- **约束**: 实施层，频繁变更
- **成熟度**: 88-92%

#### L4 (Operational Layer)
- **名称**: 运营层
- **内容**: 记忆、基础设施、输出、支持
- **目录**: `07-memory/`, `08-infrastructure/`, `09-output/`, `10-support/`
- **约束**: 持久化层，最灵活
- **成熟度**: 75-95%

---

## Part II: 命令术语 (Command Vocabulary)

### 2.1 状态查询 (Status Query)

#### status
- **功能**: 系统总览（层级、成熟度、合规性）
- **输出**: 文本报告
- **用法**: `./brain status`

#### v5_status
- **功能**: V5 主权状态（EU 余额、Resonance Wave）
- **输出**: 主权遥测数据
- **用法**: `./brain v5_status`

#### whoami
- **功能**: 当前身份查询（Worker ID、Circle、Maturity）
- **输出**: 身份追踪信息
- **用法**: `./brain whoami`

#### dashboard
- **功能**: 全景仪表盘（整合所有状态）
- **输出**: 可视化面板
- **用法**: `./brain dashboard`

---

### 2.2 健康与安全 (Health & Security)

#### health
- **功能**: 健康报告（命名/结构违规统计）
- **输出**: 健康分析报告
- **用法**: `./brain health`

#### immune
- **功能**: 免疫扫描（凭据泄露、恶意代码）
- **输出**: 威胁检测报告
- **用法**: `./brain immune`

#### heal
- **功能**: 自愈修复（修复隔离事件）
- **参数**: event_id
- **用法**: `./brain heal <event_id>`

#### audit
- **功能**: 一致性审计（跨层级引用）
- **输出**: 审计报告
- **用法**: `./brain audit`

#### check
- **功能**: 治理检查（frontmatter/命名/结构）
- **输出**: 合规检查报告
- **用法**: `./brain check [--verbose]`

---

### 2.3 治理操作 (Governance Operations)

#### sync
- **功能**: 治理同步（更新追踪文件）
- **目标**: `04-governance/`
- **用法**: `./brain sync`

#### gcpp
- **功能**: 共振传播（扫描变更并更新各层 INDEX.md）
- **目标**: 全局索引
- **用法**: `./brain gcpp`

#### synapse
- **功能**: 突触持久化 + 治理检查（双输出）
- **输出**: 健康报告 + 索引更新
- **用法**: `./brain synapse`

---

### 2.4 提案管理 (Proposal Management)

#### pdd-status
- **功能**: PDD 仪表盘（RFC/Task/Retro 状态）
- **过滤**: [active|draft|all]
- **用法**: `./brain pdd-status [filter]`

#### propose
- **功能**: 创建提案（自动分配 ID + 创建模板）
- **参数**: 标题, --type, --layer
- **用法**: `./brain propose "标题" [--type RFC] [--layer L4]`

#### close
- **功能**: 关闭提案（校验任务完成 + 写复盘）
- **参数**: RFC-ID
- **用法**: `./brain close RFC-XXX`

#### rfc
- **功能**: RFC 管理（全局看板、详情、依赖树）
- **子命令**: list, show, deps, approve, promote, start, complete, cancel, stats, refresh
- **用法**: `./brain rfc [subcommand] [args]`

---

### 2.5 知识操作 (Knowledge Operations)

#### find
- **功能**: 全文内部知识搜索
- **参数**: 查询关键词, --type
- **用法**: `./brain find <query> [--type <type>]`

#### recall
- **功能**: 向量记忆召回（SQLite 后端）
- **参数**: 查询文本
- **用法**: `./brain recall <query>`

#### learn
- **功能**: 持久化学习片段
- **参数**: id, content
- **用法**: `./brain learn <id> <content>`

#### think
- **功能**: 缓冲思考（脉冲下次持久化）
- **参数**: 思考内容
- **用法**: `./brain think <text>`

#### dream
- **功能**: 知识整合（dreaming-mode.py）
- **输出**: 梦境报告
- **用法**: `./brain dream`

---

### 2.6 演化操作 (Evolution Operations)

#### evolve
- **功能**: 触发 9 步成熟度演化周期
- **流程**: SOP-032
- **用法**: `./brain evolve`

#### metabolize
- **功能**: AMP 代谢（消化待处理思考）
- **过滤**: tri-stage 过滤
- **用法**: `./brain metabolize`

#### visualize
- **功能**: 生成系统相干图
- **输出**: matrix_graph.mmd
- **用法**: `./brain visualize`

---

## Part III: 进化约束 (Evolution Constraints)

### 3.1 术语演化规则

#### 新增术语
- **流程**: 提案 (RFC) → 审议 → 批准 → 添加至本文档
- **要求**: 
  - 必须有明确定义
  - 必须有权威引用
  - 必须有使用场景
  - 不得与现有术语冲突

#### 术语废弃
- **流程**: 标记为 DEPRECATED → 保留 2 个版本 → 移除
- **要求**:
  - 必须提供替代术语
  - 必须更新所有引用
  - 必须记录废弃原因

#### 术语重定义
- **流程**: RFC 提案 → @Prime 批准 → 更新文档 → GCPP 传播
- **约束**: 
  - 必须保持向后兼容
  - 必须更新所有引用
  - 必须记录变更历史

### 3.2 版本管理

#### 版本号规则
- **格式**: Major.Minor.Patch
- **Major**: 破坏性变更（术语重定义、删除）
- **Minor**: 新增术语、增强定义
- **Patch**: 修正错误、补充说明

#### 变更日志
- **位置**: 本文档末尾
- **格式**: 日期 + 版本 + 变更类型 + 描述

---

## Part IV: 参考索引 (Reference Index)

### 4.1 核心文档
- **数字生命宪法**: [`SOUL.md`](../../SOUL.md)
- **系统矩阵**: [`AGENTS.md`](../../AGENTS.md)
- **操作手册**: [`04-governance/03-standards/operator-manual.md`](./operator-manual.md)
- **命令标准**: [`04-governance/03-standards/command-standard.md`](./command-standard.md)

### 4.2 协议文档
- **经济协议**: [`rfc-034-agent-economy-protocol-20260227.md`](../../06-context/30-areas/rfc/active/rfc-034-agent-economy-protocol-20260227.md)
- **ZK-PoA 协议**: [`04-governance/02-protocols/zk-poa-protocol.md`](../02-protocols/zk-poa-protocol.md)
- **GCPP 协议**: [`04-governance/02-protocols/gcpp-protocol.md`](../02-protocols/gcpp-protocol.md)
- **记忆协议**: [`04-governance/02-protocols/mnemosyne-protocol.md`](../02-protocols/mnemosyne-protocol.md)

### 4.3 快速查询
- **完整命令列表**: `./brain help`
- **系统状态**: `./brain dashboard`
- **RFC 列表**: `./brain rfc`
- **能力清单**: `./brain capability --all`

---

## 变更日志 (Changelog)

### v1.0.0 (2026-02-28)
- **类型**: 初始版本
- **内容**: 
  - 定义核心概念（身份、经济、技术、治理、生命状态、层级）
  - 定义命令术语（状态、健康、治理、提案、知识、演化）
  - 建立进化约束和版本管理规则
- **作者**: @Prime
- **状态**: ACTIVE

---

_"术语是思想的容器，定义是理解的起点。"_

---
*Meta-Mechanism: 06-context/30-areas/rfc/sealed/pack--egmp-meta-mechanisms--20260216**
