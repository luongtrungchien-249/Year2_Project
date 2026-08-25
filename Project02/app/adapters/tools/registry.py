import json
from typing import Dict, List, Any, Optional
from app.domain.interfaces import ITool
from app.adapters.tools.math_tool import CalculateTool
from app.adapters.tools.file_tools import ListDirectoryTool, ReadFileTool, WriteFileTool

class ToolRegistry:
    """
    Central Tool Management & Schema Generator.
    """
    def __init__(self, tools: Optional[List[ITool]] = None):
        self._tools: Dict[str, ITool] = {}
        if tools:
            for tool in tools:
                self.register(tool)

    def register(self, tool: ITool) -> None:
        self._tools[tool.name] = tool

    def get(self, name: str) -> Optional[ITool]:
        return self._tools.get(name)

    def get_all(self) -> List[ITool]:
        return list(self._tools.values())

    def get_openai_tools_schema(self) -> List[Dict[str, Any]]:
        return [tool.to_openai_tool() for tool in self._tools.values()]

    async def execute_tool(self, name: str, arguments_json_or_dict: Any) -> str:
        tool = self.get(name)
        if not tool:
            return f"Error: Tool '{name}' is not registered."

        try:
            # Parse arguments
            if isinstance(arguments_json_or_dict, str):
                args_dict = json.loads(arguments_json_or_dict) if arguments_json_or_dict.strip() else {}
            elif isinstance(arguments_json_or_dict, dict):
                args_dict = arguments_json_or_dict
            else:
                args_dict = {}

            # Validate arguments with Pydantic Schema
            validated_model = tool.args_schema.model_validate(args_dict)
            
            # Execute
            return await tool.execute(**validated_model.model_dump())
        except Exception as e:
            return f"Tool Execution Error ({name}): {str(e)}"

def create_default_tool_registry() -> ToolRegistry:
    registry = ToolRegistry()
    registry.register(CalculateTool())
    registry.register(ListDirectoryTool())
    registry.register(ReadFileTool())
    registry.register(WriteFileTool())
    return registry
