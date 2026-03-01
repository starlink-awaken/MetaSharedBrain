"""
Tool & Skill Registry — Core Abstractions for Agentic Tool Use
工具与技能注册中心 — 智能体工具调用的核心抽象

基于 RFC-20260216-AGENTIC-WORKFLOW Phase 3 实现。

提供:
- Tool ABC: 所有工具的抽象基类
- ToolRegistry: 工具注册与发现
- SkillRegistry: 高级技能注册（技能 = 工具组合 + 策略）
- FileReadTool: 文件读取工具
- BashCommandTool: Bash 命令执行工具
"""

import abc
import asyncio
import os
from dataclasses import dataclass, field
from typing import Any

# ---------------------------------------------------------------------------
# Tool Abstract Base Class
# ---------------------------------------------------------------------------


class Tool(abc.ABC):
    """
    Abstract base class for all agentic tools.
    所有智能体工具的抽象基类。

    每个工具必须声明:
    - name: 工具的唯一标识符
    - description: 工具功能的自然语言描述
    - parameters: JSON Schema 格式的参数定义

    并实现:
    - execute(**kwargs): 异步执行工具逻辑
    """

    @property
    @abc.abstractmethod
    def name(self) -> str:
        """工具的唯一名称标识符。"""
        ...

    @property
    @abc.abstractmethod
    def description(self) -> str:
        """工具功能的自然语言描述，供 LLM 理解和选择工具。"""
        ...

    @property
    @abc.abstractmethod
    def parameters(self) -> dict[str, Any]:
        """
        工具参数的 JSON Schema 定义。

        Returns:
            Dict conforming to JSON Schema, e.g.:
            {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "File path"}
                },
                "required": ["path"]
            }
        """
        ...

    @abc.abstractmethod
    async def execute(self, **kwargs: Any) -> dict[str, Any]:
        """
        执行工具逻辑。

        Args:
            **kwargs: 由 parameters schema 定义的参数。

        Returns:
            Dict with at least {"success": bool, "result": Any}.
            失败时包含 "error" 字段。
        """
        ...

    def get_schema(self) -> dict[str, Any]:
        """
        返回工具的完整 schema，供 LLM function-calling 使用。

        Returns:
            OpenAI-compatible function schema dict.
        """
        return {
            "name": self.name,
            "description": self.description,
            "parameters": self.parameters,
        }


# ---------------------------------------------------------------------------
# Tool Registry
# ---------------------------------------------------------------------------


class ToolRegistry:
    """
    Tool Registry — 工具注册中心。

    管理工具实例的注册、查找和 schema 导出。
    ReActLoop 通过此注册中心发现和调用可用工具。
    """

    def __init__(self) -> None:
        self._tools: dict[str, Tool] = {}

    def register(self, tool: Tool) -> None:
        """
        注册一个工具实例。

        Args:
            tool: Tool 实例。

        Raises:
            ValueError: 如果同名工具已注册。
        """
        if tool.name in self._tools:
            raise ValueError(
                f"Tool '{tool.name}' is already registered. "
                f"Unregister it first or use a different name."
            )
        self._tools[tool.name] = tool

    def unregister(self, name: str) -> bool:
        """
        注销指定名称的工具。

        Args:
            name: 工具名称。

        Returns:
            True if removed, False if not found.
        """
        if name in self._tools:
            del self._tools[name]
            return True
        return False

    def get_tool(self, name: str) -> Tool | None:
        """
        按名称获取工具实例。

        Args:
            name: 工具名称。

        Returns:
            Tool instance or None if not found.
        """
        return self._tools.get(name)

    def get_all_schemas(self) -> list[dict[str, Any]]:
        """
        返回所有已注册工具的 schema 列表。

        用于传递给 LLM 的 function/tool definitions。

        Returns:
            List of tool schema dicts.
        """
        return [tool.get_schema() for tool in self._tools.values()]

    def list_tools(self) -> list[str]:
        """返回所有已注册工具的名称列表。"""
        return list(self._tools.keys())

    @property
    def count(self) -> int:
        """已注册工具数量。"""
        return len(self._tools)


# ---------------------------------------------------------------------------
# Skill Registry
# ---------------------------------------------------------------------------


