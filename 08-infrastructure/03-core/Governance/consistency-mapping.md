---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 08-infrastructure/INDEX.md
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: L4
Constraint: REQUIRED
A: "1. \u5728 Agent Profile \u4E2D\u5B9A\u4E49 `circle` \u548C `role`"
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



# Governance Consistency Mapping

**文档 ID**: GVM-003  
**版本**: v1.0.0  
**状态**: ACTIVE  
**创建时间**: 2026-02-14  
**作者**: @Worker-OpenCode  
**关联任务**: M7-3 (Phase 1 Week 1)

---

## §0 概述 (Overview)

### 文档目的

定义 SharedBrain 文件系统到治理层级的映射规则，实现自动化的一致性检查，确保文件修改操作遵守治理框架（Circle 权限 + RACI 矩阵 + Layer 边界保护）。

### 核心概念

**一致性引擎** (Consistency Engine) 是 Cosmology 定义的三层验证机制，用于在不同抽象层次上检查系统一致性：

1. **Static Layer (静态层)** — 编译时/提交前检查（语法、格式、基础规则）
2. **Automated Layer (自动化层)** — CI/CD 集成检查（回归测试、指标告警）
3. **Intelligent Layer (智能层)** — LLM 推理检查（语义分析、宪法级审查）

本文档聚焦 **Static Layer** 的实现，为 Phase 1 MVP 提供文件系统到治理规则的映射。

### 设计原则

| 原则 | 说明 |
|------|------|
| **自动化优先** | 减少人工干预，通过 Git Hooks 自动触发权限检查 |
| **快速失败** | 在提交前（pre-commit）而非推送后发现问题 |
| **清晰映射** | 文件路径到 Layer 的映射规则简单明确，便于理解和审计 |
| **渐进增强** | Phase 1 实现基础规则，Phase 2+ 扩展智能检查 |

---

## §1 文件系统到 Layer 的映射 (File System to Layer Mapping)

### 1.1 Layer 层级定义

继承自 `SoulInterface.md` 和 `permissions.rego` 的 Layer 定义：

| Layer | 文件类型 | 修改权限 | 示例 |
|-------|---------|---------|------|
| **L0** | 宪法级文档 | Circle 0 (God Mode) | `SOUL.md`, `.layermap.yaml` |
| **L1** | 愿景与组织架构 | Circle 0-1 (Prime + Board) | `Vision.md`, `Constitution.md` |
| **L2** | 标准与治理规则 | Circle 0-1 (Prime + Board) | `04-governance/03-standards/*.md`, `Infrastructure/Governance/*.md` |
| **L3** | 基础设施与项目 | Circle 0-2 (Prime + Board + Strategy) | `Infrastructure/`, `Projects/`, `Agents/Implementation/` |
| **L4** | 工作空间与产出 | Circle 0-3 (Prime + Board + Strategy + Execution) | `Workspace/`, `Memories/`, `Hive/` |

### 1.2 路径模式映射规则

**设计方法**: 使用 Glob 模式匹配文件路径，自动推断 Layer 级别。

```yaml
# 文件路径 → Layer 映射（优先级从高到低）
layer_mapping:
  L0:
    - "SOUL.md"                          # 宪法文档
    - ".layermap.yaml"                   # Layer 映射配置（自举）
    - ".governance/**"                   # 治理配置目录
  
  L1:
    - "Vision.md"                        # 愿景文档
    - "Constitution.md"                  # 组织宪章
    - "Organization/**"                  # 组织架构（如果存在）
  
  L2:
    - "04-governance/03-standards/**/*.md"                # 标准文档
    - "Infrastructure/Governance/**"     # 治理规则
    - "Agents/Profiles/**/*.md"          # Agent 身份定义
  
  L3:
    - "Infrastructure/**"                # 基础设施（排除 Governance）
    - "Projects/**"                      # 项目目录
    - "Agents/Implementation/**"         # Agent 实现
    - "Report/**"                        # 报告与分析
  
  L4:
    - "Workspace/**"                     # 个人工作空间
    - "Memories/**"                      # 记忆与反馈
    - "Hive/**"                          # 协作通信
    - "**/*.tmp"                         # 临时文件
    - "**/*.log"                         # 日志文件

# 特殊规则
exceptions:
  # 这些文件无需权限检查（公开只读）
  readonly:
    - "README.md"                        # 项目说明
    - "LICENSE"                          # 许可证
    - "**/.gitkeep"                      # Git 占位符
  
  # 这些目录完全排除检查（不受治理约束）
  ignored:
    - ".git/**"                          # Git 内部文件
    - "node_modules/**"                  # 依赖包
    - "__pycache__/**"                   # Python 缓存
    - ".DS_Store"                        # macOS 系统文件
```

