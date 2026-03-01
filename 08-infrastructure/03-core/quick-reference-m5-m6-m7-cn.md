---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Codex'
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



# M5/M6/M7 模块快速参考卡片

> **创建者**: @Worker-TraeCN
> **日期**: 2026-02-13
> **任务**: INB-TraeCN-002 / TC-2
> **用途**: Phase 1 Week 1 快速查阅
> **最后优化**: 2026-02-14 (TC-4)

---

## M5: Security Fabric (安全织网)

### 一句话描述
横向渗透所有层的安全基础设施，提供认证、授权、加密、审计能力。

### 核心功能

| 功能 | 说明 | 技术栈 |
|:---|:---|:---|
| 密钥管理 | macOS Keychain 安全存储 | Security/keychain.py |
| 数据加密 | SQLCipher + AEAD 信封加密 | Security/encryption.py |
| 能力令牌 | Macaroons/PASETO 认证 | 待实现 |
| 审计日志 | 追加只写 SQLite + SHA256 链 | 待实现 |
| 提示安全 | 本地分类器 + 规则清洗 | 待实现 |

### 关键技术栈

```
macOS Keychain → 密钥存储
SQLCipher      → 数据库加密
Macaroons      → 能力令牌
OTel           → 安全事件追踪
```

### Week 1 任务

| ID | 任务 | 工时 | 状态 |
|:---|:---|:---|:---|
| M5-1 | Keychain 密钥管理集成 | 3h | ✅ 完成 |
| M5-2 | SQLCipher 数据加密实现 | 4h | ⏳ 待开始 |
| M5-3 | 能力令牌认证机制 | 4h | ⏳ 待开始 |
| M5-4 | 审计日志基础 | 3h | ⏳ 待开始 |
| M5-5 | 提示安全分类器原型 | 2h | ⏳ 待开始 |

### 验收标准

- [ ] Keychain 可存储/读取密钥
- [ ] SQLite 数据库加密可用
- [ ] MCP 端点能力令牌验证
- [ ] 审计日志可追加写入
- [ ] 提示安全分类器可检测注入

---

## M6: Observability Plane (可观测性平面)

### 一句话描述
全系统遥测基础设施，提供指标收集、追踪、可视化、告警能力。

### 核心功能

| 功能 | 说明 | 技术栈 |
|:---|:---|:---|
| 数据收集 | OTel Collector 统一收集 | collector_config.yaml |
| 指标存储 | Prometheus 时序数据库 | prometheus.yml |
| 埋点库 | LLM/RAG/Agent 关键埋点 | instrumentation.py |
| 仪表盘 | Streamlit 可视化 | dashboard.py |
| 告警 | 阈值告警 + 通知 | 待实现 |

### 关键技术栈

```
OTel Collector  → 统一遥测收集
Prometheus      → 指标存储查询
Streamlit       → 快速仪表盘
Alertmanager    → 告警通知
```

### Blueprint 度量维度

| 维度 | 指标 | 说明 |
|:---|:---|:---|
| D-1 | 治理健康 | RFC 合规率、策略违规次数 |
| D-2 | 决策质量 | 检索 precision@k、幻觉率 |
| D-3 | 知识指标 | 索引大小、陈旧内容比率 |
| D-4 | Agent 进化 | 任务成功率、协作效率 |

### Week 1 任务

| ID | 任务 | 工时 | 状态 |
|:---|:---|:---|:---|
| M6-1 | OTel Collector 部署与配置 | 3h | ⏳ 待开始 |
| M6-2 | Prometheus 指标收集设置 | 3h | ⏳ 待开始 |
| M6-3 | 关键埋点实现 | 5h | ⏳ 待开始 |
| M6-4 | Streamlit 原型仪表盘 | 4h | ⏳ 待开始 |
| M6-5 | Blueprint D-1~D-4 指标定义 | 2h | ⏳ 待开始 |

### 验收标准

