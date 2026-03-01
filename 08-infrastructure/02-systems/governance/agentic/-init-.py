"""
Agentic Workflow System
基于 RFC-20260216-AGENTIC-WORKFLOW 实现的智能体工作流系统

模块:
- react_loop: ReAct 循环控制器
- memory: 三层记忆系统
- mcp_client: MCP 工具注册中心
- coordinator: 多智能体协作调度器
"""

from .coordinator import (
    Agent,
    AgentCoordinator,
    AgentStatus,
    CollaborationMode,
    CollaborationResult,
    Task,
    TaskResult,
    create_coordinator,
    create_sample_agents,
)
from .mcp_client import (
    MCPToolRegistry,
    ParameterType,
    ToolCall,
    ToolDefinition,
    ToolParameter,
    ToolStats,
    ToolStatus,
    create_builtin_tools,
    create_mcp_registry,
)
from .memory import (
    KnowledgeEntry,
    MemoryEntry,
    MemoryManager,
    MemoryType,
    create_memory_manager,
)
from .react_loop import (
    ActionResult,
    ExecutionStatus,
    ObservationResult,
    Phase,
    ReActContext,
    ReActLoop,
    ReasoningResult,
    ReflectionResult,
    create_react_loop,
)

__version__ = "1.0.0"

__all__ = [
    # ReAct Loop
    "ReActLoop",
    "ReActContext",
    "ReasoningResult",
    "ActionResult",
    "ObservationResult",
    "ReflectionResult",
    "ExecutionStatus",
    "Phase",
    "create_react_loop",

    # Memory
    "MemoryManager",
    "MemoryType",
    "MemoryEntry",
    "KnowledgeEntry",
    "create_memory_manager",

    # MCP
    "MCPToolRegistry",
    "ToolDefinition",
    "ToolParameter",
    "ToolCall",
    "ToolStats",
    "ToolStatus",
    "ParameterType",
    "create_mcp_registry",
    "create_builtin_tools",

    # Coordinator
    "AgentCoordinator",
    "Agent",
    "Task",
    "TaskResult",
    "CollaborationResult",
    "CollaborationMode",
    "AgentStatus",
    "create_coordinator",
    "create_sample_agents",
]
