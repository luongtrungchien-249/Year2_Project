from pathlib import Path
from app.adapters.storage.json_config_repo import AsyncJSONConfigRepository
from app.adapters.llm.openai_adapter import AsyncOpenAILLMAdapter
from app.adapters.llm.mock_adapter import MockLLMServiceAdapter
from app.adapters.tools.registry import create_default_tool_registry
from app.usecases.async_agent_engine import AsyncAgentEngine
from app.usecases.chat_usecase import AsyncChatUseCase
from app.domain.interfaces import IConfigRepository

BASE_DIR = Path(__file__).resolve().parent.parent.parent.parent
CONFIG_FILE = BASE_DIR / "agent_config.json"

_config_repo = AsyncJSONConfigRepository(str(CONFIG_FILE))
_openai_llm = AsyncOpenAILLMAdapter()
_mock_llm = MockLLMServiceAdapter()
_tool_registry = create_default_tool_registry()

_agent_engine = AsyncAgentEngine(
    llm_service=_openai_llm,
    mock_llm_service=_mock_llm,
    tool_registry=_tool_registry
)

_chat_usecase = AsyncChatUseCase(
    llm_service=_openai_llm,
    mock_llm_service=_mock_llm
)

def get_config_repo() -> IConfigRepository:
    return _config_repo

def get_agent_engine() -> AsyncAgentEngine:
    return _agent_engine

def get_chat_usecase() -> AsyncChatUseCase:
    return _chat_usecase