@dataclass
class SkillDefinition:
    """
    技能定义 — 高级能力的元数据描述。

    技能 ≠ 工具:
    - 工具是原子操作 (e.g., read_file, bash)
    - 技能是高级能力 (e.g., code_review, refactor, test_generation)
    - 技能可组合多个工具 + 策略模板
    """

    name: str
    description: str
    required_tools: list[str] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)
    enabled: bool = True


class SkillRegistry:
    """
    Skill Registry — 技能注册中心。

    管理高级技能的注册、查找和状态。
    技能是工具组合 + 策略，当前阶段为简单的名称/描述管理，
    后续将扩展为带 prompt template 的完整技能系统。
    """

    def __init__(self) -> None:
        self._skills: dict[str, SkillDefinition] = {}

    def register(self, skill: SkillDefinition) -> None:
        """
        注册一个技能。

        Args:
            skill: 技能定义实例。

        Raises:
            ValueError: 如果同名技能已注册。
        """
        if skill.name in self._skills:
            raise ValueError(f"Skill '{skill.name}' is already registered.")
        self._skills[skill.name] = skill

    def unregister(self, name: str) -> bool:
        """注销指定技能。Returns True if removed."""
        if name in self._skills:
            del self._skills[name]
            return True
        return False

    def get_skill(self, name: str) -> SkillDefinition | None:
        """按名称获取技能定义。"""
        return self._skills.get(name)

    def list_skills(self, enabled_only: bool = True) -> list[SkillDefinition]:
        """
        列出已注册的技能。

        Args:
            enabled_only: 若为 True，仅返回已启用的技能。

        Returns:
            List of SkillDefinition instances.
        """
        skills = list(self._skills.values())
        if enabled_only:
            skills = [s for s in skills if s.enabled]
        return skills

    def get_skill_names(self) -> list[str]:
        """返回所有已注册技能的名称。"""
        return list(self._skills.keys())

    @property
    def count(self) -> int:
        """已注册技能数量。"""
        return len(self._skills)


# ---------------------------------------------------------------------------
# Built-in Tools
# ---------------------------------------------------------------------------


class FileReadTool(Tool):
    """
    File Read Tool — 文件读取工具。

    读取指定路径的文件内容并返回。
    支持文本文件，自动检测编码。
    """

    @property
    def name(self) -> str:
        return "file_read"

    @property
    def description(self) -> str:
        return (
            "Read the contents of a file at the given path. "
            "Returns the file content as a string. "
            "Supports text files with UTF-8 or Latin-1 encoding."
        )

    @property
    def parameters(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "Absolute or relative path to the file to read.",
                },
                "max_lines": {
                    "type": "integer",
                    "description": "Maximum number of lines to read. -1 for all lines.",
                    "default": -1,
                },
            },
            "required": ["path"],
        }

    async def execute(self, **kwargs: Any) -> dict[str, Any]:
        """读取文件内容。"""
        path: str = kwargs.get("path", "")
        max_lines: int = kwargs.get("max_lines", -1)

        if not path:
            return {"success": False, "error": "Parameter 'path' is required."}

        resolved = os.path.expanduser(os.path.expandvars(path))

        if not os.path.exists(resolved):
            return {"success": False, "error": f"File not found: {resolved}"}

        if not os.path.isfile(resolved):
            return {"success": False, "error": f"Not a file: {resolved}"}

        try:
            with open(resolved, encoding="utf-8") as f:
                if max_lines > 0:
                    lines = []
                    for i, line in enumerate(f):
                        if i >= max_lines:
                            break
                        lines.append(line)
                    content = "".join(lines)
                else:
                    content = f.read()

            return {
                "success": True,
                "result": content,
                "metadata": {
                    "path": resolved,
                    "size_bytes": os.path.getsize(resolved),
                    "lines_read": content.count("\n") + (1 if content else 0),
                },
            }
        except UnicodeDecodeError:
            # Fallback to latin-1 for binary-ish text files
            try:
                with open(resolved, encoding="latin-1") as f:
                    content = f.read()
                return {
                    "success": True,
                    "result": content,
                    "metadata": {
                        "path": resolved,
                        "encoding": "latin-1",
                    },
                }
            except Exception as e:
                return {"success": False, "error": f"Read error: {e}"}
        except Exception as e:
            return {"success": False, "error": f"Read error: {e}"}


