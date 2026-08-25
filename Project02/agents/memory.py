from typing import List, Optional
from app.domain.entities import Message, MessageRole

class ConversationMemory:
    """
    Manages agent conversation history with token budgeting and sliding window pruning.
    """
    def __init__(self, max_messages: int = 30):
        self.max_messages = max_messages
        self._history: List[Message] = []

    def add_message(self, message: Message) -> None:
        self._history.append(message)
        self._trim_if_needed()

    def add_user_message(self, content: str) -> None:
        self.add_message(Message(role=MessageRole.USER, content=content))

    def add_assistant_message(self, content: str, tool_calls=None) -> None:
        self.add_message(Message(role=MessageRole.ASSISTANT, content=content, tool_calls=tool_calls))

    def add_tool_result(self, name: str, tool_call_id: str, content: str) -> None:
        self.add_message(Message(
            role=MessageRole.TOOL,
            name=name,
            tool_call_id=tool_call_id,
            content=content
        ))

    def get_messages(self, system_prompt: Optional[str] = None) -> List[Message]:
        messages: List[Message] = []
        if system_prompt:
            messages.append(Message(role=MessageRole.SYSTEM, content=system_prompt))
        messages.extend(self._history)
        return messages

    def clear(self) -> None:
        self._history.clear()

    def _trim_if_needed(self) -> None:
        if len(self._history) > self.max_messages:
            # Keep recent messages
            self._history = self._history[-self.max_messages:]
