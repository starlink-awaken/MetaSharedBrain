# SharedBrain Governance — Permissions Policy
# 基于 Circle 0-4 权限模型 + RACI 矩阵

package governance.permissions

import rego.v1

# ============================================================================
# §0 输入格式定义
# ============================================================================
#
# 输入格式 (input):
# {
#   "user": {
#     "name": "Prime",
#     "circle": 0,
#     "role": "Prime"  # 可选: Prime/Board/GM/Worker
#   },
#   "action": "approve_rfc",
#   "resource": {
#     "type": "rfc",
#     "id": "rfc_001",
#     "layer": "L2"  # 可选: L0/L1/L2/L3/L4
#   },
#   "activity": "rfc_approval"  # 可选: RACI 矩阵活动名
# }
#
# 输出格式:
# - allow: true/false (是否允许操作)
# - violation: ["错误消息1", "错误消息2", ...] (违规信息集合)
#

# ============================================================================
# §1 Circle 0-4 权限模型
# ============================================================================

# 默认拒绝
default allow := false

# Circle 0: God Mode (无限权限)
allow if {
    input.user.circle == 0
}

# Circle 1: Board 级权限
allow if {
    input.user.circle == 1
    input.action in circle_1_actions
}

circle_1_actions := {
    "approve_rfc",
    "veto",
    "emergency_interrupt",
    "review_architecture",
    "consult_strategy",
}

# Circle 2: 战略层权限
allow if {
    input.user.circle == 2
    input.action in circle_2_actions
}

circle_2_actions := {
    "create_rfc",
    "modify_strategy",
    "read_context",
    "propose_architecture",
    "allocate_budget",
}

# Circle 3: 执行层权限
allow if {
    input.user.circle == 3
    input.action in circle_3_actions
}

circle_3_actions := {
    "execute_task",
    "read_context",
    "write_code",
    "create_report",
    "update_status",
}

# Circle 4: Guest 权限
allow if {
    input.user.circle == 4
    input.action in circle_4_actions
}

circle_4_actions := {
    "read_public",
    "view_bulletin",
}

# ============================================================================
# §2 RACI 矩阵权限检查
# =============================================================================

# RACI 矩阵定义 (硬编码在策略中，Phase 1 MVP)
raci_matrix := {
    "rfc_approval": {
        "Prime": "A",
        "Board": "R",
        "GM": "C",
        "Workers": "I",
    },
    "standard_compliance": {
        "GM": "R",
        "Prime": "I",
        "Board": "I",
        "Workers": "I",
    },
    "violation_handling": {
        "Prime": "A",
        "GM": "R",
        "Board": "C",
        "Workers": "I",
    },
    "permission_assignment": {
        "Prime": "A",
        "Board": "R",
        "GM": "C",
        "Workers": "I",
    },
    "architecture_approval": {
        "Prime": "A",
        "Board": "R",
        "Agent-Inference": "R",
        "GM": "C",
        "Workers": "I",
    },
    "budget_allocation": {
        "Prime": "A",
        "Agent-Orchestrator": "R",
        "Agent-Cost": "R",
        "Board": "C",
        "Workers": "I",
    },
    "emergency_interrupt": {
        "Prime": "A",
        "GM": "R",
        "Board": "C",
        "Workers": "I",
    },
    "priority_arbitration": {
        "Prime": "A",
        "Board": "R",
        "Agent-Orchestrator": "C",
        "GM": "C",
        "Workers": "I",
    },
}

# RACI 权限检查: R (Responsible) 和 A (Accountable) 可执行操作
allow if {
    input.activity
    user_role := input.user.role
    raci_role := raci_matrix[input.activity][user_role]
    
    # R 和 A 可执行，C 和 I 仅可查询
    raci_role in ["R", "A"]
    input.action in raci_executable_actions
}

raci_executable_actions := {
    "execute",
    "approve",
    "reject",
    "review",
}

# RACI 咨询权限: C (Consulted) 可查询和提供意见
allow if {
    input.activity
    user_role := input.user.role
    raci_role := raci_matrix[input.activity][user_role]
    
    raci_role == "C"
    input.action in raci_consult_actions
}

# RACI 告知权限: I (Informed) 可查询
allow if {
    input.activity
    user_role := input.user.role
    raci_role := raci_matrix[input.activity][user_role]
    
    raci_role == "I"
    input.action == "read"
}

raci_consult_actions := {
    "read",
    "comment",
    "suggest",
}

# RACI 知悉权限: I (Informed) 仅可查询
allow if {
    input.activity
    user_role := input.user.role
    raci_role := raci_matrix[input.activity][user_role]
    
    raci_role == "I"
    input.action == "read"
}

# ============================================================================
# §3 层级边界保护 (L0-L4)
# ============================================================================

# L0 (天道层) 保护: 仅 Circle 0 可修改
allow if {
    input.resource.layer == "L0"
    input.action in ["read", "write", "modify"]
    input.user.circle == 0
}

# L1 (愿景层) 保护: Circle 0-1 可修改
allow if {
    input.resource.layer == "L1"
    input.action in ["read", "write", "modify"]
    input.user.circle <= 1
}

# L2 (宪法层) 保护: Circle 0-1 可修改（需 Board 审查）
allow if {
    input.resource.layer == "L2"
    input.action in ["read", "write", "modify"]
    input.user.circle <= 1
}

# L3 (战略层) 保护: Circle 0-2 可修改
allow if {
    input.resource.layer == "L3"
    input.action in ["read", "write", "modify"]
    input.user.circle <= 2
}