### 1.3 映射规则优先级

**匹配逻辑** (从高到低):

1. **精确匹配** — `SOUL.md` 直接匹配 L0
2. **目录前缀** — `04-governance/03-standards/SoulInterface.md` 匹配 `04-governance/03-standards/**` (L2)
3. **通配符** — `Workspace/draft.txt` 匹配 `Workspace/**` (L4)
4. **默认规则** — 未匹配的文件默认为 **L4** (最低权限要求)

**冲突解决**:
- 如果一个文件同时匹配多个规则，取 **Layer 级别最低**（权限要求最高）的规则
- 示例: `Infrastructure/Governance/RACI_Matrix.md` 匹配 L2 和 L3，取 L2

---

## §2 三层一致性引擎映射 (Three-Layer Consistency Engine Mapping)

### 2.1 三层架构设计

```
┌─────────────────────────────────────────────────────────────┐
│  Intelligent Layer (智能层) — Phase 2+                      │
│  ├─ LLM 语义分析 (检查修改是否符合宪法精神)                 │
│  ├─ Knowledge Curator (知识一致性审查)                      │
│  └─ Health Monitor (系统健康检查)                           │
├─────────────────────────────────────────────────────────────┤
│  Automated Layer (自动化层) — Phase 2+                      │
│  ├─ CI/CD 集成 (回归测试、构建验证)                         │
│  ├─ Sync Manager (多副本同步检查)                           │
│  └─ Log Analyst (指标告警)                                  │
├─────────────────────────────────────────────────────────────┤
│  Static Layer (静态层) — Phase 1 MVP ✅                     │
│  ├─ Git Hooks (pre-commit/pre-push)                         │
│  ├─ OPA/Rego 策略引擎 (权限检查)                            │
│  └─ Consistency Checker (格式、规则检查)                     │
└─────────────────────────────────────────────────────────────┘
```

### 2.2 Static Layer 实现 (Phase 1)

**职责**: 在文件提交前（pre-commit）或推送前（pre-push）自动检查权限。

#### 2.2.1 Git Hooks 触发点

| Hook | 触发时机 | 检查内容 | 失败处理 |
|------|---------|---------|---------|
| **pre-commit** | 执行 `git commit` 前 | 1. 文件路径 → Layer 映射<br>2. 用户 Circle → 权限检查<br>3. RACI 角色验证（如果提供 activity） | 拒绝提交，输出 violation 消息 |
| **pre-push** | 执行 `git push` 前 | 1. 累计所有提交的文件修改<br>2. 批量权限检查<br>3. 生成审计日志 | 拒绝推送，要求修复权限问题 |

#### 2.2.2 权限检查流程

```
┌──────────────┐
│ Git Hook     │
│ (pre-commit) │
└──────┬───────┘
       │
       ▼
┌──────────────────────────────┐
│ 1. 收集修改的文件列表        │
│    git diff --cached --name-only │
└──────┬───────────────────────┘
       │
       ▼
┌──────────────────────────────┐
│ 2. 查询 .layermap.yaml       │
│    文件路径 → Layer 映射      │
└──────┬───────────────────────┘
       │
       ▼
┌──────────────────────────────┐
│ 3. 识别当前用户身份          │
│    从环境变量/配置读取:       │
│    - USER_CIRCLE (0-4)       │
│    - USER_ROLE (Prime/Board/...) │
└──────┬───────────────────────┘
       │
       ▼
┌──────────────────────────────┐
│ 4. 调用 OPA 策略引擎         │
│    对每个文件执行:            │
│    opa eval -d permissions.rego \
│      --input '{"user": {...}, \
│                "action": "modify", \
│                "resource": {"layer": "L0", ...}}' \
│      data.governance.permissions.allow
└──────┬───────────────────────┘
       │
       ▼
       ├─ allow == true ─→ ✅ 通过
       │
       └─ allow == false ─→ ❌ 拒绝
            │
            ▼
       ┌──────────────────────┐
       │ 5. 查询 violation    │
       │    opa eval ... data.governance.permissions.violation
       └──────┬───────────────┘
              │
              ▼
       ┌──────────────────────┐
       │ 6. 输出拒绝消息      │
       │    LAYER_VIOLATION: Worker (Circle 3) cannot modify layer L0
       │    (requires Circle 0)
       └──────────────────────┘
```

