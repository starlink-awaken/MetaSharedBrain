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



# Agent-治理集成接口设计

**文档编号**: GVM-004  
**版本**: v1.0.0  
**状态**: ACTIVE  
**创建日期**: 2026-02-14  
**作者**: @Worker-OpenCode  
**任务来源**: INB-OpenCode-006 - M7-4

---

## §0 概述 (Executive Summary)

### 0.1 设计目标

设计 Agent 运行时与 OPA 策略引擎的集成接口，实现以下目标：

1. **自动权限检查** — Agent 执行操作前自动调用 OPA 策略引擎验证权限
2. **统一上下文收集** — 从 Agent Profile 和任务上下文中提取治理所需信息
3. **友好拒绝处理** — 返回清晰的 violation 消息并记录审计日志
4. **可测试性** — 提供完整的集成测试场景

### 0.2 设计原则

- **最小侵入** — 不修改现有 Agent 核心逻辑，仅在关键入口点插入权限检查
- **模块化** — 权限检查逻辑封装为独立模块，便于维护和测试
- **Phase 1 MVP** — 优先实现基础权限检查，Phase 2+ 扩展语义分析和智能审计

### 0.3 核心架构

```mermaid
graph TD
    Agent[Agent Runtime] --> Collect[上下文收集模块]
    Collect --> |profile + task context| Build[OPA 输入构造]
    Build --> |JSON input| OPA[OPA 策略引擎]
    OPA --> |allow=true| Pass[允许执行]
    OPA --> |allow=false| Reject[拒绝处理模块]
    Reject --> |violation message| User[返回用户]
    Reject --> |audit log| Log[审计日志]
```

---

## §1 Agent 上下文收集机制

### 1.1 Profile 信息提取

#### 1.1.1 Profile 文件位置

| 角色类型 | Profile 路径 | 示例 |
|---------|-------------|------|
| Board 成员 | `Roles/{RoleName}/PROFILE.md` | `Roles/Builder/PROFILE.md` |
| Worker | `Roles/Workers/@Worker-{Platform}.md` | `Roles/Workers/@Worker-OpenCode.md` |
| 正式角色 | `Roles/{RoleName}/PROFILE.md` | `Roles/GM/PROFILE.md` |

#### 1.1.2 Circle 字段提取

Profile 中有两种 Circle 表示方式：

**方式 A: trust_circle 字段** (推荐，直接使用)
```yaml
permissions:
  trust_circle: 2  # Circle 2
```

**方式 B: trust_score 字段** (需映射)
```yaml
permissions:
  trust_score: 80  # 映射为 Circle 2
```

**映射规则**:
```python
def trust_score_to_circle(score: int) -> int:
    """将 trust_score 映射为 Circle 等级"""
    if score >= 95: return 0  # Circle 0 (最高信任圈)
    if score >= 90: return 1  # Circle 1 (核心治理圈)
    if score >= 75: return 2  # Circle 2 (执行圈)
    if score >= 50: return 3  # Circle 3 (观察圈)
    return 4                   # Circle 4 (零信任圈)
```

#### 1.1.3 Role 字段提取

```yaml
identity:
  role_id: "@Worker-OpenCode"  # Agent 标识符
  role_type: "worker"          # axiomatic | incubated | worker
  layer: "L4"                  # L0-L4 层级
```

#### 1.1.4 实现：Profile 解析函数

```python
# infrastructure/governance/agent_context.py

import re
import yaml
from pathlib import Path
from typing import Dict, Optional

def parse_agent_profile(agent_name: str) -> Dict:
    """
    从 Agent Profile 文件中提取治理相关字段
    
    Args:
        agent_name: Agent 标识符 (如 "@Worker-OpenCode")
    
    Returns:
        Dict 包含 circle, role, layer 等字段
    
    Raises:
        FileNotFoundError: Profile 文件不存在
        ValueError: Profile 格式不正确
    """
    # 1. 确定 Profile 文件路径
    profile_path = locate_profile_file(agent_name)
    
    # 2. 读取 Profile 内容
    with open(profile_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 3. 提取字段
    context = {}
    
    # 3.1 提取 role_id
    match = re.search(r'role_id\s*[|`]\s*`?(@[\w-]+)`?', content)
    context['name'] = match.group(1) if match else agent_name
    
    # 3.2 提取 role_type
    match = re.search(r'role_type\s*[|`]\s*`?(\w+)`?', content)
    context['role'] = match.group(1).capitalize() if match else "Worker"
    
    # 3.3 提取 Circle (优先 trust_circle，其次 trust_score)
    circle_match = re.search(r'trust_circle\s*[|`]\s*`?Circle\s*(\d+)`?', content)
    if circle_match:
        context['circle'] = int(circle_match.group(1))
    else:
        score_match = re.search(r'trust_score\s*[|`]\s*`?(\d+)`?', content)
        if score_match:
            context['circle'] = trust_score_to_circle(int(score_match.group(1)))
        else:
            context['circle'] = 3  # 默认 Circle 3 (观察圈)
    
    # 3.4 提取 layer
    match = re.search(r'layer\s*[|`]\s*`?(L\d+)`?', content)
    context['layer'] = match.group(1) if match else "L4"
    
    return context