class BashCommandTool(Tool):
    """
    Bash Command Tool — Bash 命令执行工具。

    在子进程中执行 Bash 命令并返回 stdout/stderr。
    使用 asyncio.create_subprocess_shell 实现异步执行。
    内置超时保护，防止进程挂起。
    """

    DEFAULT_TIMEOUT: int = 30

    @property
    def name(self) -> str:
        return "bash_command"

    @property
    def description(self) -> str:
        return (
            "Execute a bash command and return stdout and stderr. "
            "Has a configurable timeout to prevent hanging. "
            "Use for running scripts, checking status, or system operations."
        )

    @property
    def parameters(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "command": {
                    "type": "string",
                    "description": "The bash command to execute.",
                },
                "timeout": {
                    "type": "integer",
                    "description": "Timeout in seconds. Default is 30.",
                    "default": 30,
                },
                "cwd": {
                    "type": "string",
                    "description": "Working directory for command execution. Defaults to current directory.",
                    "default": ".",
                },
            },
            "required": ["command"],
        }

    async def execute(self, **kwargs: Any) -> dict[str, Any]:
        """异步执行 Bash 命令。"""
        command: str = kwargs.get("command", "")
        timeout: int = kwargs.get("timeout", self.DEFAULT_TIMEOUT)
        cwd: str = kwargs.get("cwd", ".")

        if not command:
            return {"success": False, "error": "Parameter 'command' is required."}

        resolved_cwd = os.path.expanduser(os.path.expandvars(cwd))
        if not os.path.isdir(resolved_cwd):
            return {"success": False, "error": f"Working directory not found: {resolved_cwd}"}

        try:
            process = await asyncio.create_subprocess_shell(
                command,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                cwd=resolved_cwd,
            )

            stdout_bytes, stderr_bytes = await asyncio.wait_for(
                process.communicate(),
                timeout=timeout,
            )

            stdout = stdout_bytes.decode("utf-8", errors="replace")
            stderr = stderr_bytes.decode("utf-8", errors="replace")

            return {
                "success": process.returncode == 0,
                "result": stdout,
                "stderr": stderr,
                "return_code": process.returncode,
                "metadata": {
                    "command": command,
                    "cwd": resolved_cwd,
                    "timeout": timeout,
                },
            }

        except asyncio.TimeoutError:
            # Kill the process on timeout
            try:
                process.kill()
                await process.wait()
            except Exception:
                pass
            return {
                "success": False,
                "error": f"Command timed out after {timeout}s: {command}",
                "return_code": -1,
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"Execution error: {e}",
                "return_code": -1,
            }


# ---------------------------------------------------------------------------
# Factory Functions
# ---------------------------------------------------------------------------


def create_tool_registry(include_builtins: bool = True) -> ToolRegistry:
    """
    创建并返回一个 ToolRegistry 实例。

    Args:
        include_builtins: 若为 True，自动注册内置工具。

    Returns:
        Configured ToolRegistry instance.
    """
    registry = ToolRegistry()
    if include_builtins:
        registry.register(FileReadTool())
        registry.register(BashCommandTool())
    return registry


def create_skill_registry(include_defaults: bool = True) -> SkillRegistry:
    """
    创建并返回一个 SkillRegistry 实例。

    Args:
        include_defaults: 若为 True，注册默认技能定义。

    Returns:
        Configured SkillRegistry instance.
    """
    registry = SkillRegistry()
    if include_defaults:
        registry.register(
            SkillDefinition(
                name="code_review",
                description="Review code for quality, security, and best practices.",
                required_tools=["file_read"],
                tags=["analysis", "quality"],
            )
        )
        registry.register(
            SkillDefinition(
                name="test_generation",
                description="Generate unit tests for given source code.",
                required_tools=["file_read", "bash_command"],
                tags=["testing", "generation"],
            )
        )
        registry.register(
            SkillDefinition(
                name="refactor",
                description="Refactor code to improve structure and readability.",
                required_tools=["file_read"],
                tags=["refactoring", "quality"],
            )
        )
    return registry
