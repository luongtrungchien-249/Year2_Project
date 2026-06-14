from typing import List, Dict, Any, Optional

class Message:
    """
    Core Domain Entity: Represents a single message in a chat history.
    """
    def __init__(self, role: str, content: str):
        self.role = role
        self.content = content

    def to_dict(self) -> Dict[str, str]:
        return {"role": self.role, "content": self.content}

    @classmethod
    def from_dict(cls, data: Dict[str, str]) -> 'Message':
        return cls(role=data.get("role", "user"), content=data.get("content", ""))


class AgentConfig:
    """
    Core Domain Entity: Represents LLM configuration parameters.
    """
    def __init__(
        self,
        api_key: str = "",
        base_url: str = "",
        model: str = "gpt-4o-mini",
        temperature: float = 0.7,
        max_tokens: int = 1500
    ):
        self.api_key = api_key
        self.base_url = base_url
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens

    def to_dict(self) -> Dict[str, Any]:
        return {
            "api_key": self.api_key,
            "base_url": self.base_url,
            "model": self.model,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens
        }


class TokenUsage:
    """
    Core Domain Entity: Tracks input, output, and total token usage.
    """
    def __init__(self, input_tokens: int = 0, output_tokens: int = 0):
        self.input_tokens = input_tokens
        self.output_tokens = output_tokens
        self.total_tokens = input_tokens + output_tokens


class AgentStep:
    """
    Core Domain Entity: Represents an individual step in the ReAct execution flow.
    Types: 'thought', 'action', 'observation', 'final_answer'
    """
    def __init__(self, step_type: str, content: str, metadata: Optional[Dict[str, Any]] = None):
        self.step_type = step_type  # 'thought', 'action', 'observation', 'final_answer'
        self.content = content
        self.metadata = metadata or {}

    def to_dict(self) -> Dict[str, Any]:
        result = {
            "type": self.step_type,
            "content": self.content
        }
        if self.metadata:
            result.update(self.metadata)
        return result