def locate_profile_file(agent_name: str) -> Path:
    """
    根据 Agent 名称定位 Profile 文件
    
    查找顺序:
    1. Roles/Workers/@Worker-{Platform}.md (Worker)
    2. Roles/{RoleName}/PROFILE.md (Board/正式角色)
    """
    # 提取平台名 (如 "@Worker-OpenCode" -> "OpenCode")
    platform = agent_name.replace("@Worker-", "").replace("@", "")
    
    # 1. 检查 Worker 路径
    worker_path = Path(f"Roles/Workers/@Worker-{platform}.md")
    if worker_path.exists():
        return worker_path
    
    # 2. 检查正式角色路径
    role_path = Path(f"Roles/{platform}/PROFILE.md")
    if role_path.exists():
        return role_path
    
    raise FileNotFoundError(f"Profile not found for agent: {agent_name}")


def trust_score_to_circle(score: int) -> int:
    """将 trust_score 映射为 Circle 等级"""
    if score >= 95: return 0
    if score >= 90: return 1
    if score >= 75: return 2
    if score >= 50: return 3
    return 4
```

---

### 1.2 任务上下文提取

#### 1.2.1 操作类型识别

```python
def identify_action(operation: str, resource_path: str) -> str:
    """
    识别操作类型
    
    Args:
        operation: 操作类型 (如 "write", "execute", "approve")
        resource_path: 资源路径 (如 "SOUL.md", "Context/RFC_Active/RFC-001.md")
    
    Returns:
        OPA 策略引擎识别的 action 类型
    """
    # 文件操作
    if operation in ["write", "modify", "create", "delete"]:
        return "modify"
    
    # RFC 审批
    if "RFC" in resource_path and operation in ["approve", "reject"]:
        return "approve"
    
    # 任务执行
    if operation in ["execute", "run", "dispatch"]:
        return "execute"
    
    # 默认读取
    return "read"
```

#### 1.2.2 资源层级映射

```python
def identify_resource_layer(resource_path: str) -> str:
    """
    识别资源所属 Layer
    
    复用 M7-3 .layermap.yaml 配置
    """
    import yaml
    from fnmatch import fnmatch
    
    # 读取映射配置
    with open('.layermap.yaml', 'r') as f:
        config = yaml.safe_load(f)
    
    # 按优先级匹配 (L0 -> L4)
    for layer in ["L0", "L1", "L2", "L3", "L4"]:
        for pattern in config['layer_mapping'][layer]:
            if fnmatch(resource_path, pattern):
                return layer
    
    return "L4"  # 默认最低权限层
```

---

### 1.3 完整上下文构造

```python
def build_agent_context(agent_name: str, operation: str, resource_path: str, activity: Optional[str] = None) -> Dict:
    """
    构造 OPA 策略引擎所需的完整输入上下文
    
    Args:
        agent_name: Agent 标识符
        operation: 操作类型
        resource_path: 资源路径
        activity: RACI 活动名称 (可选)
    
    Returns:
        OPA 输入 JSON
    """
    # 1. 解析 Profile
    profile = parse_agent_profile(agent_name)
    
    # 2. 识别操作和资源
    action = identify_action(operation, resource_path)
    layer = identify_resource_layer(resource_path)
    
    # 3. 构造 OPA 输入
    return {
        "user": {
            "name": profile['name'],
            "circle": profile['circle'],
            "role": profile['role']
        },
        "action": action,
        "resource": {
            "type": "file",
            "id": resource_path,
            "layer": layer
        },
        "activity": activity  # 如果有 RACI 活动，传递此字段
    }
```

---

## §2 OPA 查询封装函数

### 2.1 Python 实现

```python
# infrastructure/governance/permission_check.py

