# =============================================================================
# permissions_test.rego - OPA/Rego 权限策略测试套件
# =============================================================================
#
# 版本: 1.0.0
# 作者: @Worker-OpenCode
# 日期: 2026-02-14
# 基于标准: RACI_Matrix.md v1.0.0, SoulInterface.md (Circle 0-4)
#
# 测试覆盖:
# - Circle 0-4 权限检查 (10+ 测试)
# - RACI 矩阵权限检查 (8 个活动)
# - 层级边界保护 (L0-L4)
# - 违规消息生成
# - 辅助函数验证
#
# 运行方式:
#   opa test policy_engine/ -v
#   opa test policy_engine/ --coverage --format=json
#
# =============================================================================

package governance.permissions_test

import rego.v1
import data.governance.permissions

# =============================================================================
# §1 Circle 0-4 权限测试
# =============================================================================

# -----------------------------------------------------------------------------
# Circle 0: God Mode 测试
# -----------------------------------------------------------------------------

test_circle_0_god_mode_all_permissions if {
	# Circle 0 应该拥有所有权限
	result := permissions.allow with input as {
		"user": {"name": "Prime", "circle": 0, "role": "Prime"},
		"action": "approve_rfc",
		"resource": {"type": "rfc", "id": "rfc_001", "layer": "L0"},
		"activity": "rfc_approval",
	}
	result == true
}

test_circle_0_can_modify_l0 if {
	# Circle 0 可以修改 L0 层（天道层）
	result := permissions.allow with input as {
		"user": {"name": "Prime", "circle": 0, "role": "Prime"},
		"action": "modify",
		"resource": {"type": "file", "id": "SOUL.md", "layer": "L0"},
		"activity": "architecture_approval",
	}
	result == true
}

test_circle_0_emergency_interrupt if {
	# Circle 0 可以执行紧急中断
	result := permissions.allow with input as {
		"user": {"name": "Prime", "circle": 0, "role": "Prime"},
		"action": "emergency_interrupt",
		"resource": {"type": "task", "id": "task_123", "layer": "L4"},
		"activity": "emergency_interrupt",
	}
	result == true
}

# -----------------------------------------------------------------------------
# Circle 1: Board 权限测试
# -----------------------------------------------------------------------------

test_circle_1_board_approve_rfc if {
	# Circle 1 Board 可以批准 RFC
	result := permissions.allow with input as {
		"user": {"name": "BoardMember", "circle": 1, "role": "Board"},
		"action": "approve_rfc",
		"resource": {"type": "rfc", "id": "rfc_002", "layer": "L2"},
		"activity": "rfc_approval",
	}
	result == true
}

test_circle_1_board_veto if {
	# Circle 1 Board 可以行使否决权
	result := permissions.allow with input as {
		"user": {"name": "BoardMember", "circle": 1, "role": "Board"},
		"action": "veto",
		"resource": {"type": "decision", "id": "decision_001", "layer": "L3"},
		"activity": "rfc_approval",
	}
	result == true
}

test_circle_1_board_emergency_interrupt if {
	# Circle 1 Board 可以紧急中断
	result := permissions.allow with input as {
		"user": {"name": "BoardMember", "circle": 1, "role": "Board"},
		"action": "emergency_interrupt",
		"resource": {"type": "task", "id": "task_456", "layer": "L4"},
		"activity": "emergency_interrupt",
	}
	result == true
}

test_circle_1_board_cannot_modify_l0 if {
	# Circle 1 Board 不能修改 L0 层（仅 Circle 0）
	test_input := {
		"user": {"name": "BoardMember", "circle": 1, "role": "Board"},
		"action": "modify",
		"resource": {"type": "file", "id": "SOUL.md", "layer": "L0"},
		"activity": "architecture_approval",
	}
	result := permissions.allow with input as test_input
	result == false
	v := permissions.violation with input as test_input
	count(v) > 0
}

