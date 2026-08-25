from typing import List, Optional
from app.domain.entities import Message, MessageRole, AgentConfig, LLMResponse
from app.domain.interfaces import ILLMService

class AsyncChatUseCase:
    """
    Standard asynchronous chat completion use case.
    """
    def __init__(self, llm_service: ILLMService, mock_llm_service: Optional[ILLMService] = None):
        self.llm_service = llm_service
        self.mock_llm_service = mock_llm_service

    def _select_llm_service(self, config: AgentConfig) -> ILLMService:
        if config.model == "mock" or config.api_key == "mock" or (config.base_url and "mock" in config.base_url.lower()):
            if self.mock_llm_service:
                return self.mock_llm_service
        return self.llm_service

    async def execute(
        self,
        user_query: str,
        config: AgentConfig,
        history: Optional[List[Message]] = None
    ) -> LLMResponse:
        active_llm = self._select_llm_service(config)

        messages = [
            Message(role=MessageRole.SYSTEM, content="You are a smart, professional, helpful AI Assistant.")
        ]
        if history:
            messages.extend(history)
        messages.append(Message(role=MessageRole.USER, content=user_query))

        return await active_llm.generate(messages=messages, config=config)
