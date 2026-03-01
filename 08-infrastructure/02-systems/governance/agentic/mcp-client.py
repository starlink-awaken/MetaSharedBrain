"""
MCP Tool Registry - MCP 工具注册中心
基于 RFC-20260216-AGENTIC-WORKFLOW 实现的 MCP 工具标准化

功能:
- 工具定义和注册
- 工具调用和执行
- Schema 生成 (用于 LLM)
- 调用统计和监控
"""

import asyncio
import json
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any


class ToolStatus(str, Enum):
    """工具状态枚举"""
    ACTIVE = "active"
    INACTIVE = "inactive"
    ERROR = "error"


class ParameterType(str, Enum):
    """参数类型枚举"""
    STRING = "string"
    NUMBER = "number"
    INTEGER = "integer"
    BOOLEAN = "boolean"
    ARRAY = "array"
    OBJECT = "object"


@dataclass
class ToolParameter:
    """工具参数定义"""
    name: str
    type: ParameterType
    description: str = ""
    required: bool = False
    default: Any = None
    enum: list[Any] = field(default_factory=list)
    properties: dict[str, Any] = field(default_factory=dict)


@dataclass
class ToolDefinition:
    """工具定义"""
    id: str
    name: str
    description: str
    category: str = "general"
    version: str = "1.0.0"
    parameters: list[ToolParameter] = field(default_factory=list)
    input_schema: dict[str, Any] = field(default_factory=dict)
    output_schema: dict[str, Any] = field(default_factory=dict)
    handler: Callable | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class ToolCall:
    """工具调用记录"""
    tool_id: str
    parameters: dict[str, Any]
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    duration_ms: float = 0.0
    success: bool = False
    result: Any = None
    error: str | None = None


@dataclass
class ToolStats:
    """工具统计信息"""
    tool_id: str
    call_count: int = 0
    success_count: int = 0
    failure_count: int = 0
    avg_duration_ms: float = 0.0
    last_called: str | None = None
    success_rate: float = 0.0