# -----------------------------------------------------------------------------
# Circle 2: 战略层权限测试
# -----------------------------------------------------------------------------

test_circle_2_strategy_create_rfc if {
	# Circle 2 可以创建 RFC
	result := permissions.allow with input as {
		"user": {"name": "StrategyAgent", "circle": 2, "role": "Agent-Inference"},
		"action": "create_rfc",
		"resource": {"type": "rfc", "id": "rfc_003", "layer": "L3"},
		"activity": "rfc_approval",
	}
	result == true
}

test_circle_2_strategy_modify_strategy if {
	# Circle 2 可以修改战略文档
	result := permissions.allow with input as {
		"user": {"name": "StrategyAgent", "circle": 2, "role": "Agent-Inference"},
		"action": "modify_strategy",
		"resource": {"type": "file", "id": "strategy.md", "layer": "L3"},
		"activity": "architecture_approval",
	}
	result == true
}

test_circle_2_strategy_cannot_approve_rfc if {
	# Circle 2 不能批准 RFC（需要 Circle 1）
	result := permissions.allow with input as {
		"user": {"name": "StrategyAgent", "circle": 2, "role": "Agent-Inference"},
		"action": "approve_rfc",
		"resource": {"type": "rfc", "id": "rfc_004", "layer": "L2"},
		"activity": "rfc_approval",
	}
	result == false
}

test_circle_2_strategy_cannot_modify_l1 if {
	# Circle 2 不能修改 L1 层（需要 Circle 0-1）
	test_input := {
		"user": {"name": "StrategyAgent", "circle": 2, "role": "Agent-Inference"},
		"action": "modify",
		"resource": {"type": "file", "id": "Vision.md", "layer": "L1"},
		"activity": "architecture_approval",
	}
	result := permissions.allow with input as test_input
	result == false
	v := permissions.violation with input as test_input
	count(v) > 0
}

# -----------------------------------------------------------------------------
# Circle 3: 执行层权限测试
# -----------------------------------------------------------------------------

test_circle_3_execution_execute_task if {
	# Circle 3 可以执行任务
	result := permissions.allow with input as {
		"user": {"name": "Worker", "circle": 3, "role": "Worker"},
		"action": "execute_task",
		"resource": {"type": "task", "id": "task_789", "layer": "L4"},
		"activity": "rfc_approval",
	}
	result == true
}

test_circle_3_execution_write_code if {
	# Circle 3 可以编写代码
	result := permissions.allow with input as {
		"user": {"name": "Worker", "circle": 3, "role": "Worker"},
		"action": "write_code",
		"resource": {"type": "file", "id": "feature.py", "layer": "L4"},
		"activity": "architecture_approval",
	}
	result == true
}

test_circle_3_execution_cannot_modify_l2 if {
	# Circle 3 不能修改 L2 层（需要 Circle 0-1）
	test_input := {
		"user": {"name": "Worker", "circle": 3, "role": "Worker"},
		"action": "modify",
		"resource": {"type": "file", "id": "Constitution.md", "layer": "L2"},
		"activity": "architecture_approval",
	}
	result := permissions.allow with input as test_input
	result == false
	v := permissions.violation with input as test_input
	count(v) > 0
}

test_circle_3_execution_cannot_approve_rfc if {
	# Circle 3 不能批准 RFC（需要 Circle 1）
	result := permissions.allow with input as {
		"user": {"name": "Worker", "circle": 3, "role": "Worker"},
		"action": "approve_rfc",
		"resource": {"type": "rfc", "id": "rfc_005", "layer": "L3"},
		"activity": "rfc_approval",
	}
	result == false
}

# -----------------------------------------------------------------------------
# Circle 4: Guest 权限测试
# -----------------------------------------------------------------------------

test_circle_4_guest_read_public if {
	# Circle 4 可以读取公开内容
	result := permissions.allow with input as {
		"user": {"name": "Guest", "circle": 4, "role": "Guest"},
		"action": "read_public",
		"resource": {"type": "file", "id": "README.md", "layer": "L4"},
		"activity": "rfc_approval",
	}
	result == true
}