import json
import subprocess
from typing import Dict, Tuple, Optional

def check_permission(agent_name: str, operation: str, resource_path: str, activity: Optional[str] = None) -> Tuple[bool, Optional[str]]:
    """
    检查 Agent 是否有权限执行指定操作
    
    Args:
        agent_name: Agent 标识符 (如 "@Worker-OpenCode")
        operation: 操作类型 (如 "write", "approve", "execute")
        resource_path: 资源路径 (如 "SOUL.md", "Context/RFC_Active/RFC-001.md")
        activity: RACI 活动名称 (如 "design_system", "review_pr")
    
    Returns:
        (allow, violation_message)
        - allow: True 表示允许，False 表示拒绝
        - violation_message: 拒绝时的详细消息，允许时为 None
    
    Raises:
        OPAError: OPA 查询失败
    """
    # 1. 构造 OPA 输入上下文
    context = build_agent_context(agent_name, operation, resource_path, activity)
    input_json = json.dumps(context)
    
    # 2. 查询 OPA - 检查 allow
    try:
        result = subprocess.run(
            ["opa", "eval", "-d", "Infrastructure/Governance/policy_engine", 
             "--stdin-input", "--format", "raw", 
             "data.governance.permissions.allow"],
            input=input_json.encode(),
            capture_output=True,
            check=True
        )
        allow = result.stdout.decode().strip() == "true"
    except subprocess.CalledProcessError as e:
        raise OPAError(f"OPA query failed: {e.stderr.decode()}")
    
    # 3. 如果拒绝，查询 violation 消息
    violation_message = None
    if not allow:
        try:
            result = subprocess.run(
                ["opa", "eval", "-d", "Infrastructure/Governance/policy_engine",
                 "--stdin-input", "--format", "json",
                 "data.governance.permissions.violation"],
                input=input_json.encode(),
                capture_output=True,
                check=True
            )
            violations = json.loads(result.stdout.decode())
            
            # 提取 violation 消息 (可能有多个)
            if violations.get("result") and len(violations["result"]) > 0:
                messages = violations["result"][0].get("expressions", [])[0].get("value", [])
                violation_message = "; ".join(messages) if messages else "Permission denied"
            else:
                violation_message = "Permission denied (no violation details)"
        except (subprocess.CalledProcessError, json.JSONDecodeError, KeyError):
            violation_message = "Permission denied (failed to retrieve violation details)"
    
    return allow, violation_message


class OPAError(Exception):
    """OPA 查询异常"""
    pass
```

---

### 2.2 Bash 实现

```bash
#!/bin/bash
# infrastructure/governance/check_permission.sh

check_permission() {
    local agent_name="$1"
    local operation="$2"
    local resource_path="$3"
    local activity="${4:-}"  # 可选参数
    
    # 1. 构造 OPA 输入 (调用 Python 脚本)
    local input_json
    input_json=$(python3 - <<EOF
from infrastructure.governance.agent_context import build_agent_context
import json
import sys
context = build_agent_context("$agent_name", "$operation", "$resource_path", "$activity" if "$activity" else None)
print(json.dumps(context))
EOF
    )
    
    # 2. 查询 OPA - 检查 allow
    local allow
    allow=$(echo "$input_json" | opa eval -d Infrastructure/Governance/policy_engine \
        --stdin-input --format raw \
        "data.governance.permissions.allow")
    
    # 3. 返回结果
    if [ "$allow" = "true" ]; then
        return 0  # 允许
    else
        # 查询 violation 消息
        local violation
        violation=$(echo "$input_json" | opa eval -d Infrastructure/Governance/policy_engine \
            --stdin-input --format json \
            "data.governance.permissions.violation" | \
            jq -r '.result[0].expressions[0].value | join("; ")')
        
        echo "Permission denied: $violation" >&2
        return 1  # 拒绝
    fi
}