class MCPToolRegistry:
    """
    MCP 工具注册中心

    标准化工具定义、调用和管理
    支持同步/异步工具执行
    """

    def __init__(self, enable_stats: bool = True):
        """
        初始化 MCP 工具注册中心

        Args:
            enable_stats: 是否启用统计
        """
        self.tools: dict[str, ToolDefinition] = {}
        self.tool_handlers: dict[str, Callable] = {}
        self.enable_stats = enable_stats
        self.call_history: list[ToolCall] = []
        self.stats: dict[str, ToolStats] = {}

    def register_tool(
        self,
        tool_definition: dict | ToolDefinition,
        handler: Callable | None = None
    ) -> bool:
        """
        注册工具

        Args:
            tool_definition: 工具定义 (字典或 ToolDefinition 对象)
            handler: 处理函数

        Returns:
            是否成功
        """
        try:
            # 转换为 ToolDefinition 对象
            if isinstance(tool_definition, dict):
                tool_def = self._dict_to_definition(tool_definition)
            else:
                tool_def = tool_definition

            # 如果没有 handler，使用提供的 handler
            if handler:
                tool_def.handler = handler
                self.tool_handlers[tool_def.id] = handler
            elif tool_def.id in self.tool_handlers:
                tool_def.handler = self.tool_handlers[tool_def.id]

            # 存储工具定义
            self.tools[tool_def.id] = tool_def

            # 初始化统计
            if self.enable_stats:
                self.stats[tool_def.id] = ToolStats(tool_id=tool_def.id)

            return True

        except Exception as e:
            print(f"Error registering tool: {e}")
            return False

    def _dict_to_definition(self, definition: dict) -> ToolDefinition:
        """将字典转换为 ToolDefinition"""
        params = []
        for p in definition.get("parameters", []):
            if isinstance(p, dict):
                params.append(ToolParameter(
                    name=p.get("name", ""),
                    type=ParameterType(p.get("type", "string")),
                    description=p.get("description", ""),
                    required=p.get("required", False),
                    default=p.get("default"),
                    enum=p.get("enum", []),
                    properties=p.get("properties", {})
                ))
            elif isinstance(p, ToolParameter):
                params.append(p)

        return ToolDefinition(
            id=definition.get("id", ""),
            name=definition.get("name", ""),
            description=definition.get("description", ""),
            category=definition.get("category", "general"),
            version=definition.get("version", "1.0.0"),
            parameters=params,
            input_schema=definition.get("inputSchema", {}),
            output_schema=definition.get("outputSchema", {}),
            metadata=definition.get("metadata", {})
        )

    def unregister_tool(self, tool_id: str) -> bool:
        """
        注销工具

        Args:
            tool_id: 工具ID

        Returns:
            是否成功
        """
        if tool_id in self.tools:
            del self.tools[tool_id]
            if tool_id in self.tool_handlers:
                del self.tool_handlers[tool_id]
            if tool_id in self.stats:
                del self.stats[tool_id]
            return True
        return False

    def get_tool(self, tool_id: str) -> ToolDefinition | None:
        """
        获取工具定义

        Args:
            tool_id: 工具ID

        Returns:
            工具定义
        """
        return self.tools.get(tool_id)

    async def call_tool(
        self,
        tool_id: str,
        parameters: dict[str, Any],
        timeout: float = 30.0
    ) -> dict:
        """
        调用工具

        Args:
            tool_id: 工具ID
            parameters: 参数字典
            timeout: 超时时间（秒）

        Returns:
            调用结果
        """
        start_time = time.time()
        tool_call = ToolCall(tool_id=tool_id, parameters=parameters)

        if tool_id not in self.tools:
            tool_call.error = f"Tool {tool_id} not found"
            tool_call.success = False
            self.call_history.append(tool_call)
            return {"success": False, "error": tool_call.error}

        tool = self.tools[tool_id]

        try:
            # 执行工具
            if tool.handler:
                # 检查是否为异步函数
                if asyncio.iscoroutinefunction(tool.handler):
                    result = await asyncio.wait_for(
                        tool.handler(parameters),
                        timeout=timeout
                    )
                else:
                    result = tool.handler(parameters)
            else:
                # 使用通用执行器
                result = await self._execute_tool(tool, parameters)

            tool_call.success = True
            tool_call.result = result
            tool_call.duration_ms = (time.time() - start_time) * 1000

            # 更新统计
            if self.enable_stats:
                self._update_stats(tool_id, tool_call)

            self.call_history.append(tool_call)
            return {"success": True, "result": result, "duration_ms": tool_call.duration_ms}

        except asyncio.TimeoutError:
            tool_call.error = f"Timeout after {timeout}s"
            tool_call.success = False
            tool_call.duration_ms = (time.time() - start_time) * 1000

            if self.enable_stats:
                self._update_stats(tool_id, tool_call)

            self.call_history.append(tool_call)
            return {"success": False, "error": tool_call.error}

        except Exception as e:
            tool_call.error = str(e)
            tool_call.success = False
            tool_call.duration_ms = (time.time() - start_time) * 1000

            if self.enable_stats:
                self._update_stats(tool_id, tool_call)

            self.call_history.append(tool_call)
            return {"success": False, "error": str(e)}

    def _execute_tool(self, tool: ToolDefinition, parameters: dict) -> Any:
        """
        执行工具的默认实现

        可以在子类中重写
        """
        return {"status": "executed", "tool_id": tool.id, "params": parameters}

    def _update_stats(self, tool_id: str, tool_call: ToolCall):
        """更新工具统计"""
        if tool_id not in self.stats:
            self.stats[tool_id] = ToolStats(tool_id=tool_id)

        stats = self.stats[tool_id]
        stats.call_count += 1

        if tool_call.success:
            stats.success_count += 1
        else:
            stats.failure_count += 1

        # 计算平均执行时间
        if stats.call_count > 1:
            stats.avg_duration_ms = (
                (stats.avg_duration_ms * (stats.call_count - 1) + tool_call.duration_ms)
                / stats.call_count
            )
        else:
            stats.avg_duration_ms = tool_call.duration_ms

        stats.last_called = tool_call.timestamp
        stats.success_rate = stats.success_count / stats.call_count if stats.call_count > 0 else 0.0

    def get_tool_schema(self, tool_id: str) -> dict:
        """
        获取工具 Schema (用于 LLM)

        Args:
            tool_id: 工具ID

        Returns:
            工具 Schema
        """
        if tool_id not in self.tools:
            return {}

        tool = self.tools[tool_id]

        # 构建参数 schema
        params_schema = {
            "type": "object",
            "properties": {},
            "required": []
        }

        for param in tool.parameters:
            param_def = {
                "type": param.type.value,
                "description": param.description
            }

            if param.enum:
                param_def["enum"] = param.enum

            if param.default is not None:
                param_def["default"] = param.default

            if param.properties:
                param_def["properties"] = param.properties

            params_schema["properties"][param.name] = param_def

            if param.required:
                params_schema["required"].append(param.name)

        return {
            "name": tool_id,
            "description": tool.description,
            "parameters": params_schema,
            "category": tool.category,
            "version": tool.version
        }

    def list_available_tools(
        self,
        category: str | None = None,
        include_inactive: bool = False
    ) -> list[str]:
        """
        列出可用工具

        Args:
            category: 分类过滤
            include_inactive: 是否包含非活跃工具

        Returns:
            工具ID列表
        """
        tool_ids = []

        for tool_id, tool in self.tools.items():
            if category and tool.category != category:
                continue
            tool_ids.append(tool_id)

        return tool_ids

    def get_all_schemas(self) -> list[dict]:
        """
        获取所有工具的 Schema

        Returns:
            所有 Schema 列表
        """
        return [self.get_tool_schema(tool_id) for tool_id in self.tools.keys()]

    def get_stats(self, tool_id: str) -> ToolStats | None:
        """
        获取工具统计

        Args:
            tool_id: 工具ID

        Returns:
            统计信息
        """
        return self.stats.get(tool_id)

    def get_all_stats(self) -> dict[str, ToolStats]:
        """
        获取所有工具统计

        Returns:
            统计信息字典
        """
        return self.stats.copy()

    def get_call_history(
        self,
        tool_id: str | None = None,
        limit: int = 100
    ) -> list[dict]:
        """
        获取调用历史

        Args:
            tool_id: 工具ID过滤
            limit: 返回数量限制

        Returns:
            调用历史列表
        """
        history = self.call_history

        if tool_id:
            history = [h for h in history if h.tool_id == tool_id]

        return [
            {
                "tool_id": h.tool_id,
                "parameters": h.parameters,
                "timestamp": h.timestamp,
                "duration_ms": h.duration_ms,
                "success": h.success,
                "result": str(h.result)[:100] if h.result else None,
                "error": h.error
            }
            for h in history[-limit:]
        ]

    def clear_history(self):
        """清空调用历史"""
        self.call_history.clear()

    def export_tools(self) -> list[dict]:
        """
        导出工具定义

        Returns:
            工具定义列表
        """
        tools = []

        for _tool_id, tool in self.tools.items():
            tools.append({
                "id": tool.id,
                "name": tool.name,
                "description": tool.description,
                "category": tool.category,
                "version": tool.version,
                "parameters": [
                    {
                        "name": p.name,
                        "type": p.type.value,
                        "description": p.description,
                        "required": p.required,
                        "default": p.default,
                        "enum": p.enum
                    }
                    for p in tool.parameters
                ],
                "input_schema": tool.input_schema,
                "output_schema": tool.output_schema,
                "metadata": tool.metadata
            })

        return tools


