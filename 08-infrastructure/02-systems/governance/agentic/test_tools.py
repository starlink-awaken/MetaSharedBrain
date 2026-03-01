"""
Unit tests for ToolRegistry, SkillRegistry, FileReadTool, and ReActLoop._act.

Tests verify:
- ToolRegistry operations (register, unregister, get_tool, get_all_schemas)
- SkillRegistry operations (register, unregister, get_skill)
- FileReadTool file reading with tempfile
- ReActLoop._act tool execution integration
"""

import os
import sys
import tempfile
from pathlib import Path

import pytest

agentic_dir = Path(__file__).parent
if str(agentic_dir) not in sys.path:
    sys.path.insert(0, str(agentic_dir))

from react_loop import ReActLoop  # noqa: E402
from tools import (  # noqa: E402
    FileReadTool,
    SkillDefinition,
    SkillRegistry,
    ToolRegistry,
    create_skill_registry,
    create_tool_registry,
)


class TestToolRegistry:
    """Tests for ToolRegistry basic operations."""

    def test_register_tool(self):
        registry = ToolRegistry()
        tool = FileReadTool()
        registry.register(tool)
        assert registry.count == 1
        assert "file_read" in registry.list_tools()

    def test_register_duplicate_raises_value_error(self):
        registry = ToolRegistry()
        tool = FileReadTool()
        registry.register(tool)
        with pytest.raises(ValueError, match="already registered"):
            registry.register(tool)

    def test_unregister_tool(self):
        registry = ToolRegistry()
        tool = FileReadTool()
        registry.register(tool)
        assert registry.unregister("file_read") is True
        assert registry.count == 0
        assert registry.unregister("file_read") is False

    def test_get_tool(self):
        registry = ToolRegistry()
        tool = FileReadTool()
        registry.register(tool)
        retrieved = registry.get_tool("file_read")
        assert retrieved is tool
        assert registry.get_tool("nonexistent") is None

    def test_get_all_schemas(self):
        registry = ToolRegistry()
        tool = FileReadTool()
        registry.register(tool)
        schemas = registry.get_all_schemas()
        assert len(schemas) == 1
        assert schemas[0]["name"] == "file_read"
        assert "description" in schemas[0]
        assert "parameters" in schemas[0]

    def test_list_tools(self):
        registry = ToolRegistry()
        tool = FileReadTool()
        registry.register(tool)
        tools = registry.list_tools()
        assert tools == ["file_read"]

    def test_count_property(self):
        registry = ToolRegistry()
        assert registry.count == 0
        registry.register(FileReadTool())
        assert registry.count == 1


class TestSkillRegistry:
    """Tests for SkillRegistry operations."""

    def test_register_skill(self):
        registry = SkillRegistry()
        skill = SkillDefinition(
            name="test_skill",
            description="A test skill",
            required_tools=["file_read"],
            tags=["test"],
        )
        registry.register(skill)
        assert registry.count == 1

    def test_register_duplicate_raises_value_error(self):
        registry = SkillRegistry()
        skill = SkillDefinition(name="test_skill", description="A test skill")
        registry.register(skill)
        with pytest.raises(ValueError, match="already registered"):
            registry.register(skill)

    def test_unregister_skill(self):
        registry = SkillRegistry()
        skill = SkillDefinition(name="test_skill", description="A test skill")
        registry.register(skill)
        assert registry.unregister("test_skill") is True
        assert registry.count == 0
        assert registry.unregister("test_skill") is False

    def test_get_skill(self):
        registry = SkillRegistry()
        skill = SkillDefinition(name="test_skill", description="A test skill")
        registry.register(skill)
        retrieved = registry.get_skill("test_skill")
        assert retrieved is skill
        assert registry.get_skill("nonexistent") is None

    def test_list_skills_enabled_only(self):
        registry = SkillRegistry()
        enabled_skill = SkillDefinition(name="enabled", description="Enabled", enabled=True)
        disabled_skill = SkillDefinition(name="disabled", description="Disabled", enabled=False)
        registry.register(enabled_skill)
        registry.register(disabled_skill)
        skills = registry.list_skills(enabled_only=True)
        assert len(skills) == 1
        assert skills[0].name == "enabled"

    def test_list_skills_all(self):
        registry = SkillRegistry()
        enabled_skill = SkillDefinition(name="enabled", description="Enabled", enabled=True)
        disabled_skill = SkillDefinition(name="disabled", description="Disabled", enabled=False)
        registry.register(enabled_skill)
        registry.register(disabled_skill)
        skills = registry.list_skills(enabled_only=False)
        assert len(skills) == 2

    def test_get_skill_names(self):
        registry = SkillRegistry()
        skill = SkillDefinition(name="test_skill", description="A test skill")
        registry.register(skill)
        names = registry.get_skill_names()
        assert "test_skill" in names


