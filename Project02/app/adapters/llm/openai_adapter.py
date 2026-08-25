import json
import asyncio
from typing import List, Dict, Any, AsyncGenerator, Optional
from openai import AsyncOpenAI, APIError, APITimeoutError, RateLimitError
from app.domain.entities import Message, AgentConfig, LLMResponse, ToolCallPayload, FunctionCall, TokenUsage
from app.domain.interfaces import ILLMService, ITool
from app.core.telemetry import logger

class AsyncOpenAILLMAdapter(ILLMService):
    """
    Production-grade Async LLM Adapter.
    Interacts with OpenAI, Ollama, LM Studio, vLLM via AsyncOpenAI client.
    Supports Native Function/Tool Calling and Streaming.
    """
    def _get_client(self, config: AgentConfig) -> AsyncOpenAI:
        api_key = config.api_key or "local-token"
        if config.base_url:
            return AsyncOpenAI(api_key=api_key, base_url=config.base_url)
        return AsyncOpenAI(api_key=api_key)

    async def generate(
        self,
        messages: List[Message],
        config: AgentConfig,
        tools: Optional[List[ITool]] = None
    ) -> LLMResponse:
        client = self._get_client(config)
        api_messages = [m.to_llm_dict() for m in messages]
        
        tool_schemas = [t.to_openai_tool() for t in tools] if tools else None

        kwargs: Dict[str, Any] = {
            "model": config.model,
            "messages": api_messages,
            "temperature": config.temperature,
            "max_tokens": config.max_tokens,
            "timeout": 45.0
        }
        if tool_schemas:
            kwargs["tools"] = tool_schemas
            kwargs["tool_choice"] = "auto"

        max_retries = 3
        last_error = None

        for attempt in range(1, max_retries + 1):
            try:
                logger.info(f"Invoking Async LLM ({config.model}) - Attempt {attempt}")
                response = await client.chat.completions.create(**kwargs)
                choice = response.choices[0]
                message = choice.message

                # Parse Native Tool Calls
                tool_calls_payload = None
                if message.tool_calls:
                    tool_calls_payload = []
                    for tc in message.tool_calls:
                        tool_calls_payload.append(
                            ToolCallPayload(
                                id=tc.id,
                                type=tc.type,
                                function=FunctionCall(
                                    name=tc.function.name,
                                    arguments=tc.function.arguments
                                )
                            )
                        )

                # Parse Token Usage
                usage = TokenUsage()
                if response.usage:
                    usage = TokenUsage(
                        input_tokens=response.usage.prompt_tokens,
                        output_tokens=response.usage.completion_tokens,
                        total_tokens=response.usage.total_tokens
                    )

                return LLMResponse(
                    content=message.content or "",
                    tool_calls=tool_calls_payload,
                    usage=usage
                )

            except (APITimeoutError, RateLimitError) as e:
                logger.warning(f"Transient LLM Error on attempt {attempt}: {e}")
                last_error = e
                await asyncio.sleep(1.5 * (2 ** (attempt - 1)))
            except APIError as e:
                logger.error(f"OpenAI API Fatal Error: {e}")
                raise e
            except Exception as e:
                logger.error(f"Unexpected LLM Failure: {e}")
                raise e

        if last_error:
            raise last_error

        raise RuntimeError("LLM request failed unexpectedly.")

    async def generate_stream(
        self,
        messages: List[Message],
        config: AgentConfig
    ) -> AsyncGenerator[str, None]:
        client = self._get_client(config)
        api_messages = [m.to_llm_dict() for m in messages]

        stream = await client.chat.completions.create(
            model=config.model,
            messages=api_messages,
            temperature=config.temperature,
            max_tokens=config.max_tokens,
            stream=True,
            timeout=45.0
        )

        async for chunk in stream:
            if chunk.choices and chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content