#### 2.2.3 用户身份识别

**方法 1: 环境变量** (推荐 Phase 1)

```bash
# 在 ~/.bashrc 或 ~/.zshrc 中配置
export SHAREDBRAIN_USER_CIRCLE=3       # Circle 级别 (0-4)
export SHAREDBRAIN_USER_ROLE="Worker"  # RACI 角色
export SHAREDBRAIN_USER_NAME="Worker-OpenCode"  # Agent 名称
```

**方法 2: 配置文件** (Phase 2+)

```yaml
# .governance/user_config.yaml
user:
  name: "Worker-OpenCode"
  circle: 3
  role: "Worker"
  god_mode: false  # 是否临时启用 God Mode（需 Prime 批准）
```

**方法 3: Git Commit 签名** (Phase 2+)

从 Git 配置读取用户信息，映射到 Circle 和 Role：

```bash
git config user.email  # → 查找用户在 RACI 矩阵中的角色
```

### 2.3 Automated Layer 设计 (Phase 2+)

**职责**: CI/CD 集成，在推送后自动运行回归测试和指标检查。

#### 2.3.1 CI/CD 集成点

| 集成点 | 触发条件 | 检查内容 |
|-------|---------|---------|
| **GitHub Actions** | 推送到 main 分支 | 1. 运行 OPA 测试套件<br>2. 检查 RACI 矩阵一致性<br>3. 验证 Layer 映射完整性 |
| **Pre-merge Check** | 创建 Pull Request | 1. 权限检查（PR 作者是否有权限修改这些文件）<br>2. RACI 角色验证（如果 PR 涉及治理活动） |

#### 2.3.2 自动化测试

```yaml
# .github/workflows/governance-check.yml
name: Governance Consistency Check

on:
  push:
    branches: [main]
  pull_request:

jobs:
  consistency-check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Install OPA
        run: |
          curl -L -o opa https://openpolicyagent.org/downloads/latest/opa_linux_amd64
          chmod +x opa
      
      - name: Run OPA Tests
        run: |
          cd Infrastructure/Governance/policy_engine
          ../../opa test . -v
      
      - name: Check Layer Mapping
        run: |
          # 验证所有修改的文件都在 .layermap.yaml 中有定义
          python scripts/check_layer_mapping.py
      
      - name: Validate RACI Matrix
        run: |
          # 检查 RACI 矩阵与策略文件的一致性
          python scripts/validate_raci.py
```

### 2.4 Intelligent Layer 设计 (Phase 2+)

**职责**: LLM 推理，检查修改是否符合宪法精神和系统整体一致性。

#### 2.4.1 语义一致性检查

| 检查类型 | 实现方式 | 示例 |
|---------|---------|------|
| **宪法精神符合度** | LLM 分析修改是否违反 SOUL.md 核心原则 | 修改 RACI 矩阵时，检查是否保留了"Prime 最终决策权" |
| **跨文档一致性** | 知识图谱推理，检查修改是否导致矛盾 | 修改 Circle 定义后，检查是否与 RACI 矩阵中的角色映射冲突 |
| **架构健康度** | 系统指标分析，检查修改是否影响健康度 | 添加新的治理规则后，检查是否增加了过多复杂度 |

#### 2.4.2 智能审查流程