# ===== 内置工具示例 =====

def create_builtin_tools() -> list[dict]:
    """
    创建内置工具定义

    Returns:
        工具定义列表
    """
    return [
        {
            "id": "read_file",
            "name": "ReadFile",
            "description": "读取文件内容",
            "category": "filesystem",
            "parameters": [
                {
                    "name": "path",
                    "type": "string",
                    "description": "文件路径",
                    "required": True
                },
                {
                    "name": "encoding",
                    "type": "string",
                    "description": "文件编码",
                    "default": "utf-8"
                }
            ]
        },
        {
            "id": "write_file",
            "name": "WriteFile",
            "description": "写入文件内容",
            "category": "filesystem",
            "parameters": [
                {
                    "name": "path",
                    "type": "string",
                    "description": "文件路径",
                    "required": True
                },
                {
                    "name": "content",
                    "type": "string",
                    "description": "文件内容",
                    "required": True
                },
                {
                    "name": "encoding",
                    "type": "string",
                    "description": "文件编码",
                    "default": "utf-8"
                }
            ]
        },
        {
            "id": "execute_command",
            "name": "ExecuteCommand",
            "description": "执行系统命令",
            "category": "system",
            "parameters": [
                {
                    "name": "command",
                    "type": "string",
                    "description": "要执行的命令",
                    "required": True
                },
                {
                    "name": "timeout",
                    "type": "number",
                    "description": "超时时间（秒）",
                    "default": 30
                }
            ]
        },
        {
            "id": "search",
            "name": "Search",
            "description": "搜索内容",
            "category": "search",
            "parameters": [
                {
                    "name": "query",
                    "type": "string",
                    "description": "搜索查询",
                    "required": True
                },
                {
                    "name": "limit",
                    "type": "integer",
                    "description": "结果数量限制",
                    "default": 10
                }
            ]
        }
    ]


# ===== 便捷函数 =====

def create_mcp_registry() -> MCPToolRegistry:
    """
    创建 MCP 工具注册中心

    Returns:
        MCPToolRegistry 实例
    """
    registry = MCPToolRegistry()

    # 注册内置工具
    for tool_def in create_builtin_tools():
        registry.register_tool(tool_def)

    return registry


# ===== 测试 =====

if __name__ == "__main__":

    # 创建注册中心
    registry = MCPToolRegistry()

    # 注册自定义工具
    def hello_tool(params):
        name = params.get("name", "World")
        return {"message": f"Hello, {name}!"}

    registry.register_tool({
        "id": "hello",
        "name": "Hello",
        "description": "打招呼工具",
        "category": "test",
        "parameters": [
            {
                "name": "name",
                "type": "string",
                "description": "名字",
                "required": False,
                "default": "World"
            }
        ]
    }, handler=hello_tool)

    # 测试调用
    print("=== 测试工具调用 ===")

    # 同步调用
    result = asyncio.run(registry.call_tool("hello", {"name": "PAI"}))
    print(f"调用结果: {result}")

    # 获取 Schema
    print("\n=== 获取 Schema ===")
    schema = registry.get_tool_schema("hello")
    print(f"Schema: {json.dumps(schema, indent=2, ensure_ascii=False)}")

    # 统计
    print("\n=== 统计信息 ===")
    stats = registry.get_stats("hello")
    print(f"Stats: {stats}")

    # 调用历史
    print("\n=== 调用历史 ===")
    history = registry.get_call_history()
    print(f"History: {history}")