# L4 (执行层) 保护: Circle 0-3 可修改
allow if {
    input.resource.layer == "L4"
    input.action in ["read", "write", "modify"]
    input.user.circle <= 3
}

# 所有层级的读取权限 (Circle 0-4 均可读)
allow if {
    input.action == "read"
    input.resource.layer in ["L0", "L1", "L2", "L3", "L4"]
    input.user.circle >= 0
    input.user.circle <= 4
}

# ============================================================================
# §4 违规检测与消息生成
# ============================================================================
# 注意：violation 规则必须独立检测拒绝场景，不依赖 `not allow`
# 因为测试中 `with input as {...}` 只影响单个规则评估

# 通用权限拒绝 - 当 action 不在任何允许的操作类别中，且不满足其他条件时
violation contains msg if {
    not input.user.circle == 0
    input.activity
    input.resource.layer
    input.action
    
    # 不是 God Mode
    not input.user.circle == 0
    # action 不是读取类操作
    not input.action in ["read", "read_public", "view_bulletin"]
    # 不是层级允许的修改操作
    not is_layer_allowed_action(input.action, input.user.circle, input.resource.layer)
    # 不是 RACI 允许的操作
    not is_raci_allowed(input.user.role, input.activity, input.action)
    
    msg := sprintf(
        "PERMISSION_DENIED: %v (Circle %v) cannot %v (insufficient permissions)",
        [input.user.name, input.user.circle, input.action]
    )
}

# 辅助规则：检查层级是否允许该操作
is_layer_allowed_action(action, user_circle, layer) if {
    action in ["modify", "write", "write_code", "execute_task"]
    required := layer_required_circle[layer]
    user_circle <= required
}

# 辅助规则：检查 RACI 是否允许该操作
is_raci_allowed(user_role, activity, action) if {
    raci_role := raci_matrix[activity][user_role]
    raci_role in ["R", "A"]
    action in raci_executable_actions
}

is_raci_allowed(user_role, activity, action) if {
    raci_role := raci_matrix[activity][user_role]
    raci_role == "C"
    action in raci_consult_actions
}

is_raci_allowed(user_role, activity, action) if {
    raci_role := raci_matrix[activity][user_role]
    raci_role == "I"
    action == "read"
}

# RACI 违规检测 - 角色未定义
violation contains msg if {
    not input.user.circle == 0
    input.activity
    input.action
    user_role := input.user.role
    not raci_matrix[input.activity][user_role]
    msg := sprintf(
        "RACI_VIOLATION: %v (role=%v) cannot %v in activity=%v (RACI role not found or insufficient)",
        [input.user.name, user_role, input.action, input.activity]
    )
}

# RACI 违规检测 - 权限不足 (角色存在但不允许该操作)
violation contains msg if {
    not input.user.circle == 0
    input.activity
    input.action
    user_role := input.user.role
    raci_role := raci_matrix[input.activity][user_role]
    
    raci_role in ["R", "A"]
    not input.action in raci_executable_actions
    msg := sprintf(
        "RACI_VIOLATION: %v (RACI=%v) attempted '%v' but only %v actions are allowed for R/A roles",
        [user_role, raci_role, input.action, raci_executable_actions]
    )
}

violation contains msg if {
    not input.user.circle == 0
    input.activity
    input.action
    user_role := input.user.role
    raci_role := raci_matrix[input.activity][user_role]
    
    raci_role == "C"
    not input.action in raci_consult_actions
    msg := sprintf(
        "RACI_VIOLATION: %v (RACI=%v) attempted '%v' but only %v actions are allowed for C role",
        [user_role, raci_role, input.action, raci_consult_actions]
    )
}

violation contains msg if {
    not input.user.circle == 0
    input.activity
    input.action
    user_role := input.user.role
    raci_role := raci_matrix[input.activity][user_role]
    
    raci_role == "I"
    not input.action == "read"
    msg := sprintf(
        "RACI_VIOLATION: %v (RACI=%v) attempted '%v' but only 'read' is allowed for I role",
        [user_role, raci_role, input.action]
    )
}

# 层级违规检测
violation contains msg if {
    not input.user.circle == 0
    input.resource.layer
    input.action
    input.action in ["modify", "write", "write_code"]
    required_circle := layer_required_circle[input.resource.layer]
    input.user.circle > required_circle
    msg := sprintf(
        "LAYER_VIOLATION: %v (Circle %v) cannot modify layer %v (requires Circle %v)",
        [input.user.name, input.user.circle, input.resource.layer, required_circle]
    )
}

# 层级边界定义
layer_required_circle := {
    "L0": 0,
    "L1": 1,
    "L2": 1,
    "L3": 2,
    "L4": 3,
}

# ============================================================================
# §5 辅助函数
# ============================================================================

# 获取用户 Circle（如果未提供，默认为 4 - Guest）
get_user_circle(user) := circle if {
    circle := object.get(user, "circle", 4)
}

# 检查用户是否为 God Mode
is_god_mode(user) if {
    user.circle == 0
}

# 检查用户是否为 Board 成员
is_board_member(user) if {
    user.circle == 1
}

# ============================================================================
# §6 策略元数据
# ============================================================================

# 策略版本
policy_version := "1.0.0"

# 策略作者
policy_author := "@Worker-OpenCode"

# 最后更新时间
policy_updated := "2026-02-14"

# 基于标准
policy_based_on := [
    "Infrastructure/Governance/RACI_Matrix.md (v1.0.0)",
    "04-governance/02-standards/SoulInterface.md (Circle 0-4)",
    "04-governance/02-standards/GovernanceOps.md (O-1~O-7)",
]