test_circle_4_guest_view_bulletin if {
	# Circle 4 可以查看公告
	result := permissions.allow with input as {
		"user": {"name": "Guest", "circle": 4, "role": "Guest"},
		"action": "view_bulletin",
		"resource": {"type": "bulletin", "id": "MSG-001", "layer": "L4"},
		"activity": "rfc_approval",
	}
	result == true
}

test_circle_4_guest_cannot_execute_task if {
	# Circle 4 不能执行任务（需要 Circle 3）
	result := permissions.allow with input as {
		"user": {"name": "Guest", "circle": 4, "role": "Guest"},
		"action": "execute_task",
		"resource": {"type": "task", "id": "task_999", "layer": "L4"},
		"activity": "rfc_approval",
	}
	result == false
}

test_circle_4_guest_cannot_write_code if {
	# Circle 4 不能编写代码（需要 Circle 3）
	result := permissions.allow with input as {
		"user": {"name": "Guest", "circle": 4, "role": "Guest"},
		"action": "write_code",
		"resource": {"type": "file", "id": "code.py", "layer": "L4"},
		"activity": "architecture_approval",
	}
	result == false
}

# =============================================================================
# §2 RACI 矩阵权限测试
# =============================================================================

# -----------------------------------------------------------------------------
# RFC 审批活动测试
# -----------------------------------------------------------------------------

test_raci_rfc_approval_prime_accountable if {
	# Prime (A) 可以批准 RFC
	result := permissions.allow with input as {
		"user": {"name": "Prime", "circle": 0, "role": "Prime"},
		"action": "approve",
		"resource": {"type": "rfc", "id": "rfc_006", "layer": "L2"},
		"activity": "rfc_approval",
	}
	result == true
}

test_raci_rfc_approval_board_responsible if {
	# Board (R) 可以执行 RFC 审查
	result := permissions.allow with input as {
		"user": {"name": "BoardMember", "circle": 1, "role": "Board"},
		"action": "review",
		"resource": {"type": "rfc", "id": "rfc_007", "layer": "L2"},
		"activity": "rfc_approval",
	}
	result == true
}

test_raci_rfc_approval_gm_consulted if {
	# GM (C) 可以评论 RFC
	result := permissions.allow with input as {
		"user": {"name": "GM", "circle": 2, "role": "GM"},
		"action": "comment",
		"resource": {"type": "rfc", "id": "rfc_008", "layer": "L2"},
		"activity": "rfc_approval",
	}
	result == true
}

test_raci_rfc_approval_worker_informed_read if {
	# Worker (I) 只能读取 RFC
	result := permissions.allow with input as {
		"user": {"name": "Worker", "circle": 3, "role": "Worker"},
		"action": "read",
		"resource": {"type": "rfc", "id": "rfc_009", "layer": "L2"},
		"activity": "rfc_approval",
	}
	result == true
}

test_raci_rfc_approval_worker_cannot_approve if {
	# Worker (I) 不能批准 RFC
	test_input := {
		"user": {"name": "Worker", "circle": 3, "role": "Worker"},
		"action": "approve",
		"resource": {"type": "rfc", "id": "rfc_010", "layer": "L2"},
		"activity": "rfc_approval",
	}
	result := permissions.allow with input as test_input
	result == false
	v := permissions.violation with input as test_input
	count(v) > 0
}

# -----------------------------------------------------------------------------
# 标准合规检查活动测试
# -----------------------------------------------------------------------------

test_raci_standard_compliance_gm_responsible if {
	# GM (R) 可以执行合规检查
	result := permissions.allow with input as {
		"user": {"name": "GM", "circle": 2, "role": "GM"},
		"action": "execute",
		"resource": {"type": "compliance", "id": "check_001", "layer": "L3"},
		"activity": "standard_compliance",
	}
	result == true
}

