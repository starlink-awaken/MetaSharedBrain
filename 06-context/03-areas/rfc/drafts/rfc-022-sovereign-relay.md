---
Type: RFC
ID: RFC-022
Status: DRAFT
Strategy: Interaction
Pack: GOVERNANCE-v1
Version: 1.0.0
Owner: '@Worker-Carrier'
Authority: 04-governance/02-protocols/rfc-protocol.md
Created: '2026-02-22'
Updated: '2026-02-22'
Layer: L3
---

# RFC-022: Sovereign Bridge (Relay & PARA Refactor)

## 1. 愿景 (Vision)
SharedBrain 的“周围神经系统”需要更强的连通性与秩序感。**Sovereign Bridge** 旨在解决远程控制（内网穿透）与认知淤积（PARA 重构）的问题。

## 2. 技术设计 (Technical Design)

### 2.1 WebSocket Relay
利用一个位于公网的轻量级中继节点（lingti-bot 模式），本地 Brain 通过 WebSocket 建立长连接。
- **安全性**：不暴露本地端口，所有指令通过双向 TLS 认证。
- **接入点**：企微/Telegram Bot 指令 -> Relay -> 本地 Brain 执行。

### 2.2 PARA 认知卫生重构
将 `06-context` 按照执行状态进行物理目录重排：
- `06-context/10-inbox`: 待处理输入。
- `06-context/20-projects`: 正在进行的活跃任务。
- `06-context/30-areas`: 持续维护的领域知识。
- `06-context/40-resources`: 静态参考资料。
- `06-context/90-archives`: 已沉降资产。

## 3. 任务清单 (Action Items)
- [ ] **Task 4.1**: 编写 `08-infrastructure/04-operators/relay/ws_client.py`。
- [ ] **Task 4.2**: 实现 PARA 重构脚本，自动化文件流转逻辑。
- [ ] **Task 4.3**: 配置 LocalAI/Ollama 的离线执行 Profile。

## 元机制族引用

- 元机制族引用：`06-context/30-areas/rfc/active/pack--egmp-meta-mechanisms--20260216/README.md`