class TestFileReadTool:
    """Tests for FileReadTool using tempfile."""

    def test_tool_properties(self):
        tool = FileReadTool()
        assert tool.name == "file_read"
        assert "read" in tool.description.lower()
        assert "path" in tool.parameters["properties"]

    @pytest.mark.asyncio
    async def test_read_file_success(self):
        tool = FileReadTool()
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            f.write("Hello, World!")
            temp_path = f.name

        try:
            result = await tool.execute(path=temp_path)
            assert result["success"] is True
            assert result["result"] == "Hello, World!"
            assert "metadata" in result
            assert result["metadata"]["path"] == temp_path
        finally:
            os.unlink(temp_path)

    @pytest.mark.asyncio
    async def test_read_file_with_max_lines(self):
        tool = FileReadTool()
        content = "Line 1\nLine 2\nLine 3\nLine 4\nLine 5"
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            f.write(content)
            temp_path = f.name

        try:
            result = await tool.execute(path=temp_path, max_lines=2)
            assert result["success"] is True
            assert result["result"] == "Line 1\nLine 2\n"
        finally:
            os.unlink(temp_path)

    @pytest.mark.asyncio
    async def test_read_nonexistent_file(self):
        tool = FileReadTool()
        result = await tool.execute(path="/nonexistent/path/file.txt")
        assert result["success"] is False
        assert "error" in result
        assert "not found" in result["error"].lower()

    @pytest.mark.asyncio
    async def test_read_missing_path_parameter(self):
        tool = FileReadTool()
        result = await tool.execute()
        assert result["success"] is False
        assert "error" in result
        assert "required" in result["error"].lower()

    def test_get_schema(self):
        tool = FileReadTool()
        schema = tool.get_schema()
        assert schema["name"] == "file_read"
        assert schema["description"] == tool.description
        assert schema["parameters"] == tool.parameters


class TestReActLoopAct:
    """Tests for ReActLoop._act tool execution."""

    @pytest.mark.asyncio
    async def test_act_no_tool_call(self):
        loop = ReActLoop()
        result = await loop._act({})
        assert result["action_type"] == "none"
        assert result["success"] is True
        assert result["result"] is None

    @pytest.mark.asyncio
    async def test_act_no_tool_registry(self):
        loop = ReActLoop(tool_registry=None)
        result = await loop._act({"tool_call": {"tool": "file_read", "args": {}}})
        assert result["action_type"] == "tool_call"
        assert result["success"] is False
        assert "ToolRegistry not configured" in result["error"]

    @pytest.mark.asyncio
    async def test_act_missing_tool_name(self):
        registry = ToolRegistry()
        loop = ReActLoop(tool_registry=registry)
        result = await loop._act({"tool_call": {"args": {}}})
        assert result["action_type"] == "tool_call"
        assert result["success"] is False
        assert "tool" in result["error"].lower()

    @pytest.mark.asyncio
    async def test_act_tool_not_found(self):
        registry = ToolRegistry()
        loop = ReActLoop(tool_registry=registry)
        result = await loop._act({"tool_call": {"tool": "nonexistent", "args": {}}})
        assert result["action_type"] == "tool_call"
        assert result["success"] is False
        assert "not found" in result["error"].lower()

    @pytest.mark.asyncio
    async def test_act_execute_file_read_tool(self):
        registry = create_tool_registry(include_builtins=True)
        loop = ReActLoop(tool_registry=registry)

        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            f.write("Test content for ReActLoop")
            temp_path = f.name

        try:
            result = await loop._act(
                {"tool_call": {"tool": "file_read", "args": {"path": temp_path}}}
            )
            assert result["action_type"] == "tool_call"
            assert result["success"] is True
            assert result["result"] == "Test content for ReActLoop"
            assert result["tool_name"] == "file_read"
        finally:
            os.unlink(temp_path)

    @pytest.mark.asyncio
    async def test_act_tool_execution_error(self):
        registry = create_tool_registry(include_builtins=True)
        loop = ReActLoop(tool_registry=registry)
        result = await loop._act(
            {"tool_call": {"tool": "file_read", "args": {"path": "/nonexistent"}}}
        )
        assert result["action_type"] == "tool_call"
        assert result["success"] is False
        assert "error" in result


class TestFactoryFunctions:
    """Tests for factory functions."""

    def test_create_tool_registry_with_builtins(self):
        registry = create_tool_registry(include_builtins=True)
        assert "file_read" in registry.list_tools()
        assert "bash_command" in registry.list_tools()

    def test_create_tool_registry_without_builtins(self):
        registry = create_tool_registry(include_builtins=False)
        assert registry.count == 0

    def test_create_skill_registry_with_defaults(self):
        registry = create_skill_registry(include_defaults=True)
        names = registry.get_skill_names()
        assert "code_review" in names
        assert "test_generation" in names
        assert "refactor" in names

    def test_create_skill_registry_without_defaults(self):
        registry = create_skill_registry(include_defaults=False)
        assert registry.count == 0
