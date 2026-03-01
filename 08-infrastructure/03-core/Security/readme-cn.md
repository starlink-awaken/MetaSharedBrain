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



# M5 安全织网模块中文说明文档

> **模块编号**: M5  
> **模块名称**: Security Fabric (安全织网)  
> **负责人**: @Worker-Kiro  
> **创建时间**: 2026-02-13  
> **状态**: 开发中  
> **最后优化**: 2026-02-14 (TC-4)  

---

## 模块概述

M5 安全织网模块是 SharedBrain 生物神经系统的基础安全层，提供端到端的安全保障。该模块采用「本地零信任 + 最小权限 + 客户端加密」的核心策略，确保系统在各种威胁模型下的安全性。

### 核心目标

- **数据安全**: 保护用户知识资产不被未授权访问
- **服务认证**: 确保服务间通信的安全可信
- **访问控制**: 实现细粒度的权限管理
- **审计追踪**: 提供完整的操作日志记录

---

## 架构设计

### 4 层安全架构

```
┌─────────────────────────────────────────────────────┐
│                Application Layer                    │
│  ┌─────────────────────────────────────────────┐   │
│  │  Agent Permission Manager                   │   │
│  │  - 能力基权限管理                          │   │
│  │  - 策略引擎集成 (OPA/Rego)                 │   │
│  └─────────────────────────────────────────────┘   │
├─────────────────────────────────────────────────────┤
│                Transport Layer                      │
│  ┌─────────────────────────────────────────────┐   │
│  │  Authenticated Communication               │   │
│  │  - Unix Domain Socket + Capability Token   │   │
│  │  - Short-lived Token Renewal               │   │
│  └─────────────────────────────────────────────┘   │
├─────────────────────────────────────────────────────┤
│                Storage Layer                        │
│  ┌─────────────────────────────────────────────┐   │
│  │  Encrypted Storage                         │   │
│  │  - SQLCipher (AES-256)                   │   │
│  │  - Client-side Encryption                  │   │
│  │  - Key Management (Keychain)              │   │
│  └─────────────────────────────────────────────┘   │
├─────────────────────────────────────────────────────┤
│                Audit Layer                          │
│  ┌─────────────────────────────────────────────┐   │
│  │  Immutable Audit Log                       │   │
│  │  - Append-only SQLite                      │   │
│  │  - SHA256 Chain for Integrity             │   │
│  └─────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────┘
```

---

## 核心功能

### 1. 密钥管理 (Keychain Integration)

**功能描述**: 与 macOS Keychain 集成，安全存储各类密钥

**技术实现**:
- 使用 macOS Keychain API
- 支持多种密钥类型 (API_KEY, ENCRYPTION_KEY, TOKEN, PASSWORD)
- 自动前缀服务名 (`com.sharedbrain.*`)

**接口**:
```python
key_manager = KeychainManager(service_prefix="com.sharedbrain")
key_manager.store("api_key", "sk-xxx...")
retrieved_key = key_manager.retrieve("api_key")
```

### 2. 数据加密 (SQLCipher)

**功能描述**: 本地数据库加密，防止数据泄露

**技术实现**:
- SQLCipher (AES-256) 加密
- 客户端加密 + 服务端存储
- 透明加密/解密

**接口**:
```python
encrypted_db = EncryptedDatabase(key_from_keychain)
encrypted_db.store_sensitive_data(data)
retrieved_data = encrypted_db.retrieve_data(id)
```

### 3. 能力认证 (Capability Tokens)

**功能描述**: 基于能力的访问控制，最小权限原则

**技术实现**:
- Macaroons 或 PASETO 令牌
- 短生命周期令牌
- 基于范围的权限控制

**接口**:
```python
token = capability_engine.generate_token(
    subject="agent_x",
    permissions=["read:memory", "write:cache"],
    expiry_minutes=30
)
```

### 4. 审计日志 (Immutable Audit)

**功能描述**: 不可篡改的操作日志记录

**技术实现**:
- 追加只写的 SQLite 数据库
- SHA256 链确保完整性
- 定期完整性验证

**接口**:
```python
audit_logger.log_action(
    actor="agent_y",
    action="read",
    resource="memory_chunk_123",
    timestamp=datetime.now()
)
```

### 5. 提示安全 (Prompt Security)

**功能描述**: 防止提示注入和恶意输入

**技术实现**:
- 本地安全分类器
- 来源过滤机制
- 规则清洗引擎

**接口**:
```python
security_checker = PromptSecurityChecker()
is_safe, reason = security_checker.validate_input(user_input)
```

---

## 快速开始

### 环境准备

```bash
# 安装依赖
pip install pysqlcipher3 cryptography python-macaroons

# 初始化安全模块
python -m Infrastructure.Security.init
```

### 基本使用

```python
from Infrastructure.Security.manager import SecurityManager

# 初始化安全管理器
security_mgr = SecurityManager()

# 存储敏感信息
security_mgr.encrypt_and_store("api_keys", {
    "openai": "sk-...",
    "anthropic": "..."
})

# 获取认证令牌
auth_token = security_mgr.get_capability_token(
    agent_id="worker-qwen",
    permissions=["read:knowledge", "write:cache"]
)

# 记录审计日志
security_mgr.audit_log(
    action="access_resource",
    resource_type="knowledge_base",
    resource_id="kb_001"
)
```

---

## 配置选项

| 配置项 | 默认值 | 说明 |
|--------|--------|------|
| KEYCHAIN_SERVICE_PREFIX | com.sharedbrain | Keychain 服务前缀 |
| TOKEN_EXPIRY_MINUTES | 30 | 能力令牌有效期 |
| AUDIT_LOG_RETENTION_DAYS | 90 | 审计日志保留天数 |
| ENCRYPTION_ALGORITHM | AES-256 | 加密算法 |
| SECURITY_CHECK_LEVEL | HIGH | 安全检查级别 |

---

## 最佳实践

1. **最小权限**: 始终授予 Agent 最小必要权限
2. **定期轮换**: 定期轮换密钥和令牌
3. **审计跟踪**: 记录所有敏感操作
4. **安全验证**: 输入验证和输出过滤
5. **监控告警**: 监控异常访问模式

---

## 故障排除

### 常见问题

**Q: Keychain 访问失败**
A: 检查应用是否具有 Keychain 访问权限，在系统偏好设置中授权

**Q: 数据库加密错误**
A: 确认 SQLCipher 正确安装，检查加密密钥是否正确

**Q: 令牌验证失败**
A: 检查令牌是否过期，确认权限范围是否匹配

### 调试命令

```bash
# 检查安全模块状态
python -m Infrastructure.Security.health_check

# 验证审计日志完整性
python -m Infrastructure.Security.verify_audit_integrity
```

---

**文档更新时间**: 2026-02-13  
**模块负责人**: @Worker-Kiro  
**安全策略版本**: v1.0
**格式优化**: 2026-02-14 (TC-4)