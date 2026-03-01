---
owner: '@Worker-Antigravity'
status: DRAFT
created: '2026-02-18'
integration_target: SharedBrain Sensor/Antibody Network
genomic_role: ANTIBODY-SENSOR
repository: https://github.com/p-e-w/heretic
version: '1.0'
Status: DRAFT
Version: 1.0
Owner: TBD
Created: 2026-02-20
Layer: L3
Type: Documentation
Authority: 06-context/INDEX.md
---


# Knowledge: GitHub - Heretic

## L0: Formal Logic & Core Engine
Heretic 采用规则驱动的扫描引擎，其核心逻辑在于通过 AST 解析与特征匹配识别系统弱点。它定义了一套形式化的安全规则集，用于描述已知漏洞的静态与动态特征。

## L1: Interface & CLI
- **Installation**:
  ```bash
  git clone https://github.com/p-e-w/heretic.git
  ./install.sh
  ```
- **Execution**:
  ```bash
  heretic scan --target [target] --output [report.json]
  ```
- **Configuration**: 通过 YAML 定义自定义安全规则，支持与 CI/CD pipeline 的原始对接。

## L2: Narrative & Antibody Patterns
### Security Philosophy
Heretic 代表了"主动防御"的理念。在 SharedBrain 中，其模式被用于 **Antibody** 机器人的前置扫描层，确保所有新入库的逻辑不包含明显的注入漏洞。
- **Input Validation Pattern**: 强制要求所有入口点进行语义级清理。
- **Access Control Enforcement**: 映射到 SharedBrain 的 RBAC 治理框架。

### Integration Stories

#### Story 1: Pre-Commit Security Gate
When code is proposed to core layers, Heretic scans for:
- SQL injection vulnerabilities in query builders
- Command injection in shell invocations
- Path traversal in file operations
- Unauthorized API calls

```python
# Heretic pre-commit hook
heretic scan --rules /etc/sharedbrain/security-rules.yaml \
  --target git:HEAD --fail-on critical
```

#### Story 2: Continuous Antibody Verification
SharedBrain's Cortex periodically runs security re-scans on all loaded knowledge documents to ensure no logic drift.

#### Story 3: Threat Response Automation
When Heretic detects new vulnerability patterns, it triggers automated mitigation through Antibody agents.

## L3: Integration Touchpoints
- **Cortex Integration**: Pre-validation layer for new components
- **Knowledge Graph**: Records security findings as entities
- **Event Stream**: Publishes security alerts to monitoring system
- **Access Control**: Feeds into RBAC decision engine

### Observable Metrics
- `security_scan_duration_ms`: Time to scan component
- `vulnerabilities_detected`: Count by severity (critical, high, medium)
- `remediation_time_hours`: Time to fix identified issues