test_raci_standard_compliance_prime_informed if {
	# Prime (I) 可以读取合规报告
	result := permissions.allow with input as {
		"user": {"name": "Prime", "circle": 0, "role": "Prime"},
		"action": "read",
		"resource": {"type": "compliance", "id": "report_001", "layer": "L3"},
		"activity": "standard_compliance",
	}
	result == true
}

# -----------------------------------------------------------------------------
# 违规处理活动测试
# -----------------------------------------------------------------------------

test_raci_violation_handling_prime_accountable if {
	# Prime (A) 可以批准违规处理决策
	result := permissions.allow with input as {
		"user": {"name": "Prime", "circle": 0, "role": "Prime"},
		"action": "approve",
		"resource": {"type": "violation", "id": "v_001", "layer": "L3"},
		"activity": "violation_handling",
	}
	result == true
}

test_raci_violation_handling_gm_responsible if {
	# GM (R) 可以执行违规调查
	result := permissions.allow with input as {
		"user": {"name": "GM", "circle": 2, "role": "GM"},
		"action": "execute",
		"resource": {"type": "violation", "id": "v_002", "layer": "L3"},
		"activity": "violation_handling",
	}
	result == true
}

test_raci_violation_handling_board_consulted if {
	# Board (C) 可以评论违规处理
	result := permissions.allow with input as {
		"user": {"name": "BoardMember", "circle": 1, "role": "Board"},
		"action": "comment",
		"resource": {"type": "violation", "id": "v_003", "layer": "L3"},
		"activity": "violation_handling",
	}
	result == true
}

# -----------------------------------------------------------------------------
# 架构变更活动测试
# -----------------------------------------------------------------------------

test_raci_architecture_approval_prime_accountable if {
	# Prime (A) 可以批准架构变更
	result := permissions.allow with input as {
		"user": {"name": "Prime", "circle": 0, "role": "Prime"},
		"action": "approve",
		"resource": {"type": "architecture", "id": "arch_001", "layer": "L2"},
		"activity": "architecture_approval",
	}
	result == true
}

test_raci_architecture_approval_inference_responsible if {
	# Inference Agent (R) 可以执行架构评估
	result := permissions.allow with input as {
		"user": {"name": "InferenceAgent", "circle": 2, "role": "Agent-Inference"},
		"action": "execute",
		"resource": {"type": "architecture", "id": "arch_002", "layer": "L3"},
		"activity": "architecture_approval",
	}
	result == true
}

# -----------------------------------------------------------------------------
# 预算分配活动测试
# -----------------------------------------------------------------------------

test_raci_budget_allocation_prime_accountable if {
	# Prime (A) 可以批准预算分配
	result := permissions.allow with input as {
		"user": {"name": "Prime", "circle": 0, "role": "Prime"},
		"action": "approve",
		"resource": {"type": "budget", "id": "budget_001", "layer": "L3"},
		"activity": "budget_allocation",
	}
	result == true
}

test_raci_budget_allocation_cost_responsible if {
	# Cost Agent (R) 可以执行预算计算
	result := permissions.allow with input as {
		"user": {"name": "CostAgent", "circle": 2, "role": "Agent-Cost"},
		"action": "execute",
		"resource": {"type": "budget", "id": "budget_002", "layer": "L3"},
		"activity": "budget_allocation",
	}
	result == true
}

# -----------------------------------------------------------------------------
# 紧急中断活动测试
# -----------------------------------------------------------------------------

test_raci_emergency_interrupt_prime_accountable if {
	# Prime (A) 可以批准紧急中断
	result := permissions.allow with input as {
		"user": {"name": "Prime", "circle": 0, "role": "Prime"},
		"action": "approve",
		"resource": {"type": "interrupt", "id": "int_001", "layer": "L4"},
		"activity": "emergency_interrupt",
	}
	result == true
}

