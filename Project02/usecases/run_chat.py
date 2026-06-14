from typing import List, Dict, Any
from domain.entities import Message, AgentConfig
from domain.interfaces import ILLMService

class RunChatUseCase:
    """
    Application Use Case: Executes standard chat without tools.
    """
    def __init__(self, llm_service: ILLMService):
        self.llm_service = llm_service

    def execute(self, user_query: str, config: AgentConfig, history: List[Message] = None) -> Dict[str, Any]:
        messages = [Message("system", "You are a helpful, smart assistant.")]
        if history:
            messages.extend(history)
        messages.append(Message("user", user_query))
        
        return self.llm_service.chat(messages, config)
