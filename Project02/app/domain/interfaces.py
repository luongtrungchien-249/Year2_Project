from abc import ABC, abstractmethod
from typing import List, Dict, Any, AsyncGenerator, Type, Optional
from pydantic import BaseModel
from app.domain.entities import Message, AgentConfig, LLMResponse

class ITool(ABC):
    """
    Domain Interface for any executable Agent Tool.
    Enforces Pydantic schema for structured validation & OpenAPI specs.
    """
    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @property
    @abstractmethod
    def description(self) -> str:
        pass

    @property
    @abstractmethod
    def args_schema(self) -> Type[BaseModel]:
        """Pydantic model representing expected input parameters."""
        pass

    @abstractmethod
    async def execute(self, **kwargs) -> str:
        """Executes the tool with validated keyword arguments."""
        pass

    def to_openai_tool(self) -> Dict[str, Any]:
        """Generates OpenAI JSON Schema for Native Tool Calling."""
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.args_schema.model_json_schema()
            }
        }

class ILLMService(ABC):
    """
    Domain Interface for Async LLM communication.
    """
    @abstractmethod
    async def generate(
        self,
        messages: List[Message],
        config: AgentConfig,
        tools: Optional[List[ITool]] = None
    ) -> LLMResponse:
        pass

    @abstractmethod
    async def generate_stream(
        self,
        messages: List[Message],
        config: AgentConfig
    ) -> AsyncGenerator[str, None]:
        pass

class IConfigRepository(ABC):
    """
    Domain Interface for Configuration Management.
    """
    @abstractmethod
    async def get_config(self) -> AgentConfig:
        pass

    @abstractmethod
    async def save_config(self, config: AgentConfig) -> None:
        pass