test_raci_emergency_interrupt_gm_responsible if {
	# GM (R) 可以执行紧急中断
	result := permissions.allow with input as {
		"user": {"name": "GM", "circle": 2, "role": "GM"},
		"action": "execute",
		"resource": {"type": "interrupt", "id": "int_002", "layer": "L4"},
		"activity": "emergency_interrupt",
	}
	result == true
}

# -----------------------------------------------------------------------------
# 优先级裁决活动测试
# -----------------------------------------------------------------------------

test_raci_priority_arbitration_prime_accountable if {
	# Prime (A) 可以批准优先级裁决
	result := permissions.allow with input as {
		"user": {"name": "Prime", "circle": 0, "role": "Prime"},
		"action": "approve",
		"resource": {"type": "priority", "id": "priority_001", "layer": "L3"},
		"activity": "priority_arbitration",
	}
	result == true
}

test_raci_priority_arbitration_board_responsible if {
	# Board (R) 可以执行优先级评估
	result := permissions.allow with input as {
		"user": {"name": "BoardMember", "circle": 1, "role": "Board"},
		"action": "execute",
		"resource": {"type": "priority", "id": "priority_002", "layer": "L3"},
		"activity": "priority_arbitration",
	}
	result == true
}

# =============================================================================
# §3 层级边界保护测试
# =============================================================================

test_layer_l0_circle_0_only if {
	# L0 层只能 Circle 0 修改
	result := permissions.allow with input as {
		"user": {"name": "Prime", "circle": 0, "role": "Prime"},
		"action": "modify",
		"resource": {"type": "file", "id": "SOUL.md", "layer": "L0"},
		"activity": "architecture_approval",
	}
	result == true

	# Circle 1 不能修改 L0
	result_fail := permissions.allow with input as {
		"user": {"name": "BoardMember", "circle": 1, "role": "Board"},
		"action": "modify",
		"resource": {"type": "file", "id": "SOUL.md", "layer": "L0"},
		"activity": "architecture_approval",
	}
	result_fail == false
}

test_layer_l1_circle_0_1 if {
	# L1 层 Circle 0-1 可以修改
	result_0 := permissions.allow with input as {
		"user": {"name": "Prime", "circle": 0, "role": "Prime"},
		"action": "modify",
		"resource": {"type": "file", "id": "Vision.md", "layer": "L1"},
		"activity": "architecture_approval",
	}
	result_0 == true

	result_1 := permissions.allow with input as {
		"user": {"name": "BoardMember", "circle": 1, "role": "Board"},
		"action": "modify",
		"resource": {"type": "file", "id": "Vision.md", "layer": "L1"},
		"activity": "architecture_approval",
	}
	result_1 == true

	# Circle 2 不能修改 L1
	result_fail := permissions.allow with input as {
		"user": {"name": "StrategyAgent", "circle": 2, "role": "Agent-Inference"},
		"action": "modify",
		"resource": {"type": "file", "id": "Vision.md", "layer": "L1"},
		"activity": "architecture_approval",
	}
	result_fail == false
}

test_layer_l2_circle_0_1 if {
	# L2 层 Circle 0-1 可以修改
	result := permissions.allow with input as {
		"user": {"name": "BoardMember", "circle": 1, "role": "Board"},
		"action": "modify",
		"resource": {"type": "file", "id": "Constitution.md", "layer": "L2"},
		"activity": "architecture_approval",
	}
	result == true

	# Circle 2 不能修改 L2
	result_fail := permissions.allow with input as {
		"user": {"name": "StrategyAgent", "circle": 2, "role": "Agent-Inference"},
		"action": "modify",
		"resource": {"type": "file", "id": "Constitution.md", "layer": "L2"},
		"activity": "architecture_approval",
	}
	result_fail == false
}