```
┌──────────────┐
│ Git Push     │
│ (已通过 Static/Automated 检查) │
└──────┬───────┘
       │
       ▼
┌──────────────────────────────┐
│ 1. Knowledge Curator 触发    │
│    提取修改内容摘要           │
└──────┬───────────────────────┘
       │
       ▼
┌──────────────────────────────┐
│ 2. LLM 语义分析              │
│    Prompt: "以下修改是否符合 SOUL.md 定义的...原则？" │
└──────┬───────────────────────┘
       │
       ▼
       ├─ 符合 ─→ ✅ 通过
       │
       └─ 不确定/违反 ─→ ⚠️ 人工审查
            │
            ▼
       ┌──────────────────────┐
       │ 3. 生成审查报告      │
       │    发送到 Hive/Bulletin │
       │    通知 @Prime 或 @Board │
       └──────────────────────┘
```

---

## §3 Git Hooks 实现 (Phase 1)

### 3.1 pre-commit Hook

**文件路径**: `.git/hooks/pre-commit`

```bash
#!/usr/bin/env bash
# SharedBrain Governance Pre-Commit Hook
# 检查文件修改是否符合 Layer 权限要求

set -e

# 配置
POLICY_DIR="Infrastructure/Governance/policy_engine"
LAYERMAP_FILE=".layermap.yaml"
OPA_BIN="opa"

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 检查依赖
if ! command -v $OPA_BIN &> /dev/null; then
    echo -e "${RED}Error: OPA not found. Install it with:${NC}"
    echo "  brew install opa"
    echo "  # or"
    echo "  curl -L -o /usr/local/bin/opa https://openpolicyagent.org/downloads/latest/opa_darwin_amd64"
    exit 1
fi

# 检查用户身份配置
if [ -z "$SHAREDBRAIN_USER_CIRCLE" ] || [ -z "$SHAREDBRAIN_USER_ROLE" ]; then
    echo -e "${YELLOW}Warning: User identity not configured.${NC}"
    echo "Set environment variables:"
    echo "  export SHAREDBRAIN_USER_CIRCLE=3"
    echo "  export SHAREDBRAIN_USER_ROLE=Worker"
    echo "  export SHAREDBRAIN_USER_NAME=Worker-YourName"
    echo ""
    echo -e "${YELLOW}Defaulting to Circle 3 (Worker) for this commit.${NC}"
    SHAREDBRAIN_USER_CIRCLE="${SHAREDBRAIN_USER_CIRCLE:-3}"
    SHAREDBRAIN_USER_ROLE="${SHAREDBRAIN_USER_ROLE:-Worker}"
    SHAREDBRAIN_USER_NAME="${SHAREDBRAIN_USER_NAME:-$(git config user.name)}"
fi

# 获取暂存文件列表（仅修改和新增）
STAGED_FILES=$(git diff --cached --name-only --diff-filter=AM)

if [ -z "$STAGED_FILES" ]; then
    echo -e "${GREEN}✓ No files to check.${NC}"
    exit 0
fi

# 加载 Layer 映射配置
if [ ! -f "$LAYERMAP_FILE" ]; then
    echo -e "${YELLOW}Warning: $LAYERMAP_FILE not found. Using default mapping.${NC}"
    # 默认映射逻辑（如果没有配置文件）
    function get_layer() {
        local file=$1
        case "$file" in
            SOUL.md|.layermap.yaml|.governance/*)
                echo "L0" ;;
            Vision.md|Constitution.md|Organization/*)
                echo "L1" ;;
            04-governance/03-standards/*|Infrastructure/Governance/*)
                echo "L2" ;;
            Infrastructure/*|Projects/*|Agents/Implementation/*|Report/*)
                echo "L3" ;;
            *)
                echo "L4" ;;
        esac
    }
else
    # 从 YAML 解析映射（需要 yq 或 Python）
    function get_layer() {
        local file=$1
        # 简化版：使用 Python 解析 YAML
        python3 -c "
import yaml, sys, fnmatch
with open('$LAYERMAP_FILE') as f:
    config = yaml.safe_load(f)
    mapping = config.get('layer_mapping', {})
    
    # 检查是否在排除列表中
    for pattern in config.get('exceptions', {}).get('ignored', []):
        if fnmatch.fnmatch('$file', pattern):
            sys.exit(0)  # 忽略该文件
    
    # 按优先级匹配
    for layer in ['L0', 'L1', 'L2', 'L3', 'L4']:
        for pattern in mapping.get(layer, []):
            if fnmatch.fnmatch('$file', pattern):
                print(layer)
                sys.exit(0)
    
    # 默认 L4
    print('L4')
"
    }
fi

# 检查每个文件
VIOLATIONS=0
echo "Checking ${#STAGED_FILES[@]} files against governance rules..."
echo ""

for file in $STAGED_FILES; do
    # 获取文件的 Layer
    LAYER=$(get_layer "$file")
    
    if [ -z "$LAYER" ]; then
        # 文件在忽略列表中，跳过
        continue
    fi
    
    # 构建 OPA 输入
    INPUT=$(cat <<EOF
{
  "user": {
    "name": "$SHAREDBRAIN_USER_NAME",
    "circle": $SHAREDBRAIN_USER_CIRCLE,
    "role": "$SHAREDBRAIN_USER_ROLE"
  },
  "action": "modify",
  "resource": {
    "type": "file",
    "id": "$file",
    "layer": "$LAYER"
  }
}
EOF
    )
    
    # 调用 OPA 检查权限
    ALLOW=$(echo "$INPUT" | $OPA_BIN eval -d "$POLICY_DIR" --stdin-input \
        --format raw data.governance.permissions.allow 2>/dev/null || echo "false")
    
    if [ "$ALLOW" = "true" ]; then
        echo -e "${GREEN}✓${NC} $file (Layer $LAYER)"
    else
        # 查询 violation 消息
        VIOLATION=$(echo "$INPUT" | $OPA_BIN eval -d "$POLICY_DIR" --stdin-input \
            --format raw 'data.governance.permissions.violation' 2>/dev/null || echo "[]")
        
        echo -e "${RED}✗${NC} $file (Layer $LAYER)"
        
        # 解析并输出 violation 消息
        if [ "$VIOLATION" != "[]" ] && [ "$VIOLATION" != "set()" ]; then
            echo "$VIOLATION" | python3 -c "
import sys, json
try:
    violations = json.load(sys.stdin)
    if isinstance(violations, list):
        for v in violations:
            print('  → ' + v)
    else:
        print('  → ' + str(violations))
except:
    pass
"
        else
            echo "  → PERMISSION_DENIED: $SHAREDBRAIN_USER_NAME (Circle $SHAREDBRAIN_USER_CIRCLE) cannot modify $file (Layer $LAYER)"
        fi
        
        VIOLATIONS=$((VIOLATIONS + 1))
    fi
done

echo ""

# 检查结果
if [ $VIOLATIONS -gt 0 ]; then
    echo -e "${RED}✗ Commit rejected: $VIOLATIONS file(s) violate governance rules.${NC}"
    echo ""
    echo "To override (use with caution):"
    echo "  git commit --no-verify"
    echo ""
    echo "To request permission:"
    echo "  Contact @Prime or @Board for Layer L0-L2 modifications."
    exit 1
else
    echo -e "${GREEN}✓ All files passed governance checks.${NC}"
    exit 0
fi
```

