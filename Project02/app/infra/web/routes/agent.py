import json
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from app.domain.entities import Message, MessageRole
from app.domain.interfaces import IConfigRepository
from app.usecases.async_agent_engine import AsyncAgentEngine
from app.usecases.chat_usecase import AsyncChatUseCase
from app.infra.web.dependencies import get_agent_engine, get_config_repo, get_chat_usecase
from app.core.telemetry import logger

router = APIRouter(prefix="/api/v1", tags=["Agent Operations"])

class AgentRunRequest(BaseModel):
    message: str = Field(..., min_length=1, description="User query or instruction")
    history: Optional[List[Dict[str, Any]]] = Field(default_factory=list, description="Chat history")

class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1)
    history: Optional[List[Dict[str, Any]]] = Field(default_factory=list)

@router.post("/agent/run")
async def run_agent_stream(
    payload: AgentRunRequest,
    engine: AsyncAgentEngine = Depends(get_agent_engine),
    config_repo: IConfigRepository = Depends(get_config_repo)
):
    """
    Server-Sent Events (SSE) Streaming Endpoint for Agent Execution.
    """
    config = await config_repo.get_config()

    history_messages: List[Message] = []
    for h in payload.history:
        role_str = h.get("role", "user")
        try:
            role_enum = MessageRole(role_str)
        except ValueError:
            role_enum = MessageRole.USER
        history_messages.append(
            Message(role=role_enum, content=h.get("content", ""))
        )

    async def event_generator():
        try:
            async for step in engine.execute(payload.message, config, history_messages):
                event_data = json.dumps(step.to_event_payload(), ensure_ascii=False)
                yield f"data: {event_data}\n\n"
        except Exception as e:
            logger.error(f"SSE Streaming failure: {e}")
            error_data = json.dumps({
                "type": "error",
                "content": f"Internal Server Error: {str(e)}",
                "metadata": {}
            })
            yield f"data: {error_data}\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")

@router.post("/chat")
async def run_direct_chat(
    payload: ChatRequest,
    chat_usecase: AsyncChatUseCase = Depends(get_chat_usecase),
    config_repo: IConfigRepository = Depends(get_config_repo)
):
    """
    Standard synchronous JSON endpoint for direct chat without tool calling.
    """
    config = await config_repo.get_config()
    history_messages: List[Message] = []
    for h in payload.history:
        role_str = h.get("role", "user")
        try:
            role_enum = MessageRole(role_str)
        except ValueError:
            role_enum = MessageRole.USER
        history_messages.append(
            Message(role=role_enum, content=h.get("content", ""))
        )

    try:
        response = await chat_usecase.execute(payload.message, config, history_messages)
        return {
            "content": response.content,
            "usage": response.usage.model_dump()
        }
    except Exception as e:
        logger.error(f"Direct chat failure: {e}")
        raise HTTPException(status_code=500, detail=str(e))