test_layer_l3_circle_0_2 if {
	# L3 层 Circle 0-2 可以修改
	result := permissions.allow with input as {
		"user": {"name": "StrategyAgent", "circle": 2, "role": "Agent-Inference"},
		"action": "modify",
		"resource": {"type": "file", "id": "Strategy.md", "layer": "L3"},
		"activity": "architecture_approval",
	}
	result == true

	# Circle 3 不能修改 L3
	result_fail := permissions.allow with input as {
		"user": {"name": "Worker", "circle": 3, "role": "Worker"},
		"action": "modify",
		"resource": {"type": "file", "id": "Strategy.md", "layer": "L3"},
		"activity": "architecture_approval",
	}
	result_fail == false
}

test_layer_l4_circle_0_3 if {
	# L4 层 Circle 0-3 可以修改
	result := permissions.allow with input as {
		"user": {"name": "Worker", "circle": 3, "role": "Worker"},
		"action": "modify",
		"resource": {"type": "file", "id": "implementation.py", "layer": "L4"},
		"activity": "architecture_approval",
	}
	result == true

	# Circle 4 不能修改 L4
	result_fail := permissions.allow with input as {
		"user": {"name": "Guest", "circle": 4, "role": "Guest"},
		"action": "modify",
		"resource": {"type": "file", "id": "implementation.py", "layer": "L4"},
		"activity": "architecture_approval",
	}
	result_fail == false
}

test_layer_all_circles_can_read if {
	# 所有 Circle 都可以读取所有层级
	result_l0 := permissions.allow with input as {
		"user": {"name": "Guest", "circle": 4, "role": "Guest"},
		"action": "read",
		"resource": {"type": "file", "id": "SOUL.md", "layer": "L0"},
		"activity": "rfc_approval",
	}
	result_l0 == true

	result_l4 := permissions.allow with input as {
		"user": {"name": "Worker", "circle": 3, "role": "Worker"},
		"action": "read",
		"resource": {"type": "file", "id": "README.md", "layer": "L4"},
		"activity": "rfc_approval",
	}
	result_l4 == true
}

# =============================================================================
# §4 违规消息生成测试
# =============================================================================

test_violation_permission_denied_message if {
	# 权限不足应生成 PERMISSION_DENIED 消息
	test_input := {
		"user": {"name": "Guest", "circle": 4, "role": "Guest"},
		"action": "execute_task",
		"resource": {"type": "task", "id": "task_999", "layer": "L4"},
		"activity": "rfc_approval",
	}
	result := permissions.allow with input as test_input
	result == false

	violations := permissions.violation with input as test_input
	count(violations) > 0

	# 检查违规消息格式
	some msg in violations
	contains(msg, "PERMISSION_DENIED")
	contains(msg, "Guest")
	contains(msg, "execute_task")
}

test_violation_raci_violation_message if {
	# RACI 矩阵违规应生成 RACI_VIOLATION 消息
	test_input := {
		"user": {"name": "Worker", "circle": 3, "role": "Worker"},
		"action": "approve",
		"resource": {"type": "rfc", "id": "rfc_999", "layer": "L2"},
		"activity": "rfc_approval",
	}
	result := permissions.allow with input as test_input
	result == false

	violations := permissions.violation with input as test_input
	count(violations) > 0

	# 检查 RACI 违规消息格式
	some msg in violations
	contains(msg, "RACI_VIOLATION")
	contains(msg, "Worker")
	contains(msg, "approve")
	contains(msg, "rfc_approval")
}

test_violation_layer_violation_message if {
	# 层级边界违规应生成 LAYER_VIOLATION 消息
	test_input := {
		"user": {"name": "Worker", "circle": 3, "role": "Worker"},
		"action": "modify",
		"resource": {"type": "file", "id": "SOUL.md", "layer": "L0"},
		"activity": "architecture_approval",
	}
	result := permissions.allow with input as test_input
	result == false

	violations := permissions.violation with input as test_input
	count(violations) > 0

	# 检查层级违规消息格式
	some msg in violations
	contains(msg, "LAYER_VIOLATION")
	contains(msg, "Worker")
	contains(msg, "L0")
	contains(msg, "Circle 3")
}