- [ ] OTel Collector 运行并收集指标
- [ ] Prometheus 可查询指标
- [ ] 关键操作已埋点
- [ ] Streamlit 仪表盘可显示基础指标
- [ ] D-1~D-4 指标映射文档完成

---

## M7: Governance Bridge (治理桥接)

### 一句话描述
连接技术架构与治理框架的桥梁，实现策略执行、RACI 绑定、RFC 自动化。

### 核心功能

| 功能 | 说明 | 技术栈 |
|:---|:---|:---|
| 策略引擎 | OPA/Rego 规则执行 | policy_engine/ |
| RACI 执行 | Agent 权限控制 | raci_enforcer.py |
| RFC 自动化 | Git PR + CI + Probot | rfc_automation/ |
| 事件溯源 | W3C PROV + 签名日志 | event_sourcing.py |

### 关键技术栈

```
OPA/Rego      → 策略引擎
RACI 矩阵     → 角色权限
W3C PROV      → 决策链追溯
Git CI/CD     → RFC 流程自动化
```

### 与现有治理体系集成

| 现有体系 | M7 连接点 |
|:---|:---|
| B.D.S.K. 董事会 | RACI A (批准) 层 |
| GFP 冻结协议 | 策略引擎规则 |
| Trust Circles | 权限分级 |
| 一致性引擎 | 三层映射到 Agent |

### Week 1 任务

| ID | 任务 | 工时 | 状态 |
|:---|:---|:---|:---|
| M7-1 | RACI 矩阵定义 | 3h | ⏳ 待开始 |
| M7-2 | OPA/Rego 策略引擎原型 | 5h | ⏳ 待开始 |
| M7-3 | 一致性引擎映射设计 | 3h | ⏳ 待开始 |
| M7-4 | Agent-治理集成接口设计 | 4h | ⏳ 待开始 |
| M7-5 | 事件溯源基础 | 3h | ⏳ 待开始 |

### 验收标准

- [ ] RACI 矩阵完整定义
- [ ] OPA/Rego 策略引擎可执行基础规则
- [ ] 一致性引擎三层映射清晰
- [ ] Agent-治理集成接口设计文档完成
- [ ] 事件溯源原型可记录决策链

---

## 模块依赖关系

```
┌─────────────────────────────────────────────────────────┐
│                    Week 1 依赖图                         │
├─────────────────────────────────────────────────────────┤
│                                                         │
│   M5 Security ◄─────────────────────────────────────┐   │
│        │                                             │   │
│        │ 提供安全能力                                 │   │
│        ▼                                             │   │
│   M6 Observability ◄──────────────────────────────┐ │   │
│        │                                           │ │   │
│        │ 提供遥测能力                               │ │   │
│        ▼                                           │ │   │
│   M7 Governance ◄──────────────────────────────────┼─┘   │
│        │                                           │     │
│        │ 依赖安全 + 遥测                            │     │
│        ▼                                           │     │
│   M1-M4 核心服务 (Week 2+)                         │     │
│                                                     │     │
└─────────────────────────────────────────────────────────┘
```

**执行顺序**: M5 → M6 → M7 (或 M5/M6 并行，M7 依赖前两者)

---

## 快速命令参考

### M5 Security

```bash
# 测试 Keychain 集成
python -m Infrastructure.Security.keychain

# 运行加密测试
python -m Infrastructure.Security.encryption
```

### M6 Observability

```bash
# 启动 OTel + Prometheus
cd Infrastructure/Observability
docker-compose up -d

# 启动仪表盘
streamlit run dashboard.py

# 查看指标
curl http://localhost:9090/api/v1/query?query=up
```

### M7 Governance

```bash
# 运行 OPA 策略测试
opa test Infrastructure/Governance/policy_engine/

# 查看策略定义
cat Infrastructure/Governance/policy_engine/*.rego
```

---

---

*卡片创建于 2026-02-13*
*格式优化于 2026-02-14*
