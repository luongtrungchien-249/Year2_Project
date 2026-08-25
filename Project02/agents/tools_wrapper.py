from typing import List, Optional
from app.domain.interfaces import ITool
from app.adapters.tools.registry import ToolRegistry, create_default_tool_registry
from app.adapters.tools.math_tool import CalculateTool
from app.adapters.tools.file_tools import ListDirectoryTool, ReadFileTool, WriteFileTool

class AgentToolsManager:
    """
    High-level Tool Manager for Autonomous Agents.
    Enables adding custom tools and loading default tools.
    """
    def __init__(self, registry: Optional[ToolRegistry] = None):
        self.registry = registry or create_default_tool_registry()

    def register_tool(self, tool: ITool) -> None:
        self.registry.register(tool)

    def get_tool(self, name: str) -> Optional[ITool]:
        return self.registry.get(name)

    def get_all_tools(self) -> List[ITool]:
        return self.registry.get_all()

    def get_openai_tools(self):
        return self.registry.get_openai_tools_schema()

    async def execute(self, tool_name: str, arguments) -> str:
        return await self.registry.execute_tool(tool_name, arguments)