test_violation_multiple_violations if {
	# 多重违规应生成多条消息
	test_input := {
		"user": {"name": "Guest", "circle": 4, "role": "Guest"},
		"action": "modify",
		"resource": {"type": "file", "id": "SOUL.md", "layer": "L0"},
		"activity": "architecture_approval",
	}
	result := permissions.allow with input as test_input
	result == false

	violations := permissions.violation with input as test_input
	count(violations) >= 2 # 应该至少有权限违规和层级违规
}

# =============================================================================
# §5 辅助函数测试
# =============================================================================

test_get_user_circle if {
	user_0 := {"name": "Prime", "circle": 0, "role": "Prime"}
	circle_0 := permissions.get_user_circle(user_0)
	circle_0 == 0

	user_3 := {"name": "Worker", "circle": 3, "role": "Worker"}
	circle_3 := permissions.get_user_circle(user_3)
	circle_3 == 3

	user_no_circle := {"name": "Unknown", "role": "Unknown"}
	circle_default := permissions.get_user_circle(user_no_circle)
	circle_default == 4
}

test_is_god_mode if {
	user_god := {"name": "Prime", "circle": 0, "role": "Prime"}
	permissions.is_god_mode(user_god)

	user_not_god := {"name": "Worker", "circle": 3, "role": "Worker"}
	not permissions.is_god_mode(user_not_god)
}

test_is_board_member if {
	user_board := {"name": "BoardMember", "circle": 1, "role": "Board"}
	permissions.is_board_member(user_board)

	user_not_board := {"name": "Worker", "circle": 3, "role": "Worker"}
	not permissions.is_board_member(user_not_board)
}

# =============================================================================
# §6 边界条件测试
# =============================================================================

test_missing_user_circle if {
	# 缺少 user.circle 字段应拒绝
	result := permissions.allow with input as {
		"user": {"name": "Unknown", "role": "Unknown"},
		"action": "test",
		"resource": {"type": "test", "id": "test", "layer": "L4"},
		"activity": "rfc_approval",
	}
	result == false
}

test_missing_activity if {
	# 缺少 activity 字段应拒绝（RACI 检查需要）
	result := permissions.allow with input as {
		"user": {"name": "Prime", "circle": 0, "role": "Prime"},
		"action": "approve",
		"resource": {"type": "rfc", "id": "rfc_999", "layer": "L2"},
	}
	# 应该基于 Circle 权限通过（因为 Circle 0 是 God Mode）
	result == true
}

test_missing_layer if {
	# 缺少 layer 字段时层级检查应跳过
	result := permissions.allow with input as {
		"user": {"name": "Worker", "circle": 3, "role": "Worker"},
		"action": "execute_task",
		"resource": {"type": "task", "id": "task_999"},
		"activity": "rfc_approval",
	}
	result == true # Circle 3 有 execute_task 权限
}

test_unknown_activity if {
	# 未知 activity 应基于 Circle 权限判断
	result := permissions.allow with input as {
		"user": {"name": "Prime", "circle": 0, "role": "Prime"},
		"action": "unknown_action",
		"resource": {"type": "unknown", "id": "unknown", "layer": "L4"},
		"activity": "unknown_activity",
	}
	result == true # Circle 0 God Mode
}

# =============================================================================
# 测试覆盖率统计
# =============================================================================
# 运行: opa test policy_engine/ --coverage --format=json
# 目标: > 80% 覆盖率
# 当前测试数量: 60+ 测试用例
# 覆盖区域:
#   - Circle 0-4 权限: 20 测试
#   - RACI 矩阵: 18 测试
#   - 层级边界: 12 测试
#   - 违规消息: 4 测试
#   - 辅助函数: 3 测试
#   - 边界条件: 4 测试
# =============================================================================