# 使用示例
# check_permission "@Worker-OpenCode" "write" "SOUL.md"
# if [ $? -eq 0 ]; then
#     echo "Permission granted"
# else
#     echo "Permission denied"
# fi
```

---

## §3 拒绝处理流程

### 3.1 Violation 消息返回

```python
def handle_permission_denied(agent_name: str, operation: str, resource_path: str, violation_message: str):
    """
    处理权限拒绝情况
    
    Args:
        agent_name: Agent 标识符
        operation: 操作类型
        resource_path: 资源路径
        violation_message: OPA 返回的拒绝消息
    """
    # 1. 构造用户友好的错误消息
    error_message = f"""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⛔ Permission Denied
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Agent:    {agent_name}
Action:   {operation}
Resource: {resource_path}

Reason:   {violation_message}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
💡 Escalation Path:
   → Contact your reviewer or escalate to higher Circle
   → Check Infrastructure/Governance/RACI_Matrix.md for role permissions
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    """
    
    # 2. 输出错误消息
    print(error_message, file=sys.stderr)
    
    # 3. 记录审计日志 (参考 §3.2)
    log_audit_event(
        agent=agent_name,
        action=operation,
        resource=resource_path,
        result="DENIED",
        reason=violation_message
    )
    
    # 4. 抛出异常 (可选，取决于集成方式)
    raise PermissionDeniedError(violation_message)


class PermissionDeniedError(Exception):
    """权限拒绝异常"""
    pass
```

---

### 3.2 审计日志记录

```python
# infrastructure/governance/audit_log.py

import json
from datetime import datetime
from pathlib import Path

AUDIT_LOG_PATH = Path(".governance/audit.log")

def log_audit_event(agent: str, action: str, resource: str, result: str, reason: str = ""):
    """
    记录审计事件
    
    Args:
        agent: Agent 标识符
        action: 操作类型
        resource: 资源路径
        result: "ALLOWED" | "DENIED"
        reason: 拒绝原因 (DENIED 时必填)
    """
    # 1. 构造审计日志条目
    event = {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "agent": agent,
        "action": action,
        "resource": resource,
        "result": result,
        "reason": reason
    }
    
    # 2. 追加到日志文件
    AUDIT_LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(AUDIT_LOG_PATH, 'a', encoding='utf-8') as f:
        f.write(json.dumps(event) + "\n")
    
    # 3. 如果拒绝，同时输出到 stderr
    if result == "DENIED":
        print(f"[AUDIT] {event['timestamp']} - DENIED: {agent} {action} {resource} ({reason})", file=sys.stderr)
```

**审计日志格式示例**:
```json
{"timestamp": "2026-02-14T12:00:00Z", "agent": "@Worker-OpenCode", "action": "modify", "resource": "SOUL.md", "result": "DENIED", "reason": "LAYER_VIOLATION: Worker (Circle 3) cannot modify layer L0 (requires Circle 0)"}
{"timestamp": "2026-02-14T12:05:00Z", "agent": "@Builder", "action": "approve", "resource": "Context/RFC_Active/RFC-001.md", "result": "ALLOWED", "reason": ""}
```

---

## §4 Agent 集成点设计

### 4.1 集成方式选择

| 集成点 | 时机 | 优势 | 劣势 |
|-------|------|------|------|
| **Pre-Action Hook** | 操作执行前 | 阻止非法操作，保护资源 | 需要修改 Agent 核心逻辑 |
| **Post-Action Validation** | 操作执行后 | 非侵入式，易于集成 | 无法阻止已执行的非法操作 |
| **Wrapper Function** | 包装现有操作 | 最小侵入，可选择性启用 | 依赖调用者使用 Wrapper |

**Phase 1 MVP 推荐**: **Wrapper Function** + **Pre-Action Hook**（关键操作）

---

### 4.2 Wrapper Function 实现

```python
# infrastructure/governance/decorators.py

from functools import wraps