### 3.2 安装 Hook

**方法 1: 手动复制** (开发者本地)

```bash
# 创建 Hook
cp scripts/hooks/pre-commit .git/hooks/pre-commit
chmod +x .git/hooks/pre-commit

# 测试
git add SOUL.md
git commit -m "test"  # 应该被拒绝（除非是 Circle 0）
```

**方法 2: 自动安装脚本** (推荐)

```bash
# scripts/install-hooks.sh
#!/usr/bin/env bash

HOOK_DIR=".git/hooks"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "Installing SharedBrain governance hooks..."

# 复制 pre-commit hook
cp "$SCRIPT_DIR/hooks/pre-commit" "$HOOK_DIR/pre-commit"
chmod +x "$HOOK_DIR/pre-commit"

echo "✓ pre-commit hook installed."
echo ""
echo "Configure your user identity:"
echo "  export SHAREDBRAIN_USER_CIRCLE=3"
echo "  export SHAREDBRAIN_USER_ROLE=Worker"
echo "  export SHAREDBRAIN_USER_NAME=Worker-YourName"
```

### 3.3 配置文件 (.layermap.yaml)

**文件路径**: `.layermap.yaml`

```yaml
# SharedBrain Layer Mapping Configuration
# Version: 1.0.0
# Date: 2026-02-14

layer_mapping:
  L0:
    - "SOUL.md"
    - ".layermap.yaml"
    - ".governance/**"
  
  L1:
    - "Vision.md"
    - "Constitution.md"
    - "Organization/**"
  
  L2:
    - "04-governance/03-standards/**/*.md"
    - "Infrastructure/Governance/**"
    - "Agents/Profiles/**/*.md"
  
  L3:
    - "Infrastructure/**"  # 排除已在 L2 中定义的 Governance
    - "Projects/**"
    - "Agents/Implementation/**"
    - "Report/**"
  
  L4:
    - "Workspace/**"
    - "Memories/**"
    - "Hive/**"
    - "**/*.tmp"
    - "**/*.log"

exceptions:
  readonly:
    - "README.md"
    - "LICENSE"
    - "**/.gitkeep"
  
  ignored:
    - ".git/**"
    - "node_modules/**"
    - "__pycache__/**"
    - ".DS_Store"
    - "*.pyc"

# 用户身份配置（可选，优先级低于环境变量）
# user:
#   name: "Worker-OpenCode"
#   circle: 3
#   role: "Worker"
```

