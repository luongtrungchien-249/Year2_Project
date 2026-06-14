from abc import ABC, abstractmethod
from typing import List, Dict, Any, Generator
from domain.entities import Message, AgentConfig

class ILLMService(ABC):
    """
    Domain Interface: Defines contract for LLM communication.
    """
    @abstractmethod
    def chat(self, messages: List[Message], config: AgentConfig) -> Dict[str, Any]:
        """
        Synchronous non-streaming chat invocation.
        Returns: Dict containing 'content' and 'usage' keys.
        """
        pass

    @abstractmethod
    def chat_stream(self, messages: List[Message], config: AgentConfig) -> Generator[str, None, None]:
        """
        Streaming chat invocation yielding text fragments.
        """
        pass


class ITool(ABC):
    """
    Domain Interface: Defines contract for any executable tool that the Agent can call.
    """
    @property
    @abstractmethod
    def name(self) -> str:
        """
        The name of the tool used by the Agent to invoke it.
        """
        pass

    @property
    @abstractmethod
    def description(self) -> str:
        """
        The description of the tool describing what it does and how to pass arguments.
        """
        pass

    @abstractmethod
    def execute(self, argument: str) -> str:
        """
        Executes the tool with the string argument and returns string observation.
        """
        pass


class IConfigRepository(ABC):
    """
    Domain Interface: Defines contract for fetching and updating Agent configurations.
    """
    @abstractmethod
    def get_config(self) -> AgentConfig:
        """
        Retrieves the saved LLM configuration.
        """
        pass

    @abstractmethod
    def save_config(self, config: AgentConfig) -> None:
        """
        Saves/updates the LLM configuration.
        """
        pass