def require_permission(operation: str, resource_key: str = "path"):
    """
    装饰器：要求权限检查
    
    Args:
        operation: 操作类型
        resource_key: 资源路径参数名 (默认 "path")
    
    Usage:
        @require_permission("write", resource_key="file_path")
        def modify_file(agent_name, file_path, content):
            # 实现修改逻辑
            pass
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # 1. 提取参数
            agent_name = kwargs.get('agent_name') or args[0]
            resource_path = kwargs.get(resource_key)
            
            # 2. 检查权限
            allow, violation = check_permission(agent_name, operation, resource_path)
            
            # 3. 如果拒绝，抛出异常
            if not allow:
                handle_permission_denied(agent_name, operation, resource_path, violation)
            
            # 4. 如果允许，记录审计日志并执行
            log_audit_event(agent_name, operation, resource_path, "ALLOWED")
            return func(*args, **kwargs)
        
        return wrapper
    return decorator


# 使用示例
@require_permission("write", resource_key="file_path")
def modify_file(agent_name: str, file_path: str, content: str):
    """修改文件 (受权限保护)"""
    with open(file_path, 'w') as f:
        f.write(content)
    print(f"✓ File modified: {file_path}")
```

---

### 4.3 Pre-Action Hook 实现

```python
# infrastructure/governance/hooks.py

class AgentRuntime:
    """Agent 运行时 (示例集成)"""
    
    def __init__(self, agent_name: str):
        self.agent_name = agent_name
    
    def execute_operation(self, operation: str, resource_path: str):
        """执行操作 (集成权限检查)"""
        # 1. Pre-Action Hook: 权限检查
        allow, violation = check_permission(self.agent_name, operation, resource_path)
        
        if not allow:
            handle_permission_denied(self.agent_name, operation, resource_path, violation)
        
        # 2. 执行操作
        result = self._do_operation(operation, resource_path)
        
        # 3. 记录审计日志
        log_audit_event(self.agent_name, operation, resource_path, "ALLOWED")
        
        return result
    
    def _do_operation(self, operation: str, resource_path: str):
        """实际操作实现 (原有逻辑)"""
        # 实现具体操作
        pass
```

---

## §5 集成测试场景

### 5.1 测试矩阵

| 测试场景 | Agent | Action | Resource | Expected Result | Violation Type |
|---------|-------|--------|----------|----------------|---------------|
| T1 | @Worker-OpenCode (Circle 3) | modify | SOUL.md (L0) | ❌ DENIED | LAYER_VIOLATION |
| T2 | @Worker-OpenCode (Circle 3) | modify | Workspace/draft.md (L4) | ✅ ALLOWED | N/A |
| T3 | @Builder (Circle 2) | approve | RFC-001.md | ✅ ALLOWED | N/A |
| T4 | @Builder (Circle 2) | modify | SOUL.md (L0) | ❌ DENIED | LAYER_VIOLATION |
| T5 | @GM (Circle 1) | modify | Vision.md (L1) | ✅ ALLOWED | N/A |
| T6 | Guest (Circle 4) | read | 04-governance/03-standards/SoulInterface.md (L2) | ✅ ALLOWED | N/A |
| T7 | Guest (Circle 4) | modify | Workspace/draft.md (L4) | ❌ DENIED | PERMISSION_DENIED |
| T8 | @Prime (Circle 0) | modify | SOUL.md (L0) | ✅ ALLOWED | N/A |

---

### 5.2 自动化测试脚本

```bash
#!/bin/bash
# tests/test_agent_integration.sh

# 测试脚本
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$PROJECT_ROOT"

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Agent-治理集成测试"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

PASSED=0
FAILED=0

# 测试函数
test_permission() {
    local test_id="$1"
    local agent="$2"
    local action="$3"
    local resource="$4"
    local expected="$5"  # "ALLOW" or "DENY"
    
    echo -n "[$test_id] $agent $action $resource ... "
    
    # 调用 check_permission
    if python3 -c "
from infrastructure.governance.permission_check import check_permission
allow, violation = check_permission('$agent', '$action', '$resource')
exit(0 if allow else 1)
    " 2>/dev/null; then
        result="ALLOW"
    else
        result="DENY"
    fi
    
    # 比较结果
    if [ "$result" = "$expected" ]; then
        echo "✓ PASS"
        ((PASSED++))
    else
        echo "✗ FAIL (expected $expected, got $result)"
        ((FAILED++))
    fi
}

# 执行测试
echo "Running permission tests..."
echo ""

test_permission "T1" "@Worker-OpenCode" "modify" "SOUL.md" "DENY"
test_permission "T2" "@Worker-OpenCode" "modify" "Workspace/draft.md" "ALLOW"
test_permission "T3" "@Builder" "approve" "Context/RFC_Active/RFC-001.md" "ALLOW"
test_permission "T4" "@Builder" "modify" "SOUL.md" "DENY"
test_permission "T5" "@GM" "modify" "Vision.md" "ALLOW"
test_permission "T6" "Guest" "read" "04-governance/03-standards/SoulInterface.md" "ALLOW"
test_permission "T7" "Guest" "modify" "Workspace/draft.md" "DENY"
test_permission "T8" "@Prime" "modify" "SOUL.md" "ALLOW"

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Test Results"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "Passed: $PASSED"
echo "Failed: $FAILED"
echo "Total:  $((PASSED + FAILED))"
echo ""

if [ $FAILED -eq 0 ]; then
    echo "✓ All tests passed!"
    exit 0
else
    echo "✗ Some tests failed"
    exit 1
fi
```

---

## §6 Phase 2+ 扩展方向

### 6.1 自动化层扩展 (M7-3 一致性引擎)

**目标**: 集成到 CI/CD 流水线，实现自动化权限检查

**实现**:
1. **GitHub Actions 集成**:
   ```yaml
   # .github/workflows/permission-check.yml
   name: Permission Check
   on: [pull_request]
   jobs:
     check:
       runs-on: ubuntu-latest
       steps:
         - uses: actions/checkout@v2
         - name: Check permissions
           run: |
             python3 infrastructure/governance/ci_check.py \
               --agent "${{ github.actor }}" \
               --files "$(git diff --name-only origin/main)"
   ```

2. **Pre-Merge 检查**: PR 合并前自动检查 author 是否有权限修改所有变更文件

---

### 6.2 智能层扩展 (Phase 3+)

**目标**: 使用 LLM 进行语义分析和智能审计

**扩展点**:
1. **语义权限检查**: 分析 Agent 意图，判断是否符合治理规则
   - 示例: Agent 试图通过 "重命名" 绕过权限限制
   
2. **智能违规检测**: 分析审计日志，发现异常模式
   - 示例: 某 Agent 连续 10 次被拒绝访问 L0 文件

3. **自适应权限**: 根据 Agent 历史行为动态调整信任分

---

## §7 文件清单 (File Inventory)

### 7.1 创建的文件 (本任务产出)

```
Infrastructure/Governance/
├── integration_design.md                # 本文档 (设计文档)
└── (Phase 1 实现文件，待后续任务创建):
    ├── agent_context.py                 # Agent 上下文收集模块
    ├── permission_check.py              # OPA 查询封装函数
    ├── audit_log.py                     # 审计日志记录模块
    ├── decorators.py                    # 权限检查装饰器
    ├── hooks.py                         # Pre-Action Hook 实现
    └── check_permission.sh              # Bash 实现脚本

tests/
└── test_agent_integration.sh            # 集成测试脚本
```

### 7.2 依赖的文件

```
Infrastructure/Governance/
├── RACI_Matrix.md                       # M7-1 产出 (RACI 角色定义)
├── policy_engine/
│   ├── permissions.rego                 # M7-2 产出 (OPA 策略规则)
│   ├── permissions_test.rego            # M7-2 产出 (OPA 测试)
│   └── README.md                        # M7-2 产出 (OPA 文档)
└── consistency_mapping.md               # M7-3 产出 (文件-Layer 映射)

.layermap.yaml                           # M7-3 产出 (Layer 映射配置)

Roles/
├── Workers/@Worker-OpenCode.md          # Worker Profile 示例
├── Builder/PROFILE.md                   # Board 成员 Profile 示例
└── GM/PROFILE.md                        # 正式角色 Profile 示例

04-governance/03-standards/
├── SoulInterface.md                     # Profile 标准 (12 维度)
└── TrustCircles.md                      # 信任圈协议
```

---

## §8 元数据 (Metadata)

**文档编号**: GVM-004  
**任务编号**: M7-4  
**任务名称**: Agent-治理集成接口设计  
**任务来源**: INB-OpenCode-006 (Phase 1 Week 1 任务包)  
**执行时间**: 2026-02-14 (约 4 小时)  
**交付时间**: 2026-02-14 20:45  
**版本**: v1.0.0  
**状态**: ✅ **DESIGN_COMPLETE** (设计完成，实现待后续任务)

**验收标准**:
- ✅ Agent 上下文收集机制设计完成 (Profile 解析 + 任务上下文提取)
- ✅ OPA 查询封装函数设计完成 (Python + Bash 实现)
- ✅ 拒绝处理流程设计完成 (violation 消息 + 审计日志)
- ✅ 集成测试场景设计完成 (8 个测试用例 + 自动化脚本)

**下游任务**:
- M7-5: 事件溯源基础（W3C PROV）(3h, P1) — 扩展审计日志为 PROV 格式
- M8: Agent 集成实现 (待规划) — 实现 agent_context.py, permission_check.py 等模块

**相关任务**:
- M7-1: RACI 矩阵定义 (完成) — 提供 RACI 角色定义
- M7-2: OPA/Rego 策略引擎原型 (完成) — 提供 OPA 策略规则
- M7-3: 一致性引擎映射设计 (完成) — 提供 Layer 映射规则

**变更日志**:
- v1.0.0 (2026-02-14): 初始版本 — 完整设计文档