---

## §4 验证与测试 (Verification and Testing)

### 4.1 手动测试场景

| 测试场景 | 操作 | 预期结果 |
|---------|------|---------|
| **L0 文件保护** | Worker 修改 `SOUL.md` | ❌ 拒绝提交，输出 `LAYER_VIOLATION: Worker (Circle 3) cannot modify layer L0` |
| **L2 权限检查** | Worker 修改 `04-governance/03-standards/SoulInterface.md` | ❌ 拒绝提交 |
| **L4 正常操作** | Worker 修改 `Workspace/draft.md` | ✅ 允许提交 |
| **God Mode 绕过** | Prime (Circle 0) 修改任何文件 | ✅ 允许提交 |
| **Board 权限** | Board (Circle 1) 修改 `Vision.md` | ✅ 允许提交 |

### 4.2 自动化测试

```bash
# tests/test_layer_mapping.sh
#!/usr/bin/env bash

# 设置测试环境
export SHAREDBRAIN_USER_CIRCLE=3
export SHAREDBRAIN_USER_ROLE=Worker
export SHAREDBRAIN_USER_NAME=Worker-Test

# 测试 1: Worker 不能修改 L0
echo "Test 1: Worker cannot modify L0 files"
git add SOUL.md
if git commit -m "test" 2>&1 | grep -q "LAYER_VIOLATION"; then
    echo "✓ Test 1 passed"
else
    echo "✗ Test 1 failed"
fi
git reset HEAD~1  # 回滚

# 测试 2: Worker 可以修改 L4
echo "Test 2: Worker can modify L4 files"
touch Workspace/test.md
git add Workspace/test.md
if git commit -m "test" 2>&1 | grep -q "passed governance checks"; then
    echo "✓ Test 2 passed"
else
    echo "✗ Test 2 failed"
fi

# 测试 3: God Mode 可以修改任何文件
echo "Test 3: God Mode can modify any file"
export SHAREDBRAIN_USER_CIRCLE=0
git add SOUL.md
if git commit -m "test" 2>&1 | grep -q "passed governance checks"; then
    echo "✓ Test 3 passed"
else
    echo "✗ Test 3 failed"
fi
```

---

## §5 Phase 2+ 扩展方向 (Phase 2+ Extensions)

### 5.1 Automated Layer 集成

| 功能 | 实现方式 | 优先级 |
|------|---------|-------|
| **CI/CD 集成** | GitHub Actions + OPA 测试 | P0 |
| **PR 权限检查** | GitHub API + OPA 策略 | P1 |
| **自动化回归测试** | 修改后运行所有 OPA 测试 | P1 |
| **指标告警** | 检测治理规则复杂度增长 | P2 |

### 5.2 Intelligent Layer 集成

