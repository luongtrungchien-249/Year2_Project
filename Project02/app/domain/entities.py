from enum import Enum
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

class StepType(str, Enum):
    THOUGHT = "thought"
    TOOL_CALL = "action"
    OBSERVATION = "observation"
    FINAL_ANSWER = "final_answer"
    ERROR = "error"

class MessageRole(str, Enum):
    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"
    TOOL = "tool"

class FunctionCall(BaseModel):
    name: str
    arguments: str

class ToolCallPayload(BaseModel):
    id: str
    type: str = "function"
    function: FunctionCall

class Message(BaseModel):
    role: MessageRole
    content: Optional[str] = ""
    name: Optional[str] = None
    tool_call_id: Optional[str] = None
    tool_calls: Optional[List[ToolCallPayload]] = None

    def to_llm_dict(self) -> Dict[str, Any]:
        """Convert to OpenAI-compatible message dictionary."""
        data: Dict[str, Any] = {"role": self.role.value, "content": self.content or ""}
        if self.name:
            data["name"] = self.name
        if self.tool_call_id:
            data["tool_call_id"] = self.tool_call_id
        if self.tool_calls:
            data["tool_calls"] = [tc.model_dump() for tc in self.tool_calls]
        return data

class AgentConfig(BaseModel):
    """
    LLM Model and Generation parameters.
    """
    api_key: str = Field(default="", description="OpenAI/Provider API Key")
    base_url: Optional[str] = Field(default=None, description="Custom LLM API Base URL")
    model: str = Field(default="gpt-4o-mini", description="Model identifier")
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)
    max_tokens: int = Field(default=2000, ge=100, le=32000)

class TokenUsage(BaseModel):
    input_tokens: int = 0
    output_tokens: int = 0
    total_tokens: int = 0

class AgentStep(BaseModel):
    """
    Represents an event/step in the Agent Trajectory.
    """
    step_type: StepType
    content: str
    metadata: Dict[str, Any] = Field(default_factory=dict)

    def to_event_payload(self) -> Dict[str, Any]:
        return {
            "type": self.step_type.value,
            "content": self.content,
            "metadata": self.metadata
        }

class LLMResponse(BaseModel):
    content: Optional[str] = None
    tool_calls: Optional[List[ToolCallPayload]] = None
    usage: TokenUsage = Field(default_factory=TokenUsage)