| 功能 | 实现方式 | 优先级 |
|------|---------|-------|
| **语义一致性检查** | LLM 分析修改是否符合宪法精神 | P1 |
| **跨文档一致性** | 知识图谱推理 | P2 |
| **架构健康度监控** | 系统指标分析 | P2 |
| **智能审查报告** | 自动生成审查摘要发送到 Bulletin | P1 |

### 5.3 配置文件增强

| 功能 | 说明 | 优先级 |
|------|------|-------|
| **活动标签** | 在 Git Commit Message 中添加 `activity: rfc_approval`，触发 RACI 检查 | P1 |
| **临时 God Mode** | 通过 Prime 批准，临时提升用户权限 | P2 |
| **审计日志** | 记录所有权限检查结果到 `.governance/audit.log` | P1 |
| **多用户协作** | 支持多个用户同时提交，避免冲突 | P2 |

---

## §6 常见问题 (FAQ)

### Q1: 如何临时绕过权限检查？


**警告**: 仅在紧急情况下使用（如 INT-0 中断），事后需要在 Bulletin 报告并补充审查。

### Q2: 如何申请修改 L0/L1/L2 文件？

1. 在 Hive/Bulletin 发布修改请求 (REQUEST 类型消息)
2. @Prime 或 @Board 审查后批准
3. Prime/Board 提交修改，或临时授予 God Mode 权限

### Q3: 如何添加新的 Layer 映射规则？

1. 修改 `.layermap.yaml` 文件（**注意**: 这是 L0 文件，需要 Circle 0 权限）
2. 运行 `make test` 验证配置正确
3. 提交并推送

### Q4: Hook 失败但我确定有权限，怎么办？

1. 检查环境变量配置: `echo $SHAREDBRAIN_USER_CIRCLE`
2. 手动运行 OPA 检查: `opa eval -d Infrastructure/Governance/policy_engine --input '...' data.governance.permissions.allow`
3. 查看 violation 消息: `opa eval ... data.governance.permissions.violation`
4. 如果确认是 Bug，报告到 Hive/Inbox/Worker-OpenCode

### Q5: 如何为新 Agent 配置身份？

1. 在 Agent Profile 中定义 `circle` 和 `role`
2. 在 Agent 运行环境中设置环境变量:
   ```bash
   export SHAREDBRAIN_USER_CIRCLE=3
   export SHAREDBRAIN_USER_ROLE=Worker
   export SHAREDBRAIN_USER_NAME=Worker-NewAgent
   ```
3. 或在 `.layermap.yaml` 中添加用户配置

---

## §7 文件清单 (File Inventory)

### 创建的文件

```
.layermap.yaml                          # Layer 映射配置
scripts/
├── hooks/
│   ├── pre-commit                      # Pre-commit Hook
│   └── pre-push                        # Pre-push Hook (可选)
├── install-hooks.sh                    # Hook 安装脚本
└── check_layer_mapping.py              # Layer 映射验证脚本

tests/
└── test_layer_mapping.sh               # Layer 映射测试脚本
```

### 依赖的文件

```
Infrastructure/Governance/
├── RACI_Matrix.md                      # M7-1 产出
└── policy_engine/
    ├── permissions.rego                # M7-2 产出
    └── permissions_test.rego           # M7-2 产出

04-governance/03-standards/
└── SoulInterface.md                    # Layer 定义参考
```

---

## §8 元数据 (Metadata)

**文档 ID**: GVM-003  
**版本**: v1.0.0  
**状态**: ACTIVE  
**创建时间**: 2026-02-14  
**最后修改**: 2026-02-14  
**作者**: @Worker-OpenCode  
**审查者**: 待审查  
**关联任务**: M7-3 (Phase 1 Week 1)

**变更日志**:
- 2026-02-14 v1.0.0: 初始版本，定义文件系统到 Layer 映射规则和 Git Hooks 实现

**下游任务**:
- M7-4: Agent-治理集成接口设计 (依赖本文档的映射规则)
- M7-5: 事件溯源基础 (依赖本文档的审计日志设计)

**关联文档**:
- GVM-001: RACI 矩阵定义 (`Infrastructure/Governance/RACI_Matrix.md`)
- GVM-002: OPA/Rego 策略引擎 (`Infrastructure/Governance/policy_engine/`)
